"""The library database: one SQLite file at data/library.db.

Ownership of rows, which every importer respects:

- Read from files and Rekordbox, rewritten by every import: version (file fields), version_song,
  rekordbox_track, cue, playlist, playlist_track, song (fields from the names file).
- His, never written by an import: link, recipe, link_feedback, dj_set, set_step, correction, and
  placement rows with source 'rafa'.
  Placement rows from the layout step (data/layout/positions.json) are refreshed by each import.
- Appended, never rewritten: play (each row keyed by source_ref, so a re-import adds nothing twice).
- Stable ids for what comes later (prepared sets): a version row is never deleted (a file that goes
  away gets present = 0), a link keeps its id until he deletes it, a song id is a slug.

A correction row wins over anything read from a file: it is applied after every import.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS song (
    id               TEXT PRIMARY KEY,          -- slug, e.g. me-rehuso--danny-ocean
    title            TEXT NOT NULL,
    artists          TEXT NOT NULL DEFAULT '[]', -- JSON list
    style            TEXT,                      -- the names file's guess, or his correction
    style_source     TEXT,                      -- names, or correction (his: beats the map's genre)
    style_confidence TEXT,
    year             INTEGER,
    year_confidence  TEXT,
    search_text      TEXT NOT NULL DEFAULT '',  -- folded title, artists, aliases
    in_names_file    INTEGER NOT NULL DEFAULT 1,
    origin           TEXT NOT NULL DEFAULT 'names',  -- names, or correction (made by a split)
    merged_into      TEXT,                           -- set by a merge correction; the song is hidden
    updated_at       TEXT
);

CREATE TABLE IF NOT EXISTS song_alias (
    song_id TEXT NOT NULL REFERENCES song(id) ON DELETE CASCADE,
    alias   TEXT NOT NULL,
    PRIMARY KEY (song_id, alias)
);

CREATE TABLE IF NOT EXISTS version (
    id            INTEGER PRIMARY KEY,
    path          TEXT NOT NULL UNIQUE,         -- absolute, NFC, as on disk
    root          TEXT,                         -- which music folder it was found under
    file_name     TEXT NOT NULL,
    name_fixed    TEXT,                         -- display name, accents repaired, no extension
    kind          TEXT,                         -- original remix edit extended mashup transition intro mix other
    made_by       TEXT,
    pack          TEXT,
    confidence    TEXT,
    review        TEXT,
    bpm           REAL,
    bpm_source    TEXT,                         -- correction rekordbox tag name
    musical_key   TEXT,
    key_source    TEXT,
    duration_s    REAL,
    format        TEXT,
    size_bytes    INTEGER,
    mtime         REAL,
    tag_title     TEXT,
    tag_artist    TEXT,
    tag_album     TEXT,
    tag_genre     TEXT,
    tag_year      TEXT,
    tag_bpm       REAL,
    tag_key       TEXT,
    bpm_in_name   REAL,
    in_rekordbox  INTEGER NOT NULL DEFAULT 0,
    present       INTEGER NOT NULL DEFAULT 1,   -- 0 when a scan no longer finds the file
    search_text   TEXT NOT NULL DEFAULT '',
    first_seen    TEXT,
    last_scanned  TEXT
);

CREATE TABLE IF NOT EXISTS version_song (
    version_id INTEGER NOT NULL REFERENCES version(id) ON DELETE CASCADE,
    song_id    TEXT NOT NULL REFERENCES song(id) ON DELETE CASCADE,
    position   INTEGER NOT NULL DEFAULT 0,      -- order inside a mashup or mix
    PRIMARY KEY (version_id, song_id)
);

-- His: song to song, "goes well into". Never written by an import.
CREATE TABLE IF NOT EXISTS link (
    id           INTEGER PRIMARY KEY,
    from_song_id TEXT NOT NULL,
    to_song_id   TEXT NOT NULL,
    note         TEXT,
    created_at   TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (from_song_id, to_song_id)
);

-- His: how he mixes one link, one recipe per link. Never written by an import.
CREATE TABLE IF NOT EXISTS recipe (
    id          INTEGER PRIMARY KEY,
    link_id     INTEGER NOT NULL REFERENCES link(id) ON DELETE CASCADE,
    out_marker  TEXT,                           -- JSON {label, time_s, cue}: where he leaves the first song
    in_marker   TEXT,                           -- JSON {label, time_s, cue}: where he brings the next one in
    steps       TEXT NOT NULL DEFAULT '[]',     -- JSON list of strings, in order, in controller words
    note        TEXT,
    source_url  TEXT,                           -- the clip it came from
    status      TEXT NOT NULL DEFAULT 'accepted', -- draft or accepted; only accepted go to Rekordbox
    out_version_id INTEGER REFERENCES version(id) ON DELETE SET NULL,  -- the file the out marker is on
    in_version_id  INTEGER REFERENCES version(id) ON DELETE SET NULL,  -- the file the in marker is on
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT
);

-- His: after he tries a link, did it work. Never written by an import.
CREATE TABLE IF NOT EXISTS link_feedback (
    id          INTEGER PRIMARY KEY,
    link_id     INTEGER NOT NULL REFERENCES link(id) ON DELETE CASCADE,
    worked      INTEGER NOT NULL,               -- 1 worked, 0 rough
    played_at   TEXT NOT NULL,                  -- ISO time, local, no zone
    source_ref  TEXT UNIQUE,                    -- feedback:<client id>, so a resend counts once
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- His: prepared sets. ("set" is an SQL keyword, hence dj_set.) Never written by an import.
CREATE TABLE IF NOT EXISTS dj_set (
    id         INTEGER PRIMARY KEY,
    name       TEXT NOT NULL,
    purpose    TEXT,                            -- e.g. warm-up, peak, birthday at Juan's
    note       TEXT,
    origin     TEXT NOT NULL DEFAULT 'his',     -- his, or play-log (saved from a night's plays)
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- One step of a set: a file (or a song with no file chosen yet), the link into it, a note.
-- Positions are kept 0..n-1 by the code; there is no unique rule, so reordering is one update.
CREATE TABLE IF NOT EXISTS set_step (
    id         INTEGER PRIMARY KEY,
    set_id     INTEGER NOT NULL REFERENCES dj_set(id) ON DELETE CASCADE,
    position   INTEGER NOT NULL,
    version_id INTEGER REFERENCES version(id) ON DELETE SET NULL,
    song_id    TEXT,
    link_id    INTEGER REFERENCES link(id) ON DELETE SET NULL,
    note       TEXT
);

-- What the map layout says about each song, from the same file as the layout's placements
-- (data/layout/positions-v2.json): its genre bubble, the second genre it leans toward, how English
-- it is (0 to 1) and its era. Replaced on every load, whatever he did to the placement row.
CREATE TABLE IF NOT EXISTS song_map (
    song_id      TEXT PRIMARY KEY,
    genre        TEXT,
    second_genre TEXT,        -- "between" in the file; BETWEEN is an SQL keyword
    english      REAL,
    era          REAL,        -- a year, sometimes a half year when it was blended
    era_from     TEXT,
    model        TEXT
);

-- The layout file's map-wide parts (model, genres, wheel, eras, bubbles) as one JSON row, kept
-- from the same load as song_map so the two always agree.
CREATE TABLE IF NOT EXISTS layout_meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- Where a song sits on the map. Rows with source 'rafa' are his and are never written by an
-- import; rows from the layout step (data/layout/positions.json) may be replaced by the next one.
CREATE TABLE IF NOT EXISTS placement (
    song_id    TEXT PRIMARY KEY,
    x          REAL NOT NULL,
    y          REAL NOT NULL,
    grp        TEXT,
    pinned     INTEGER NOT NULL DEFAULT 0,
    source     TEXT NOT NULL DEFAULT 'rafa',
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS play (
    id           INTEGER PRIMARY KEY,
    version_id   INTEGER REFERENCES version(id) ON DELETE SET NULL,
    song_id      TEXT,                          -- when he logged the song, not a file
    from_song_id TEXT,                          -- the song he came from, when he said
    rb_id        TEXT,                          -- Rekordbox track id, when it came from there
    played_at    TEXT NOT NULL,                 -- ISO time, local, no zone
    set_name     TEXT,
    source       TEXT NOT NULL,                 -- rekordbox, tap
    source_ref   TEXT UNIQUE                    -- e.g. rekordbox:history-song:123, tap:<client id>
);

-- His: one fix on the fix screen (merge, split, set kind, set songs). Deleting it undoes the fix.
CREATE TABLE IF NOT EXISTS correction_batch (
    id         INTEGER PRIMARY KEY,
    kind       TEXT NOT NULL,                   -- merge split set_version set_songs set_song
    request    TEXT NOT NULL DEFAULT '{}',      -- JSON, what was asked, as sent
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- His: what he fixed about how a file was read. Applied in id order after every import, so the
-- latest fix wins and undoing it lets the one before show through.
--   target 'version', key = path:  field in name_fixed kind made_by pack bpm musical_key
--                                  song_ids (whole list) replace_song ({from, to})
--   target 'song',    key = id:    field in title artists style year aliases
--                                  merged_into (song id) create ({title, artists, style, year})
-- value is JSON.
CREATE TABLE IF NOT EXISTS correction (
    id         INTEGER PRIMARY KEY,
    batch_id   INTEGER REFERENCES correction_batch(id) ON DELETE CASCADE,
    target     TEXT NOT NULL CHECK (target IN ('version', 'song')),
    target_key TEXT NOT NULL,
    field      TEXT NOT NULL,
    value      TEXT NOT NULL,
    note       TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- What Rekordbox says, kept apart from the files so a re-import never loses a match.
CREATE TABLE IF NOT EXISTS rekordbox_track (
    rb_id         TEXT PRIMARY KEY,
    title         TEXT,
    artist        TEXT,
    album         TEXT,
    genre         TEXT,
    bpm           REAL,
    musical_key   TEXT,
    duration_s    REAL,
    rating        INTEGER,
    play_count    INTEGER,
    date_added    TEXT,
    comment       TEXT,
    rb_path       TEXT NOT NULL,                -- where Rekordbox thinks the file is
    resolved_path TEXT,                         -- where it is now, or null
    match_method  TEXT,                         -- exists move-log file-name ambiguous none
    analysis_path TEXT,                         -- Rekordbox's ANLZ file for it, as master.db stores it
    version_id    INTEGER REFERENCES version(id) ON DELETE SET NULL,
    is_library    INTEGER NOT NULL DEFAULT 1,   -- 0 for Rekordbox's own sampler and demo sounds
    source        TEXT NOT NULL,                -- masterdb, xml
    imported_at   TEXT
);

CREATE TABLE IF NOT EXISTS cue (
    id         INTEGER PRIMARY KEY,
    rb_id      TEXT NOT NULL REFERENCES rekordbox_track(rb_id) ON DELETE CASCADE,
    kind       TEXT NOT NULL,                   -- memory, hot
    type       TEXT NOT NULL DEFAULT 'cue',     -- cue loop fade-in fade-out load
    num        INTEGER,                         -- hot cue pad: 0 = A ... 7 = H; null for memory
    start_s    REAL NOT NULL,
    end_s      REAL,
    name       TEXT,
    color      TEXT,
    source_ref TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS playlist (
    id        TEXT PRIMARY KEY,                 -- rekordbox:<id> or xml:<path>
    name      TEXT NOT NULL,
    parent_id TEXT,
    kind      TEXT NOT NULL,                    -- folder playlist smart
    position  INTEGER
);

CREATE TABLE IF NOT EXISTS playlist_track (
    playlist_id TEXT NOT NULL REFERENCES playlist(id) ON DELETE CASCADE,
    rb_id       TEXT NOT NULL,
    position    INTEGER NOT NULL,
    PRIMARY KEY (playlist_id, position)
);

CREATE TABLE IF NOT EXISTS import_run (
    id          INTEGER PRIMARY KEY,
    started_at  TEXT NOT NULL,
    finished_at TEXT,
    what        TEXT NOT NULL,
    summary     TEXT                            -- JSON
);

CREATE INDEX IF NOT EXISTS version_song_song ON version_song(song_id);
CREATE INDEX IF NOT EXISTS correction_target ON correction(target, target_key);
CREATE UNIQUE INDEX IF NOT EXISTS recipe_one_per_link ON recipe(link_id);
CREATE INDEX IF NOT EXISTS link_feedback_link ON link_feedback(link_id);
CREATE INDEX IF NOT EXISTS set_step_set ON set_step(set_id, position);
CREATE INDEX IF NOT EXISTS play_version ON play(version_id);
CREATE INDEX IF NOT EXISTS rekordbox_track_version ON rekordbox_track(version_id);
"""


def connect(path: str | Path) -> sqlite3.Connection:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    conn.executescript(SCHEMA)
    _migrate(conn)
    return conn


def _migrate(conn: sqlite3.Connection) -> None:
    """Bring a database made by an earlier version of this code up to the schema above."""
    added = {
        "placement": [("pinned", "INTEGER NOT NULL DEFAULT 0"), ("source", "TEXT NOT NULL DEFAULT 'rafa'")],
        "song": [("origin", "TEXT NOT NULL DEFAULT 'names'"), ("merged_into", "TEXT"), ("style_source", "TEXT")],
        "play": [("song_id", "TEXT"), ("from_song_id", "TEXT")],
        "rekordbox_track": [("analysis_path", "TEXT")],
        "recipe": [("updated_at", "TEXT"), ("status", "TEXT NOT NULL DEFAULT 'accepted'"),
                   ("out_version_id", "INTEGER REFERENCES version(id) ON DELETE SET NULL"),
                   ("in_version_id", "INTEGER REFERENCES version(id) ON DELETE SET NULL")],
    }
    with conn:
        for table, cols in added.items():
            have = {r["name"] for r in conn.execute(f"PRAGMA table_info({table})")}
            for name, ddl in cols:
                if name not in have:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")
        have = {r["name"] for r in conn.execute("PRAGMA table_info(correction)")}
        if "batch_id" not in have:
            # the first correction table had one row per (target, key, field); fixes now stack
            conn.execute("ALTER TABLE correction RENAME TO correction_v1")
            conn.executescript(SCHEMA)
            conn.execute(
                "INSERT INTO correction (id, target, target_key, field, value, note, created_at) "
                "SELECT id, target, target_key, field, value, note, created_at FROM correction_v1")
            conn.execute("DROP TABLE correction_v1")
            conn.execute("CREATE INDEX IF NOT EXISTS correction_target ON correction(target, target_key)")
