# Map layout

Places every song on the map. Why it works this way: `docs/research/map-layout-2026-12-02.md`.

| File | What |
|---|---|
| `config.toml` | Every tuning weight, with plain names: genres and their order, distance weights, spacing |
| `score.py` | Scores new songs once with the Claude API (says so plainly when there is no key) |
| `place.py` | Turns songs and scores into `data/layout/positions.json` and `preview.html` |
| `layoutlib.py` | The model itself |
| `preview.py` | The self-contained preview page |
| `test_layout.py` | Same input same map; adding songs moves nothing; pins never move; songs stay in their bubble |

```bash
uv run --script server/layout/score.py          # score songs that have none
uv run --script server/layout/place.py          # place new songs; the rest stay put
uv run --script server/layout/place.py --full   # lay out every unpinned song again
uv run --script server/layout/test_layout.py   # both map versions
```

**For another program (the inbox):** `--versions`, `--scores`, `--positions`, `--neighbours`,
`--preview` (v2 also `--positions-es`, `--preview-es`) point `place.py` at other files, with or
without `--v2`. `--only SONG_ID` (repeatable) places just that new song onto an existing map: no
song or file already placed moves, other new songs wait. Tested in `test_one_song_mode_moves_nothing`.

**Map v2** (`config-v2.toml`): an open genre list, reggaeton as a timeline river, files (versions)
as satellites, an English share axis, and a Spanish-only map. Scores: `score_v2.py` into
`song-scores-v2.json` (songs by id, files by path under `~/Music/DJ`, plus `calibration`). Layout:
`place.py --v2` writes `positions-v2.json` (with `versions`), `neighbours-v2.json` (songs and files),
`preview-v2.html`, and the Spanish-only `positions-v2-es.json` and `preview-v2-es.html`.
To add a genre: add a line to `genres` in `config-v2.toml`, run `score_v2.py` (re-scores only the
genre axis of every song and file), then `place.py --v2 --full`.

`positions.json`: `songs[id] = {x, y, pinned, source, genre, between?}`, x and y from 0 to 1 with
y down; `source` is the model version, or `rafa` for a song he placed. `bubbles` and `wheel` give
each genre's circle in the same space, so the app can draw them.
