# Inbox: a new song puts itself on the map

Drop a music file anywhere under `~/Music/DJ/` and within about a minute it is read, scored, placed
next to its nearest songs and imported, with no step from Rafa. ROADMAP.md, risk "Upkeep".

## The one command to leave running

From the repo root:

```bash
uv run --script server/inbox/inbox.py watch
```

It checks every 30 seconds, prints one line per file it adds, and keeps going after an error.
Once only: `claude auth login` in a terminal, so `claude -p` can score on his subscription.

| Command | Does |
|---|---|
| `inbox.py scan` | Lists new files and changes nothing (a dry run). |
| `inbox.py once` | One cycle of `watch`, then stops. |
| `inbox.py status` | Songs the inbox holds that the names and layout files do not yet. |
| `test_inbox.py` | The tests: `uv run --script server/inbox/test_inbox.py`. |

Options: `--map v1|v2`, `--root DIR` (repeatable, default `~/Music/DJ`), `--model sonnet` (or
`haiku`, `opus`), `--every 30`, `--data DIR`, `--db FILE`, `--claude PATH`.

**Which map.** One setting, `MAP` at the top of `inbox.py`: `"v2"`, Rafa's pick of 2026-12-03;
`--map` overrides it for one run. The inbox imports with that map's positions file, so it must match
the map the importer loads on a plain `djmap import` (`MAP_LAYOUT` in `server/djmap/paths.py`, also
v2). Going back to v1 means changing both, or `DJMAP_MAP=v1` for the server and `--map v1` here.

## One cycle

Every step runs through its owner's own command; the inbox writes only to `data/inbox/`.

1. **Find.** An audio file under the root is new when the names file (`data/names/versions.json`)
   does not list it, the inbox has not read it, and the library database has not attached it to a
   song. A file written to in the last 5 seconds is still being copied: the cycle waits for it.
   Files are only read; nothing is moved, renamed, retagged or copied.
2. **Name.** `server/names/read_names.py --file PATH`: the names step's reading of just those files,
   the same one a full run gives. Kept in `data/inbox/versions.json`.
3. **Score.** One `claude -p` call per new song (Sonnet by default, his subscription, no API key)
   with the layout's own prompt and schema: `score_song()` in `server/layout/score.py`, handed a
   client that runs `claude -p` instead of the API. Map v2 adds one call per new song for its genre
   axis and one per new file, with `score_v2.py`'s prompt and schema. A mashup of songs he already
   has needs no call on v1 and one on v2. Kept in `data/inbox/scores.json` and `scores-v2.json`.
   With no login, the file still goes into the library and its song waits off the map; the scorer
   tries again every 5 minutes, or at once when another file arrives.
4. **Place.** `server/layout/place.py --only SONG_ID` (plus `--v2` on map v2), pointed at merged
   copies in `data/inbox/stage/`: the new song starts from its nearest songs in the full song space
   and settles in its genre's region. Every song already on the map is checked to come out where it
   went in, or nothing is imported. Spots go to `data/inbox/placed.json` and never change after.
5. **Import.** `uv run djmap import --inbox data/inbox`, which folds in `versions.json` and
   `placed.json` (server/djmap/staging.py). A plain `djmap import` by anyone does the same, so the
   new songs stay on the map. A line per file goes to `data/inbox/log.jsonl`: file, songs, score,
   spot, five nearest songs, `claude -p` calls and seconds per step.

The inbox steps aside as the owners catch up: once the names file lists a file, its reading wins;
once the layout scores or places a song itself, its score and spot win. An import run with
`--no-inbox` takes the new songs off; the next cycle imports again and they come back in the same spots.

## How long, and what it costs

Measured 2026-12-03 with three test files (a Latin song, a mashup of two of his songs, an English
house remix) on a copy of library.db, with a stand-in scorer because `claude -p` had no login yet:
3.2 seconds of work in one cycle (names 0.2, place 0.3, import 1.2), so a file is on the map at most
30 seconds plus that after it lands. A real `claude -p` call adds its own time, not yet measured;
calls run four at a time. Each call's seconds, tokens and notional dollar cost are in the log.

## Still wanted from the other steps

- **map-layout:** `score_v2.score_item()` refuses to run without an API key even when handed a
  client, so the inbox calls its `system_prompt`, `schema` and `norm` and builds the score entry
  itself, as `score_missing()` does.
- **library-server:** `placed.json` names its `map` and `model`; the fold-in could skip it when they
  differ from the positions file being loaded, so a run with `DJMAP_MAP=v1` never puts v2 spots on
  the v1 map. On map v2, the inbox's `stage/neighbours.json` has the layout's v2 shape (`items`,
  songs and files together).

Checked 2026-12-03 on map v2, on a copy of library.db with one song dragged by hand: one cycle put
the test songs on the map in 4.8 s of work (7 stand-in `claude -p` calls); a bare `djmap import`
then kept both spots and the drag, and none of the 448 songs on the layout's map moved.

## Files

`data/inbox/` (never committed): `versions.json`, `scores.json`, `scores-v2.json`, `placed.json`
(the current map's spots, read by `djmap import`), `placed-v1.json` and `placed-v2.json` (every spot
the inbox gave on each map), `log.jsonl`, `state.json` (unreadable files, scorer pause), and `stage/`
(merged files for `place.py`, plus `neighbours.json`, which the API reads for inbox songs).
