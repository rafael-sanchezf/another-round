"""Recipe drafts from data/recipes/drafts.json (written by the recipe-drafts step; read only here).

A draft is not a recipe. It becomes his only through POST /api/links/{id}/recipe with status
accepted, and from then on his recipe wins: a draft for a pair whose link already has an accepted
recipe is marked superseded and listed last.

Shape (recipe-drafts/1): {"schema", "made_from", "counts", "drafts": {from id: {to id: Draft}}}.
"""

from __future__ import annotations

import sqlite3


def _merged(conn: sqlite3.Connection) -> dict[str, str]:
    return {r["id"]: r["merged_into"] for r in conn.execute("SELECT id, merged_into FROM song WHERE merged_into IS NOT NULL")}


def _his(conn: sqlite3.Connection, merged: dict[str, str]) -> dict[tuple[str, str], dict]:
    """(from, to) to his link and its recipe, if any."""
    out = {}
    for r in conn.execute(
        "SELECT l.id, l.from_song_id, l.to_song_id, r.id AS recipe_id, r.status FROM link l "
        "LEFT JOIN recipe r ON r.link_id = l.id ORDER BY l.id"
    ):
        key = (merged.get(r["from_song_id"], r["from_song_id"]), merged.get(r["to_song_id"], r["to_song_id"]))
        out.setdefault(key, {"link_id": r["id"], "recipe_id": r["recipe_id"], "recipe_status": r["status"]})
    return out


def _annotate(draft: dict, his: dict, merged: dict[str, str]) -> dict:
    a = merged.get(draft.get("from_song_id"), draft.get("from_song_id"))
    b = merged.get(draft.get("to_song_id"), draft.get("to_song_id"))
    h = his.get((a, b), {})
    accepted = h.get("recipe_status") == "accepted"
    return {**draft, "link_id": h.get("link_id"), "superseded": accepted,
            "superseded_by_recipe_id": h.get("recipe_id") if accepted else None}


def meta(data: dict | None) -> dict:
    if not data:
        return {"schema": None, "made_from": None}
    return {"schema": data.get("schema"), "made_from": data.get("made_from")}


def pair(conn: sqlite3.Connection, data: dict | None, from_id: str, to_id: str) -> dict | None:
    table = (data or {}).get("drafts") or {}
    merged = _merged(conn)
    sources = [from_id] + sorted(a for a, b in merged.items() if b == from_id)
    for f in sources:
        d = (table.get(f) or {}).get(to_id)
        if d is None:
            d = next((x for t, x in (table.get(f) or {}).items() if merged.get(t) == to_id), None)
        if d is not None:
            return {**meta(data), "draft": _annotate(d, _his(conn, merged), merged)}
    return None


def out_of(conn: sqlite3.Connection, data: dict | None, song_id: str, limit: int = 20,
           min_confidence: float = 0.0) -> dict:
    table = (data or {}).get("drafts") or {}
    merged = _merged(conn)
    his = _his(conn, merged)
    sources = [song_id] + sorted(a for a, b in merged.items() if b == song_id)
    found = [_annotate(d, his, merged) for f in sources for d in (table.get(f) or {}).values()]
    found = [d for d in found if (d.get("confidence") or {}).get("score", 0) >= min_confidence]
    found.sort(key=lambda d: (d["superseded"], -((d.get("confidence") or {}).get("score") or 0), d.get("to_song_id") or ""))
    return {**meta(data), "song_id": song_id, "count": len(found), "drafts": found[:limit]}
