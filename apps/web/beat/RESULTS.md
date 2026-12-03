# The beat line's ear: results

Measured 2026-12-02 with `harness.mjs` over `beat-core.js`. Raw numbers: `data/beat/results.json`.

**Verdict.** Good enough for play mode on reggaeton and house with the mic alone: it locks in 2 to 6
seconds and keeps 82 to 100% of beats within 30 ms in a clean signal, 75 to 95% in a simulated loud
room. Not good enough alone for salsa and merengue: on the synthetic stand-ins it locks confidently
half a beat off, every time. One tap on the 1 fixes that: 96 to 98% of beats within 30 ms clean,
68 to 98% in the loud room. So play mode should ask for one tap on salsa and merengue (the map
knows each song's genre) and treat it as optional on reggaeton. Real salsa and merengue are
untested: there is none in his library.

## How it was measured

- **Songs.** Five real files read in place from `~/Music/DJ` (three reggaeton, one bachata x
  reggaeton mashup, one house remix) and four synthetic ones (two salsa, two merengue). His library
  holds no salsa or merengue (checked: file names, genre tags, the whole Mac), so `synth.js`
  builds them from what carries their pulse and what confuses a beat finder: no kick, a salsa bass
  that never plays beat 1, merengue bass and tambora on and off the beat, off-beat piano, horns and
  accordion, a singer with vibrato, 5 to 9 ms of human timing and a live band's tempo drift (up to
  1.5%).
- **Truth.** For real songs, Rekordbox's own beat grid, read with pyrekordbox from copies of its
  analysis files (`read_grids.py`; copied while Rekordbox was closed). Two corrections, both from
  measuring where the onsets sit against the grid: MP3 grids are moved 15 ms earlier (Rekordbox
  decodes MP3s ~15 ms later than macOS does; WAVs line up within 5 ms), and "Volví x Yonaguni" 40 ms
  more (its grid is late, see the last section). For synthetic songs, the grid they were built on.
- **Listening.** Each song is heard from three cold starts (15%, 45% and 75% through), 45 seconds
  each, as if the iPad started listening mid-song. The tracker is told the song's BPM and allowed
  to find a tempo up to 8% away from it.
- **Conditions.** Clean: the file as decoded. Noisy, a loud room: reverb as loud as the direct
  sound (0.8 s), a phone mic's roll-off below 90 Hz and above 12 kHz, six voices of crowd chatter
  6 dB under the music, and a clap or shout about once a second. One tap: a human tap on a beat
  4 seconds in, off by a random 25 ms (one standard deviation). Pitch +3%: the deck sped up 3% while
  the app still holds the track's BPM.
- **Scores.** Lock: seconds until the tracker says it is locked (median of the three starts).
  Median error and within 30 ms: every beat after the first lock, the tracker's beat against the
  true one. A whole beat early or late counts as on the beat (which beat is the 1 comes from the
  tap). About 10,000 beats in all.
- **Modes.** Kick: the low band alone (30 to 200 Hz). Pulse: four bands (low, low-mid, mid, high),
  each weighted by how sharply its onsets pile up on one beat, so cowbell, güira, congas and bass
  count. Auto: whichever of the two is clearer, and pulse after a tap. Auto is what play mode would
  use; the first two tables are auto.

## Mic only

| Song | Genre | BPM | Clean: lock | Median | Within 30 ms | Noisy: lock | Median | Within 30 ms |
|---|---|---|---|---|---|---|---|---|
| Gasolina (Luigi Beltrán intro edit) | reggaeton | 96 | 2.3 s | 4 ms | 100% | 6.3 s | 8 ms | 75% |
| Te Felicito (Luigi Beltrán extended) | reggaeton | 95 | 16.4 s | 14 ms | 82% | 4.2 s | 12 ms | 81% |
| Party (Luigi Beltrán party starter) | reggaeton | 97 | 2.2 s | 10 ms | 95% | 2.8 s | 8 ms | 91% |
| Volví x Yonaguni (mashup) | bachata x reggaeton | 94 | 3.3 s | 9 ms | 100% | 5.8 s | 9 ms | 95% |
| Ultra Solo (Conrado & Lucas Cash remix) | house | 122 | 6.1 s | 2 ms | 92% | 12.3 s | 3 ms | 82% |
| Salsa, 3-2 clave, drifting band | salsa (synthetic) | 96 | 3.0 s | 305 ms | 2% | 5.7 s | 280 ms | 43% |
| Salsa dura, 2-3 clave | salsa (synthetic) | 104 | 3.8 s | 281 ms | 0% | 6.8 s | 279 ms | 22% |
| Merengue orquesta | merengue (synthetic) | 134 | 2.5 s | 220 ms | 0% | 2.4 s | 222 ms | 0% |
| Merengue típico, accordion | merengue (synthetic) | 148 | 2.7 s | 196 ms | 0% | 2.5 s | 197 ms | 0% |

A median near half a beat (305 ms at 96 BPM, 220 ms at 134) means it locked onto the off-beat.

## One tap on the 1

| Song | Clean: median | Within 30 ms | Noisy: median | Within 30 ms |
|---|---|---|---|---|
| Gasolina | 3 ms | 100% | 2 ms | 100% |
| Te Felicito | 13 ms | 100% | 14 ms | 98% |
| Party | 10 ms | 100% | 8 ms | 100% |
| Volví x Yonaguni | 6 ms | 96% | 8 ms | 96% |
| Ultra Solo (house) | 2 ms | 99% | 2 ms | 68% |
| Salsa (synthetic) | 8 ms | 97% | 10 ms | 98% |
| Salsa dura (synthetic) | 6 ms | 98% | 10 ms | 68% |
| Merengue (synthetic) | 4 ms | 97% | 8 ms | 96% |
| Merengue típico (synthetic) | 7 ms | 97% | 9 ms | 96% |

The two 68% cells are one listening start of three sitting a steady 30 to 50 ms off: the tap was
moved to a neighbouring onset (a late conga or bass note) instead of the beat's own. A second tap
fixes it.

## Kick against pulse (share of beats within 30 ms)

| Song | Kick clean | Kick noisy | Pulse clean | Pulse noisy | Auto clean | Auto noisy |
|---|---|---|---|---|---|---|
| Gasolina | 97% | 74% | 100% | 76% | 100% | 75% |
| Te Felicito | 78% | 80% | 73% | 88% | 82% | 81% |
| Party | 94% | 83% | 89% | 96% | 95% | 91% |
| Volví x Yonaguni | 98% | 95% | 100% | 94% | 100% | 95% |
| Ultra Solo (house) | 55% | 77% | 92% | 69% | 92% | 82% |
| Salsa (synthetic) | 2% | 17% | 3% | 99% | 2% | 43% |
| Salsa dura (synthetic) | 0% | 0% | 0% | 24% | 0% | 22% |
| Merengue (synthetic) | 0% | 0% | 0% | 0% | 0% | 0% |
| Merengue típico (synthetic) | 0% | 0% | 0% | 0% | 0% | 0% |

- The kick works on reggaeton. On the house remix it is weak (55% clean): the bassline sits on the
  off-beat in the same band.
- Pulse is as good or better on most real songs, and on salsa and merengue it finds the tempo and
  the grid of onsets, but not which pile is the beat: the off-beat piano, bass anticipation,
  tambora and accordion are louder than what lands on the beat. Neither approach solves that
  alone; the tap does.

## Pitch fader at +3% (mic only, clean)

| Song | Lock | Median | Within 30 ms |
|---|---|---|---|
| Gasolina | 3.7 s | 6 ms | 98% |
| Te Felicito | 11.9 s | 26 ms | 55% |
| Party | 2.4 s | 12 ms | 82% |
| Volví x Yonaguni | 4.9 s | 11 ms | 97% |
| Ultra Solo (house) | 4.7 s | 6 ms | 78% |

Salsa and merengue: off-beat as above (0 to 4%).

## What play mode should take from this

1. **Genre decides the default.** Reggaeton, house, trap: mic alone, tap optional. Salsa and
   merengue: the line waits for one tap on the 1, then the mic holds it there through the band's
   drift.
2. **The tap also gives the bar.** The mic finds where beats fall, not which one is the 1.
3. **Calibrate once on the iPad.** The tracker's beat lands 4 to 14 ms after Rekordbox's grid on
   reggaeton (onsets register slightly after they start), and the iPad's mic and screen add their
   own delay, unmeasured here. The test page's tap-along readout measures the total; one button
   stores it.
4. **Te Felicito is the slow one:** 16 seconds to lock clean, 55% after a 3% pitch change. Some
   songs will need the tap even in reggaeton.

## Limits

- **Salsa and merengue are synthetic.** They show the failure (off-beat lock) and the fix (one
  tap) on rhythms built from the right parts. Real recordings have horn sections, voices and room
  sound that this does not. Two real songs of each, analysed in Rekordbox, would let the harness
  rerun with real truth: add them to `SONGS` in `harness.mjs`, rerun `read_grids.py`, then the
  harness (about 3 minutes).
- **The room is simulated**, not his room through the iPad's own mic.
- **Tuned on the same songs.** Settings were adjusted while watching these numbers (about 12
  rounds); the last two changes made things worse on other songs and were reverted. Expect real
  sets to land somewhat lower.
- Five real songs, DJ edits and remixes at a steady tempo; mashups with a tempo change inside
  them were left out (Rekordbox gives them one BPM, so there is no truth to score against).

## Found on the way

- **"Volví x Yonaguni" has a late grid in Rekordbox.** Its onsets sit 45 to 55 ms before
  Rekordbox's beat grid in every band, about 40 ms later than his other MP3s. Beat sync and
  quantize on that file land late; worth a look in Rekordbox's grid editor.
- **Rekordbox reads MP3s about 15 ms later than macOS does** (15 MP3s and 15 WAVs compared). Any
  later work that lines up Rekordbox's grid with audio decoded on the Mac needs that shift.

## Rerun

```
uv run --python 3.13 --with pyrekordbox python apps/web/beat/read_grids.py   # grids from data/beat/anlz
node apps/web/beat/harness.mjs                  # the tables above, about 2 minutes
node apps/web/beat/harness.mjs --check-grid     # onsets against Rekordbox's grid, 30 songs
```
