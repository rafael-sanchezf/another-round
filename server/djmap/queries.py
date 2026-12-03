"""Read side: search, one song, and everything the map needs."""

from __future__ import annotations

import json
import sqlite3
from collections import Counter, defaultdict
from itertools import combinations

from .text import fold, query_patterns

KIND_ORDER = ["original", "extended", "edit", "remix", "mashup", "transition", "intro", "mix", "other", None]
BASE_KINDS = ("original", "extended", "edit", "intro")


def _last_played_by_version(conn: sqlite3.Connection) -> dict[int, str]:
    return {r["version_id"]: r["last"] for r in conn.execute(
        "SELECT version_id, MAX(played_at) AS last FROM play WHERE version_id IS NOT NULL GROUP BY version_id")}


def _songs_by_version(conn: sqlite3.Connection) -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = defaultdict(list)
    for r in conn.execute(
        "SELECT vs.version_id, vs.position, s.id, s.title FROM version_song vs JOIN song s ON s.id = vs.song_id "
        "ORDER BY vs.version_id, vs.position"
    ):
        out[r["version_id"]].append({"id": r["id"], "title": r["title"]})
    return out


def _version_dict(v: sqlite3.Row, last: dict[int, str], songs: dict[int, list[dict]]) -> dict:
    return {
        "id": v["id"],
        "name": v["name_fixed"] or v["file_name"],
        "file_name": v["file_name"],
        "path": v["path"],
        "kind": v["kind"],
        "made_by": v["made_by"],
        "pack": v["pack"],
        "bpm": v["bpm"],
        "bpm_source": v["bpm_source"],
        "key": v["musical_key"],
        "duration_s": v["duration_s"],
        "in_rekordbox": bool(v["in_rekordbox"]),
        "present": bool(v["present"]),
        "review": v["review"],
        "songs": songs.get(v["id"], []),
        "last_played": last.get(v["id"]),
    }


def _song_summary(song: sqlite3.Row, versions: list[dict]) -> dict:
    """BPM and key for a song: from a plain version if there is one, else the commonest value."""
    base = [v for v in versions if v["kind"] in BASE_KINDS and v["bpm"]]
    pool = base or [v for v in versions if v["bpm"] and len(v["songs"]) <= 1] or [v for v in versions if v["bpm"]]
    bpm = Counter(round(v["bpm"]) for v in pool).most_common(1)[0][0] if pool else None
    keys = [v["key"] for v in (base or versions) if v["key"]]
    lasts = [v["last_played"] for v in versions if v["last_played"]]
    return {
        "id": song["id"],
        "title": song["title"],
        "artists": json.loads(song["artists"] or "[]"),
        "style": song["style"],
        "year": song["year"],
        "bpm": bpm,
        "key": Counter(keys).most_common(1)[0][0] if keys else None,
        "last_played": max(lasts) if lasts else None,
        "version_count": len(versions),
    }


def _group_by_kind(versions: list[dict]) -> list[dict]:
    groups: dict[str | None, list[dict]] = defaultdict(list)
    for v in versions:
        groups[v["kind"]].append(v)
    order = {k: i for i, k in enumerate(KIND_ORDER)}
    return [{"kind": k, "versions": sorted(vs, key=lambda v: v["name"].casefold())}
            for k, vs in sorted(groups.items(), key=lambda kv: order.get(kv[0], 99))]


def _matches(text: str, readings) -> bool:
    return any(all(p.search(text) for p in reading) for reading in readings)


def search(conn: sqlite3.Connection, q: str, limit: int = 50) -> dict:
    readings = query_patterns(q)
    if not readings:
        return {"query": q, "songs": [], "other_versions": []}
    last = _last_played_by_version(conn)
    songs_of = _songs_by_version(conn)
    vrows = {v["id"]: v for v in conn.execute("SELECT * FROM version WHERE present=1")}
    versions_of_song: dict[str, list[int]] = defaultdict(list)
    for r in conn.execute("SELECT version_id, song_id FROM version_song"):
        if r["version_id"] in vrows:
            versions_of_song[r["song_id"]].append(r["version_id"])

    qfold = fold(q)
    hits = []
    for s in conn.execute("SELECT * FROM song"):
        if not _matches(s["search_text"], readings):
            continue
        if not versions_of_song[s["id"]] and not s["in_names_file"]:
            continue  # dropped from the names file and no file left: kept only for his map rows
        title = fold(s["title"])
        rank = 0 if title == qfold else 1 if title.startswith(qfold) else 2
        hits.append((rank, -len(versions_of_song[s["id"]]), s["title"].casefold(), s))
    hits.sort(key=lambda h: h[:3])

    shown_versions: set[int] = set()
    songs_out = []
    for *_, s in hits[:limit]:
        vs = [_version_dict(vrows[vid], last, songs_of) for vid in versions_of_song[s["id"]]]
        shown_versions.update(versions_of_song[s["id"]])
        out = _song_summary(s, vs)
        out["versions_by_kind"] = _group_by_kind(vs)
        songs_out.append(out)

    # files whose own name matches but that no matching song lists: missed by the names step
    others = [
        _version_dict(v, last, songs_of)
        for vid, v in vrows.items()
        if vid not in shown_versions and _matches(v["search_text"], readings)
    ]
    others.sort(key=lambda v: v["name"].casefold())
    return {"query": q, "songs": songs_out, "other_versions": others[:limit]}


def song(conn: sqlite3.Connection, song_id: str) -> dict | None:
    s = conn.execute("SELECT * FROM song WHERE id=?", (song_id,)).fetchone()
    if s is None:
        return None
    last = _last_played_by_version(conn)
    songs_of = _songs_by_version(conn)
    vs = [_version_dict(v, last, songs_of) for v in conn.execute(
        "SELECT v.* FROM version v JOIN version_song vs ON vs.version_id = v.id WHERE vs.song_id=? AND v.present=1",
        (song_id,))]
    out = _song_summary(s, vs)
    out["aliases"] = [r["alias"] for r in conn.execute("SELECT alias FROM song_alias WHERE song_id=?", (song_id,))]
    out["style_confidence"] = s["style_confidence"]
    out["year_confidence"] = s["year_confidence"]
    out["versions_by_kind"] = _group_by_kind(vs)
    p = conn.execute("SELECT x, y, grp, pinned, source FROM placement WHERE song_id=?", (song_id,)).fetchone()
    out["placement"] = ({"x": p["x"], "y": p["y"], "group": p["grp"], "pinned": bool(p["pinned"]),
                         "source": p["source"]} if p else None)
    out["links"] = [dict(r) for r in conn.execute(
        "SELECT id, from_song_id, to_song_id, note FROM link WHERE from_song_id=? OR to_song_id=?", (song_id, song_id))]
    return out


def library(conn: sqlite3.Connection) -> dict:
    last = _last_played_by_version(conn)
    songs_of = _songs_by_version(conn)
    vrows = {v["id"]: v for v in conn.execute("SELECT * FROM version WHERE present=1")}
    vdicts = {vid: _version_dict(v, last, songs_of) for vid, v in vrows.items()}
    versions_of_song: dict[str, list[dict]] = defaultdict(list)
    for r in conn.execute("SELECT version_id, song_id FROM version_song ORDER BY version_id, position"):
        if r["version_id"] in vdicts:
            versions_of_song[r["song_id"]].append(vdicts[r["version_id"]])
    placements = {r["song_id"]: dict(r) for r in conn.execute("SELECT song_id, x, y, grp, pinned, source FROM placement")}
    user_links = [dict(r) for r in conn.execute(
        "SELECT l.id, l.from_song_id, l.to_song_id, l.note, COUNT(r.id) AS recipes "
        "FROM link l LEFT JOIN recipe r ON r.link_id = l.id GROUP BY l.id")]
    linked = {x for l in user_links for x in (l["from_song_id"], l["to_song_id"])}

    songs_out = []
    for s in conn.execute("SELECT * FROM song ORDER BY title COLLATE NOCASE"):
        vs = versions_of_song.get(s["id"], [])
        if not vs and s["id"] not in placements and s["id"] not in linked:
            continue
        out = _song_summary(s, vs)
        p = placements.get(s["id"])
        out["placement"] = ({"x": p["x"], "y": p["y"], "group": p["grp"], "pinned": bool(p["pinned"]),
                             "source": p["source"]} if p else None)
        songs_out.append(out)

    # The ready-made line every mashup draws: a version holding two or more songs links them.
    # A mix links only neighbours in its tracklist; anything else links every pair, in order.
    implied: dict[tuple[str, str], dict] = {}
    for vid, v in vdicts.items():
        ids = [s["id"] for s in v["songs"]]
        if len(ids) < 2:
            continue
        pairs = list(zip(ids, ids[1:])) if v["kind"] == "mix" else list(combinations(ids, 2))
        for a, b in pairs:
            key = (a, b)
            entry = implied.setdefault(key, {"from_song_id": a, "to_song_id": b, "kind": v["kind"] or "mashup",
                                             "version_ids": []})
            entry["version_ids"].append(vid)

    return {
        "songs": songs_out,
        "links": [{**l, "source": "his"} for l in user_links],
        "implied_links": list(implied.values()),
        "counts": {
            "songs": len(songs_out),
            "versions": len(vdicts),
            "versions_without_song": sum(1 for v in vdicts.values() if not v["songs"]),
            "links": len(user_links),
            "implied_links": len(implied),
        },
    }
