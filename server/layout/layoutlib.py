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
from dataclasses import dataclass, field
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
IN_BUBBLE, BETWEEN, CENTER, FREE = 0, 1, 2, 3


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
        return sorted(songs, key=lambda s: s.id), str(versions.relative_to(REPO))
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
        names = s.artists or (sc or {}).get("artists_guess") or []  # the AI's guess only when none is known
        artists.append(frozenset(a for a in (fold(x) for x in names) if a))
    ids = [s.id for s in songs]
    return Features(ids, genre, year, energy, mood, bpm, scene, artists, scored,
                    {sid: i for i, sid in enumerate(ids)})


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


def make_geometry(feats: Features, cfg: dict) -> dict:
    """Bubbles on a wheel in spectrum order. A bubble's slice of the wheel grows with the square
    root of its song count; its radius fills that slice. Scaled and centered into 0..1."""
    m = cfg["map"]
    G = len(cfg["genres"])
    counts = np.zeros(G)
    for row in feats.genre:
        kind, a, b = classify(row, m["between_min"])
        if kind == IN_BUBBLE:
            counts[a] += 1
        elif kind == BETWEEN:
            counts[a] += 0.5
            counts[b] += 0.5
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
            "name": gd["name"], "hue": gd["hue"],
            "x": round(float(cx + scale * ux[g]), 6), "y": round(float(cy + scale * uy[g]), 6),
            "r": round(float(scale * c[g]), 6), "songs": float(counts[g]),
        }
    return {"wheel": {"x": round(float(cx), 6), "y": round(float(cy), 6), "r": round(float(scale), 6)},
            "bubbles": bubbles}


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


T_LO, T_HI = 0.25, 0.75  # where along the line between two bubbles a "between" song may sit


def make_regions(feats: Features, geom: dict, cfg: dict, gap: float) -> Regions:
    A, R = anchors(geom, cfg)
    w = geom["wheel"]
    n = len(feats.ids)
    kind = np.zeros(n, dtype=int)
    first = np.full(n, -1)
    second = np.full(n, -1)
    home = np.zeros((n, 2))
    p = np.zeros((n, 2))
    q = np.zeros((n, 2))
    rad = np.zeros(n)
    t0 = np.zeros(n)
    t1 = np.zeros(n)
    for i, row in enumerate(feats.genre):
        k, a, b = classify(row, cfg["map"]["between_min"])
        kind[i], first[i], second[i] = k, a, b
        if k == CENTER:
            home[i] = p[i] = (w["x"], w["y"])
            rad[i] = 0.3 * w["r"]
        elif k == BETWEEN:
            t = row[b] / (row[a] + row[b])
            home[i] = A[a] + t * (A[b] - A[a])
            p[i], q[i] = A[a], A[b]
            rad[i] = max(0.45 * min(R[a], R[b]) - gap / 2, gap)
            t0[i], t1[i] = T_LO, T_HI
        else:
            home[i] = row @ A  # the genre mix pulls a song toward its second genre's side
            p[i] = A[a]
            rad[i] = max(R[a] - gap / 2, gap)
    return Regions(kind, first, second, home, p, q, rad, t0, t1)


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
    return X


def inside(X: np.ndarray, reg: Regions, i: int, tol: float = 1e-9) -> bool:
    if reg.kind[i] in (IN_BUBBLE, CENTER):
        return float(np.linalg.norm(X[i] - reg.p[i])) <= reg.rad[i] + tol
    if reg.kind[i] == BETWEEN:
        seg = reg.q[i] - reg.p[i]
        t = float((X[i] - reg.p[i]) @ seg / (seg @ seg))
        foot = reg.p[i] + seg * t
        return reg.t0[i] - tol <= t <= reg.t1[i] + tol and float(np.linalg.norm(X[i] - foot)) <= reg.rad[i] + tol
    return True


# ---------------------------------------------------------------- distances


def distances(feats: Features, home: np.ndarray, wheel_r: float, cfg: dict) -> np.ndarray:
    """How unlike every pair of songs is, 0 to 1. Parts with a missing value are skipped for
    that pair; a shared artist then pulls the pair closer."""
    dc = cfg["distance"]
    n = len(feats.ids)
    num = np.zeros((n, n))
    den = np.zeros((n, n))

    def part(weight: float, d: np.ndarray) -> None:
        ok = ~np.isnan(d)
        num[ok] += weight * np.clip(d[ok], 0, 1)
        den[ok] += weight

    gd = np.linalg.norm(home[:, None, :] - home[None, :, :], axis=2) / (2 * wheel_r)
    part(dc["genre"], gd)
    part(dc["era"], np.abs(feats.year[:, None] - feats.year[None, :]) / dc["era_years"])
    b = feats.bpm
    folded = np.fmin(np.abs(b[:, None] - b[None, :]),
                     np.fmin(np.abs(2 * b[:, None] - b[None, :]), np.abs(b[:, None] - 2 * b[None, :])))
    part(dc["bpm"], folded / dc["bpm_span"])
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
            # 0.7: loose packing holds about half of what a perfect hexagonal grid would
            fit = 0.7 * b["r"] * math.sqrt(2 * math.pi / (math.sqrt(3) * b["songs"]))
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
    radius = np.array([geom["bubbles"][g]["r"] for g in gids])
    first = reg.first
    r_i = np.where(first >= 0, radius[np.maximum(first, 0)], geom["wheel"]["r"] * 0.3)
    same = first[:, None] == first[None, :]
    scale = sv["inner_spread"] * (r_i[:, None] + r_i[None, :])  # 2 x radius when both share one
    target = np.where(same, D * scale, D * 2 * geom["wheel"]["r"])
    shared = np.array([[bool(a & b) for b in feats.artists] for a in feats.artists])
    W = np.where(same | shared, 1.0, 0.0)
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
            sub = Regions(*(np.repeat(np.atleast_1d(getattr(reg, f))[i:i + 1], n, axis=0)
                            for f in ("kind", "first", "second", "home", "p", "q", "rad", "t0", "t1")))
            cands = project(cands, sub, np.ones(n, dtype=bool))
            d = np.linalg.norm(cands[:, None, :] - X[others][None, :, :], axis=2).min(axis=1)
            j = int(np.argmax(d))
            if d[j] > best_d:
                best, best_d = cands[j], float(d[j])
            if best_d >= gap * 0.999:
                break
        X[i] = best
        if best_d < gap * 0.999:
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


def layout_full(feats: Features, cfg: dict, pins: dict[str, tuple[float, float]]) -> Result:
    """Every unpinned song placed from scratch. Pinned songs are fixed points."""
    geom = make_geometry(feats, cfg)
    gap = spacing(geom, feats, cfg)
    reg = make_regions(feats, geom, cfg, gap)
    n = len(feats.ids)
    fixed = np.array([sid in pins for sid in feats.ids], dtype=bool)
    for sid, xy in pins.items():
        if sid in feats.index:
            reg.kind[feats.index[sid]] = FREE
    X = np.array([reg.home[i] + jitter(feats.ids[i], gap * 3) for i in range(n)])
    for sid, xy in pins.items():
        if sid in feats.index:
            X[feats.index[sid]] = xy
    D = distances(feats, reg.home, geom["wheel"]["r"], cfg)
    target, W = pair_targets(D, feats, reg, geom, cfg, gap)
    movable = ~fixed
    X = stress(X, target, W, reg, movable, cfg["solver"]["iterations"], cfg)
    X = separate(X, reg, movable, gap, feats.ids)
    X, stuck = settle(X, reg, movable, gap)
    return Result(X, geom, reg, gap, [], crowd_warnings(stuck, feats, reg, cfg, full=True))


def layout_incremental(feats: Features, cfg: dict, prev: dict,
                       pins: dict[str, tuple[float, float]]) -> Result:
    """Songs already on the map stay exactly where they are; only new songs are placed.
    The saved bubbles are reused so the wheel does not shift as songs are added."""
    geom = {"wheel": prev["wheel"], "bubbles": prev["bubbles"]}
    gap = prev.get("gap") or spacing(geom, feats, cfg)
    reg = make_regions(feats, geom, cfg, gap)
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
    if new.size == 0:
        return Result(X, geom, reg, gap, [], [])
    D = distances(feats, reg.home, geom["wheel"]["r"], cfg)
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
    return Result(X, geom, reg, gap, [feats.ids[i] for i in new], crowd_warnings(stuck, feats, reg, cfg))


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
        out_songs[sid] = entry
    return {
        "model": cfg["model"],
        "space": "x and y from 0 to 1, y grows downward; the wheel's middle is wheel.x, wheel.y",
        "songs_from": songs_from,
        "scores": scores_meta,
        "gap": round(res.gap, 6),
        "wheel": res.geom["wheel"],
        "bubbles": res.geom["bubbles"],
        "songs": out_songs,
        "warnings": res.warnings,
    }
