"""The write side: what Rafa does on the map and the fix screen. Every row written here is his.

- Placements are saved with source "rafa" and pinned, so no import or layout run moves them.
- Links are one-way: "A goes well into B". B into A is a separate link.
- Plays are appended; sending the same play twice stores it once.
- Corrections are saved as a batch (one fix on the fix screen) and applied at once; deleting the
  batch undoes the fix. Both re-read the names file and re-apply every correction in order.
"""

from __future__ import annotations

import datetime as dt
import json
import sqlite3
from pathlib import Path

from . import importer
from .importer import SONG_FIELDS, VERSION_FIELDS
from .names import KINDS
from .text import slug


class NotFound(LookupError):
    pass


class Invalid(ValueError):
    pass


class Conflict(Exception):
    pass


def _song(conn: sqlite3.Connection, sid: str) -> sqlite3.Row:
    r = conn.execute("SELECT * FROM song WHERE id=?", (sid,)).fetchone()
    if r is None:
        raise NotFound(f"no song {sid!r}")
    return r


def _version(conn: sqlite3.Connection, vid: int) -> sqlite3.Row:
    r = conn.execute("SELECT * FROM version WHERE id=?", (vid,)).fetchone()
    if r is None:
        raise NotFound(f"no version {vid}")
    return r


# --- placements -----------------------------------------------------------------------------


def put_placement(conn: sqlite3.Connection, song_id: str, x: float, y: float, group: str | None = None) -> dict:
    """x and y are in the map-layout space, 0 to 1 each (y grows downward)."""
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise Invalid("x and y are 0 to 1, the map-layout space")
    _song(conn, song_id)
    with conn:
        conn.execute(
            "INSERT INTO placement (song_id, x, y, grp, pinned, source, updated_at) "
            "VALUES (?,?,?,?,1,'rafa',datetime('now')) ON CONFLICT(song_id) DO UPDATE SET x=excluded.x, "
            "y=excluded.y, grp=COALESCE(excluded.grp, placement.grp), pinned=1, source='rafa', "
            "updated_at=excluded.updated_at",
            (song_id, x, y, group),
        )
    r = conn.execute("SELECT song_id, x, y, grp, pinned, source, updated_at FROM placement WHERE song_id=?",
                     (song_id,)).fetchone()
    return {"song_id": r["song_id"], "x": r["x"], "y": r["y"], "group": r["grp"], "pinned": bool(r["pinned"]),
            "source": r["source"], "updated_at": r["updated_at"]}


def delete_placement(conn: sqlite3.Connection, song_id: str) -> None:
    with conn:
        if conn.execute("DELETE FROM placement WHERE song_id=?", (song_id,)).rowcount == 0:
            raise NotFound(f"song {song_id!r} is not on the map")


# --- links ----------------------------------------------------------------------------------


def _link(conn: sqlite3.Connection, link_id: int) -> dict:
    r = conn.execute("SELECT id, from_song_id, to_song_id, note, created_at FROM link WHERE id=?", (link_id,)).fetchone()
    return dict(r)


def add_link(conn: sqlite3.Connection, from_song_id: str, to_song_id: str, note: str | None = None) -> tuple[dict, bool]:
    """One-way: from goes well into to. Returns (link, created); the same pair twice is one link."""
    if from_song_id == to_song_id:
        raise Invalid("a song cannot link to itself")
    _song(conn, from_song_id)
    _song(conn, to_song_id)
    with conn:
        r = conn.execute("SELECT id FROM link WHERE from_song_id=? AND to_song_id=?", (from_song_id, to_song_id)).fetchone()
        if r:
            if note is not None:
                conn.execute("UPDATE link SET note=? WHERE id=?", (note, r["id"]))
            return _link(conn, r["id"]), False
        cur = conn.execute("INSERT INTO link (from_song_id, to_song_id, note) VALUES (?,?,?)",
                           (from_song_id, to_song_id, note))
    return _link(conn, cur.lastrowid), True


def delete_link(conn: sqlite3.Connection, link_id: int) -> None:
    with conn:
        if conn.execute("DELETE FROM link WHERE id=?", (link_id,)).rowcount == 0:
            raise NotFound(f"no link {link_id}")


# --- plays ----------------------------------------------------------------------------------


def _local_time(value: str) -> str:
    """ISO time to local time with no zone, as every play is stored."""
    try:
        t = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        raise Invalid(f"played_at is not an ISO time: {value!r}")
    if t.tzinfo is not None:
        t = t.astimezone().replace(tzinfo=None)
    return t.isoformat(timespec="seconds")


def add_play(conn: sqlite3.Connection, *, played_at: str, version_id: int | None = None, song_id: str | None = None,
             from_song_id: str | None = None, set_name: str | None = None,
             client_ref: str | None = None) -> tuple[dict, bool]:
    if version_id is None and not song_id:
        raise Invalid("a play needs version_id or song_id")
    if version_id is not None:
        _version(conn, version_id)
    if song_id:
        _song(conn, song_id)
    if from_song_id:
        _song(conn, from_song_id)
    when = _local_time(played_at)
    ref = f"tap:{client_ref}" if client_ref else f"tap:{version_id or ''}:{song_id or ''}:{when}"
    with conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO play (version_id, song_id, from_song_id, played_at, set_name, source, source_ref) "
            "VALUES (?,?,?,?,?,'tap',?)", (version_id, song_id, from_song_id, when, set_name, ref))
    row = conn.execute("SELECT * FROM play WHERE source_ref=?", (ref,)).fetchone()
    return _play(row), cur.rowcount == 1


def _play(r: sqlite3.Row) -> dict:
    return {k: r[k] for k in ("id", "version_id", "song_id", "from_song_id", "played_at", "set_name", "source")}


def delete_play(conn: sqlite3.Connection, play_id: int) -> None:
    """Take back a mistaken tap. Plays read from Rekordbox are not his to delete here."""
    with conn:
        r = conn.execute("SELECT source FROM play WHERE id=?", (play_id,)).fetchone()
        if r is None:
            raise NotFound(f"no play {play_id}")
        if r["source"] != "tap":
            raise Invalid("only a play logged with a tap can be deleted")
        conn.execute("DELETE FROM play WHERE id=?", (play_id,))


def list_plays(conn: sqlite3.Connection, limit: int = 200) -> list[dict]:
    return [_play(r) for r in conn.execute("SELECT * FROM play ORDER BY played_at DESC, id DESC LIMIT ?", (limit,))]


# --- corrections ----------------------------------------------------------------------------


def _new_song_id(conn: sqlite3.Connection, title: str, artists: list[str]) -> str:
    base = slug(title) + ("--" + slug(artists[0]) if artists else "")
    base = base or "song"
    sid, i = base, 2
    while conn.execute("SELECT 1 FROM song WHERE id=?", (sid,)).fetchone():
        sid, i = f"{base}-{i}", i + 1
    return sid


def _canonical(conn: sqlite3.Connection, sid: str) -> str:
    seen = {sid}
    while True:
        r = conn.execute("SELECT merged_into FROM song WHERE id=?", (sid,)).fetchone()
        if not r or not r["merged_into"] or r["merged_into"] in seen:
            return sid
        sid = r["merged_into"]
        seen.add(sid)


def add_correction(conn: sqlite3.Connection, req: dict, names_path: Path, inbox_dir: Path | None = None) -> dict:
    """One fix from the fix screen. Types:

    merge        {song_id, into_song_id}           the first song's files move to the second
    split        {song_id, version_ids, new_song: {title, artists?, style?, year?}}
                                                   those files now hold a new song instead
    set_version  {version_id, kind?, name_fixed?, made_by?, pack?, bpm?, musical_key?}
    set_songs    {version_id, song_ids}            the songs inside a file, in order (a mix's tracklist)
    set_song     {song_id, title?, artists?, style?, year?, aliases?}
    """
    kind = req.get("type")
    rows: list[tuple[str, str, str, object]] = []
    if kind == "merge":
        a, b = req.get("song_id"), req.get("into_song_id")
        if not a or not b or a == b:
            raise Invalid("merge needs two different songs: song_id and into_song_id")
        _song(conn, a)
        _song(conn, b)
        if _canonical(conn, b) == a or _canonical(conn, a) == _canonical(conn, b):
            raise Invalid(f"{b!r} is already merged into {a!r}" if _canonical(conn, b) == a else "already merged")
        rows.append(("song", a, "merged_into", b))
    elif kind == "split":
        a = req.get("song_id")
        new = req.get("new_song") or {}
        vids = req.get("version_ids") or []
        _song(conn, a or "")
        if not new.get("title"):
            raise Invalid("split needs new_song.title")
        if not vids:
            raise Invalid("split needs the version_ids that hold the new song")
        for vid in vids:
            _version(conn, vid)
            if not conn.execute("SELECT 1 FROM version_song WHERE version_id=? AND song_id=?", (vid, a)).fetchone():
                raise Invalid(f"version {vid} does not hold {a!r}")
        artists = list(new.get("artists") or [])
        nid = _new_song_id(conn, new["title"], artists)
        rows.append(("song", nid, "create", {"title": new["title"], "artists": artists,
                                             "style": new.get("style"), "year": new.get("year")}))
        for vid in vids:
            rows.append(("version", _version(conn, vid)["path"], "replace_song", {"from": a, "to": nid}))
    elif kind == "set_version":
        v = _version(conn, req.get("version_id") or 0)
        fields = {k: req[k] for k in VERSION_FIELDS if k in req}
        if not fields:
            raise Invalid(f"set_version needs one of {sorted(VERSION_FIELDS)}")
        if "kind" in fields and fields["kind"] not in KINDS:
            raise Invalid(f"kind must be one of {sorted(KINDS)}")
        rows += [("version", v["path"], k, val) for k, val in fields.items()]
    elif kind == "set_songs":
        v = _version(conn, req.get("version_id") or 0)
        ids = req.get("song_ids")
        if not isinstance(ids, list):
            raise Invalid("set_songs needs song_ids, a list (empty for a mix with no tracklist)")
        for sid in ids:
            _song(conn, sid)
        rows.append(("version", v["path"], "song_ids", ids))
    elif kind == "set_song":
        s = _song(conn, req.get("song_id") or "")
        fields = {k: req[k] for k in (*SONG_FIELDS, "aliases") if k in req}
        if not fields:
            raise Invalid("set_song needs one of title, artists, style, year, aliases")
        rows += [("song", s["id"], k, val) for k, val in fields.items()]
    else:
        raise Invalid("type must be merge, split, set_version, set_songs or set_song")

    with conn:
        bid = conn.execute("INSERT INTO correction_batch (kind, request) VALUES (?,?)",
                           (kind, json.dumps(req, ensure_ascii=False))).lastrowid
        conn.executemany(
            "INSERT INTO correction (batch_id, target, target_key, field, value) VALUES (?,?,?,?,?)",
            [(bid, t, k, f, json.dumps(val, ensure_ascii=False)) for t, k, f, val in rows])
    importer.rebuild(conn, names_path, inbox_dir)
    return get_batch(conn, bid)


def get_batch(conn: sqlite3.Connection, batch_id: int) -> dict:
    b = conn.execute("SELECT * FROM correction_batch WHERE id=?", (batch_id,)).fetchone()
    if b is None:
        raise NotFound(f"no correction {batch_id}")
    rows = conn.execute("SELECT target, target_key, field, value FROM correction WHERE batch_id=? ORDER BY id",
                        (batch_id,)).fetchall()
    return {"id": b["id"], "type": b["kind"], "request": json.loads(b["request"]), "created_at": b["created_at"],
            "rows": [{"target": r["target"], "key": r["target_key"], "field": r["field"],
                      "value": json.loads(r["value"])} for r in rows]}


def list_corrections(conn: sqlite3.Connection) -> list[dict]:
    return [get_batch(conn, r[0]) for r in conn.execute("SELECT id FROM correction_batch ORDER BY id DESC")]


def undo_correction(conn: sqlite3.Connection, batch_id: int, names_path: Path, inbox_dir: Path | None = None) -> None:
    with conn:
        conn.execute("DELETE FROM correction WHERE batch_id=?", (batch_id,))
        if conn.execute("DELETE FROM correction_batch WHERE id=?", (batch_id,)).rowcount == 0:
            raise NotFound(f"no correction {batch_id}")
    importer.rebuild(conn, names_path, inbox_dir)


# --- recipes --------------------------------------------------------------------------------

RECIPE_FIELDS = ("out_marker", "in_marker", "steps", "note", "source_url", "status", "out_version_id", "in_version_id")
RECIPE_STATUS = ("draft", "accepted")


def _link_row(conn: sqlite3.Connection, link_id: int) -> sqlite3.Row:
    r = conn.execute("SELECT * FROM link WHERE id=?", (link_id,)).fetchone()
    if r is None:
        raise NotFound(f"no link {link_id}")
    return r


def _marker(v) -> str | None:
    """A marker is a label ("hot cue C", "bar 64"), or {label, time_s, cue}. Stored as JSON."""
    if v is None:
        return None
    if isinstance(v, str):
        v = {"label": v}
    if not isinstance(v, dict):
        raise Invalid("a marker is a label or {label, time_s, cue}")
    out = {k: v.get(k) for k in ("label", "time_s", "cue") if v.get(k) is not None}
    if "time_s" in out:
        try:
            out["time_s"] = float(out["time_s"])
        except (TypeError, ValueError):
            raise Invalid("marker time_s is seconds, a number")
    return json.dumps(out, ensure_ascii=False)


def _recipe(r: sqlite3.Row) -> dict:
    return {
        "id": r["id"], "link_id": r["link_id"],
        "out_marker": json.loads(r["out_marker"]) if r["out_marker"] else None,
        "in_marker": json.loads(r["in_marker"]) if r["in_marker"] else None,
        "steps": json.loads(r["steps"] or "[]"),
        "note": r["note"], "source_url": r["source_url"], "status": r["status"],
        "out_version_id": r["out_version_id"], "in_version_id": r["in_version_id"],
        "created_at": r["created_at"], "updated_at": r["updated_at"],
    }


def get_recipe(conn: sqlite3.Connection, link_id: int) -> dict:
    _link_row(conn, link_id)
    r = conn.execute("SELECT * FROM recipe WHERE link_id=?", (link_id,)).fetchone()
    if r is None:
        raise NotFound(f"link {link_id} has no recipe yet")
    return _recipe(r)


def save_recipe(conn: sqlite3.Connection, link_id: int, body: dict, *, create_only: bool = False,
                partial: bool = False) -> tuple[dict, bool]:
    """POST creates (409 if one exists); PUT replaces, or creates. Steps are strings, in order.
    out_version_id and in_version_id say which file each marker is on; each must hold its song."""
    link = _link_row(conn, link_id)
    if body.get("status") is not None and body["status"] not in RECIPE_STATUS:
        raise Invalid("status is draft or accepted")
    for key, song_key in (("out_version_id", "from_song_id"), ("in_version_id", "to_song_id")):
        vid = body.get(key)
        if vid is not None:
            _version(conn, vid)
            if not conn.execute("SELECT 1 FROM version_song WHERE version_id=? AND song_id=?",
                                (vid, link[song_key])).fetchone():
                raise Invalid(f"{key} {vid} does not hold {link[song_key]!r}")
    steps = body.get("steps")
    if steps is not None and (not isinstance(steps, list) or not all(isinstance(x, str) for x in steps)):
        raise Invalid("steps is a list of strings, in order")
    existing = conn.execute("SELECT * FROM recipe WHERE link_id=?", (link_id,)).fetchone()
    if existing and create_only:
        raise Conflict(f"link {link_id} already has a recipe; PUT replaces it")
    values = {
        "out_marker": _marker(body.get("out_marker")),
        "in_marker": _marker(body.get("in_marker")),
        "steps": json.dumps([x.strip() for x in steps or []], ensure_ascii=False),
        "note": body.get("note"),
        "source_url": body.get("source_url"),
        "status": body.get("status") or "accepted",
        "out_version_id": body.get("out_version_id"),
        "in_version_id": body.get("in_version_id"),
    }
    with conn:
        if existing:
            if partial:
                values = {k: v for k, v in values.items() if k in body}
            sets = ", ".join(f"{k}=?" for k in values)
            conn.execute(f"UPDATE recipe SET {sets}, updated_at=datetime('now') WHERE link_id=?",
                         (*values.values(), link_id))
        else:
            conn.execute(
                "INSERT INTO recipe (link_id, out_marker, in_marker, steps, note, source_url, status, out_version_id, "
                "in_version_id, updated_at) VALUES (?,?,?,?,?,?,?,?,?,datetime('now'))", (link_id, *values.values()))
    return get_recipe(conn, link_id), existing is None


def delete_recipe(conn: sqlite3.Connection, link_id: int) -> None:
    _link_row(conn, link_id)
    with conn:
        if conn.execute("DELETE FROM recipe WHERE link_id=?", (link_id,)).rowcount == 0:
            raise NotFound(f"link {link_id} has no recipe")


# --- worked or rough ------------------------------------------------------------------------


def link_stats(conn: sqlite3.Connection, link_id: int) -> dict:
    r = conn.execute("SELECT COUNT(*) AS uses, COALESCE(SUM(worked), 0) AS worked, MAX(played_at) AS last_used "
                     "FROM link_feedback WHERE link_id=?", (link_id,)).fetchone()
    return {"uses": r["uses"], "worked": r["worked"],
            "worked_rate": round(r["worked"] / r["uses"], 3) if r["uses"] else None, "last_used": r["last_used"]}


def add_feedback(conn: sqlite3.Connection, link_id: int, worked: bool, played_at: str,
                 client_ref: str | None = None) -> tuple[dict, bool]:
    _link_row(conn, link_id)
    when = _local_time(played_at)
    ref = f"feedback:{client_ref}" if client_ref else f"feedback:{link_id}:{when}"
    with conn:
        cur = conn.execute("INSERT OR IGNORE INTO link_feedback (link_id, worked, played_at, source_ref) VALUES (?,?,?,?)",
                           (link_id, 1 if worked else 0, when, ref))
    r = conn.execute("SELECT * FROM link_feedback WHERE source_ref=?", (ref,)).fetchone()
    out = {"id": r["id"], "link_id": r["link_id"], "worked": bool(r["worked"]), "played_at": r["played_at"]}
    out["link"] = link_stats(conn, link_id)
    return out, cur.rowcount == 1


def list_feedback(conn: sqlite3.Connection, link_id: int) -> dict:
    _link_row(conn, link_id)
    rows = [{"id": r["id"], "worked": bool(r["worked"]), "played_at": r["played_at"]} for r in conn.execute(
        "SELECT * FROM link_feedback WHERE link_id=? ORDER BY played_at DESC, id DESC", (link_id,))]
    return {"link_id": link_id, **link_stats(conn, link_id), "feedback": rows}
