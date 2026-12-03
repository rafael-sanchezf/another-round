# Recipe drafts

A suggested way from one song into the next, drafted from what Rekordbox already computed: beat
grid, phrases, cue points, tempo and key. **A draft is not a recipe.** It becomes his only when
he accepts it, edited or not, through the recipe API ("Accepting", below). Manual first,
automatic after.

## Run it

From the repo root, with the library server up on port 8421:

```bash
uv run --script server/recipes/gather.py               # about 15 s: API + Rekordbox copies -> inputs.json
uv run --script server/recipes/draft.py                # under 1 s: inputs.json -> drafts.json, examples.md
uv run --with pytest pytest server/recipes -q          # the engine's tests, on hand-written fakes
```

`gather.py --copy-anlz` first refreshes the copies of Rekordbox's analysis files. It refuses while
Rekordbox is running. Run it after he runs phrase or key analysis in Rekordbox, then run `draft.py`.

| File | What |
|---|---|
| `gather.py` | Reads, never writes: the API (songs, his links, mashup lines, files, 5 nearest songs), the newest `data/rekordbox/master-*.db` copy (pyrekordbox), `data/library.db` read only (which Rekordbox track is which file), and the analysis copies in `data/recipes/anlz/`. Writes `data/recipes/inputs.json`. |
| `engine.py` | Pure functions: pairs, file choice, tempo and key gaps, out and in points, steps, confidence. No disk, no network. |
| `draft.py` | Runs the engine. Writes `data/recipes/drafts.json` and `data/recipes/examples.md`. Reads no clock, so the same inputs give the same bytes. |
| `test_engine.py` | Tests. |

## Which pairs

Every one-way pair from three places, merged when a pair comes from more than one:
his drawn lines (`links`), the mashup lines (`implied_links`: kinds `mashup`, `transition`, `intro`),
and each song's 5 nearest songs (`/api/songs/{id}/neighbours`). A pair is "from goes well into to",
as with links: the reverse pair is its own draft.

## drafts.json

```jsonc
{
  "schema": "recipe-drafts/1",
  "made_from": {"library_import": "…", "rekordbox_copy": "master-….db", "anlz_copied": "…"},
  "rules": {"sync_pct": 4.0, "short_pct": 8.0, …},   // the thresholds below
  "manual": {"title": "…", "url": "…", "pages": {…}},
  "counts": {"drafts": 2498, "by_way": {…}, "by_confidence": {…}, "phrases": {…}, "with_key": 2, …},
  "drafts": {"<from_song_id>": {"<to_song_id>": Draft}}
}
```

A **Draft**:

| Field | What |
|---|---|
| `from_song_id`, `to_song_id`, `status` | `status` is always `"draft"` in this file. |
| `way` | `blend`, `short_blend`, `double_time`, `cut`; or `mashup`, `transition`, `intro` when he owns a file with both songs. |
| `sources` | Why the pair exists: `{kind: "link", link_id}`, `{kind: "mashup" / "transition" / "intro", version_ids}`, `{kind: "neighbour", rank, distance}`. His line first, then files, then neighbours. |
| `files.out`, `files.in` | The file to leave and the file to bring in: `version_id`, name, kind, made_by, `bpm` (the tempo it ends or starts at), Camelot `key`, `in_rekordbox`, `folder`, `beat_grid`, `phrases`, `song_ids`. For a file way, both are the file to play. |
| `out` | `{label, time_s, bar, phrase, phrase_before?, basis, runway_bars}`. `basis` says where it came from: `cue` (his own cue point), `phrases` (Rekordbox's phrase analysis), `grid` (counted from the beat grid), `length` (no grid: from the file's length and BPM), `none`, or `file`. |
| `in` | `{label, time_s, bar, phrase, basis, intro_bars, next_phrase?, next_phrase_s?}`. `intro_bars` is 0 when the song opens without an intro. |
| `blend_bars` | How long both play together; null for a cut or a file. |
| `times` | Seconds on the playing deck: `start_s`, `swap_s`, `end_s` for a blend; `loop_s`, `cut_s` for a cut. |
| `gaps.bpm` | `{from, to, pct, relation (same / double / half / unknown), way, advice, into}`. `into` is `file` when the gap is into the mashup rather than into the next song. |
| `gaps.key` | `{from, to, relation (same / relative / adjacent / two steps / clash / unknown), compatible, advice}`, in Camelot. |
| `data` | What the draft stands on: `phrases` (`both`, `from`, `to`, `none`, or `file`), `key` (true when both keys are known), `beat_grid` ([out, in]). |
| `confidence` | `{level: high / medium / low, score 0–1, reasons}`. Each reason starts with `+`, `-` or `·` (no weight). |
| `recipe` | Exactly the body `POST /api/links/{id}/recipe` takes: `out_marker`, `in_marker` (`{label, time_s, cue}`), `steps` (3 to 5 strings, in order), `note`, `source_url` (null), `status` (`"draft"`), `out_version_id`, `in_version_id`. |

`in_marker.cue` is `"A"`: where hot cue A would go on the next song when phase 3 writes cues back.
The steps themselves use the CUE button, which needs no setup.

## Accepting (for the library server)

Suggested, not built: the library server owns the API.

1. Serve the file: `GET /api/drafts?from=&to=` (one draft) and `GET /api/songs/{id}/drafts` (every
   draft out of a song, ordered by confidence). Re-read `drafts.json` when it changes, as with
   `neighbours.json`.
2. When he accepts a draft, edited or as it is: if there is no link for the pair yet, `POST
   /api/links {from_song_id, to_song_id}`; then `POST /api/links/{id}/recipe` with `draft.recipe`
   after his edits and `status: "accepted"`. From then on the recipe is his and no re-run of
   `draft.py` touches it.
3. A recipe he has saved always wins over a draft for the same pair.

## How a draft is made

1. **Files.** For each song, the files that hold it. Files holding both songs are left out of a
   blend unless there is nothing else. The pair of files that scores best wins: analysed in
   Rekordbox, holding only that song, with phrase data, close in tempo; into a song, a DJ intro edit
   first, since it opens on drums. A tempo range in a file's name ("105-98 Transition") is read as
   start and end: the file is entered at the first number and left at the second.
2. **Way.** From the tempo gap, after allowing half or double time. At or under 4%: BEAT SYNC and
   blend 16 bars. Up to 8%: BEAT SYNC, short blend of 8 bars. Within 4% of twice the other tempo:
   a double-time blend. Anything else: a cut. These numbers are Claude's defaults, his to change
   (`RULES` in `engine.py`).
3. **Out point.** His own memory or hot cue near the end, if any (he has none yet). Else, with
   Rekordbox's phrases: for a blend, the outro when it is 8 bars or more, else the last phrase that
   leaves about the blend's length; for a cut, the 1 where the outro starts (the end of the last
   chorus). With no phrases: the last 8-bar boundary counted from bar 1 that leaves room for the
   blend, said as a bar to check by ear.
4. **In point.** His hot cue near the start, if any; else the first downbeat of the intro (phrases)
   or of the grid.
5. **Blend length.** Up to 16 bars over the outro; elsewhere no longer than the next song's intro,
   so two vocals do not overlap for long. Fader up over the first half, swap the bass at the
   middle, fader down by the end.
6. **Steps.** 3 to 5, in the controller's words, times on the playing deck.
7. **Confidence.** Starts at 0.5. Up for a real file that pairs the two songs, phrases on both,
   a small tempo gap, compatible keys, his own line. Down for a missing beat grid, a song he only
   owns inside another song's file, a cut, a double-time blend, a key clash, a style change, a grid
   that drifts, a file whose tempo walks off its grid. High at 0.7, low under 0.45.

## Checked, and not

Checked 2026-12-02:
- Controls and what they do: Pioneer's DDJ-FLX4 Instruction Manual (DRI1804A),
  <https://downloads.support.alphatheta.com/manuals/dj-controllers/DDJ-FLX4/DDJ-FLX4_DRI1804A_manual.pdf>.
  `[CUE]` pressed while paused sets the cue point (p19); `[PLAY/PAUSE ►/❚❚]` (p19); `[BEAT SYNC]`
  matches tempo and beatgrid to the master deck (p17); `[4 BEAT/EXIT]` starts a 4-beat loop and
  exits one (p16, p54-55); EQ `HI`, `MID`, `LOW` (p26); channel faders and crossfader (p28);
  `[SMART FADER]` moves the tempo with the faders, adds echo and lowers LOW (p27, p71-74); 8 hot
  cues A to H on the pads in `[HOT CUE]` mode (p56); tempo range `±6/10/16%/WIDE` by
  `[SHIFT]` + `[BEAT SYNC]` (p17); beat jump pads 1 to 8 jump 1, 2, 4, 8 beats left and right (p59-60).
- Phrase names and fields: Deep Symmetry's analysis notes,
  <https://djl-analysis.deepsymmetry.org/rekordbox-export-analysis/anlz.html>, and pyrekordbox 0.5's
  source, which unmasks the phrase tag on parse. On his files the first phrase starts at grid beat 1
  in 86 of 93, so `beat` is read as a 1-based index into the beat grid.
- His library, copied 2026-12-02: 241 of 503 files have a beat grid, 93 have phrases, none has a
  cue point, one has a key.

Not checked:
- Whether BEAT SYNC matches tempos at half or double. Not in the FLX4 manual; the draft says so
  and gives the TEMPO slider as the fallback.
- That Rekordbox's alphanumeric keys (`9A`) use Camelot's numbers. From memory; only one file has a
  key today.
- That a range in a file's name is its tempo at the start and the end. True of Luigi Beltrán's and
  Jotape's transition edits by their names; not measured.
- That phrases run in 8 bars from bar 1 when Rekordbox has none: the usual shape of reggaeton and
  house, so grid-only points say "check by ear".
- Which effect the CFX knob and the pad FX give in his Rekordbox: set in Rekordbox, not in the
  manual, so no step relies on them.
