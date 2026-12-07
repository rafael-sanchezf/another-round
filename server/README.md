# Library server

The Mac side of the DJ map: reads Rekordbox and the music folders into `data/library.db`, and
answers the iPad on port 8421. Python 3.13 through uv (pyrekordbox 0.5 supports 3.12 to 3.14, not the Mac's 3.15).

## Run it

From `server/`:

1. Quit Rekordbox, then copy its database (refuses while Rekordbox runs):

   ```bash
   uv run djmap copy-rekordbox
   ```

2. Import: scans `~/Music/DJ` and the Music app folder, reads `data/names/versions.json` and
   the map layout if they exist, reads the newest copy in `data/rekordbox/`, applies corrections.
   About 3 seconds; safe to run again.

   The map layout is v2 since 2026-12-03 (his pick): `data/layout/positions-v2.json` and
   `neighbours-v2.json`. Going back to the first map is one setting: `DJMAP_MAP=v1` (or the
   default in `djmap/paths.py`), then import and restart the server.

   A plain import also folds in the inbox's new songs (`data/inbox/versions.json` and
   `placed.json`, read only), so songs the names and layout steps have not caught up with stay on
   the map. The names file wins for a file it lists; the layout's spot wins for a song it placed.
   When `--names` or `--positions` is passed (the inbox's own run hands over its merged copies)
   the inbox is not layered again; `--inbox DIR` and `--no-inbox` override.

   ```bash
   uv run djmap import
   ```

   Once his XML export exists, use it instead of the database copy:

   ```bash
   uv run djmap import --rekordbox-xml ../data/rekordbox/rekordbox.xml
   ```

3. Serve on the wifi:

   ```bash
   uv run djmap serve
   ```

   Then `http://<the Mac's wifi address>:8421/api/library` from the iPad.

Tests: `uv run pytest`. Rekordbox tracks with no file found: `uv run djmap report`.

Trying fixes without touching his library: copy the database, then run the `library-test` entry in
`.claude/launch.json` (port 8422) and open the sketch with `?api=http://<host>:8422/api`.

```bash
python3 -c "import sqlite3; s=sqlite3.connect('../data/library.db'); d=sqlite3.connect('../data/library-test.db'); s.backup(d)"
```

## Back into Rekordbox

```bash
uv run djmap export-rekordbox
```

Writes `data/rekordbox/export/another-round-<date>.xml`. Nothing is loaded into Rekordbox: Rafa loads
it himself, in Preferences > Advanced > Database > rekordbox xml (menu path from the 2020 format
doc and community guides, unchecked on 7.2.14).

- Every prepared set becomes a playlist in an "Another Round" folder, in step order. A step that
  is a song with more than one file is left out until he picks the file.
- Every accepted recipe's markers become hot cues on the file each marker is on: the recipe's
  `out_version_id` / `in_version_id`, else the file a set puts there, else the song's only file.
  A marker with no time (a label only) makes no cue.
- **Pad plan:** A = the track's first in point (green), B = its first out point (red), any more
  take the next free pad C to H. A pad Rekordbox already uses on that track is never taken; with
  all eight in use the marker becomes a memory cue. Each track also carries Rekordbox's own cues,
  unchanged, and its own title, artist, genre and key, so a load rewrites them as they were.
- **Before loading:** while the database copy still shows tracks at their old place (today: 245
  at `~/Desktop/Remixes Spotify`), the command warns. Relink in Rekordbox first, then
  `djmap copy-rekordbox` and `djmap import`; loading before that can add those tracks twice.
  Back up the Rekordbox library before the first load: whether a load overwrites a track's beat
  grid is not checked.
- `Location` is the file's real path, composed (NFC), which is how Rekordbox stores its own paths
  (checked on the copy).

## API

No login: anyone on the same wifi can read and write. Fine for his home network, not for a venue's;
put a token in front before the server runs anywhere public. CORS is open to any page on port 8420
(the sketch) for GET, POST, PUT and DELETE.

**Read**

| Call | Gives |
|---|---|
| `GET /api/search?q=me rehuso` | Songs matching, each with every version that contains it grouped by kind, BPM, key, last played. Files the names step missed come back in `other_versions`. Accent and case blind; reads "Reh£so" and "PreguntÃ³" as "Rehúso" and "Preguntó". |
| `GET /api/songs/{id}` | One song: the same song fields as the library (`style`, `english`, `between`, `era`; search results carry them too), aliases, versions by kind, placement, his links, `merged_into` and `merged_from`. Every version, here and in search, carries `rekordbox_id` (Rekordbox's track id, or null), `rekordbox_ids` (two when Rekordbox also holds a trashed duplicate of the file) and `rekordbox_analysis_path` (its ANLZ file, from the database copy). |
| `GET /api/library` | `map`: the layout's map-wide parts, `model`, `genres` (as in the file: id, name, hue, `english_only`, in wheel order), `english_cutoff` (0.5: a song at or above it counts as English, hidden by default), `wheel`, `eras`, `bubbles`, passed through as-is; null before any layout is loaded. Then every song the map needs (style, `english` 0 to 1, `between` (the second genre it leans toward, or null), `era` (a year, a half year when blended, or null), artists, year, BPM, version count, `plays`, `last_played`, `added_at`, placement, and `versions`: id, name, kind, made_by, BPM, `added_at`); his `links`, each with `has_recipe`, `uses`, `worked_rate`, `last_used`; and `implied_links`: the line each mashup draws between its songs (read only), with each mashup's `versions` (name, kind, made_by) and `made_by`. |
| `GET /api/songs/{id}/neighbours?limit=10` | The song's nearest songs from `data/layout/neighbours-v2.json` (the map-layout step's file, re-read when it changes; files listed among them are skipped), closest first: title, style, distance 0 to 1, his link to it if any, x and y. A song only the inbox has placed is looked up in `data/inbox/stage/neighbours.json`. |
| `GET /api/drafts?from=&to=` | The recipe draft for that pair from `data/recipes/drafts.json` (the recipe-drafts step's file, re-read when it changes), with `link_id` and `superseded`: true once his link has an accepted recipe, which always wins. |
| `GET /api/songs/{id}/drafts?limit=20&min_confidence=0` | Every draft out of the song, best confidence first, superseded ones last. A draft becomes his only through `POST /api/links/{id}/recipe` with `status` `accepted` (create the link first if there is none). |
| `GET /api/plays?limit=` | Plays, newest first. |
| `GET /api/corrections` | His fixes, newest first, each with the rows it wrote. |
| `GET /api/review` | The fix screen's "needs a look" list: every file the names step left a `review` note on, or that holds no song, as in search, each with a `reason` (`tracklist`, `which`, `artist`, `check`), plus `reasons` (id, label, count) and `total`. A file leaves the list when he clears its note. |
| `GET /api/health` | Up, and when the last import finished. |

**Write** (JSON bodies)

| Call | Does |
|---|---|
| `PUT /api/placements/{song_id}` `{x, y, group?}` | Puts a song on the map, saved as his (`source` `rafa`, pinned). x and y are 0 to 1, the map-layout space (y grows downward). No import or layout run moves it. |
| `DELETE /api/placements/{song_id}` | Takes it off the map. |
| `POST /api/links` `{from_song_id, to_song_id, note?}` | Draws a line: **one-way**, "from goes well into to". The reverse is its own line. The same pair twice returns the first (200, not 201). |
| `DELETE /api/links/{id}` | Deletes his line and its recipes. |
| `POST /api/plays` `{version_id or song_id, played_at, from_song_id?, set_name?, client_ref?}` | Logs a play. `played_at` is ISO; with a zone it is stored as the Mac's local time. Send the browser's own id as `client_ref` and a resend is stored once. |
| `DELETE /api/plays/{id}` | Takes back a mistaken tap (not a play read from Rekordbox). |
| `POST /api/corrections` `{type, ...}` | One fix, applied at once and on every import after. Types below. |
| `DELETE /api/corrections/{id}` | Undoes that fix; any earlier fix on the same thing shows through again. |

**Recipes and how a link went** (his; no import touches them)

| Call | Does |
|---|---|
| `GET /api/links/{id}/recipe` | The link's recipe, or 404 if it has none yet. One recipe per link. |
| `POST /api/links/{id}/recipe` `{out_marker, in_marker, steps, note, source_url, status?, out_version_id?, in_version_id?}` | Writes it (409 if one exists). A marker is a label (`"hot cue C"`) or `{label, time_s, cue}`. `steps` is a list of strings in controller words; their order is their number. `status` is `accepted` (default) or `draft`; only accepted recipes go to Rekordbox. `out_version_id` / `in_version_id` name the file each marker is on and must hold the link's song. |
| `PUT /api/links/{id}/recipe` | Changes the fields sent; creates the recipe if there is none. |
| `DELETE /api/links/{id}/recipe` | Deletes it. Deleting the link deletes its recipe and feedback too. |
| `POST /api/links/{id}/feedback` `{worked, played_at, client_ref?}` | Worked or rough, after he tries it. Feeds `uses` and `worked_rate`. |
| `GET /api/links/{id}/feedback` | Every try, newest first, with the totals. |

**Prepared sets** (his; no import touches them)

| Call | Does |
|---|---|
| `GET /api/sets` | Every set: name, purpose, note, number of steps, newest first. |
| `POST /api/sets` `{name, purpose?, note?, steps?}` | A new set. A step is `{version_id or song_id, link_id?, note?}`: a file, or a song with no file chosen yet, and the link into it from the step before. |
| `GET /api/sets/{id}` | The set with its steps in order, each with its file, songs, BPM, key and link. |
| `PUT /api/sets/{id}` `{name?, purpose?, note?}` | Renames or re-describes it. |
| `DELETE /api/sets/{id}` | Deletes it and its steps. |
| `PUT /api/sets/{id}/steps` `[step, ...]` | Replaces the whole order: what an editor sends after a drag. |
| `POST /api/sets/{id}/steps` `{..., position?}` | Adds a step, at `position` (0 is first) or at the end. |
| `PUT /api/sets/{id}/steps/{step_id}` `{..., position?}` | Changes or moves one step. |
| `DELETE /api/sets/{id}/steps/{step_id}` | Removes one step. |
| `POST /api/sets/from-plays` `{name?, since?, until?, purpose?, note?}` | Saves the plays in that window (default the last 12 hours) as a set, in order, with the link into each step where he has drawn one. |

Correction types:

- `merge` `{song_id, into_song_id}`: the first song's files, links, plays and names go to the second;
  the first is hidden. Chains follow through (a into b, b into c).
- `split` `{song_id, version_ids, new_song: {title, artists?, style?, year?}}`: those files hold a new
  song instead. Undo deletes the new song.
- `set_version` `{version_id, kind?, name_fixed?, made_by?, pack?, bpm?, musical_key?, review?}`, for
  example `{"type": "set_version", "version_id": 12, "kind": "remix"}`. `"review": null` is the fix
  screen's "it looks right now": the names step's note is cleared and stays cleared on re-import.
- `set_songs` `{version_id, song_ids}`: the songs inside a file, in order. For a mix this is its
  tracklist, and its neighbours become implied links.
- `set_song` `{song_id, title?, artists?, style?, year?, aliases?}`.

A merge is shown at read time, so undoing it leaves his own links and placements as they were.

## What an import owns

Rewritten every import: `version` file fields, `version_song`, `song` fields from the names file,
`rekordbox_track`, `cue`, `playlist`, and from the layout step (`data/layout/positions-v2.json`,
read only here) its `placement` rows, `song_map` (genre, between, English, era for every song,
his dragged ones too) and `layout_meta` (the map-wide parts). Never touched: `link`, `recipe`,
`link_feedback`, `dj_set`, `set_step`, `correction_batch`, `correction`, and any `placement` row whose `source` is `rafa` (a row written
without a source counts as his). `play` only gains rows, each keyed by `source_ref`, so nothing is
counted twice. Corrections (a version by its path, a song by its id) are applied after everything
else, in the order he made them, so they win and the latest one wins.

Sets point at versions by id, and version ids never change: a version row is never deleted, and a
file that goes away is marked `present = 0`. A step whose link he deletes keeps its place, without
the link. The set table is `dj_set` because `set` is an SQL keyword.

A song's `style` is chosen in one place, `style_of` in `djmap/queries.py`: his correction
(`set_song` with `style`, or a split's new song) first, then the layout's genre id (reggaeton,
trap, merengueton, merengue, bachata, salsa, edm, gringada, pop), then the names file's guess for a
song the layout has not scored yet. A drag moves the dot and never changes the genre.

## Rules this code keeps

- Never opens `~/Library/Pioneer/rekordbox/`: it copies `master.db` out, only when Rekordbox is
  not running, and `read_masterdb` refuses any path under `Library/Pioneer`.
- Never renames, moves, retags or writes a music file. Files are only read.
- Nothing in `data/` is committed.
