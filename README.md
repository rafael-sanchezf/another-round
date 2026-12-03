# Another Round

A tablet companion to Rekordbox for Latin and open-format DJ sets. It shows every song you own on
a map, draws a line between two songs when one goes well into the other, and keeps the steps for
each transition on the controller. In play mode the map grows out of the song that is playing: its
lines fan out to what can come next and pulse on the beat, and songs already played tonight are
marked.

It plays no audio and never edits the Rekordbox library. Rekordbox keeps the laptop screen; this
runs in the browser of an iPad (or phone) on the same wifi, served from the Mac.

The name is "Otro Trago" by Sech and Darell, translated into English. A personal tool first, built
for a Pioneer DDJ-FLX4 and Rekordbox 7.

## Status

Phase 1 of 4, in progress.

| Piece | Where | State |
|---|---|---|
| Motion sketch of the map, play mode and song page | `apps/web/sketch/` | Clickable, waiting on sign-off |
| Library server: Rekordbox import, file scan, search API | `server/djmap/` | Working, with tests |
| File names to songs and versions (accents, remixers, mashups) | `server/names/` | Working on the real library |
| Map placement from per-song scores | `server/layout/` | In progress |
| Beat finding from the iPad mic, for the lines that move on the beat | `apps/web/beat/` | In progress |

| Phase | You can |
|---|---|
| 1. Library and map | Search a song, see every version you own, arrange the map |
| 2. Recipes and play mode | Play a practice set from the iPad, lines moving to the beat |
| 3. Wired into the gear | Hot cues on the pads, no tapping "now playing" |
| 4. Crate partner | Have a SoundCloud creator checked, fetched and filed |

The plan and every decision behind it: [ROADMAP.md](ROADMAP.md). The product:
[docs/VISION.md](docs/VISION.md). How it is built: [ARCHITECTURE.md](ARCHITECTURE.md). Every
document: [docs/README.md](docs/README.md).

## How it is built

```
Rekordbox 7 (laptop)                     iPad browser
   | read from a copy or an XML export        ^
   v                                          | same wifi
server/  Python on the Mac  ------------->  apps/web/
import, SQLite, search API                  map, play mode, beat line
   |
data/  library database, exports, art, play log  (local only, never committed)
```

- **Server:** Python 3.13 with uv, FastAPI, [pyrekordbox](https://github.com/dylanljones/pyrekordbox)
  to read Rekordbox, mutagen for file tags, SQLite.
- **Front end:** plain HTML, CSS and JavaScript modules. No build step.
- **Beat finding:** a pure JavaScript module that runs the same in Safari (live mic) and in Node
  (a test harness over real songs).
- **Map placement:** the Claude API scores each song once; the scores are cached and a local
  layout places the songs. Anything placed by hand stays put.

## Run it

Needs Python 3 for the sketch, and [uv](https://docs.astral.sh/uv/) for the server.

The sketch, with sample songs:

```bash
python3 apps/web/serve.py
```

Then open `http://<the Mac's wifi address>:8420` on the iPad. Without album art downloaded, every
cover is a tile in its genre's color.

The library server and its tests, from `server/`:

```bash
uv run pytest
uv run djmap serve
```

Importing a real library is in [server/README.md](server/README.md).

## What is not in this repo

No audio, no Rekordbox database or export, no library database, no album art and no play history.
All of that lives in `data/` on the Mac, which git ignores. The test fixtures are hand-written
fakes shaped like the real files.

## Working with Claude Code

Built with [Claude Code](https://claude.com/claude-code). [CLAUDE.md](CLAUDE.md) holds the rules
every session follows here, and the research notes in [docs/research/](docs/research/) record
where each decision came from.
