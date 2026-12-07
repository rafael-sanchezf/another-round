"""Read side: search, one song, and everything the map needs."""

from __future__ import annotations

import json
import sqlite3
from collections import Counter, defaultdict
from itertools import combinations

from .positions import map_meta
from .text import fold, query_patterns

KIND_ORDER = ["original", "extended", "edit", "remix", "mashup", "transition", "intro", "mix", "other", None]
BASE_KINDS = ("original", "extended", "edit", "intro")


def _last_played_by_version(conn: sqlite3.Connection) -> dict[int, str]:
    return {r["version_id"]: r["last"] for r in conn.execute(
        "SELECT version_id, MAX(played_at) AS last FROM play WHERE version_id IS NOT NULL GROUP BY version_id")}


def _merged(conn: sqlite3.Connection) -> dict[str, str]:
    """Song id to the song a merge sent it into (already followed to the end of any chain)."""
    return {r["id"]: r["merged_into"] for r in conn.execute("SELECT id, merged_into FROM song WHERE merged_into IS NOT NULL")}


def _song_play_stats(conn: sqlite3.Connection, merged: dict[str, str]) -> dict[str, dict]:
    """Per song: how many plays and the last one. A play of a file counts for every song in it;
    a play logged against a song with no file counts for that song."""
    out: dict[str, dict] = defaultdict(lambda: {"plays": 0, "last_played": None})

    def add(sid: str, n: int, last: str) -> None:
        st = out[merged.get(sid, sid)]
        st["plays"] += n
        st["last_played"] = max(st["last_played"] or "", last) or None

    for r in conn.execute(
        "SELECT vs.song_id, COUNT(*) AS n, MAX(p.played_at) AS last FROM play p "
        "JOIN version_song vs ON vs.version_id = p.version_id GROUP BY vs.song_id"
    ):
        add(r["song_id"], r["n"], r["last"])
    for r in conn.execute(
        "SELECT song_id, COUNT(*) AS n, MAX(played_at) AS last FROM play "
        "WHERE song_id IS NOT NULL AND version_id IS NULL GROUP BY song_id"
    ):
        add(r["song_id"], r["n"], r["last"])
    return out


def style_of(song: sqlite3.Row, m: sqlite3.Row | None = None) -> str | None:
    """The one place a song's style is chosen: his correction first, then the map layout's genre
    (a v2 genre id since 2026-12-03, from song_map), then the names file's guess for a song the
    layout has not scored yet."""
    if song["style_source"] == "correction" and song["style"]:
        return song["style"]
    if m is not None and m["genre"]:
        return m["genre"]
    return song["style"]


def map_rows(conn: sqlite3.Connection) -> dict[str, sqlite3.Row]:
    """What the map layout says about each song (song_map), by song id."""
    return {r["song_id"]: r for r in conn.execute("SELECT * FROM song_map")}


def _map_fields(m: sqlite3.Row | None) -> dict:
    return {
        "english": m["english"] if m else None,
        "between": m["second_genre"] if m else None,
        "era": (int(m["era"]) if m and m["era"] is not None and float(m["era"]).is_integer()
                else m["era"] if m else None),
    }


def _his_links(conn: sqlite3.Connection, merged: dict[str, str]) -> list[dict]:
    """His links, with a merged song shown as the song it went into. One-way: from goes into to.
    Each carries whether it has a recipe and how it went when he tried it."""
    out = []
    for r in conn.execute(
        "SELECT l.id, l.from_song_id, l.to_song_id, l.note, l.created_at, "
        "(SELECT COUNT(*) FROM recipe r WHERE r.link_id = l.id) AS has_recipe, "
        "(SELECT COUNT(*) FROM link_feedback f WHERE f.link_id = l.id) AS uses, "
        "(SELECT COALESCE(SUM(f.worked), 0) FROM link_feedback f WHERE f.link_id = l.id) AS worked, "
        "(SELECT MAX(f.played_at) FROM link_feedback f WHERE f.link_id = l.id) AS last_used "
        "FROM link l ORDER BY l.id"
    ):
        d = dict(r)
        d["has_recipe"] = bool(d["has_recipe"])
        d["worked_rate"] = round(d["worked"] / d["uses"], 3) if d["uses"] else None
        d["from_song_id"] = merged.get(d["from_song_id"], d["from_song_id"])
        d["to_song_id"] = merged.get(d["to_song_id"], d["to_song_id"])
        if d["from_song_id"] != d["to_song_id"]:
            out.append(d)
    return out


def _songs_by_version(conn: sqlite3.Connection) -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = defaultdict(list)
    for r in conn.execute(
        "SELECT vs.version_id, vs.position, s.id, s.title FROM version_song vs JOIN song s ON s.id = vs.song_id "
        "ORDER BY vs.version_id, vs.position"
    ):
        out[r["version_id"]].append({"id": r["id"], "title": r["title"]})
    return out


def _rekordbox_by_version(conn: sqlite3.Connection) -> dict[int, list[sqlite3.Row]]:
    out: dict[int, list[sqlite3.Row]] = defaultdict(list)
    for r in conn.execute("SELECT version_id, rb_id, analysis_path FROM rekordbox_track "
                          "WHERE version_id IS NOT NULL ORDER BY rb_id"):
        out[r["version_id"]].append(r)
    return out


def _version_dict(v: sqlite3.Row, last: dict[int, str], songs: dict[int, list[dict]],
                  rb: dict[int, list[sqlite3.Row]] | None = None) -> dict:
    tracks = (rb or {}).get(v["id"], [])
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
        # Rekordbox's track id; two when Rekordbox holds a trashed duplicate of the same file too
        "rekordbox_id": tracks[0]["rb_id"] if tracks else None,
        "rekordbox_ids": [t["rb_id"] for t in tracks],
        "rekordbox_analysis_path": next((t["analysis_path"] for t in tracks if t["analysis_path"]), None),
        "present": bool(v["present"]),
        "review": v["review"],
        "songs": songs.get(v["id"], []),
        "last_played": last.get(v["id"]),
        "added_at": v["first_seen"],
    }


def _song_summary(song: sqlite3.Row, versions: list[dict], stats: dict | None = None,
                  m: sqlite3.Row | None = None) -> dict:
    """BPM and key for a song: from a plain version if there is one, else the commonest value."""
    base = [v for v in versions if v["kind"] in BASE_KINDS and v["bpm"]]
    pool = base or [v for v in versions if v["bpm"] and len(v["songs"]) <= 1] or [v for v in versions if v["bpm"]]
    bpm = Counter(round(v["bpm"]) for v in pool).most_common(1)[0][0] if pool else None
    keys = [v["key"] for v in (base or versions) if v["key"]]
    stats = stats or {"plays": 0, "last_played": None}
    return {
        "id": song["id"],
        "title": song["title"],
        "artists": json.loads(song["artists"] or "[]"),
        "style": style_of(song, m),
        **_map_fields(m),
        "year": song["year"],
        "bpm": bpm,
        "key": Counter(keys).most_common(1)[0][0] if keys else None,
        "plays": stats["plays"],
        "last_played": stats["last_played"],
        "added_at": min((v["added_at"] for v in versions if v["added_at"]), default=None),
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
    merged = _merged(conn)
    stats = _song_play_stats(conn, merged)
    songs_of = _songs_by_version(conn)
    rb = _rekordbox_by_version(conn)
    maps = map_rows(conn)
    vrows = {v["id"]: v for v in conn.execute("SELECT * FROM version WHERE present=1")}
    versions_of_song: dict[str, list[int]] = defaultdict(list)
    for r in conn.execute("SELECT version_id, song_id FROM version_song"):
        if r["version_id"] in vrows:
            versions_of_song[r["song_id"]].append(r["version_id"])

    qfold = fold(q)
    hits = []
    for s in conn.execute("SELECT * FROM song"):
        if s["merged_into"] or not _matches(s["search_text"], readings):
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
        vs = [_version_dict(vrows[vid], last, songs_of, rb) for vid in versions_of_song[s["id"]]]
        shown_versions.update(versions_of_song[s["id"]])
        out = _song_summary(s, vs, stats.get(s["id"]), maps.get(s["id"]))
        out["versions_by_kind"] = _group_by_kind(vs)
        songs_out.append(out)

    # files whose own name matches but that no matching song lists: missed by the names step
    others = [
        _version_dict(v, last, songs_of, rb)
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
    merged = _merged(conn)
    songs_of = _songs_by_version(conn)
    rb = _rekordbox_by_version(conn)
    vs = [_version_dict(v, last, songs_of, rb) for v in conn.execute(
        "SELECT v.* FROM version v JOIN version_song vs ON vs.version_id = v.id WHERE vs.song_id=? AND v.present=1",
        (song_id,))]
    m = conn.execute("SELECT * FROM song_map WHERE song_id=?", (song_id,)).fetchone()
    out = _song_summary(s, vs, _song_play_stats(conn, merged).get(song_id), m)
    out["merged_into"] = s["merged_into"]
    out["merged_from"] = sorted(a for a, b in merged.items() if b == song_id)
    out["origin"] = s["origin"]
    out["aliases"] = [r["alias"] for r in conn.execute("SELECT alias FROM song_alias WHERE song_id=?", (song_id,))]
    out["style_confidence"] = s["style_confidence"]
    out["year_confidence"] = s["year_confidence"]
    out["versions_by_kind"] = _group_by_kind(vs)
    p = conn.execute("SELECT x, y, grp, pinned, source FROM placement WHERE song_id=?", (song_id,)).fetchone()
    out["placement"] = ({"x": p["x"], "y": p["y"], "group": p["grp"], "pinned": bool(p["pinned"]),
                         "source": p["source"]} if p else None)
    out["links"] = [l for l in _his_links(conn, merged) if song_id in (l["from_song_id"], l["to_song_id"])]
    return out


# The fix screen's "needs a look" list: why a file is on it, in the order he works through them.
REVIEW_REASONS = [
    ("tracklist", "Sets with no tracklist"),
    ("which", "Which song is this?"),
    ("artist", "A song with no artist"),
    ("check", "Check how it was read"),
]


def _review_reason(v: dict) -> str:
    note = (v["review"] or "").casefold()
    if not v["songs"] or "tracklist" in note:
        return "tracklist"
    if "no known artist" in note:
        return "artist"
    if note.startswith("title only: which") or "which song" in note or "unclear" in note:
        return "which"
    return "check"


def review(conn: sqlite3.Connection) -> dict:
    """Files the names step was unsure of (a review note) or that hold no song, until he fixes them
    or says they look right (set_version with review null, which every import keeps)."""
    last = _last_played_by_version(conn)
    songs_of = _songs_by_version(conn)
    rb = _rekordbox_by_version(conn)
    files = []
    for v in conn.execute("SELECT * FROM version WHERE present=1 ORDER BY id"):
        d = _version_dict(v, last, songs_of, rb)
        if not d["review"] and d["songs"]:
            continue
        d["reason"] = _review_reason(d)
        files.append(d)
    order = {k: i for i, (k, _) in enumerate(REVIEW_REASONS)}
    files.sort(key=lambda d: (order[d["reason"]], d["name"].casefold()))
    counts = Counter(d["reason"] for d in files)
    return {
        "reasons": [{"id": k, "label": label, "count": counts.get(k, 0)} for k, label in REVIEW_REASONS],
        "files": files,
        "total": len(files),
    }


def library(conn: sqlite3.Connection) -> dict:
    last = _last_played_by_version(conn)
    merged = _merged(conn)
    stats = _song_play_stats(conn, merged)
    songs_of = _songs_by_version(conn)
    rb = _rekordbox_by_version(conn)
    vrows = {v["id"]: v for v in conn.execute("SELECT * FROM version WHERE present=1")}
    vdicts = {vid: _version_dict(v, last, songs_of, rb) for vid, v in vrows.items()}
    versions_of_song: dict[str, list[dict]] = defaultdict(list)
    for r in conn.execute("SELECT version_id, song_id FROM version_song ORDER BY version_id, position"):
        if r["version_id"] in vdicts:
            versions_of_song[r["song_id"]].append(vdicts[r["version_id"]])
    placements = {r["song_id"]: dict(r) for r in conn.execute("SELECT song_id, x, y, grp, pinned, source FROM placement")}
    maps = map_rows(conn)
    user_links = _his_links(conn, merged)
    linked = {x for l in user_links for x in (l["from_song_id"], l["to_song_id"])}

    songs_out = []
    for s in conn.execute("SELECT * FROM song ORDER BY title COLLATE NOCASE"):
        vs = versions_of_song.get(s["id"], [])
        if s["merged_into"] or (not vs and s["id"] not in placements and s["id"] not in linked):
            continue
        out = _song_summary(s, vs, stats.get(s["id"]), maps.get(s["id"]))
        out["versions"] = [{k: v[k] for k in ("id", "name", "kind", "made_by", "bpm", "added_at", "rekordbox_id")}
                           for v in vs]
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
                                             "version_ids": [], "versions": [], "made_by": []})
            entry["version_ids"].append(vid)
            entry["versions"].append({"id": vid, "name": v["name"], "kind": v["kind"], "made_by": v["made_by"],
                                      "added_at": v["added_at"]})
            if v["made_by"] and v["made_by"] not in entry["made_by"]:
                entry["made_by"].append(v["made_by"])

    return {
        "map": map_meta(conn),
        "songs": songs_out,
        "links": [{**l, "source": "his", "direction": "one-way"} for l in user_links],
        "implied_links": list(implied.values()),
        "counts": {
            "songs": len(songs_out),
            "versions": len(vdicts),
            "versions_without_song": sum(1 for v in vdicts.values() if not v["songs"]),
            "links": len(user_links),
            "implied_links": len(implied),
        },
    }
