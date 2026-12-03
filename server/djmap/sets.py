"""Prepared sets: a named, ordered list of steps he follows while he plays, then edits afterwards.

A step is a file (version_id), or a song with no file chosen yet (song_id); the link into it from
the step before; and a note. Positions are kept 0..n-1 here. Imports never touch sets.
"""

from __future__ import annotations

import datetime as dt
import json
import sqlite3

from .writes import Invalid, NotFound, _local_time

SET_FIELDS = ("name", "purpose", "note")


def _set_row(conn: sqlite3.Connection, set_id: int) -> sqlite3.Row:
    r = conn.execute("SELECT * FROM dj_set WHERE id=?", (set_id,)).fetchone()
    if r is None:
        raise NotFound(f"no set {set_id}")
    return r


def _check_step(conn: sqlite3.Connection, step: dict) -> dict:
    vid, sid, lid = step.get("version_id"), step.get("song_id"), step.get("link_id")
    if vid is None and not sid:
        raise Invalid("a step needs version_id or song_id")
    if vid is not None and not conn.execute("SELECT 1 FROM version WHERE id=?", (vid,)).fetchone():
        raise NotFound(f"no version {vid}")
    if sid and not conn.execute("SELECT 1 FROM song WHERE id=?", (sid,)).fetchone():
        raise NotFound(f"no song {sid!r}")
    if lid is not None and not conn.execute("SELECT 1 FROM link WHERE id=?", (lid,)).fetchone():
        raise NotFound(f"no link {lid}")
    return {"version_id": vid, "song_id": sid or None, "link_id": lid, "note": step.get("note")}


def _ordered_ids(conn: sqlite3.Connection, set_id: int) -> list[int]:
    return [r[0] for r in conn.execute("SELECT id FROM set_step WHERE set_id=? ORDER BY position, id", (set_id,))]


def _renumber(conn: sqlite3.Connection, set_id: int, ids: list[int]) -> None:
    conn.executemany("UPDATE set_step SET position=? WHERE id=?", [(i, sid) for i, sid in enumerate(ids)])
    conn.execute("UPDATE dj_set SET updated_at=datetime('now') WHERE id=?", (set_id,))


def _insert_steps(conn: sqlite3.Connection, set_id: int, steps: list[dict]) -> None:
    for i, st in enumerate(steps):
        conn.execute("INSERT INTO set_step (set_id, position, version_id, song_id, link_id, note) VALUES (?,?,?,?,?,?)",
                     (set_id, i, st["version_id"], st["song_id"], st["link_id"], st["note"]))


# --- read -----------------------------------------------------------------------------------


def list_sets(conn: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in conn.execute(
        "SELECT s.id, s.name, s.purpose, s.note, s.origin, s.created_at, s.updated_at, "
        "(SELECT COUNT(*) FROM set_step t WHERE t.set_id = s.id) AS steps FROM dj_set s ORDER BY s.updated_at DESC, s.id DESC")]


def get_set(conn: sqlite3.Connection, set_id: int) -> dict:
    s = _set_row(conn, set_id)
    steps = []
    for t in conn.execute("SELECT * FROM set_step WHERE set_id=? ORDER BY position, id", (set_id,)):
        step = {"id": t["id"], "position": t["position"], "note": t["note"], "version": None, "song": None, "link": None}
        if t["version_id"] is not None:
            v = conn.execute("SELECT id, name_fixed, file_name, kind, made_by, bpm, musical_key FROM version WHERE id=?",
                             (t["version_id"],)).fetchone()
            songs = [{"id": r["id"], "title": r["title"]} for r in conn.execute(
                "SELECT s.id, s.title FROM version_song vs JOIN song s ON s.id = vs.song_id "
                "WHERE vs.version_id=? ORDER BY vs.position", (t["version_id"],))]
            step["version"] = {"id": v["id"], "name": v["name_fixed"] or v["file_name"], "kind": v["kind"],
                               "made_by": v["made_by"], "bpm": v["bpm"], "key": v["musical_key"], "songs": songs}
        if t["song_id"]:
            r = conn.execute("SELECT id, title FROM song WHERE id=?", (t["song_id"],)).fetchone()
            step["song"] = {"id": r["id"], "title": r["title"]} if r else {"id": t["song_id"], "title": None}
        if t["link_id"] is not None:
            l = conn.execute("SELECT l.id, l.from_song_id, l.to_song_id, l.note, "
                             "(SELECT COUNT(*) FROM recipe r WHERE r.link_id = l.id) AS has_recipe "
                             "FROM link l WHERE l.id=?", (t["link_id"],)).fetchone()
            if l:
                step["link"] = {**dict(l), "has_recipe": bool(l["has_recipe"])}
        steps.append(step)
    return {"id": s["id"], "name": s["name"], "purpose": s["purpose"], "note": s["note"], "origin": s["origin"],
            "created_at": s["created_at"], "updated_at": s["updated_at"], "steps": steps}


# --- write ----------------------------------------------------------------------------------


def create_set(conn: sqlite3.Connection, body: dict, origin: str = "his") -> dict:
    if not (body.get("name") or "").strip():
        raise Invalid("a set needs a name")
    steps = [_check_step(conn, st) for st in body.get("steps") or []]
    with conn:
        set_id = conn.execute("INSERT INTO dj_set (name, purpose, note, origin) VALUES (?,?,?,?)",
                              (body["name"].strip(), body.get("purpose"), body.get("note"), origin)).lastrowid
        _insert_steps(conn, set_id, steps)
    return get_set(conn, set_id)


def update_set(conn: sqlite3.Connection, set_id: int, body: dict) -> dict:
    _set_row(conn, set_id)
    fields = {k: body[k] for k in SET_FIELDS if k in body}
    if "name" in fields and not (fields["name"] or "").strip():
        raise Invalid("a set needs a name")
    with conn:
        if fields:
            conn.execute(f"UPDATE dj_set SET {', '.join(f'{k}=?' for k in fields)}, updated_at=datetime('now') "
                         "WHERE id=?", (*fields.values(), set_id))
    return get_set(conn, set_id)


def delete_set(conn: sqlite3.Connection, set_id: int) -> None:
    with conn:
        if conn.execute("DELETE FROM dj_set WHERE id=?", (set_id,)).rowcount == 0:
            raise NotFound(f"no set {set_id}")


def replace_steps(conn: sqlite3.Connection, set_id: int, steps: list[dict]) -> dict:
    """The whole ordered list at once: what an editor sends after a drag to reorder."""
    _set_row(conn, set_id)
    checked = [_check_step(conn, st) for st in steps]
    with conn:
        conn.execute("DELETE FROM set_step WHERE set_id=?", (set_id,))
        _insert_steps(conn, set_id, checked)
        conn.execute("UPDATE dj_set SET updated_at=datetime('now') WHERE id=?", (set_id,))
    return get_set(conn, set_id)


def add_step(conn: sqlite3.Connection, set_id: int, body: dict) -> dict:
    _set_row(conn, set_id)
    st = _check_step(conn, body)
    with conn:
        new = conn.execute("INSERT INTO set_step (set_id, position, version_id, song_id, link_id, note) "
                           "VALUES (?,?,?,?,?,?)", (set_id, 10**9, st["version_id"], st["song_id"], st["link_id"],
                                                    st["note"])).lastrowid
        ids = [i for i in _ordered_ids(conn, set_id) if i != new]
        pos = body.get("position")
        ids.insert(len(ids) if pos is None else max(0, min(int(pos), len(ids))), new)
        _renumber(conn, set_id, ids)
    return get_set(conn, set_id)


def update_step(conn: sqlite3.Connection, set_id: int, step_id: int, body: dict) -> dict:
    _set_row(conn, set_id)
    t = conn.execute("SELECT * FROM set_step WHERE id=? AND set_id=?", (step_id, set_id)).fetchone()
    if t is None:
        raise NotFound(f"no step {step_id} in set {set_id}")
    merged = {k: body.get(k, t[k]) for k in ("version_id", "song_id", "link_id", "note")}
    st = _check_step(conn, merged)
    with conn:
        conn.execute("UPDATE set_step SET version_id=?, song_id=?, link_id=?, note=? WHERE id=?",
                     (st["version_id"], st["song_id"], st["link_id"], st["note"], step_id))
        ids = _ordered_ids(conn, set_id)
        if body.get("position") is not None:
            ids.remove(step_id)
            ids.insert(max(0, min(int(body["position"]), len(ids))), step_id)
        _renumber(conn, set_id, ids)
    return get_set(conn, set_id)


def delete_step(conn: sqlite3.Connection, set_id: int, step_id: int) -> dict:
    _set_row(conn, set_id)
    with conn:
        if conn.execute("DELETE FROM set_step WHERE id=? AND set_id=?", (step_id, set_id)).rowcount == 0:
            raise NotFound(f"no step {step_id} in set {set_id}")
        _renumber(conn, set_id, _ordered_ids(conn, set_id))
    return get_set(conn, set_id)


# --- tonight's plays as a set ---------------------------------------------------------------


def from_plays(conn: sqlite3.Connection, body: dict) -> dict:
    """Save the plays between since and until (default: the last 12 hours) as a set, in order.
    Each step gets the link into it when he has drawn one from the song before."""
    now = dt.datetime.now()
    since = _local_time(body["since"]) if body.get("since") else (now - dt.timedelta(hours=12)).isoformat(timespec="seconds")
    until = _local_time(body["until"]) if body.get("until") else now.isoformat(timespec="seconds")
    plays = conn.execute("SELECT * FROM play WHERE played_at >= ? AND played_at <= ? ORDER BY played_at, id",
                         (since, until)).fetchall()
    if not plays:
        raise Invalid(f"no plays between {since} and {until}")
    merged = {r["id"]: r["merged_into"] for r in conn.execute("SELECT id, merged_into FROM song WHERE merged_into IS NOT NULL")}
    canon = lambda s: merged.get(s, s)  # noqa: E731
    links = {}
    for r in conn.execute("SELECT id, from_song_id, to_song_id FROM link ORDER BY id"):
        links.setdefault((canon(r["from_song_id"]), canon(r["to_song_id"])), r["id"])

    def songs_of(p) -> list[str]:
        if p["version_id"] is not None:
            ids = [r[0] for r in conn.execute("SELECT song_id FROM version_song WHERE version_id=? ORDER BY position",
                                              (p["version_id"],))]
            if ids:
                return [canon(s) for s in ids]
        return [canon(p["song_id"])] if p["song_id"] else []

    steps, prev = [], []
    for p in plays:
        here = songs_of(p)
        came_from = [canon(p["from_song_id"])] if p["from_song_id"] else prev
        link_id = next((links[(a, b)] for a in came_from for b in here if (a, b) in links), None)
        steps.append({"version_id": p["version_id"], "song_id": None if p["version_id"] is not None else p["song_id"],
                      "link_id": link_id, "note": None})
        prev = here
    name = body.get("name") or f"Played {since[:10]}"
    return create_set(conn, {"name": name, "purpose": body.get("purpose"), "note": body.get("note"), "steps": steps},
                      origin="play-log")
