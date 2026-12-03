"""Each song's nearest songs, from data/layout/neighbours.json (written by the map-layout step;
read only here). Re-read whenever the file changes.

Shape (map-layout/1): {"model", "about", "songs": {song id: [[neighbour id, distance], ...]}},
closest first, distance 0 (same) to 1. map-layout/2 (neighbours-v2.json, 2026-12-03) has the same
lists under "items", with files (paths) mixed in among songs; only songs are returned here. A song
the inbox placed and the layout has not yet is looked up in the inbox's own copy,
data/inbox/stage/neighbours.json.
"""

from __future__ import annotations

import json
import sqlite3

from .queries import map_rows, style_of
from .watched import JsonFile


NeighboursFile = JsonFile  # kept for callers of the first name


def neighbours(conn: sqlite3.Connection, song_id: str, data: dict | list | None, limit: int = 10) -> dict | None:
    """data: the layout's file, or a list of files to try in order (the layout's, then the inbox's)."""
    s = conn.execute("SELECT id, merged_into FROM song WHERE id=?", (song_id,)).fetchone()
    if s is None:
        return None
    docs = [d for d in (data if isinstance(data, list) else [data]) if d]
    merged = {r["id"]: r["merged_into"] for r in conn.execute("SELECT id, merged_into FROM song WHERE merged_into IS NOT NULL")}
    canonical = merged.get(song_id, song_id)
    raw, data = [], None
    for d in docs:
        table = d.get("songs") or d.get("items") or {}
        raw = table.get(song_id) or table.get(canonical) or []
        if raw:
            data = d
            break
    if data is None:
        return {"song_id": canonical, "model": docs[0].get("model") if docs else None, "neighbours": []}
    links = {r["to_song_id"]: r["id"] for r in conn.execute("SELECT id, to_song_id FROM link WHERE from_song_id=?", (canonical,))}
    placements = {r["song_id"]: (r["x"], r["y"]) for r in conn.execute("SELECT song_id, x, y FROM placement")}
    maps = map_rows(conn)
    out, seen = [], {canonical}
    for item in raw:
        nid, dist = (item[0], item[1]) if isinstance(item, (list, tuple)) else (item.get("id"), item.get("distance"))
        nid = merged.get(nid, nid)
        if nid in seen:
            continue
        r = conn.execute(
            "SELECT s.*, (SELECT COUNT(*) FROM version_song vs WHERE vs.song_id = s.id) AS n "
            "FROM song s WHERE s.id=?", (nid,)).fetchone()
        if r is None:
            continue
        seen.add(nid)
        xy = placements.get(nid)
        out.append({"id": nid, "title": r["title"], "artists": json.loads(r["artists"] or "[]"), "style": style_of(r, maps.get(nid)),
                    "distance": dist, "version_count": r["n"], "link_id": links.get(nid),
                    "x": xy[0] if xy else None, "y": xy[1] if xy else None})
        if len(out) >= limit:
            break
    return {"song_id": canonical, "model": data.get("model"), "neighbours": out}
