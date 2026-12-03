"""Load data/layout/positions.json (written by the map-layout step; read only here) into placement.

Shape accepted: a list of entries, or a map of song id to entry, either at the top level or under
"positions". An entry is {song_id or id, x, y, pinned, source, group}.

His rows win: a placement row whose source is "rafa" is never overwritten. A row with no source
counts as his.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

RAFA = "rafa"


@dataclass
class PositionsReport:
    file: str | None = None
    written: int = 0
    kept_his: int = 0
    unknown_songs: int = 0
    problems: list[str] = field(default_factory=list)


def _entries(raw) -> list[dict]:
    if isinstance(raw, dict) and "positions" in raw:
        raw = raw["positions"]
    if isinstance(raw, dict):
        return [{**v, "song_id": k} for k, v in raw.items() if isinstance(v, dict)]
    if isinstance(raw, list):
        return [e for e in raw if isinstance(e, dict)]
    return []


def load(conn: sqlite3.Connection, path: str | Path) -> PositionsReport:
    rep = PositionsReport()
    p = Path(path)
    if not p.exists():
        return rep
    rep.file = str(p)
    entries = _entries(json.loads(p.read_text(encoding="utf-8")))
    songs = {r[0] for r in conn.execute("SELECT id FROM song")}
    current = {r["song_id"]: r["source"] for r in conn.execute("SELECT song_id, source FROM placement")}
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
            (sid, x, y, e.get("group"), 1 if e.get("pinned") else 0, e.get("source") or "layout"),
        )
        rep.written += 1
    return rep
