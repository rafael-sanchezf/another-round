"""Load the map layout (written by the map-layout step; read only here) into placement and song_map.

The file is data/layout/positions-v2.json since 2026-12-03 (paths.MAP_LAYOUT; v1 was positions.json).
Shape (map-layout/2): {"model", "genres", "wheel", "eras", "bubbles", "songs": {song id: {x, y,
pinned, source, genre, between, english, era, era_from, ...}}, ...}. map-layout/1 is the same
without english and era. Also accepted: a list of entries, or a map of song id to entry, under
"songs", "positions" or at the top level. The bubble ("genre", or "group") is stored as grp.

His rows win: a placement row whose source is "rafa" is never overwritten. Every other row is the
layout's: each load replaces them, so a song the new layout leaves out comes off the map.

What the layout says about a song (genre, between, english, era) goes to song_map for every song,
his dragged ones too: a drag moves the dot, it does not change the genre. His style correction
still beats the genre when the API picks a style (queries.style_of). The map-wide parts go to
layout_meta, so /api/library serves them from the same load.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

RAFA = "rafa"
ENGLISH_CUTOFF = 0.5  # a song at or above this counts as English: hidden on the map by default
MAP_KEYS = ("model", "genres", "wheel", "eras", "bubbles")  # passed through to /api/library as-is


@dataclass
class PositionsReport:
    file: str | None = None
    model: str | None = None
    written: int = 0
    kept_his: int = 0
    unknown_songs: int = 0
    problems: list[str] = field(default_factory=list)


def _entries(raw) -> list[dict]:
    if isinstance(raw, dict):
        for key in ("songs", "positions"):
            if key in raw:
                raw = raw[key]
                break
    if isinstance(raw, dict):
        return [{**v, "song_id": k} for k, v in raw.items() if isinstance(v, dict)]
    if isinstance(raw, list):
        return [e for e in raw if isinstance(e, dict)]
    return []


def read(path: str | Path) -> dict | list | None:
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def load(conn: sqlite3.Connection, path: str | Path, raw=None) -> PositionsReport:
    """Load the layout file at path, or the doc given as raw (the file with the inbox folded in)."""
    rep = PositionsReport()
    if raw is None:
        raw = read(path)
    if raw is None:
        return rep
    rep.file = str(path)
    rep.model = raw.get("model") if isinstance(raw, dict) else None
    entries = _entries(raw)
    _load_map(conn, raw, entries, rep.model)
    songs = {r[0] for r in conn.execute("SELECT id FROM song")}
    current = {r["song_id"]: r["source"] for r in conn.execute("SELECT song_id, source FROM placement")}
    conn.execute("DELETE FROM placement WHERE source != ?", (RAFA,))
    for e in entries:
        sid = e.get("song_id") or e.get("id")
        try:
            x, y = float(e["x"]), float(e["y"])
        except (KeyError, TypeError, ValueError):
            rep.problems.append(f"no x, y for {sid!r}")
            continue
        if not sid:
            rep.problems.append(f"entry without song id: {e!r:.100}")
            continue
        if sid not in songs:
            rep.unknown_songs += 1
        if current.get(sid) == RAFA:
            rep.kept_his += 1
            continue
        conn.execute(
            "INSERT INTO placement (song_id, x, y, grp, pinned, source, updated_at) "
            "VALUES (?,?,?,?,?,?, datetime('now')) ON CONFLICT(song_id) DO UPDATE SET x=excluded.x, y=excluded.y, "
            "grp=excluded.grp, pinned=excluded.pinned, source=excluded.source, updated_at=excluded.updated_at",
            (sid, x, y, e.get("genre") or e.get("group"), 1 if e.get("pinned") else 0, e.get("source") or "layout"),
        )
        rep.written += 1
    return rep


def _number(v) -> float | int | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f.is_integer() else f


def _load_map(conn: sqlite3.Connection, raw, entries: list[dict], model: str | None) -> None:
    conn.execute("DELETE FROM song_map")
    for e in entries:
        sid = e.get("song_id") or e.get("id")
        if not sid:
            continue
        conn.execute(
            "INSERT OR REPLACE INTO song_map (song_id, genre, second_genre, english, era, era_from, model) "
            "VALUES (?,?,?,?,?,?,?)",
            (sid, e.get("genre") or e.get("group"), e.get("between"), _number(e.get("english")),
             _number(e.get("era")), e.get("era_from"), e.get("source") or model),
        )
    conn.execute("DELETE FROM layout_meta WHERE key='map'")
    if isinstance(raw, dict):
        meta = {k: raw[k] for k in MAP_KEYS if k in raw}
        conn.execute("INSERT INTO layout_meta (key, value) VALUES ('map', ?)", (json.dumps(meta, ensure_ascii=False),))


def map_meta(conn: sqlite3.Connection) -> dict | None:
    """The map-wide parts of the last layout loaded, plus the English cutoff; None before any load."""
    r = conn.execute("SELECT value FROM layout_meta WHERE key='map'").fetchone()
    if r is None:
        return None
    meta = json.loads(r["value"])
    return {"model": meta.get("model"), "genres": meta.get("genres"), "english_cutoff": ENGLISH_CUTOFF,
            "wheel": meta.get("wheel"), "eras": meta.get("eras"), "bubbles": meta.get("bubbles")}
