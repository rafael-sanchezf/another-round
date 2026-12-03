# How the map places songs (2026-12-02)

Rafa's call tonight: a one-time AI pass scores each song, the score is cached, and a model turns
the scores into a spot on the map. His drags always win. This note compares four ways to do it and
says which one was built. Code: `server/layout/`. Output: `data/layout/`.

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

**(b) text embeddings.** Claude has no embeddings endpoint: Anthropic's docs say it "does not offer
its own embedding model" and point to Voyage AI (checked 2026-12-02 on platform.claude.com). That
means a second account and key, and the vectors measure wording, not the axes he named. Wheel order
and artist would still be added by hand, so (b) is (a) with an extra vendor in the middle.

**(c) audio embeddings.** Open audio models (CLAP, MERT; from memory, not checked) need weights
downloaded, hundreds of MB. They hear timbre and tempo but not artist or year, which are his first
two rules, and a mashup producer's new beat would pull an edit away from its original. Worth it
later for "sounds like" lines, not for placement.

**(d) graph and forces.** What the sketch draws today (`apps/web/sketch/map.js`). Good local
neighborhoods, but every node pushes every other, so a new song nudges the map unless all others
are frozen, and the picture depends on the start. Its best idea, placing a new song from its
nearest neighbors (Rafa's suggestion), is kept inside (a).

## Recommendation: (a), with (d)'s nearest-neighbor placement for new songs

It is the only route that meets all five rules by construction, explains itself (every term has
a plain name and a weight), and needs nothing installed or signed up for tonight.

**Scores per song** (`data/layout/song-scores.json`, keyed by song id, with prompt version and
date): genre mix over the 7 genres (sums to 1), year, energy (0 to 1), mood (0 dark to 1 bright),
scene (where the sound comes from: Puerto Rico, Colombia, Spain, Dominican Republic, US, and so
on). The first pass was scored by Claude in the session that built this; later songs go through
`score.py`, which calls the Claude API when a key is present and says so plainly when not. A song
with no score is placed from the file-names guess (style and year) until it is scored.

**Distance between two songs:** a weighted mean of artist (shared artist is 0), genre mix, era
(years apart over 15), BPM (half and double time folded, skipped when unknown), energy, mood and
scene. Weights live in `server/layout/config.toml`: artist 0.40, genre 0.25, era 0.15, BPM 0.08,
energy 0.05, mood 0.04, scene 0.03.

**The map** (0 to 1 on both axes):

1. Seven anchors on a circle in wheel order. A bubble's radius grows with the square root of its
   song count, and its slice of the circle with its radius, so big bubbles do not overlap. An empty
   genre keeps a small bubble so the spectrum reads whole.
2. Each song's home is its genre mix of the anchors: a 50/50 trap and new school song sits between
   those two bubbles.
3. Stress majorization: songs move so map distances match the distances above, near pairs counted
   most, with a pull toward home. Each song is held inside its bubble, or in the gap between two
   bubbles if it is truly between them. Pinned songs are fixed points that others arrange around.
4. Dots keep a minimum spacing.

**Adding songs:** everything already in `positions.json` is frozen. A new song starts at the mean
of its 5 nearest neighbors, blended with its home, takes a few solver steps with only itself
moving, then steps off any dot it covers. Only `--full`, run by hand after a weight change, moves
existing songs, and never pinned ones. Bubble geometry is stored with the positions so it does not
shift as songs are added.

## Cost of the per-song call (prices checked 2026-12-02, platform.claude.com pricing page)

| Model | Price per million tokens, in / out | One new song (estimate: 1,500 in, 500 out) | Whole library again (about 400 songs) |
|---|---|---|---|
| Claude Haiku 5.5 | $0.10 / $0.50 | about $0.0004 | about $0.15 |
| Claude Opus 5.5 | $4 / $20 | about $0.016 | about $6.50 |

Token counts are estimates, not measured. The Batch API halves either. The code defaults to Opus
5.5; Haiku is about 40 times cheaper and likely good enough for naming a genre and a year. His call.

## Open

- Genre names and order are the sketch's; his to rename or reorder (`config.toml`, `genres`).
- The AI's year and genre for remixes and DJ edits are guesses; a correction he makes should be
  stored and win over a rescore, the same rule as file names.
- BPM comes from the library server once `data/library.db` has songs; until then it is ignored.
