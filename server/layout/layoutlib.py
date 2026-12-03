"""Map layout core: songs and their AI scores in, an XY spot per song out (0 to 1, y down).

Route (a) of docs/research/map-layout-2026-12-02.md: genre bubbles on a fixed color wheel, stress
majorization inside them, new songs placed against a frozen map, pinned songs never touched.
No randomness anywhere: same input, same output.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import tomllib
import unicodedata
from dataclasses import dataclass, field, fields
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CONFIG = HERE / "config.toml"
DATA = REPO / "data"
VERSIONS = DATA / "names" / "versions.json"
SKETCH_DATA = REPO / "apps" / "web" / "sketch" / "data.js"
LAYOUT_DIR = DATA / "layout"
SCORES = LAYOUT_DIR / "song-scores.json"
POSITIONS = LAYOUT_DIR / "positions.json"
PREVIEW = LAYOUT_DIR / "preview.html"
LIBRARY_DB = DATA / "library.db"

STYLE_IDS = {
    "open format": "open", "open": "open", "edm": "open", "pop": "open", "house": "open",
    "trap": "trap",
    "new school": "new", "new": "new",
    "reggaeton": "reggaeton",
    "old school": "old", "old": "old",
    "salsa": "salsa",
    "merengue": "merengue",
}

# Region kinds a song is held inside.
IN_BUBBLE, BETWEEN, CENTER, FREE, RIVER = 0, 1, 2, 3, 4


# ---------------------------------------------------------------- input


def load_config(path: Path = CONFIG) -> dict:
    with open(path, "rb") as f:
        return tomllib.load(f)


def fold(s: str) -> str:
    """Accent- and case-blind, punctuation to spaces: 'Jhay Cortéz' -> 'jhay cortez'."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


@dataclass
class Song:
    id: str
    title: str
    artists: list[str]
    style_guess: str | None = None
    year_guess: int | None = None
    bpm: float | None = None


def load_songs(versions: Path = VERSIONS, sketch: Path = SKETCH_DATA) -> tuple[list[Song], str]:
    """Songs from the file-names step; the sketch's sample songs until that file exists."""
    if versions.exists():
        raw = json.loads(versions.read_text(encoding="utf-8"))
        songs = [
            Song(
                id=s["id"],
                title=s["title"],
                artists=list(s.get("artists") or []),
                style_guess=STYLE_IDS.get((s.get("style_guess") or "").lower()),
                year_guess=s.get("year_guess"),
            )
            for s in raw.get("songs", [])
            if s.get("id") and s.get("title")
        ]
        try:
            shown = str(Path(versions).resolve().relative_to(REPO))
        except ValueError:
            shown = str(versions)
        return sorted(songs, key=lambda s: s.id), shown
    rows = re.findall(
        r"\['([\w-]+)', '([^']*)', '([^']*)', '(\w+)', (\d+), (\d+)(?:, (?:true|false))?\]",
        sketch.read_text(encoding="utf-8"),
    )
    songs = [
        Song(id=i, title=t, artists=a.split(", "), style_guess=g, year_guess=int(y), bpm=float(b))
        for i, t, a, g, b, y in rows
    ]
    return sorted(songs, key=lambda s: s.id), str(sketch.relative_to(REPO))


def load_bpms(db: Path = LIBRARY_DB) -> dict[str, float]:
    """Song BPM from the library server's database, read only: the median of its versions,
    single-song versions first. Empty when the database or its songs are not there yet."""
    if not db.exists():
        return {}
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        rows = con.execute(
            """SELECT vs.song_id, v.bpm,
                      (SELECT COUNT(*) FROM version_song x WHERE x.version_id = v.id) AS n
               FROM version_song vs JOIN version v ON v.id = vs.version_id
               WHERE v.bpm IS NOT NULL AND v.bpm > 0"""
        ).fetchall()
        con.close()
    except sqlite3.Error:
        return {}
    solo: dict[str, list[float]] = {}
    any_: dict[str, list[float]] = {}
    for sid, bpm, n in rows:
        any_.setdefault(sid, []).append(float(bpm))
        if n == 1:
            solo.setdefault(sid, []).append(float(bpm))
    return {sid: float(np.median(solo.get(sid) or v)) for sid, v in any_.items()}


def load_db_pins(db: Path = LIBRARY_DB) -> dict[str, tuple[float, float]]:
    """Songs Rafa placed by hand, from the library server's placement table (read only).
    Only rows in the map's 0-to-1 space are taken."""
    if not db.exists():
        return {}
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        rows = con.execute(
            "SELECT song_id, x, y FROM placement WHERE source = 'rafa' OR pinned = 1"
        ).fetchall()
        con.close()
    except sqlite3.Error:
        return {}
    return {sid: (float(x), float(y)) for sid, x, y in rows if 0 <= x <= 1 and 0 <= y <= 1}


def load_json(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


# ---------------------------------------------------------------- features


@dataclass
class Features:
    ids: list[str]
    genre: np.ndarray  # n x G, rows sum to 1 (all zero for a song with no genre at all)
    year: np.ndarray  # nan when unknown
    energy: np.ndarray
    mood: np.ndarray
    bpm: np.ndarray
    scene: list[str | None]
    artists: list[frozenset[str]]
    scored: np.ndarray  # bool: has an AI score
    index: dict[str, int] = field(default_factory=dict)
    conf: list[str] = field(default_factory=list)  # the score's confidence: high, medium, low or none
    english: np.ndarray | None = None  # 0 Spanish lyrics to 1 English (or an international instrumental)


def build_features(songs: list[Song], scores: dict[str, dict], cfg: dict,
                   bpms: dict[str, float] | None = None) -> Features:
    gids = [g["id"] for g in cfg["genres"]]
    songs = sorted(songs, key=lambda s: s.id)  # the order songs arrive in never changes the map
    n, G = len(songs), len(gids)
    genre = np.zeros((n, G))
    year = np.full(n, np.nan)
    energy = np.full(n, np.nan)
    mood = np.full(n, np.nan)
    bpm = np.full(n, np.nan)
    scene: list[str | None] = []
    artists: list[frozenset[str]] = []
    scored = np.zeros(n, dtype=bool)
    conf: list[str] = []
    english = np.full(n, np.nan)
    bpms = bpms or {}
    for i, s in enumerate(songs):
        sc = scores.get(s.id)
        if sc and isinstance(sc.get("genre"), dict):
            for g, w in sc["genre"].items():
                if g in gids and w and w > 0:
                    genre[i, gids.index(g)] = float(w)
            scored[i] = genre[i].sum() > 0
        if not scored[i] and s.style_guess in gids:
            genre[i, gids.index(s.style_guess)] = 1.0
        tot = genre[i].sum()
        if tot > 0:
            genre[i] /= tot
        y = (sc or {}).get("year") or s.year_guess
        if y:
            year[i] = float(y)
        for arr, key in ((energy, "energy"), (mood, "mood")):
            v = (sc or {}).get(key)
            if v is not None:
                arr[i] = float(v)
        b = bpms.get(s.id) or s.bpm
        if b:
            bpm[i] = float(b)
        scene.append((sc or {}).get("scene") or None)
        conf.append((sc or {}).get("confidence") or "none")
        if (sc or {}).get("english") is not None:
            english[i] = float(sc["english"])
        names = s.artists or (sc or {}).get("artists_guess") or []  # the AI's guess only when none is known
        artists.append(frozenset(a for a in (fold(x) for x in names) if a))
    ids = [s.id for s in songs]
    return Features(ids, genre, year, energy, mood, bpm, scene, artists, scored,
                    {sid: i for i, sid in enumerate(ids)}, conf, english)


# ---------------------------------------------------------------- wheel and bubbles


def classify(genre_row: np.ndarray, between_min: float) -> tuple[int, int, int]:
    """(region kind, first genre index, second genre index or -1)."""
    if genre_row.sum() <= 0:
        return CENTER, -1, -1
    order = np.argsort(-genre_row, kind="stable")
    a, b = int(order[0]), int(order[1]) if len(order) > 1 else -1
    if b >= 0 and genre_row[b] >= between_min:
        return BETWEEN, a, b
    return IN_BUBBLE, a, -1


def genre_counts(feats: Features, cfg: dict) -> np.ndarray:
    """Songs per genre; a song between two genres counts half in each."""
    counts = np.zeros(len(cfg["genres"]))
    for row in feats.genre:
        kind, a, b = classify(row, cfg["map"]["between_min"])
        if kind == IN_BUBBLE:
            counts[a] += 1
        elif kind == BETWEEN:
            counts[a] += 0.5
            counts[b] += 0.5
    return counts


def river_index(cfg: dict) -> int:
    """The genre drawn as a timeline river instead of a bubble (v2: reggaeton), or -1."""
    rv = cfg.get("river") or {}
    gids = [g["id"] for g in cfg["genres"]]
    return gids.index(rv["genre"]) if rv.get("genre") in gids else -1


def make_geometry(feats: Features, cfg: dict, ty: np.ndarray | None = None) -> dict:
    if river_index(cfg) >= 0:
        return river_geometry(feats, cfg, ty)
    return wheel_geometry(feats, cfg)


def wheel_geometry(feats: Features, cfg: dict) -> dict:
    """Bubbles on a wheel in spectrum order. A bubble's slice of the wheel grows with the square
    root of its song count; its radius fills that slice. Scaled and centered into 0..1."""
    m = cfg["map"]
    G = len(cfg["genres"])
    counts = genre_counts(feats, cfg)
    size = np.sqrt(np.maximum(counts, m["min_songs"]))
    theta = 2 * math.pi * size / size.sum()
    phi = np.zeros(G)
    phi[0] = math.pi  # first genre centered at the left; increasing angle is clockwise (y down)
    for g in range(1, G):
        phi[g] = phi[g - 1] + (theta[g - 1] + theta[g]) / 2
    c = np.minimum(m["bubble_fill"] * np.sin(np.minimum(theta / 2, math.pi / 2)), m["max_bubble"])
    ux, uy = np.cos(phi), np.sin(phi)
    x0, x1 = (ux - c).min(), (ux + c).max()
    y0, y1 = (uy - c).min(), (uy + c).max()
    scale = (1 - 2 * m["margin"]) / max(x1 - x0, y1 - y0)
    cx, cy = 0.5 - scale * (x0 + x1) / 2, 0.5 - scale * (y0 + y1) / 2
    bubbles = {}
    for g, gd in enumerate(cfg["genres"]):
        bubbles[gd["id"]] = {
            "name": gd["name"], "hue": gd.get("hue", 0),
            "x": round(float(cx + scale * ux[g]), 6), "y": round(float(cy + scale * uy[g]), 6),
            "r": round(float(scale * c[g]), 6), "songs": float(counts[g]),
        }
    return {"wheel": {"x": round(float(cx), 6), "y": round(float(cy), 6), "r": round(float(scale), 6)},
            "bubbles": bubbles}


def river_geometry(feats: Features, cfg: dict, ty: np.ndarray | None) -> dict:
    """The wheel with one genre drawn as a river: a band along the wheel's circle, its length
    running through time. The other genres stay bubbles. Every genre gets room in proportion to
    its songs; the river's new end faces the genre listed before it (v2: Trap)."""
    m, rv = cfg["map"], cfg["river"]
    G = len(cfg["genres"])
    ri = river_index(cfg)
    counts = genre_counts(feats, cfg)
    n_eff = np.maximum(counts, m["min_songs"])
    hw, fill, gapa = rv["half_width"], m["bubble_fill"], rv["gap_angle"]

    def angles(k: float) -> np.ndarray:
        th = np.zeros(G)
        for g in range(G):
            if g == ri:  # area of a band = its length x its thickness, on a wheel of radius 1
                th[g] = math.pi * k * k * n_eff[g] / (2 * hw)
            else:
                c = min(k * math.sqrt(n_eff[g]), m["max_bubble"])
                th[g] = 2 * math.asin(min(c / fill, 0.999))
        return th

    lo, hi = 1e-4, 2.0
    for _ in range(100):  # the size at which everything fills the wheel exactly
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if angles(mid).sum() + G * gapa < 2 * math.pi else (lo, mid)
    th = angles(lo)
    phi = np.zeros(G)
    phi[0] = math.pi
    for g in range(1, G):
        phi[g] = phi[g - 1] + th[g - 1] / 2 + gapa + th[g] / 2
    phi = phi + (rv.get("mid_angle", phi[ri]) - phi[ri])  # turn the wheel so the river sits where asked
    c = np.minimum(fill * np.sin(np.minimum(th / 2, math.pi / 2)), m["max_bubble"])
    a_new, a_old = phi[ri] - th[ri] / 2, phi[ri] + th[ri] / 2
    pts = []
    for g in range(G):
        if g == ri:
            a = np.linspace(a_new, a_old, 240)
            for rad in (1 - hw, 1 + hw):
                pts += list(zip(rad * np.cos(a), rad * np.sin(a)))
        else:
            ux, uy = math.cos(phi[g]), math.sin(phi[g])
            pts += [(ux - c[g], uy - c[g]), (ux + c[g], uy + c[g])]
    P = np.array(pts)
    x0, y0 = P.min(axis=0)
    x1, y1 = P.max(axis=0)
    scale = (1 - 2 * m["margin"]) / max(x1 - x0, y1 - y0)
    cx, cy = 0.5 - scale * (x0 + x1) / 2, 0.5 - scale * (y0 + y1) / 2
    bubbles = {}
    for g, gd in enumerate(cfg["genres"]):
        if g == ri:
            bubbles[gd["id"]] = {
                "name": gd["name"], "hue": gd.get("hue", 0), "kind": "river",
                "x": round(float(cx), 6), "y": round(float(cy), 6), "r": round(float(scale), 6),
                "w": round(float(scale * hw), 6), "a_new": round(float(a_new), 6),
                "a_old": round(float(a_old), 6), "songs": float(counts[g]),
                "new_hue": rv.get("new_hue", 300), "old_hue": rv.get("old_hue", 20),
                "era_marks": rv.get("era_marks", []), "old_label": rv.get("old_label", ""),
                "timeline": timeline_table(feats, cfg, ty),
            }
        else:
            bubbles[gd["id"]] = {
                "name": gd["name"], "hue": gd.get("hue", 0),
                "x": round(float(cx + scale * math.cos(phi[g])), 6),
                "y": round(float(cy + scale * math.sin(phi[g])), 6),
                "r": round(float(scale * c[g]), 6), "songs": float(counts[g]),
            }
    return {"wheel": {"x": round(float(cx), 6), "y": round(float(cy), 6), "r": round(float(scale), 6)},
            "bubbles": bubbles}


def timeline_years(feats: Features, cfg: dict) -> tuple[np.ndarray, list[str]]:
    """The year each song sits at on the river. A year scored with high or medium confidence is
    used as is. Otherwise the song takes the median year of its nearest songs (found with the year
    left out): a low-confidence guess is averaged with that and kept within 3 years of it, so a
    wrong guess cannot throw a song far along the river."""
    k = int(cfg["river"].get("neighbours_for_year", 7))
    sure = np.array([c in ("high", "medium") for c in feats.conf]) & ~np.isnan(feats.year)
    ty = feats.year.copy()
    src = ["score" if s else "" for s in sure]
    if not sure.any():
        ty[np.isnan(ty)] = np.nanmedian(ty) if (~np.isnan(ty)).any() else 2015.0
        return ty, ["score"] * len(ty)
    Dn = distances(feats, cfg, skip=("era",))
    cand = np.flatnonzero(sure)
    for i in np.flatnonzero(~sure):
        near = cand[np.argsort(Dn[i, cand], kind="stable")]
        near = near[near != i][:k]
        est = float(np.median(feats.year[near]))
        if np.isnan(feats.year[i]):
            ty[i], src[i] = est, "neighbours"
        else:
            ty[i] = float(np.clip((feats.year[i] + est) / 2, est - 3, est + 3))
            src[i] = "blend"
    return ty, src


def timeline_table(feats: Features, cfg: dict, ty: np.ndarray | None) -> dict:
    """Year -> place along the river, 0 at the old end, 1 at the new end. Half linear in years,
    half by how many river songs are older (config by_rank), so the busy recent years get room."""
    rv = cfg["river"]
    ri = river_index(cfg)
    years = np.arange(rv["first_year"], rv["last_year"] + 1, dtype=float)
    lin = (years - years[0]) / (years[-1] - years[0])
    on = np.array([classify(r, cfg["map"]["between_min"])[1:] for r in feats.genre])
    mine = (on[:, 0] == ri) | (on[:, 1] == ri) if len(on) else np.zeros(0, dtype=bool)
    vals = ty[mine] if ty is not None else np.zeros(0)
    vals = vals[~np.isnan(vals)]
    if vals.size:
        cdf = np.clip(years[:, None] - vals[None, :] + 0.5, 0, 1).mean(axis=1)
    else:
        cdf = lin
    t = (1 - rv["by_rank"]) * lin + rv["by_rank"] * cdf
    t = (t - t[0]) / max(t[-1] - t[0], 1e-9)
    return {"year": [int(y) for y in years], "t": [round(float(v), 5) for v in t]}


def timeline_t(geom: dict, cfg: dict, ty: np.ndarray) -> np.ndarray:
    gid = cfg["genres"][river_index(cfg)]["id"]
    tl = geom["bubbles"][gid]["timeline"]
    t = np.interp(ty, tl["year"], tl["t"])
    return np.where(np.isnan(ty), 0.5, t)


def river_point(b: dict, t: np.ndarray | float) -> np.ndarray:
    a = b["a_old"] + (b["a_new"] - b["a_old"]) * np.asarray(t)
    return np.stack([b["x"] + b["r"] * np.cos(a), b["y"] + b["r"] * np.sin(a)], axis=-1)


def anchors(geom: dict, cfg: dict) -> tuple[np.ndarray, np.ndarray]:
    gids = [g["id"] for g in cfg["genres"]]
    missing = [g for g in gids if g not in geom["bubbles"]]
    if missing:
        raise ValueError(f"genres {missing} have no bubble in the saved map: run with --full")
    A = np.array([[geom["bubbles"][g]["x"], geom["bubbles"][g]["y"]] for g in gids])
    R = np.array([geom["bubbles"][g]["r"] for g in gids])
    return A, R


@dataclass
class Regions:
    kind: np.ndarray  # n ints
    first: np.ndarray
    second: np.ndarray
    home: np.ndarray  # n x 2
    # disk (IN_BUBBLE, CENTER): centre p and radius rad
    # capsule (BETWEEN): segment p -> q, t in [t0, t1], radius rad
    p: np.ndarray
    q: np.ndarray
    rad: np.ndarray
    t0: np.ndarray
    t1: np.ndarray
    # river (RIVER): annular sector around p, radius r_in..rad, angle a0..a1 (amid in between);
    # tl: the song's place along the river, 0 old to 1 new (nan when not on the river)
    r_in: np.ndarray | None = None
    a0: np.ndarray | None = None
    a1: np.ndarray | None = None
    amid: np.ndarray | None = None
    tl: np.ndarray | None = None


T_LO, T_HI = 0.25, 0.75  # where along the line between two bubbles a "between" song may sit


def make_regions(feats: Features, geom: dict, cfg: dict, gap: float,
                 ty: np.ndarray | None = None) -> Regions:
    A, R = anchors(geom, cfg)
    w = geom["wheel"]
    n, G = len(feats.ids), len(cfg["genres"])
    gids = [g["id"] for g in cfg["genres"]]
    ri = river_index(cfg)
    kind = np.zeros(n, dtype=int)
    first = np.full(n, -1)
    second = np.full(n, -1)
    home = np.zeros((n, 2))
    p = np.zeros((n, 2))
    q = np.zeros((n, 2))
    rad = np.zeros(n)
    t0 = np.zeros(n)
    t1 = np.zeros(n)
    r_in, a0, a1, amid = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    tl = np.full(n, np.nan)
    # Each song's own anchor for every genre: a bubble's centre, or the river at the song's year.
    Ai = np.repeat(A[None, :, :], n, axis=0)
    if ri >= 0:
        rb = geom["bubbles"][gids[ri]]
        tl = timeline_t(geom, cfg, ty if ty is not None else np.full(n, np.nan))
        Ai[:, ri, :] = river_point(rb, tl)
        R = R.copy()
        R[ri] = rb["w"]
        span = rb["a_old"] - rb["a_new"]
        slack = cfg["river"]["slack"] * span
        edge = (gap / 2) / rb["r"]
    tilt = cfg.get("era_direction") or {}
    rank = era_rank(feats, cfg, ty)
    for i, row in enumerate(feats.genre):
        k, a, b = classify(row, cfg["map"]["between_min"])
        kind[i], first[i], second[i] = k, a, b
        if k == CENTER:
            home[i] = p[i] = (w["x"], w["y"])
            rad[i] = 0.3 * w["r"]
        elif k == BETWEEN:
            t = row[b] / (row[a] + row[b])
            home[i] = Ai[i, a] + t * (Ai[i, b] - Ai[i, a])
            p[i], q[i] = Ai[i, a], Ai[i, b]
            rad[i] = max(0.45 * min(R[a], R[b]), 0.35 * max(R[a], R[b])) - gap / 2
            rad[i] = max(rad[i], gap)
            t0[i], t1[i] = T_LO, T_HI
        elif a == ri:
            kind[i] = RIVER
            home[i] = row @ Ai[i]
            p[i] = (rb["x"], rb["y"])
            rad[i] = rb["r"] + rb["w"] - gap / 2
            r_in[i] = rb["r"] - rb["w"] + gap / 2
            mid = rb["a_old"] - span * tl[i]
            amid[i] = mid
            lo, hi = rb["a_new"] + edge, rb["a_old"] - edge
            if lo > hi:  # a river shorter than a dot: everyone sits at its middle
                lo = hi = (rb["a_new"] + rb["a_old"]) / 2
            a0[i] = max(mid - slack, lo)
            a1[i] = min(mid + slack, hi)
            if a0[i] > a1[i]:  # the song's years lie past the river's end: it sits at the end
                a0[i] = a1[i] = min(max(mid, lo), hi)
        else:
            home[i] = row @ Ai[i]  # the genre mix pulls a song toward its second genre's side
            g = gids[a]
            if tilt.get(g) and not np.isnan(rank[i]):
                # era as a direction inside the bubble: newer songs toward the next genre clockwise
                ang = math.atan2(A[a, 1] - w["y"], A[a, 0] - w["x"])
                home[i] = home[i] + tilt[g] * R[a] * (2 * rank[i] - 1) * np.array([-math.sin(ang), math.cos(ang)])
            p[i] = A[a]
            rad[i] = max(R[a] - gap / 2, gap)
    return Regions(kind, first, second, home, p, q, rad, t0, t1, r_in, a0, a1, amid, tl)


def era_rank(feats: Features, cfg: dict, ty: np.ndarray | None) -> np.ndarray:
    """For bubbles with an era direction: each song's place in its bubble's years, 0 oldest to 1
    newest (by order, so a bubble with few old songs still uses its whole width)."""
    out = np.full(len(feats.ids), np.nan)
    tilt = cfg.get("era_direction") or {}
    if not tilt:
        return out
    years = ty if ty is not None else feats.year
    gids = [g["id"] for g in cfg["genres"]]
    firsts = np.array([classify(r, cfg["map"]["between_min"])[1] for r in feats.genre])
    for g, v in tilt.items():
        if not v or g not in gids:
            continue
        idx = np.flatnonzero((firsts == gids.index(g)) & ~np.isnan(years))
        if idx.size < 2:
            continue
        yv = years[idx]
        out[idx] = np.array([(np.sum(yv < y) + 0.5 * (np.sum(yv == y) - 1)) / (idx.size - 1) for y in yv])
    return out


def project(X: np.ndarray, reg: Regions, movable: np.ndarray) -> np.ndarray:
    """Hold every movable song inside its region."""
    X = X.copy()
    disk = movable & ((reg.kind == IN_BUBBLE) | (reg.kind == CENTER))
    d = X[disk] - reg.p[disk]
    dist = np.linalg.norm(d, axis=1)
    over = dist > reg.rad[disk]
    scale = np.where(over, reg.rad[disk] / np.maximum(dist, 1e-12), 1.0)
    X[disk] = reg.p[disk] + d * scale[:, None]
    cap = movable & (reg.kind == BETWEEN)
    if cap.any():
        # A band across the gap between two bubbles: along the line, clamped to [t0, t1];
        # across it, at most rad either side.
        p, q = reg.p[cap], reg.q[cap]
        seg = q - p
        t = np.einsum("ij,ij->i", X[cap] - p, seg) / np.einsum("ij,ij->i", seg, seg)
        foot = p + seg * t[:, None]
        perp = X[cap] - foot
        dist = np.linalg.norm(perp, axis=1)
        scale = np.where(dist > reg.rad[cap], reg.rad[cap] / np.maximum(dist, 1e-12), 1.0)
        t = np.clip(t, reg.t0[cap], reg.t1[cap])
        X[cap] = p + seg * t[:, None] + perp * scale[:, None]
    riv = movable & (reg.kind == RIVER)
    if riv.any():
        # The river: between its inner and outer banks, and within the song's stretch of years.
        v = X[riv] - reg.p[riv]
        rho = np.clip(np.linalg.norm(v, axis=1), reg.r_in[riv], reg.rad[riv])
        mid = reg.amid[riv]
        d = (np.arctan2(v[:, 1], v[:, 0]) - mid + math.pi) % (2 * math.pi) - math.pi
        d = np.clip(d, reg.a0[riv] - mid, reg.a1[riv] - mid)
        X[riv] = reg.p[riv] + rho[:, None] * np.stack([np.cos(mid + d), np.sin(mid + d)], axis=1)
    return X


def inside(X: np.ndarray, reg: Regions, i: int, tol: float = 1e-9) -> bool:
    if reg.kind[i] in (IN_BUBBLE, CENTER):
        return float(np.linalg.norm(X[i] - reg.p[i])) <= reg.rad[i] + tol
    if reg.kind[i] == BETWEEN:
        seg = reg.q[i] - reg.p[i]
        t = float((X[i] - reg.p[i]) @ seg / (seg @ seg))
        foot = reg.p[i] + seg * t
        return reg.t0[i] - tol <= t <= reg.t1[i] + tol and float(np.linalg.norm(X[i] - foot)) <= reg.rad[i] + tol
    if reg.kind[i] == RIVER:
        v = X[i] - reg.p[i]
        rho = float(np.linalg.norm(v))
        d = (math.atan2(v[1], v[0]) - reg.amid[i] + math.pi) % (2 * math.pi) - math.pi
        ang_tol = tol / max(rho, 1e-9)
        return (reg.r_in[i] - tol <= rho <= reg.rad[i] + tol
                and reg.a0[i] - reg.amid[i] - ang_tol <= d <= reg.a1[i] - reg.amid[i] + ang_tol)
    return True


# ---------------------------------------------------------------- distances


def genre_kernel(cfg: dict) -> np.ndarray:
    """How alike two genres are (1 = same, 0 = unrelated), from [genre_affinity] in config.toml.
    Made a valid similarity (no negative eigenvalues) so the distance below is a true distance."""
    gids = [g["id"] for g in cfg["genres"]]
    ga = cfg.get("genre_affinity", {})
    if ga.get("from") == "data":
        return np.array(ga["_K"]) if "_K" in ga else np.eye(len(gids))
    K = np.eye(len(gids))
    for pair, v in ga.items():
        a, b = pair.split("-")
        i, j = gids.index(a), gids.index(b)
        K[i, j] = K[j, i] = float(v)
    w, V = np.linalg.eigh(K)
    if w.min() < 0:
        K = V @ np.diag(np.maximum(w, 0)) @ V.T
    return K


def data_affinity(genre: np.ndarray) -> np.ndarray:
    """How alike two genres are, learned from the scores: the cosine similarity of their columns
    over every song and file. Genres that songs often mix come out alike; no hand-set table."""
    norms = np.linalg.norm(genre, axis=0)
    U = genre / np.where(norms > 0, norms, 1)
    K = U.T @ U
    np.fill_diagonal(K, 1.0)
    return np.clip(K, 0, 1)


def genre_distances(genre: np.ndarray, K: np.ndarray) -> np.ndarray:
    """Distance between genre mixes in the full 7-genre space, 0 to 1: sqrt((a-b)' K (a-b) / 2).
    Two pure genres sit sqrt(1 - affinity) apart. Nothing here depends on where the map draws them."""
    AK = genre @ K
    q = (AK * genre).sum(axis=1)
    d2 = q[:, None] + q[None, :] - 2 * AK @ genre.T
    d = np.sqrt(np.clip(d2, 0, None) / 2)
    unknown = genre.sum(axis=1) <= 0
    d[unknown, :] = np.nan
    d[:, unknown] = np.nan
    return d


def distances(feats: Features, cfg: dict, skip: tuple[str, ...] = ()) -> np.ndarray:
    """How unlike every pair of songs is, 0 to 1, measured on every axis of the song space: genre
    mix, year, BPM, energy, mood, scene, artists. Never on the 2D map. A value missing for either
    song counts as that axis' average distance; a shared artist then pulls the pair closer."""
    dc = cfg["distance"]
    n = len(feats.ids)
    num = np.zeros((n, n))
    den = np.zeros((n, n))

    def part(weight: float, d: np.ndarray) -> None:
        # A value missing for either song counts as the average distance on that axis: not
        # knowing a song's year must not make it look like every other song.
        d = np.clip(d, 0, 1)
        ok = ~np.isnan(d)
        if not ok.any():
            return
        fill = float(d[ok].mean())
        num[...] += weight * np.where(ok, d, fill)
        den[...] += weight

    part(dc["genre"], genre_distances(feats.genre, genre_kernel(cfg)))
    if "era" not in skip:
        part(dc["era"], np.abs(feats.year[:, None] - feats.year[None, :]) / dc["era_years"])
    b = feats.bpm
    folded = np.fmin(np.abs(b[:, None] - b[None, :]),
                     np.fmin(np.abs(2 * b[:, None] - b[None, :]), np.abs(b[:, None] - 2 * b[None, :])))
    part(dc["bpm"], folded / dc["bpm_span"])
    if dc.get("english") and feats.english is not None:
        part(dc["english"], np.abs(feats.english[:, None] - feats.english[None, :]))
    part(dc["energy"], np.abs(feats.energy[:, None] - feats.energy[None, :]))
    part(dc["mood"], np.abs(feats.mood[:, None] - feats.mood[None, :]))
    sc = np.array([s if s else "" for s in feats.scene])
    has = sc != ""
    sd = (sc[:, None] != sc[None, :]).astype(float)
    sd[~(has[:, None] & has[None, :])] = np.nan
    part(dc["scene"], sd)
    D = np.where(den > 0, num / np.maximum(den, 1e-12), 1.0)
    overlap = np.zeros((n, n))
    for i in range(n):
        ai = feats.artists[i]
        if not ai:
            continue
        for j in range(i + 1, n):
            aj = feats.artists[j]
            if aj:
                shared = len(ai & aj)
                if shared:
                    overlap[i, j] = overlap[j, i] = shared / min(len(ai), len(aj))
    D = D * (1 - dc["artist_pull"] * overlap)
    np.fill_diagonal(D, 0)
    return D


# ---------------------------------------------------------------- solver


def jitter(sid: str, size: float) -> np.ndarray:
    """A small fixed offset from the song id, so no two songs start on the same spot."""
    h = hashlib.sha256(sid.encode()).digest()
    a = int.from_bytes(h[:4], "big") / 2**32 * 2 * math.pi
    r = (0.35 + 0.65 * int.from_bytes(h[4:8], "big") / 2**32) * size
    return np.array([r * math.cos(a), r * math.sin(a)])


def spacing(geom: dict, feats: Features, cfg: dict) -> float:
    """Minimum gap between dots, shrunk so the fullest bubble can still hold its songs."""
    gap = cfg["map"]["min_gap"]
    for b in geom["bubbles"].values():
        if b["songs"] >= 1:
            area = ((b["a_old"] - b["a_new"]) * b["r"] * 2 * b["w"] if b.get("kind") == "river"
                    else math.pi * b["r"] ** 2)
            # 0.7: loose packing holds about half of what a perfect hexagonal grid would
            fit = 0.7 * math.sqrt(2 * area / (math.sqrt(3) * b["songs"]))
            gap = min(gap, fit)
    return gap


def pair_targets(D: np.ndarray, feats: Features, reg: Regions, geom: dict, cfg: dict,
                 gap: float) -> tuple[np.ndarray, np.ndarray]:
    """How far apart each pair should sit on the map, and how much that pair counts.

    Songs in the same bubble are spread to fill it: unlikeness D is scaled by the bubble's size.
    Across bubbles only a shared artist counts (the wheel already places the genres); those pairs
    are pulled toward the border the two bubbles share."""
    sv = cfg["solver"]
    gids = [g["id"] for g in cfg["genres"]]
    radius = np.array([geom["bubbles"][g].get("w", geom["bubbles"][g]["r"])
                       if geom["bubbles"][g].get("kind") == "river" else geom["bubbles"][g]["r"] for g in gids])
    first = reg.first
    r_i = np.where(first >= 0, radius[np.maximum(first, 0)], geom["wheel"]["r"] * 0.3)
    same = first[:, None] == first[None, :]
    scale = sv["inner_spread"] * (r_i[:, None] + r_i[None, :])  # 2 x radius when both share one
    target = np.where(same, D * scale, D * 2 * geom["wheel"]["r"])
    shared = np.array([[bool(a & b) for b in feats.artists] for a in feats.artists])
    W = np.where(same | shared, 1.0, 0.0)
    ri = river_index(cfg)
    if ri >= 0 and reg.tl is not None:
        # On the river, only songs close in time pull on each other: the timeline already sets
        # how far apart the eras are.
        tl = np.where(np.isnan(reg.tl), -9, reg.tl)
        far = np.abs(tl[:, None] - tl[None, :]) > 4 * cfg["river"]["slack"]
        both = (reg.kind[:, None] == RIVER) & (reg.kind[None, :] == RIVER)
        W = np.where(both & far, 0.0, W)
    # No pair wants to sit closer than the dot gap, so the solver itself spreads songs evenly.
    target = np.maximum(target, gap * 1.1)
    W = W / target**2
    np.fill_diagonal(W, 0)
    return target, W


def stress(X: np.ndarray, target: np.ndarray, W: np.ndarray, reg: Regions, movable: np.ndarray,
           iterations: int, cfg: dict) -> np.ndarray:
    """Stress majorization: move songs so map distances match their targets, near pairs counted
    most, with a pull toward each song's genre home. Fixed songs pull others but never move."""
    sv = cfg["solver"]
    # Only rows of movable songs matter; fixed songs still count as neighbours.
    rows = np.flatnonzero(movable)
    if rows.size == 0:
        return X
    Wm, Tm = W[rows], target[rows]
    wsum = Wm.sum(axis=1)
    lam = sv["home_pull"] * wsum + 1e-12  # a song with no related songs simply goes home
    X = project(X, reg, movable)
    for _ in range(iterations):
        diff = X[rows][:, None, :] - X[None, :, :]
        dist = np.linalg.norm(diff, axis=2)
        unit = diff / np.maximum(dist, 1e-9)[:, :, None]
        Z = X[None, :, :] + Tm[:, :, None] * unit
        new = (np.einsum("ij,ijk->ik", Wm, Z) + lam[:, None] * reg.home[rows]) / (wsum + lam)[:, None]
        X = X.copy()
        X[rows] = new
        X = project(X, reg, movable)
    return X


def separate(X: np.ndarray, reg: Regions, movable: np.ndarray, gap: float, ids: list[str],
             rounds: int = 120) -> np.ndarray:
    """Push apart dots closer than the gap. Only movable songs move; fixed ones push."""
    rows = np.flatnonzero(movable)
    if rows.size == 0:
        return X
    tie = np.array([jitter(ids[i] + "#tie", 1.0) for i in rows])
    for _ in range(rounds):
        diff = X[rows][:, None, :] - X[None, :, :]
        dist = np.linalg.norm(diff, axis=2)
        dist[np.arange(rows.size), rows] = np.inf
        close = dist < gap
        if not close.any():
            break
        unit = np.where(dist[:, :, None] > 1e-9, diff / np.maximum(dist, 1e-9)[:, :, None], tie[:, None, :])
        share = np.where(movable[None, :], 0.5, 1.0)  # a fixed neighbour does not give way
        push = np.where(close, (gap - np.where(np.isinf(dist), gap, dist)) * share, 0.0)
        X = X.copy()
        X[rows] += np.einsum("ij,ijk->ik", push, unit) * 0.9
        X = project(X, reg, movable)
    return X


def settle(X: np.ndarray, reg: Regions, movable: np.ndarray, gap: float) -> tuple[np.ndarray, list[int]]:
    """A movable song still covering another steps to the nearest free spot inside its region,
    searched on rings around it in a fixed order. Returns the songs that found no free spot."""
    X = X.copy()
    stuck = []
    for i in np.flatnonzero(movable):
        others = np.ones(len(X), dtype=bool)
        others[i] = False
        if np.linalg.norm(X[others] - X[i], axis=1).min(initial=np.inf) >= gap * 0.999:
            continue
        best, best_d = X[i].copy(), -1.0
        for k in range(1, 41):
            n = 6 * k
            ang = np.arange(n) * 2 * math.pi / n + k * 0.5
            cands = X[i] + (k * gap * 0.5) * np.stack([np.cos(ang), np.sin(ang)], axis=1)
            sub = Regions(*(None if getattr(reg, f.name) is None else
                            np.repeat(np.atleast_1d(getattr(reg, f.name))[i:i + 1], n, axis=0)
                            for f in fields(Regions)))
            cands = project(cands, sub, np.ones(n, dtype=bool))
            d = np.linalg.norm(cands[:, None, :] - X[others][None, :, :], axis=2).min(axis=1)
            j = int(np.argmax(d))
            if d[j] > best_d:
                best, best_d = cands[j], float(d[j])
            if best_d >= gap * 0.999:
                break
        X[i] = best
        if best_d < gap * 0.8:  # a little under the gap is invisible; under 0.8 a dot is covered
            stuck.append(int(i))
    return X, stuck


# ---------------------------------------------------------------- the two ways to run


@dataclass
class Result:
    X: np.ndarray
    geom: dict
    regions: Regions
    gap: float
    placed_new: list[str]
    warnings: list[str]
    D: np.ndarray | None = None  # full-space distances the layout was drawn from
    ty: np.ndarray | None = None  # the year each song sits at on the river (v2)
    ty_src: list[str] | None = None  # where that year came from: score, blend or neighbours


def layout_full(feats: Features, cfg: dict, pins: dict[str, tuple[float, float]]) -> Result:
    """Every unpinned song placed from scratch. Pinned songs are fixed points."""
    ty, ty_src = timeline_years(feats, cfg) if river_index(cfg) >= 0 else (None, None)
    geom = make_geometry(feats, cfg, ty)
    gap = spacing(geom, feats, cfg)
    reg = make_regions(feats, geom, cfg, gap, ty)
    n = len(feats.ids)
    fixed = np.array([sid in pins for sid in feats.ids], dtype=bool)
    for sid, xy in pins.items():
        if sid in feats.index:
            reg.kind[feats.index[sid]] = FREE
    X = np.array([reg.home[i] + jitter(feats.ids[i], gap * 3) for i in range(n)])
    for sid, xy in pins.items():
        if sid in feats.index:
            X[feats.index[sid]] = xy
    D = distances(feats, cfg)
    target, W = pair_targets(D, feats, reg, geom, cfg, gap)
    movable = ~fixed
    X = stress(X, target, W, reg, movable, cfg["solver"]["iterations"], cfg)
    X = separate(X, reg, movable, gap, feats.ids)
    X, stuck = settle(X, reg, movable, gap)
    return Result(X, geom, reg, gap, [], crowd_warnings(stuck, feats, reg, cfg, full=True), D, ty, ty_src)


def layout_incremental(feats: Features, cfg: dict, prev: dict,
                       pins: dict[str, tuple[float, float]]) -> Result:
    """Songs already on the map stay exactly where they are; only new songs are placed.
    The saved bubbles are reused so the wheel does not shift as songs are added."""
    geom = {"wheel": prev["wheel"], "bubbles": prev["bubbles"]}
    gap = prev.get("gap") or spacing(geom, feats, cfg)
    ty, ty_src = timeline_years(feats, cfg) if river_index(cfg) >= 0 else (None, None)
    reg = make_regions(feats, geom, cfg, gap, ty)
    n = len(feats.ids)
    X = np.zeros((n, 2))
    fixed = np.zeros(n, dtype=bool)
    for i, sid in enumerate(feats.ids):
        if sid in pins:
            X[i] = pins[sid]
            fixed[i] = True
            reg.kind[i] = FREE
        elif sid in prev["songs"]:
            X[i] = (prev["songs"][sid]["x"], prev["songs"][sid]["y"])
            fixed[i] = True
    new = np.flatnonzero(~fixed)
    D = distances(feats, cfg)
    if new.size == 0:
        return Result(X, geom, reg, gap, [], [], D, ty, ty_src)
    sv = cfg["solver"]
    old = np.flatnonzero(fixed)
    for i in new:
        start = reg.home[i] + jitter(feats.ids[i], gap * 3)
        if old.size:
            near = old[np.argsort(D[i, old], kind="stable")[: sv["neighbors"]]]
            w = 1.0 / (D[i, near] + 0.02)
            knn = (w[:, None] * X[near]).sum(axis=0) / w.sum()
            start = (1 - sv["home_blend"]) * knn + sv["home_blend"] * start
        X[i] = start
    target, W = pair_targets(D, feats, reg, geom, cfg, gap)
    movable = ~fixed
    X = stress(X, target, W, reg, movable, sv["new_song_iterations"], cfg)
    X = separate(X, reg, movable, gap, feats.ids)
    X, stuck = settle(X, reg, movable, gap)
    return Result(X, geom, reg, gap, [feats.ids[i] for i in new], crowd_warnings(stuck, feats, reg, cfg), D,
                  ty, ty_src)


def nearest(D: np.ndarray, k: int) -> np.ndarray:
    """Each song's k nearest songs in the full song space (indices), closest first."""
    Dm = D.copy()
    np.fill_diagonal(Dm, np.inf)
    Dm = np.where(np.isnan(Dm), np.inf, Dm)
    return np.argsort(Dm, axis=1, kind="stable")[:, :k]


def neighbour_quality(D: np.ndarray, X: np.ndarray, reg: Regions) -> dict:
    """How much drawing in 2D distorts the song space: of each song's true nearest songs (full
    space), the share that are also nearest on screen. Compared with picking at random."""
    n = len(X)
    E = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    np.fill_diagonal(E, np.inf)
    screen = np.argsort(E, axis=1, kind="stable")
    out = {}
    for k, within in ((5, 5), (10, 10), (10, 30)):
        true = nearest(D, k)
        kept = np.mean([len(set(true[i]) & set(screen[i, :within])) / k for i in range(n)])
        key = f"true_{k}_in_screen_{within}"
        out[key] = {"kept": round(float(kept), 3), "by_chance": round(min(1.0, within / (n - 1)), 3)}
    true = nearest(D, 10)
    out["true_10_in_same_bubble"] = round(float(np.mean(
        [np.mean(reg.first[true[i]] == reg.first[i]) for i in range(n)])), 3)
    return out


def crowd_warnings(stuck: list[int], feats: Features, reg: Regions, cfg: dict,
                   full: bool = False) -> list[str]:
    """Songs that found no free spot: their bubble is full and needs resizing."""
    if not stuck:
        return []
    names = {g["id"]: g["name"] for g in cfg["genres"]}
    gids = [g["id"] for g in cfg["genres"]]
    where = sorted({names[gids[reg.first[i]]] for i in stuck if reg.first[i] >= 0})
    fix = "lower min_gap in config.toml" if full else "rerun with --full to resize the bubbles"
    return [f"{len(stuck)} songs sit closer than the dot gap ({', '.join(where)} full): {fix}"]


def era_summary(songs: dict) -> dict | None:
    src = [e.get("era_from") for e in songs.values() if "era_from" in e]
    if not src:
        return None
    return {"from_score": src.count("score"), "blend": src.count("blend"), "neighbours": src.count("neighbours")}


def to_json(res: Result, feats: Features, cfg: dict, pins: dict, songs_from: str,
            scores_meta: dict) -> dict:
    gids = [g["id"] for g in cfg["genres"]]
    out_songs = {}
    for i, sid in enumerate(feats.ids):
        entry = {
            "x": round(float(res.X[i, 0]), 5),
            "y": round(float(res.X[i, 1]), 5),
            "pinned": sid in pins,
            "source": "rafa" if sid in pins else cfg["model"],
            "genre": gids[res.regions.first[i]] if res.regions.first[i] >= 0 else None,
        }
        if res.regions.second[i] >= 0:
            entry["between"] = gids[res.regions.second[i]]
        if res.regions.first[i] < 0:
            entry["unsorted"] = True
        if res.ty is not None and res.regions.tl is not None and not np.isnan(res.regions.tl[i]) \
                and river_index(cfg) in (res.regions.first[i], res.regions.second[i]):
            entry["era"] = round(float(res.ty[i]), 1)
            entry["era_from"] = res.ty_src[i]
            entry["on_river"] = round(float(res.regions.tl[i]), 4)
        out_songs[sid] = entry
    for g, tilt in (cfg.get("era_direction") or {}).items():
        if tilt and g in res.geom["bubbles"]:
            res.geom["bubbles"][g]["era_direction"] = tilt  # newer songs toward the next genre clockwise
    return {
        "model": cfg["model"],
        "genres": cfg["genres"],
        "order_from": cfg.get("order_from", "config"),
        "space": "x and y from 0 to 1, y grows downward; the wheel's middle is wheel.x, wheel.y",
        "songs_from": songs_from,
        "scores": scores_meta,
        "gap": round(res.gap, 6),
        "wheel": res.geom["wheel"],
        "bubbles": res.geom["bubbles"],
        "songs": out_songs,
        "quality": neighbour_quality(res.D, res.X, res.regions) if res.D is not None else None,
        "eras": era_summary(out_songs),
        "warnings": res.warnings,
    }


# ---------------------------------------------------------------- v2: the wheel chosen by the data


def genre_centre_distances(feats: Features, D: np.ndarray, M: np.ndarray | None = None) -> np.ndarray:
    """Distance between genres' centres in the full song space: each song counts toward a genre by
    its share of it. Squared centre distance = cross mean of D squared minus the halves of each
    genre's own spread (the usual identity for centroids)."""
    M = feats.genre if M is None else M
    S = M.sum(axis=0)
    D2 = D ** 2
    E = (M.T @ D2 @ M) / np.maximum(np.outer(S, S), 1e-12)
    C2 = E - 0.5 * np.diag(E)[:, None] - 0.5 * np.diag(E)[None, :]
    return np.sqrt(np.clip(C2, 0, None))


def shortest_loop(C: np.ndarray) -> list[int]:
    """The shortest closed loop through every genre: exact for up to 10 genres, then a greedy
    loop improved by 2-opt. Ties fall to the earlier order, so the answer never changes run to run."""
    import itertools

    G = len(C)
    if G <= 3:
        return list(range(G))
    if G <= 10:
        best, best_len = None, math.inf
        for perm in itertools.permutations(range(1, G)):
            if perm[0] > perm[-1]:
                continue  # a loop and its reverse are the same loop
            order = (0,) + perm
            length = sum(C[order[k], order[(k + 1) % G]] for k in range(G))
            if length < best_len - 1e-12:
                best, best_len = list(order), length
        return best
    order, left = [0], set(range(1, G))
    while left:
        nxt = min(left, key=lambda j: (C[order[-1], j], j))
        order.append(nxt)
        left.remove(nxt)
    improved = True
    while improved:
        improved = False
        for i in range(1, G - 1):
            for j in range(i + 1, G):
                a, b, c, d = order[i - 1], order[i], order[j], order[(j + 1) % G]
                if C[a, c] + C[b, d] < C[a, b] + C[c, d] - 1e-12:
                    order[i:j + 1] = reversed(order[i:j + 1])
                    improved = True
    return order


def resolve_wheel(feats: Features, D: np.ndarray, cfg: dict) -> dict:
    """A copy of the config with the genres in wheel order and their colors. The order is the
    config's `order` if set, else the shortest loop through the genre centres. The river's new end
    faces whichever neighbour is newer. Colors run evenly around the color wheel in that order."""
    import copy

    cfg = copy.deepcopy(cfg)
    gids = [g["id"] for g in cfg["genres"]]
    by_id = {g["id"]: g for g in cfg["genres"]}
    ri = gids.index(cfg["river"]["genre"]) if cfg.get("river", {}).get("genre") in gids else -1
    G0 = len(gids)
    if cfg.get("order"):
        order = [gids.index(g) for g in cfg["order"] if g in gids]
        order += [i for i in range(G0) if i not in order]
        cfg["order_from"] = "config"
    elif ri >= 0:
        # The river has two ends: its newer and its older songs are two points, joined in the loop,
        # so a genre settles next to the end of the river it is close to.
        M = feats.genre
        y = np.where(np.isnan(feats.year), np.nanmedian(feats.year), feats.year)
        w = M[:, ri]
        cut = float(np.median(y[w > 0])) if (w > 0).any() else 2015.0
        old_col = w * (y < cut)
        M2 = np.column_stack([M.copy(), old_col])
        M2[:, ri] = w * (y >= cut)
        C = genre_centre_distances(feats, D, M2)
        Cf = C.copy()
        Cf[ri, G0] = Cf[G0, ri] = -1e3  # the two ends are always neighbours: the river runs between them
        loop = shortest_loop(Cf)
        k = loop.index(ri)
        if loop[(k + 1) % len(loop)] != G0:  # walk the loop so the new end comes just before the old end
            loop = loop[::-1]
            k = loop.index(ri)
        loop = loop[k + 2:] + loop[:k + 2]  # start just after the old end: the river is last
        order = [g for g in loop if g != G0]
        cfg["order_from"] = "data: shortest loop through the genre centres (the river's two ends as two points)"
        cfg["genre_centre_distances"] = {f"{gids[a]}-{gids[b]}": round(float(C[a, b]), 3)
                                         for a in range(G0) for b in range(a + 1, G0)}
        cfg["river"]["split_year"] = cut
    else:
        C = genre_centre_distances(feats, D)
        order = shortest_loop(C)
        cfg["order_from"] = "data: shortest loop through the genre centres"
    G = len(order)
    step = 360 / G
    cfg["genres"] = []
    for n, gi in enumerate(order):
        g = dict(by_id[gids[gi]])
        g["hue"] = round((cfg.get("hue_start", 200) + n * step) % 360, 1)
        cfg["genres"].append(g)
    if ri >= 0:
        h = cfg["genres"][-1]["hue"]
        cfg["river"]["new_hue"] = round((h - 0.45 * step) % 360, 1)
        cfg["river"]["old_hue"] = round((h + 0.45 * step) % 360, 1)
    return cfg


def wheel_from_saved(cfg: dict, prev: dict) -> dict:
    """For adding songs: the wheel order and colors the saved map was drawn with."""
    import copy

    cfg = copy.deepcopy(cfg)
    have = {g["id"] for g in cfg["genres"]}
    saved = prev.get("genres") or []
    if {g["id"] for g in saved} != have:
        raise ValueError("the genre list changed since this map was drawn: run with --full")
    cfg["genres"] = saved
    cfg["order_from"] = prev.get("order_from", "saved map")
    rb = next((b for b in prev["bubbles"].values() if b.get("kind") == "river"), None)
    if rb:
        cfg["river"]["new_hue"], cfg["river"]["old_hue"] = rb["new_hue"], rb["old_hue"]
    return cfg


# ---------------------------------------------------------------- v2: files (versions) beside their songs


def load_version_bpms(db: Path = LIBRARY_DB, music_root: str = str(Path.home() / "Music" / "DJ") + "/") -> dict[str, float]:
    if not db.exists():
        return {}
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        rows = con.execute("SELECT path, bpm FROM version WHERE bpm IS NOT NULL AND bpm > 0").fetchall()
        con.close()
    except sqlite3.Error:
        return {}
    return {unicodedata.normalize("NFC", p).replace(music_root, ""): float(b) for p, b in rows}


def build_version_features(vscores: dict[str, dict], songs: Features, cfg: dict,
                           bpms: dict[str, float] | None = None) -> Features:
    """Each file as a point in the same space as the songs: its own genre mix, energy and BPM;
    its songs' year, mood and scene; its songs' artists plus whoever made the file."""
    gids = [g["id"] for g in cfg["genres"]]
    paths = sorted(vscores)
    n, G = len(paths), len(gids)
    genre = np.zeros((n, G))
    year, energy, mood, bpm, english = (np.full(n, np.nan) for _ in range(5))
    scene: list[str | None] = []
    artists: list[frozenset[str]] = []
    bpms = bpms or {}
    for i, path in enumerate(paths):
        v = vscores[path]
        for g, w in (v.get("genre") or {}).items():
            if g in gids:
                genre[i, gids.index(g)] = w
        if genre[i].sum() > 0:
            genre[i] /= genre[i].sum()
        idx = [songs.index[s] for s in v.get("song_ids") or [] if s in songs.index]
        if idx:
            year[i] = np.nanmean(songs.year[idx]) if (~np.isnan(songs.year[idx])).any() else np.nan
            mood[i] = np.nanmean(songs.mood[idx]) if (~np.isnan(songs.mood[idx])).any() else np.nan
        sc = {songs.scene[j] for j in idx}
        scene.append(sc.pop() if len(sc) == 1 else None)
        names = set().union(*(songs.artists[j] for j in idx)) if idx else set()
        if v.get("made_by"):
            names |= {fold(v["made_by"])}
        artists.append(frozenset(names))
        energy[i] = v.get("energy", np.nan)
        english[i] = v.get("english", np.nan)
        if path in bpms:
            bpm[i] = bpms[path]
    return Features(paths, genre, year, energy, mood, bpm, scene, artists, np.ones(n, dtype=bool),
                    {p: i for i, p in enumerate(paths)}, ["high"] * n, english)


def concat_features(a: Features, b: Features) -> Features:
    ids = a.ids + b.ids
    return Features(ids, np.vstack([a.genre, b.genre]), np.concatenate([a.year, b.year]),
                    np.concatenate([a.energy, b.energy]), np.concatenate([a.mood, b.mood]),
                    np.concatenate([a.bpm, b.bpm]), a.scene + b.scene, a.artists + b.artists,
                    np.concatenate([a.scored, b.scored]), {x: i for i, x in enumerate(ids)}, a.conf + b.conf,
                    np.concatenate([a.english, b.english]))


def place_versions(res: Result, songs: Features, versions: Features, vscores: dict, D_all: np.ndarray,
                   cfg: dict) -> dict:
    """Each file is drawn as a satellite of its song (a mashup: between its songs), moved part of the
    way toward where it truly sits: the mean position of its nearest songs in the full space."""
    vc = cfg.get("versions", {})
    pull, k = vc.get("pull", 0.6), int(vc.get("neighbours", 5))
    reach = vc.get("reach", 3.0) * res.gap  # a satellite stays within this of its song
    ns = len(songs.ids)
    out, groups = {}, {}
    for j, path in enumerate(versions.ids):
        row = D_all[ns + j, :ns]
        near = np.argsort(row, kind="stable")[:k]
        w = 1.0 / (row[near] + 0.02)
        true = (w[:, None] * res.X[near]).sum(axis=0) / w.sum()
        idx = [songs.index[s] for s in vscores[path].get("song_ids") or [] if s in songs.index]
        base = res.X[idx].mean(axis=0) if idx else true
        lean = pull * (true - base)
        dist = float(np.linalg.norm(lean))
        out[path] = {"song_ids": vscores[path].get("song_ids") or [], "kind": vscores[path].get("kind"),
                     "from": [round(float(base[0]), 5), round(float(base[1]), 5)],
                     "toward": [round(float(true[0]), 5), round(float(true[1]), 5)],
                     "lean": round(dist / max(res.gap, 1e-9), 2), "_base": base,
                     "_ang": math.atan2(lean[1], lean[0]) if dist > 1e-9 else jitter(path, 1)[0] * 6,
                     "_r": min(dist, reach) if idx else 0.0}
        groups.setdefault(tuple(sorted(idx)), []).append(path)
    for key, paths in groups.items():
        # files of the same song (or pair) fan out around it, each at its own angle, none on another
        paths.sort(key=lambda p: (out[p]["_ang"], p))
        min_sep = 0.9 * res.gap
        for n, path in enumerate(paths):
            o = out[path]
            r = max(o["_r"], 0.9 * res.gap) if key else 0.0
            ang = o["_ang"]
            if n and key:
                prev = out[paths[n - 1]]
                need = min_sep / max(r, 1e-9)
                if ang - prev["_ang2"] < need:
                    ang = prev["_ang2"] + need
            o["_ang2"] = ang
            xy = o["_base"] + r * np.array([math.cos(ang), math.sin(ang)])
            o["x"], o["y"] = round(float(xy[0]), 5), round(float(xy[1]), 5)
            o["moved"] = round(float(np.linalg.norm(xy - o["_base"])), 5)
    for o in out.values():
        for tmp in ("_base", "_ang", "_r", "_ang2"):
            o.pop(tmp, None)
    return out
