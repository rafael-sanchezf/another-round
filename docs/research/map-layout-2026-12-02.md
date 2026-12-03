# How the map places songs (2026-12-02)

Rafa's call tonight: a one-time AI pass scores each song, the score is cached, and a model turns
the scores into a spot on the map. His drags always win. Later the same evening: XY is only how
the map is drawn; the back end keeps as many dimensions as it needs. This note compares four routes
and says which was built. Code: `server/layout/`. Output: `data/layout/`.

## What the placement has to do

1. Genre bubbles sit around one color wheel in spectrum order (open format, trap, new school,
   reggaeton, old school, salsa, merengue); wheel neighbors are map neighbors.
2. Same artist together first, then release year, then BPM a little.
3. Adding songs moves no song already on the map.
4. A song he dragged never moves.
5. The same input gives the same map on every run.

## The four routes

| | (a) AI scores on named axes | (b) Text embeddings | (c) Audio embeddings | (d) Similarity graph + forces |
|---|---|---|---|---|
| What it knows | Genre mix, year, energy, mood, scene; artist from the names | How an AI-written blurb is worded | How the file sounds: timbre, tempo, energy | Whatever distance feeds it |
| Wheel order | By construction: each song's home is its genre mix of fixed anchors | Not on its own; anchors bolted on after | Not on its own | Only with anchor forces |
| Artist together | Explicit term, the heaviest weight | Only if the blurb repeats the name | No: deaf to who sings | If the distance has it |
| New song, nothing moves | Yes: old positions frozen, new one placed against them | UMAP/t-SNE re-runs move everything | Same as (b) | Forces touch every node unless frozen |
| Pins | Fixed points the solver works around | Same work as (a) | Same | Same |
| Same result each run | Yes: no randomness | t-SNE is random unless seeded | Same as (b) | Depends on start and order |
| What it needs | One short call per new song | A second vendor (below) | Model weights download, minutes of CPU | Nothing new |

**(b)** Claude has no embeddings endpoint: Anthropic's docs say it "does not offer its own embedding
model" and point to Voyage AI (checked 2026-12-02). A second account and key, for vectors that
measure wording; wheel order and artist would still be added by hand. **(c)** Open audio models
(CLAP, MERT; from memory) need a weights download of hundreds of MB and hear timbre and tempo, not
artist or year, his first two rules. Worth it later for "sounds like" lines. **(d)** is what the
sketch draws today: good neighborhoods, but a new song nudges every other unless all are frozen.
Its best idea, placing a new song from its nearest neighbors (Rafa's), is kept inside (a).

## Recommendation: (a), with (d)'s nearest-neighbor placement for new songs

The only route that meets all five rules by construction, explains itself (every axis has a name
and a weight), and needs nothing installed or signed up for tonight.

## The song space: what every feature reads

Each song is a point on these axes. Similarity is measured here, never on the map; the map is a
drawing of it. Suggesting lines and ranking next songs in play mode should read the same space.

| Axis | Values | From | In the distance |
|---|---|---|---|
| Genre mix | 7 shares summing to 1 | AI score | 0.40, with genre affinity (trap and new school 0.6, salsa and merengue 0.5...) |
| Year | release year of the original | AI score, else file names | 0.30, years apart over 15 |
| BPM | Rekordbox BPM | `data/library.db` | 0.12, half and double time folded, over 25 |
| Energy | 0 chill to 1 peak time | AI score | 0.08 |
| Mood | 0 dark to 1 bright | AI score | 0.06 |
| Scene | one of 14 places (Puerto Rico, Colombia, Spain...) | AI score | 0.04, same or not |
| Artists | names | file names (the AI's guess when none) | a shared artist cuts the distance by 80% |

Distance runs 0 (same) to 1. An axis missing for either song counts as that axis' average
distance, so an unknown year never makes a song look like every other. Weights and
affinities: `server/layout/config.toml`. Scores, with these axes described inside the file:
`data/layout/song-scores.json`, keyed by song id, with prompt version and date. Each song's 10
nearest songs in the full space, with distances: `data/layout/neighbours.json`. Later songs are
scored by `score.py`, which calls the Claude API when a key is present and says so plainly when
not; until then a song is placed from the file-names guess of style and year.

## Drawing it in 2D (0 to 1 on both axes)

1. Seven anchors on a circle in wheel order. A bubble's slice of the circle grows with the square
   root of its song count and its radius fills the slice, so bubbles never overlap. An empty genre
   keeps a small bubble so the spectrum reads whole.
2. A song's home is its genre mix of the anchors: a 50/50 trap and new school song sits between them.
3. Stress majorization: songs move so screen distances match full-space distances, near pairs
   counted most, with a pull home. Inside a bubble distances are scaled to its size so its songs fill
   it; across bubbles only a shared artist pulls. Each song is held in its bubble, or in a band
   across the gap if it is truly between two genres. Pinned songs are fixed points.
4. Dots keep a minimum gap; a song still covering another steps to the nearest free spot.

**Adding songs:** everything in `positions.json` is frozen, bubbles included. A new song's 5
nearest songs are found in the full space; it starts at their mean on screen, blended with its
home, then settles with only itself moving. Only `--full`, run by hand, moves existing songs, never
pinned ones.

**How much 2D distorts** (448 songs): of each song's 10 nearest in the full space, 30% are also its
10 nearest on screen and 58% are within its 30 nearest (by chance: 2% and 7%); 92% of them share its
bubble. A free 2D projection with no bubbles (classical MDS) keeps 41% and 66%: the bubbles cost
about 10 points, and two dimensions hold only 52% of the space's spread. So features rank from the
full space, never from screen distance. `positions.json` carries these numbers under `quality`;
`place.py` prints them on every run. Hovering a song in the preview rings its 5 truest neighbours.

## v2 (same night, Rafa's corrections)

`config-v2.toml`, model `map-layout/2`, its own `-v2` files; v1 untouched.

- **Open genre list:** Reggaeton, Trap, Merengueton, Merengue, Bachata, Salsa, EDM/House, Gringada,
  Pop (Spanish-language). To add one: add a line to `genres` in `config-v2.toml`, run `score_v2.py`
  (re-scores only the genre axis of every song and file), then `place.py --v2 --full`.
- **AI decides membership:** every song and all 505 files scored on each genre's share (files by
  remixer and kind from the file name; house remixes lean EDM/House). Genre similarity is learned from
  how songs mix genres, not a hand table. New axis: English share. Calibration: Rafa's "Superestrella"
  and "Gran Vía" score Pop with Reggaeton second and land between them, next to Mon Amour; never drawn.
- **Wheel order from the data:** the shortest loop through the genre centres in the full space, with
  the reggaeton river's new and old ends as two points so neighbours attach to the right end. `order`
  in config overrides it. The tropical genres hold 1 to 3 songs each, so their places are noise.
- **Files** are satellites of their song (a mashup sits between its songs), leaning toward where they
  truly sit, at most 3 dot gaps away. **English** can be hidden in the full map; a separate
  Spanish-only layout (`positions-v2-es.json`) leaves out English songs and Gringada.
- **2D verdict:** nine genres plus files do not make one clean picture. Kept as nearest on screen:
  27% (v1 30%), within 30: 54% (v1 58%); counting files, 15% and 32%. The honest view is the focus
  view: click a song (or open `preview-v2.html#focus=<song id>`) to see its 14 nearest songs and 8
  nearest files at their true distance, each toward its genre. It is exact for one song and is what
  play mode needs; the wheel stays as the overview.

## Cost of the per-song call (prices checked 2026-12-02, platform.claude.com pricing page)

| Model | Price per million tokens, in / out | One new song (estimate: 1,500 in, 500 out) | All 448 songs again |
|---|---|---|---|
| Claude Haiku 5.5 | $0.10 / $0.50 | about $0.0004 | about $0.20 |
| Claude Opus 5.5 | $4 / $20 | about $0.016 | about $7 |

Token counts are estimates, not measured. The Batch API halves either. The code defaults to Opus
5.5; Haiku is about 40 times cheaper and likely good enough for naming a genre and a year. His call.

## Built and checked (2026-12-02)

- 448 songs, all scored once by Claude from memory: 270 high confidence, 51 medium, 127 low. 58
  have no artist; 44 of those exist only as Lucas Cash house remixes and sit as a Latin house group
  between open format and reggaeton. 377 songs have a BPM.
- A full layout takes about 3 seconds. Seven tests pass, the real library included: same input,
  same map, in any song order; 20 added songs move nothing; pinned songs never move; every song in
  its bubble or on the band between its two genres; distances unchanged when only the drawing
  changes; true neighbours kept far above chance.

## Open

- Genre names and order are the sketch's; his to rename or reorder (`config.toml`, `genres`).
- Salsa and merengue hold 1 song each, so their bubbles are empty placeholders.
- The AI's year and genre for remixes and DJ edits are guesses; a correction he makes should be
  stored and win over a rescore, the same rule as file names.
