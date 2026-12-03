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
   `data/layout/positions.json` if they exist, reads the newest copy in `data/rekordbox/`, applies
   corrections. About 3 seconds; safe to run again.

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

## API

| Call | Gives |
|---|---|
| `GET /api/search?q=me rehuso` | Songs matching, each with every version that contains it grouped by kind, BPM, key, last played. Files the names step missed come back in `other_versions`. Accent and case blind; reads "Reh£so" and "PreguntÃ³" as "Rehúso" and "Preguntó". |
| `GET /api/songs/{id}` | One song: aliases, versions by kind, placement, his links. |
| `GET /api/library` | Every song the map needs (style, artists, year, BPM, version count, last played, placement), his links, and `implied_links`: the line each mashup draws between its songs. |
| `GET /api/health` | Up, and when the last import finished. |

CORS is open to any page on port 8420 (the sketch), GET only.

## What an import owns

Rewritten every import: `version` file fields, `version_song`, `song` fields from the names file,
`rekordbox_track`, `cue`, `playlist`, and `placement` rows from the layout step
(`data/layout/positions.json`, read only here). Never touched: `link`, `recipe`, `correction`, and
any `placement` row whose `source` is `rafa` (a row written without a source counts as his).
`play` only gains rows, each keyed by `source_ref`, so nothing is counted twice. A `correction`
row (version by path, song by id; value is JSON) is applied after everything else and wins.

## Rules this code keeps

- Never opens `~/Library/Pioneer/rekordbox/`: it copies `master.db` out, only when Rekordbox is
  not running, and `read_masterdb` refuses any path under `Library/Pioneer`.
- Never renames, moves, retags or writes a music file. Files are only read.
- Nothing in `data/` is committed.
