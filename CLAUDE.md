# Another Round, for Claude sessions in this repo

A tablet companion to Rekordbox for Rafa's Latin DJ sets: a 2D map of every song he owns, a line
between two songs when one goes well into the other, step-by-step transition recipes for his
controller, and a play mode, the map growing out of the playing song, that knows what he already played. Personal tool first.
Working name **Another Round** (Rafa, 2026-12-02, "for now"): Sech and Darell's "Otro Trago"
translated into English the way the remixer Boyd titles his remixes. It is in English because the
repo is part of his recruiting portfolio. The GitHub repo and the folder are `another-round`
(folder renamed 2026-12-03); `~/code/dj-map` is a shortcut to it, kept so older sessions and the
server's Python setup keep working. The server package keeps the name `djmap`.
Started 2026-12-02 as startup idea 9 (`~/cbs/startup-ideas/IDEAS.md`).

**State (2026-12-02): phase 1 started.** The sketch in `apps/web/sketch/` (plain HTML, CSS and
JavaScript, no build step) runs on his real library from the server on port 8421 and saves his
drags, lines and plays there; with the server down it falls back to the sample in `data.js`,
labelled. Run `python3 apps/web/serve.py` (or the "sketch" entry in `.claude/launch.json`) plus
the library server (`uv run djmap serve` in `server/`); he opens `http://<the Mac's wifi
address>:8420` on the iPad or iPhone. Covers: `python3 apps/web/fetch_art.py` after new songs.

## Read first

1. `ROADMAP.md`: the four phases, what counts as done for each, the calls Claude made for him and
   the risks. The source of truth for scope and what comes next. Update it, dated, when a decision
   is made.
2. `docs/VISION.md`: what the product is and is not.
3. `ARCHITECTURE.md`: the planned stack, the tables, how Rekordbox is read and written. Planned
   and unverified until phase 1 checks it.
4. `docs/design/screens.md`: the two screens Rafa approved as a sketch; play mode revised the
   same evening to the branch view.

## Layout

```
ROADMAP.md        phases, decisions, risks (source of truth)
ARCHITECTURE.md   one-page map of how it is built and why
docs/VISION.md    product vision
docs/design/      decided designs: screens, data model, recipe wording
docs/research/    what decisions came from; cite, do not re-derive
apps/web/         the front end (map and play mode); sketch/ is phase 1's motion sketch
server/           the Mac side: database, importers, Rekordbox in/out  empty until phase 1
data/             his library database, Rekordbox exports, logs     never committed
```

`docs/README.md` indexes every document.

## Where the music is

`~/Music/DJ`, outside this repo: `Rekordbox library/` (the files Rekordbox plays) and
`New, not in Rekordbox/` (packs and `Singles/`). The Music app's own library at
`~/Music/Music/Media.localized/Music` holds 7 songs that exist nowhere else; its other 345 were
duplicates and were trashed. Byte-for-byte
duplicates may be trashed; same title or same sound with a different label is raised to Rafa, never
decided for him (his rule, 2026-12-02). Details and the move log: `ROADMAP.md`, "Where the music is".

## Decided by Rafa (do not reopen without being asked)

- A companion to Rekordbox, never a replacement. It plays no audio, until a very-long-term phase 5
  where the iPhone plays his queued mixes over aux (2026-12-02).
- It lives on an iPad Pro beside the laptop; Rekordbox keeps the laptop screen. It also has to work
  on his iPhone Duo and iPhone. He will mostly use the Duo open in landscape (the wide layout);
  upright and closed stay supported. His controller is a Pioneer DDJ-FLX4.
- Home is the 2D map: one bubble per genre (merengue, salsa, reggaeton, trap, old school, new
  school) around the color wheel. The app places songs near related ones, same artist first, then
  release year, then BPM; anything he drags stays put. Play mode is horizontal: the playing song on
  a line, played songs trailing left, the line splitting into one lane per next song with artist
  and BPM, and a wave traveling down it on each beat. Search on every screen. Album covers and
  artist photos on every song; a mashup's cover blends both songs' covers. A third screen, the
  song page: numbers, his history with it, versions he owns, songs it goes into, more online.
- In play mode a single tap on a next song opens its focus view (mashups and versions first, then
  how to mix in; no "or instead" list); a double tap says it is playing. Never make a single tap advance, and never show
  how to mix in on the lanes. Play mode has two views: Lanes (a few options) and Cloud (many songs
  around the line; tap to shortlist, Compare to see them as lanes).
- The next-song options and the mixing steps in the sketch are placeholders (2026-12-02): only the
  mashup pairs come from his real files. Never present a guess as a fact; mark it. What replaces
  them, and how steps get targeted: `ROADMAP.md`, "Where the next songs come from" and "Mixing
  steps that actually help".
- It learns (2026-12-02): every play, transition and one-tap "worked or rough" is kept, and comes
  back as stats and as the order of his options, so he gets better the more he uses it. See
  `ROADMAP.md`, "It learns". Map positions will come from a one-time embedding per song, built in a
  separate session.
- The look (2026-12-02): extremely clean and colorful; color is a spectrum by genre, one color
  wheel from cool to warm, and lines blend from one genre's color to the other's. The lines out of the
  playing song move to the beat: the iPad's mic by default, a tap on a downbeat as the fallback,
  both in phase 2.
- Songs and versions are separate things. A song is the composition; a version is a file he owns
  (original, remix, edit, mashup, full mix) and points at every song inside it. Searching a song
  lists every version that contains it.
- Search and play mode say when a song was last played.
- Mixgraph is the model to follow, rebuilt for Latin open format (2026-12-03): mirror its loop and
  its explained score, beat it on Latin rhythm, his own history and steps on his controller.
  Personal first; release undecided. See `ROADMAP.md`, "Mixgraph is the model".
- Wanted later: "now playing" without a tap, a SoundCloud partner that finds and files remixes,
  making his own mashups in plain English.

Claude's own calls, still open to his pushback, are listed in `ROADMAP.md` under "Calls made for
him". Treat those as defaults, not as decided.

## How to work here

- **Show a screen before building it.** He reacts to screens, not descriptions. Each phase opens
  with a sketch he says yes to.
- **Manual first, automatic after.** A feature ships in the form he can use tonight, then loses its
  manual step.
- **His map is his.** Never move, relink or delete what he placed. Corrections he makes to how a
  file was read are stored and never overwritten by a re-import.
- **Rekordbox is read, not edited.** Never write to `~/Library/Pioneer/rekordbox/master.db` or
  anything beside it, and never open it while a write could happen: work from an export or a copy
  in `data/`. Changes go back only through an import file he loads himself.
- **Nothing from `data/` is committed.** No audio, no library database, no exports, no play logs.
  Music files are never copied into the repo.
- **SoundCloud:** fetch only what a creator offers for download. No stream ripping (stated to Rafa
  2026-12-02; his to overrule).
- **Glanceable in play mode:** big text, few words, no typing, readable in a dark room.
- **The repo will be public** (2026-12-02): `github.com/rafael-sanchezf/another-round`, for his coding
  portfolio. Private for now (his call, the same evening): it goes public only when he says it is
  presentable to a recruiter, never on a session's own judgment. Write every commit as if it were
  already public. Commit and push only when he asks. Before any commit, nothing personal goes in: no
  keys or tokens, no files from his disk named as they sit there (`server/names/overrides.txt` is
  git-ignored for that reason), no album art, and test fixtures stay hand-written fakes.
- Facts about Rekordbox, the controller and SoundCloud in these docs are from memory unless a doc
  says checked. Verify before building on one.
