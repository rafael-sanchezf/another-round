"""One import: scan files, read the names file, read Rekordbox, apply his corrections.

Safe to run again and again. It rewrites only what it reads (see db.py for who owns what) and
never touches link, recipe or correction rows, or a placement row whose source is "rafa".
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sqlite3
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from . import names as names_mod
from . import positions as positions_mod
from . import scan
from . import staging
from .paths import nfc
from .rekordbox import RbLibrary
from .relink import MoveLog, Resolver
from .text import best_repair, fold_all

REKORDBOX_OWN_SOUNDS = ("/Music/rekordbox/Sampler/", "/Music/PioneerDJ/")
BASE_KINDS = ("original", "extended", "edit", "intro")  # whose BPM speaks for the song


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


@dataclass
class Report:
    files_scanned: int = 0
    files_new: int = 0
    files_gone: int = 0
    tag_errors: list[str] = field(default_factory=list)
    names_file: str | None = None
    names_versions_matched: int = 0
    names_versions_missing_on_disk: list[str] = field(default_factory=list)
    names_problems: list[str] = field(default_factory=list)
    songs: int = 0
    rekordbox_source: str | None = None
    rekordbox_tracks: int = 0
    rekordbox_own_sounds: int = 0
    rekordbox_matched: Counter = field(default_factory=Counter)
    rekordbox_unmatched: list[dict] = field(default_factory=list)
    rekordbox_shared_files: list[dict] = field(default_factory=list)
    cues: int = 0
    playlists: int = 0
    plays_added: int = 0
    corrections_applied: int = 0
    positions: dict = field(default_factory=dict)
    inbox: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        d = self.__dict__.copy()
        d["rekordbox_matched"] = dict(self.rekordbox_matched)
        return d


# --- files ----------------------------------------------------------------------------------


def import_files(conn: sqlite3.Connection, roots: list[Path], report: Report) -> list[str]:
    found = scan.walk(roots)
    report.files_scanned = len(found)
    existing = {r["path"]: r for r in conn.execute("SELECT id, path, size_bytes, mtime FROM version")}
    stamp = now()
    seen = set()
    for path, root in found:
        seen.add(path)
        st = os.stat(path)
        prev = existing.get(path)
        unchanged = prev is not None and prev["size_bytes"] == st.st_size and prev["mtime"] == st.st_mtime
        info = scan.read(path, root, st, with_tags=not unchanged)
        if info.error:
            report.tag_errors.append(f"{path}: {info.error}")
        if prev is None:
            report.files_new += 1
            conn.execute(
                "INSERT INTO version (path, root, file_name, format, size_bytes, mtime, first_seen) "
                "VALUES (?,?,?,?,?,?,?)",
                (path, root, info.file_name, info.format, info.size_bytes, info.mtime, stamp),
            )
        conn.execute(
            "UPDATE version SET root=?, file_name=?, format=?, size_bytes=?, mtime=?, present=1, "
            "last_scanned=? WHERE path=?",
            (root, info.file_name, info.format, info.size_bytes, info.mtime, stamp, path),
        )
        if not unchanged:
            t = info.tags
            conn.execute(
                "UPDATE version SET duration_s=?, tag_title=?, tag_artist=?, tag_album=?, tag_genre=?, "
                "tag_year=?, tag_bpm=?, tag_key=? WHERE path=?",
                (info.duration_s, t.get("title"), t.get("artist"), t.get("album"), t.get("genre"),
                 t.get("year"), t.get("bpm"), t.get("key"), path),
            )
    gone = [p for p in existing if p not in seen]
    report.files_gone = len(gone)
    conn.executemany("UPDATE version SET present=0 WHERE path=?", [(p,) for p in gone])
    return [p for p, _ in found]


# --- names file -----------------------------------------------------------------------------


def import_names(conn: sqlite3.Connection, names_path: Path, report: Report, inbox_dir: Path | None = None,
                 inbox: staging.InboxReport | None = None) -> None:
    nf = names_mod.load(names_path)
    if inbox_dir is not None:
        inbox = inbox if inbox is not None else staging.InboxReport()
        nf = staging.overlay_names(nf, inbox_dir, inbox)
    stamp = now()
    if nf is None:
        # No names file yet: show each file under its own name, repaired, with no songs.
        _name_from_file(conn, set())
        return
    report.names_file = f"{names_path} (generated {nf.generated_at})"
    report.names_problems = nf.problems[:50]

    conn.execute("UPDATE song SET in_names_file=0")
    for sid, s in nf.songs.items():
        conn.execute(
            "INSERT INTO song (id, title, artists, style, style_source, style_confidence, year, year_confidence, "
            "in_names_file, updated_at) VALUES (?,?,?,?,?,?,?,?,1,?) ON CONFLICT(id) DO UPDATE SET title=excluded.title, "
            "artists=excluded.artists, style=excluded.style, style_source=excluded.style_source, "
            "style_confidence=excluded.style_confidence, year=excluded.year, "
            "year_confidence=excluded.year_confidence, in_names_file=1, updated_at=excluded.updated_at",
            (sid, s["title"], json.dumps(s.get("artists") or [], ensure_ascii=False), s.get("style_guess"),
             "names" if s.get("style_guess") else None, s.get("style_confidence"), s.get("year_guess"),
             s.get("year_confidence"), stamp),
        )
        conn.execute("DELETE FROM song_alias WHERE song_id=?", (sid,))
        conn.executemany("INSERT OR IGNORE INTO song_alias (song_id, alias) VALUES (?,?)",
                         [(sid, a) for a in s.get("aliases") or [] if a])
    report.songs = len(nf.songs)

    ids = {r["path"]: r["id"] for r in conn.execute("SELECT id, path FROM version")}
    for path, v in nf.versions.items():
        vid = ids.get(path)
        if vid is None:
            report.names_versions_missing_on_disk.append(path)
            continue
        report.names_versions_matched += 1
        conn.execute(
            "UPDATE version SET name_fixed=?, kind=?, made_by=?, pack=?, confidence=?, review=?, bpm_in_name=? WHERE id=?",
            (v.get("name_fixed"), v.get("kind"), v.get("made_by"), v.get("pack"), v.get("confidence"),
             v.get("review"), v.get("bpm_in_name"), vid),
        )
        conn.execute("DELETE FROM version_song WHERE version_id=?", (vid,))
        for pos, sid in enumerate(v.get("song_ids") or []):
            if sid in nf.songs:
                conn.execute("INSERT OR IGNORE INTO version_song (version_id, song_id, position) VALUES (?,?,?)",
                             (vid, sid, pos))
    # files the names file does not cover still get a readable name
    _name_from_file(conn, {ids[p] for p in nf.versions if p in ids})


def _name_from_file(conn: sqlite3.Connection, skip: set[int]) -> None:
    """Display name from the file name, accents repaired. Recomputed every import."""
    for row in conn.execute("SELECT id, file_name FROM version").fetchall():
        if row["id"] not in skip:
            conn.execute("UPDATE version SET name_fixed=?, kind=NULL, made_by=NULL, pack=NULL, confidence=NULL, "
                         "review=NULL, bpm_in_name=NULL WHERE id=?",
                         (best_repair(os.path.splitext(row["file_name"])[0]), row["id"]))
            conn.execute("DELETE FROM version_song WHERE version_id=?", (row["id"],))


# --- Rekordbox ------------------------------------------------------------------------------


def import_rekordbox(conn: sqlite3.Connection, lib: RbLibrary, move_log: MoveLog,
                     scanned_paths: list[str], report: Report) -> None:
    report.rekordbox_source = lib.source
    report.rekordbox_tracks = len(lib.tracks)
    resolver = Resolver(move_log, scanned_paths)
    ids = {r["path"]: r["id"] for r in conn.execute("SELECT id, path FROM version")}
    stamp = now()

    # Rekordbox is the truth for its own rows: the latest import replaces them (cues cascade).
    conn.execute("DELETE FROM playlist")
    conn.execute("DELETE FROM rekordbox_track")
    conn.execute("UPDATE version SET in_rekordbox=0")

    rb_to_version: dict[str, int] = {}
    by_version: dict[int, list[str]] = defaultdict(list)
    for t in lib.tracks:
        own_sound = any(s in t.path for s in REKORDBOX_OWN_SOUNDS)
        if own_sound:
            report.rekordbox_own_sounds += 1
            m_path, method, cands = (t.path if os.path.exists(t.path) else None), "rekordbox-own", ()
        else:
            m = resolver.resolve(t.path)
            m_path, method, cands = m.path, m.method, m.candidates
            report.rekordbox_matched[method] += 1
        vid = ids.get(m_path) if m_path else None
        if not own_sound and m_path and vid is None:
            method = f"{method}-outside-scan"
        if not own_sound and vid is None:
            report.rekordbox_unmatched.append(
                {"rb_id": t.rb_id, "title": t.title, "rb_path": t.path, "method": method,
                 "candidates": list(cands)})
        if vid is not None:
            rb_to_version[t.rb_id] = vid
            by_version[vid].append(t.rb_id)
        conn.execute(
            "INSERT INTO rekordbox_track (rb_id, title, artist, album, genre, bpm, musical_key, duration_s, rating, "
            "play_count, date_added, comment, rb_path, resolved_path, match_method, version_id, is_library, source, "
            "imported_at, analysis_path) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (t.rb_id, t.title, t.artist, t.album, t.genre, t.bpm, t.musical_key, t.duration_s, t.rating,
             t.play_count, t.date_added, t.comment, t.path, m_path, method, vid, 0 if own_sound else 1,
             lib.source, stamp, t.analysis_path),
        )
        if vid is not None:
            conn.execute("UPDATE version SET in_rekordbox=1 WHERE id=?", (vid,))
    report.rekordbox_shared_files = [
        {"version_id": vid, "rb_ids": rbs} for vid, rbs in by_version.items() if len(rbs) > 1
    ]

    known = {t.rb_id for t in lib.tracks}
    for q in lib.cues:
        if q.rb_id in known:
            conn.execute(
                "INSERT OR REPLACE INTO cue (rb_id, kind, type, num, start_s, end_s, name, color, source_ref) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (q.rb_id, q.kind, q.type, q.num, q.start_s, q.end_s, q.name, q.color, q.ref),
            )
            report.cues += 1
    for p in lib.playlists:
        conn.execute("INSERT OR REPLACE INTO playlist (id, name, parent_id, kind, position) VALUES (?,?,?,?,?)",
                     (p.id, p.name, p.parent_id, p.kind, p.position))
        conn.executemany("INSERT OR REPLACE INTO playlist_track (playlist_id, rb_id, position) VALUES (?,?,?)",
                         [(p.id, rid, i) for i, rid in enumerate(p.track_ids)])
    report.playlists = len(lib.playlists)

    before = conn.total_changes
    for pl in lib.plays:
        conn.execute(
            "INSERT OR IGNORE INTO play (version_id, rb_id, played_at, set_name, source, source_ref) "
            "VALUES (?,?,?,?, 'rekordbox', ?)",
            (rb_to_version.get(pl.rb_id), pl.rb_id, pl.played_at, pl.set_name, pl.ref),
        )
    report.plays_added = conn.total_changes - before
    # a play imported before its file was matched picks up the match now
    conn.execute(
        "UPDATE play SET version_id = (SELECT version_id FROM rekordbox_track r WHERE r.rb_id = play.rb_id) "
        "WHERE rb_id IS NOT NULL AND version_id IS NULL"
    )


# --- derived fields and corrections ---------------------------------------------------------


def derive(conn: sqlite3.Connection) -> None:
    rb = {r["version_id"]: r for r in conn.execute(
        "SELECT version_id, bpm, musical_key FROM rekordbox_track WHERE version_id IS NOT NULL")}
    for v in conn.execute("SELECT id, tag_bpm, tag_key, bpm_in_name FROM version").fetchall():
        r = rb.get(v["id"])
        bpm, bpm_src = None, None
        for value, src in ((r["bpm"] if r else None, "rekordbox"), (v["tag_bpm"], "tag"), (v["bpm_in_name"], "name")):
            if value:
                bpm, bpm_src = round(float(value), 2), src
                break
        key, key_src = None, None
        for value, src in ((r["musical_key"] if r else None, "rekordbox"), (v["tag_key"], "tag")):
            if value:
                key, key_src = value, src
                break
        conn.execute("UPDATE version SET bpm=?, bpm_source=?, musical_key=?, key_source=? WHERE id=?",
                     (bpm, bpm_src, key, key_src, v["id"]))


# review: the names step's note on a file; he clears it on the fix screen once it looks right
VERSION_FIELDS = {"name_fixed", "kind", "made_by", "pack", "bpm", "musical_key", "review"}
SONG_FIELDS = {"title", "artists", "style", "year"}


def _set_version_songs(conn: sqlite3.Connection, vid: int, song_ids: list[str]) -> None:
    conn.execute("DELETE FROM version_song WHERE version_id=?", (vid,))
    pos = 0
    for sid in song_ids:
        if conn.execute("SELECT 1 FROM song WHERE id=?", (sid,)).fetchone():
            conn.execute("INSERT OR IGNORE INTO version_song VALUES (?,?,?)", (vid, sid, pos))
            pos += 1


def _version_songs(conn: sqlite3.Connection, vid: int) -> list[str]:
    return [r[0] for r in conn.execute(
        "SELECT song_id FROM version_song WHERE version_id=? ORDER BY position", (vid,))]


def resolve_merges(merged: dict[str, str]) -> dict[str, str]:
    """Song id to the song it ends up in, following chains (a into b, b into c); cycles dropped."""
    out = {}
    for a in merged:
        seen, cur = {a}, merged[a]
        while cur in merged and cur not in seen:
            seen.add(cur)
            cur = merged[cur]
        if cur not in seen:
            out[a] = cur
    return out


def apply_corrections(conn: sqlite3.Connection) -> int:
    """Apply every correction in id order on top of what the files say. Returns rows applied."""
    rows = conn.execute("SELECT target, target_key, field, value FROM correction ORDER BY id").fetchall()
    n = 0

    # songs a split made: re-made from their corrections; ones whose split was undone go
    created: dict[str, dict] = {}
    for c in rows:
        if c["target"] == "song" and c["field"] == "create":
            created[c["target_key"]] = json.loads(c["value"])
    for (sid,) in conn.execute("SELECT id FROM song WHERE origin='correction'").fetchall():
        if sid not in created:
            conn.execute("DELETE FROM song WHERE id=?", (sid,))
    for sid, v in created.items():
        conn.execute(
            "INSERT INTO song (id, title, artists, style, style_source, year, in_names_file, origin, updated_at) "
            "VALUES (?,?,?,?,?,?,0,'correction',?) ON CONFLICT(id) DO UPDATE SET title=excluded.title, "
            "artists=excluded.artists, style=excluded.style, style_source=excluded.style_source, "
            "year=excluded.year WHERE song.origin='correction'",
            (sid, v["title"], json.dumps(v.get("artists") or [], ensure_ascii=False), v.get("style"),
             "correction" if v.get("style") else None, v.get("year"), now()),
        )
        n += 1

    vid_by_path: dict[str, int | None] = {}

    def vid_of(path: str) -> int | None:
        if path not in vid_by_path:
            r = conn.execute("SELECT id FROM version WHERE path=?", (nfc(path),)).fetchone()
            vid_by_path[path] = r["id"] if r else None
        return vid_by_path[path]

    merged: dict[str, str] = {}
    for c in rows:
        value = json.loads(c["value"])
        field_ = c["field"]
        if c["target"] == "version":
            vid = vid_of(c["target_key"])
            if vid is None:
                continue
            if field_ in VERSION_FIELDS:
                conn.execute(f"UPDATE version SET {field_}=? WHERE id=?", (value, vid))
                if field_ == "bpm":
                    conn.execute("UPDATE version SET bpm_source='correction' WHERE id=?", (vid,))
                if field_ == "musical_key":
                    conn.execute("UPDATE version SET key_source='correction' WHERE id=?", (vid,))
                n += 1
            elif field_ == "song_ids":
                _set_version_songs(conn, vid, value or [])
                n += 1
            elif field_ == "replace_song":
                ids = _version_songs(conn, vid)
                if value["from"] in ids:
                    ids = [value["to"] if s == value["from"] else s for s in ids]
                    _set_version_songs(conn, vid, list(dict.fromkeys(ids)))
                n += 1
        elif c["target"] == "song":
            sid = c["target_key"]
            if field_ == "merged_into":
                merged[sid] = value
                continue
            if field_ == "create" or not conn.execute("SELECT 1 FROM song WHERE id=?", (sid,)).fetchone():
                continue
            if field_ in SONG_FIELDS:
                v = json.dumps(value, ensure_ascii=False) if field_ == "artists" else value
                conn.execute(f"UPDATE song SET {field_}=? WHERE id=?", (v, sid))
                if field_ == "style":
                    conn.execute("UPDATE song SET style_source='correction' WHERE id=?", (sid,))
                n += 1
            elif field_ == "aliases":
                conn.execute("DELETE FROM song_alias WHERE song_id=?", (sid,))
                conn.executemany("INSERT OR IGNORE INTO song_alias VALUES (?,?)", [(sid, a) for a in value or []])
                n += 1

    # merges last, so a fix made to a song before it was merged follows it into the other one
    conn.execute("UPDATE song SET merged_into=NULL WHERE merged_into IS NOT NULL")
    exists = {r[0] for r in conn.execute("SELECT id FROM song")}
    for a, b in resolve_merges(merged).items():
        if a not in exists or b not in exists:
            continue
        conn.execute("UPDATE song SET merged_into=? WHERE id=?", (b, a))
        for r in conn.execute("SELECT version_id FROM version_song WHERE song_id=?", (a,)).fetchall():
            ids = [b if s == a else s for s in _version_songs(conn, r[0])]
            _set_version_songs(conn, r[0], list(dict.fromkeys(ids)))
        n += 1
    return n


def build_search_text(conn: sqlite3.Connection) -> None:
    aliases = defaultdict(list)
    for r in conn.execute("SELECT song_id, alias FROM song_alias"):
        aliases[r["song_id"]].append(r["alias"])
    # a merged song's names keep finding the song it went into
    for r in conn.execute("SELECT id, title, merged_into FROM song WHERE merged_into IS NOT NULL"):
        aliases[r["merged_into"]] += [r["title"], *aliases[r["id"]]]
    for s in conn.execute("SELECT id, title, artists FROM song").fetchall():
        parts = [s["title"], *json.loads(s["artists"] or "[]"), *aliases[s["id"]]]
        conn.execute("UPDATE song SET search_text=? WHERE id=?",
                     (" || ".join(fold_all(p) for p in parts if p), s["id"]))
    for v in conn.execute("SELECT id, file_name, name_fixed, made_by, tag_title, tag_artist FROM version").fetchall():
        parts = [os.path.splitext(v["file_name"])[0], v["name_fixed"], v["made_by"], v["tag_title"], v["tag_artist"]]
        conn.execute("UPDATE version SET search_text=? WHERE id=?",
                     (" || ".join(fold_all(p) for p in parts if p), v["id"]))


def rebuild(conn: sqlite3.Connection, names_path: Path, inbox_dir: Path | None = None) -> Report:
    """Re-read the names file and re-apply every correction, without scanning files or Rekordbox.

    Run after a correction is added or undone, so the fix shows at once."""
    report = Report()
    with conn:
        import_names(conn, names_path, report, inbox_dir)
        derive(conn)
        report.corrections_applied = apply_corrections(conn)
        build_search_text(conn)
    return report


# --- the whole run --------------------------------------------------------------------------


def run(conn: sqlite3.Connection, *, roots: list[Path], names_path: Path, move_log_path: Path,
        rekordbox: RbLibrary | None, positions_path: Path | None = None, inbox_dir: Path | None = None) -> Report:
    """inbox_dir: fold in the inbox's new songs (staging.py). A plain `djmap import` passes data/inbox."""
    report = Report()
    started = now()
    inbox = staging.InboxReport()
    with conn:
        scanned = import_files(conn, roots, report)
        import_names(conn, names_path, report, inbox_dir, inbox)
        if rekordbox is not None:
            import_rekordbox(conn, rekordbox, MoveLog.load(move_log_path), scanned, report)
        derive(conn)
        report.corrections_applied = apply_corrections(conn)
        if positions_path is not None:
            raw = positions_mod.read(positions_path)
            if inbox_dir is not None:
                raw = staging.overlay_positions(raw, inbox_dir, inbox)
            report.positions = positions_mod.load(conn, positions_path, raw).__dict__
        report.inbox = inbox.__dict__
        build_search_text(conn)
        conn.execute("INSERT INTO import_run (started_at, finished_at, what, summary) VALUES (?,?,?,?)",
                     (started, now(), "full", json.dumps(report.as_dict(), ensure_ascii=False, default=str)))
    return report
