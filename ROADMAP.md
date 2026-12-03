# Another Round: roadmap

Draft of 2026-12-02, replacing the five-step plan of the same day. Rafa said go and left the
calls to Claude, to push back as needed; every call Claude made is listed under "Calls made for
him". No calendar dates: phases are agreed first. Estimates are Claude's guesses, not measured.
Vision: `docs/VISION.md`. Rechecked with Rafa the same evening: "The look" below is his, and the
facts under "Where the music is" were counted again.

## One screen

| Phase | Name | He can | Estimate |
|---|---|---|---|
| 1 | Library and map | See the look first, then search a song, see every version he owns, arrange the map | 2 to 3 evenings |
| 2 | Recipes and play mode | Play a practice set from the iPad; the lines move to the beat; it knows what he played | 3 to 4 evenings |
| | **Working prototype** | | |
| 3 | Wired into the gear | Pads light up on the right beats; no tapping "now playing" | 2 evenings and one experiment |
| 4 | Crate partner | Ask it to check a SoundCloud creator, fetch and file what it finds | 2 evenings |
| 5 | Plays from the phone (very long term) | Library on the iPhone, his mixes queued, played out over aux with no mixing by hand | Not estimated |

Phase 4 does not depend on phase 3 and can jump ahead of it if he wants the files sooner.

## The look (Rafa, 2026-12-02)

Decided before any screen is built, so every phase builds toward it.

- **Extremely clean and colorful.** Dark background for a dark room.
- **Color is a spectrum by genre** (Rafa, 2026-12-02, after the first read). The genres sit on one
  color wheel, cool to warm, and neighbors on the wheel are neighbors on the map. A line between
  two songs blends across the spectrum from one genre to the other. The sketch's order: open
  format, trap, new school, reggaeton, old school, salsa, merengue; his to reorder.
- **Play mode is horizontal** (Rafa, 2026-12-02, after the first sketch). The playing song sits on
  a horizontal line; played songs trail off to the left on the same line. To the right the line
  splits into one lane per next song, best on top; each title sits on its own lane with artist and
  BPM under it (not "mashup" or "3 steps"). The selected lane shows its steps.
- **The lines move to the beat as a wave**, not a pulse: a wave leaves the playing song on each
  beat and travels down the line and into the lanes.
- **The map is genre bubbles, not columns** (Rafa, 2026-12-02). Each genre is a bubble around the
  color wheel, spread in both directions. Inside a bubble, songs sit near the songs they are most
  related to: same artist first (all Danny Ocean together), then release year, then BPM a little.
  The app places songs this way; a song he drags stays where he put it.
  **Exact positions from an embedding** (Rafa, 2026-12-02): one call per song to an embedding
  model on what matters (mostly artist, genre and era, a little BPM), reduced to x and y, run once
  and again only for new songs. Being built in a separate session; the sketch's force layout is the
  stand-in until it lands.
- **Album covers and artist photos** (Rafa, 2026-12-02) on every song: map pills, play mode,
  search, the song card and the song page. Source: Deezer's public API, no account, the same
  official artwork as Spotify; cached on the Mac in `data/art/`. Spotify's own API is the
  alternative if he wants it, at the cost of a developer app on his Premium account.
  `docs/research/artwork-2026-12-02.md`.
- **Mashup covers show both songs** (Rafa, 2026-12-02): the first song's cover bottom left, the
  next song's top right. Three seams to choose from in the sketch: a hard wavy line (default), a
  straight diagonal, a soft fade. On mashup lanes, in the focus view and on the song page.
- **Tapping a next song never moves the set on** (Rafa, 2026-12-02). It opens a focus view: the
  line runs straight into that one song, and under it how to mix in (his recipe, or "play the
  mashup"), a suggestion from the tempo and style gap, every mashup and version that helps, and
  the other songs he could go to instead. Only "It's playing" advances; "All options" goes back.
- **Three screens: Map, Play, Song**, switched from the top left.
- **The song page** (Rafa, 2026-12-02): one place for everything about a song. Its numbers (BPM,
  key, year, length, album), his history with it (times played, last played, played tonight),
  every version he owns, every song it goes into with how often he used that line, and what the
  crate partner finds online. Opened from search, the map card, the Song tab, or by tapping the
  playing song.
- **Search on every screen.** Title or artist, accents ignored, says what was played tonight. In
  play mode a result becomes the song playing; on the map it is found and opened; on the Song tab
  its page opens.
- **Where the beat comes from:** the iPad's microphone listens to the speakers and finds the
  beat; a tap on a downbeat is the fallback. Both are built in phase 2, and both start from the
  song's BPM in Rekordbox. The sketch runs at a fixed tempo, lined up by tapping.
- **Built for an iPad Pro**, whose 120 Hz screen keeps the motion smooth.
- **Also on his iPhone Duo and iPhone** (Rafa, 2026-12-02). Every screen works at three shapes:
  wide (iPad, Duo open on its side), near square (Duo open upright) and narrow (Duo closed,
  iPhone). On a narrow screen play mode keeps its horizontal lanes; they drop off the left edge of
  the playing song's line instead of splitting after its title. **His likely Duo use is open and
  in landscape** (Rafa, 2026-12-02), which gets the wide layout, the same as the iPad; upright and
  closed stay supported.

## It learns: the more he plays, the better he gets (Rafa, 2026-12-02)

The thread through every phase. Each time he uses it, it keeps what he did and how it went, and
gives it back to him, so his own history makes him a better DJ.

| What it keeps | What he gets back | Phase |
|---|---|---|
| Every song he plays, when, and from which song | Times played, last played, played tonight, on search and the song page | 2 (the sketch already counts taps) |
| Every transition he takes | "Used 3×" on each line; the lines he actually uses rise to the top of play mode | 2 |
| One tap after a transition: worked or rough | A worked rate per line; rough lines sink, and a recipe that keeps going rough is flagged to rework | 2 |
| Sets he played before the app | The same history, back-filled from Rekordbox | 3 |
| What he skips and what he searches for mid-set | Gaps in his crate: songs he reaches for that have no good line yet | 3 |
| All of the above | A short report after each practice set: what worked, what to practice, which songs he leans on too much | After the prototype |

Rules: the feedback is one tap at most and never interrupts a mix; it suggests, he decides, as
with everything on his map; and the history is his, kept on his Mac.

## Phase 1: library and map

Simple on purpose. No recipes, no play mode.

- Opens with a sketch of both screens in the look above, running on the iPad Pro, with the
  play-mode lines moving to a fixed tempo so he can judge the motion before anything is built.
  **Built 2026-12-02:** `apps/web/sketch/`, served by `apps/web/serve.py`. Real song names and
  mashup pairs from his file names; genres, most BPMs and all recipe steps are placeholders. A tap
  on the beat dots lines the motion up with music he is playing. Rafa's first reaction: yes to the
  look; play mode made horizontal with a wave, the map made into bubbles, artist and BPM on the
  next songs, and a search bar, all rebuilt the same evening. Third pass the same night: album
  covers and artist photos everywhere, and the Song page with a play log behind it. He tests it
  on the Mac next.
- The song page, fed by the real library: numbers from Rekordbox (BPM, key), versions from the
  file reading, lines from the map.
- Read the Rekordbox library (songs, BPM, key, cue points, playlists).
- Read the remix and mashup folders.
- Sort every file into **songs** (the composition) and **versions** (a file: original, remix, edit,
  mashup, full mix). A version points at every song inside it.
- Search: type "Me Rehúso", see every version that contains it, by kind.
- A screen to fix what was read wrong: merge two songs, split one, tag a mix's tracklist.
- The map: canvas with his style groups; drag songs on, draw a line between two.
- A mashup of two songs appears as a ready-made line between them.
- Opens in the iPad's browser from the Mac, same wifi.

**Done when:** he has said yes to the sketch, "Me Rehúso" lists every file he owns that has it,
and 30 songs sit on the map with lines he drew.
**From Rafa:** a yes on the sketch; then relink Rekordbox's tracks to `~/Music/DJ/Rekordbox
library` and File, Export Collection in xml format (about 10 minutes together), which he does once
the sketch works (his call, 2026-12-02); then his time arranging songs. Folders, devices (iPad Pro,
iPhone Duo) and controller (DDJ-FLX4) are settled.

## Phase 2: recipes and play mode

- A recipe on each line: out marker, in marker, numbered steps in his controller's words (pad,
  jog, fader, loop), a note, and the link to the clip it came from.
- Play mode, the branch view (see "The look"): tap the song that is playing; its lines fan out to
  where he can go, best first; pick one; see its steps.
- The beat line: the iPad's microphone finds the beat and the lines move with it; a tap on a
  downbeat is the fallback, pulsing at the song's Rekordbox BPM. The iPad gives a page its
  microphone only over a secure connection, so a certificate is installed on it once (about 10
  minutes).
- The play log: every tap is kept with its time. Search and play mode show "played 2 hours
  ago"; songs already played tonight are dimmed.
- Sets: tonight's log is saved as a set he can look back at and turn into a path on the map.

**Done when:** he plays a 30-minute practice set from the iPad, 10 lines have recipes he has
tried, search tells him what he already played, and the lines stay on the beat through a whole
song without a tap.
**From Rafa:** a spoken minute per recipe for the first few, so the wording of the steps matches
how he thinks about the controller.

## Phase 3: wired into the gear

- **Hot cues back into Rekordbox:** each recipe's markers become hot cues on the pads; a path on
  the map becomes a playlist.
- **Now playing without a tap:** an experiment, three routes tried in this order.
  1. Read Rekordbox's own play history on the Mac. Likely works, likely lags by about a minute.
  2. Listen to the controller alongside Rekordbox (play, cue and fader moves) to know which deck
     is live. Tells the deck, not the song, so it sharpens route 1.
  3. Match the sound coming out of the Mac against his own files.
  4. Read the playing track and its exact beat from Rekordbox's memory, as the open-source
     rkbx_link does. Would replace both the tap and the mic. On 2026-12-02 its Mac support listed
     only Rekordbox 7.2.8 and he runs 7.2.14; each Rekordbox update can break it. Watched, not
     installed: `docs/research/beat-sync-2026-12-02.md`.
  The tap stays as the fallback whatever happens.
- **No wifi:** the tablet reaches the Mac over its own hotspot or a cable, or keeps a copy.
- **Rekordbox's past history in:** sets he played before the app existed count as played.

**Done when:** he plays a set without touching "now playing" and the pads light up on the recipe's
beats.

## Phase 4: crate partner

- Follow a list of SoundCloud creators. "Check DJ X for new remixes" lists what is new since the
  last look, with which of his songs each one contains.
- Fetch what the creator offers: the track's own download button, or the free-download link in its
  description. Gates that ask for a follow or a repost open for him to click through.
- Tracks with no download: shown with the buy link, or added to a SoundCloud playlist that
  Rekordbox can play directly with a SoundCloud Go+ account.
- Every fetched file is named, filed under its songs, and placed in a Rekordbox import folder.
- Paste a TikTok or SoundCloud link on a line and get the recipe drafted for him to fix.

**Done when:** one request about one creator ends with the new files in the library, linked to
their songs, without him renaming anything.

**The line on SoundCloud to MP3 (Claude):** the roadmap does not include ripping the stream of a
track the creator has not put up for download. It breaks SoundCloud's terms, it copies music the
creator chose not to give away, and the stream is low quality next to a real download (128 kbps,
from memory), which shows on club speakers. Most DJ mashup creators do post a download, so the
allowed route covers most of what he wants. His to push back on.

## Phase 5: plays from the phone (Rafa, 2026-12-02, very long term)

- His library downloaded onto the iPhone; a set of his own transitions queued; the phone plays it
  out over aux, doing the mixes he mapped, with no controller and no mixing by hand.
- This is the one phase where the app plays audio. Until then it plays none, as decided.
- Builds on everything before it: the recipes become instructions the phone carries out itself.
  Not planned in detail; no estimate.

## Later, unplaced

- Other DJs' maps and transitions on one shared map.
- Suggested lines from tracklists of recorded sets.
- **Make his own mashups in plain English** (Rafa, 2026-12-02): pick two songs on the map, say what
  he wants ("this vocal over that beat, switch at the chorus"), get a file back in the library. No
  product does this from real recordings today; the buildable form is Claude scripting stem
  splitting, tempo and key matching on the Mac. Read of the tools, free and paid:
  `docs/research/mashup-tools-2026-12-02.md`.

## Calls made for him

1. The prototype line sits at the end of phase 2, not phase 1.
2. Phase 1 has no recipes and no play mode.
3. "Now playing" is a tap until phase 3.
4. It is a page the Mac serves, not an app installed on the tablet.
5. SoundCloud downloads only where the creator offers one.
6. Gear before crate (phase 3 before 4).
7. The repo is `~/code/dj-map`, created 2026-12-02. Rafa named the product **Another Round** the
   same day, "for now": "Otro Trago" (Sech, Darell) in English, the way Boyd titles his remixes.
   The GitHub repo was renamed to `another-round` the same day; the local folder stays `dj-map`
   for now.
8. ~~The map is arranged by hand; the app suggests no positions.~~ Replaced by Rafa 2026-12-02:
   the app places songs by relatedness (artist, year, BPM; an embedding once it lands) and his
   drags win. It still suggests no lines in phases 1 and 2.
12. Covers come from Deezer, not Spotify: no account needed, same artwork.
13. The learning feedback is a single tap after a transition, worked or rough; nothing more
    during a set.
9. The motion sketch opens phase 1; the lines follow the real beat only in phase 2, with play mode.
10. On the map, outside play mode, the lines are still.
11. File names with broken accents (94 files, such as "Me Reh£so" and "Luigi Beltr†n") are shown
    fixed in the app; the files keep their names so Rekordbox does not lose them.
14. Public on GitHub (Rafa's call, 2026-12-02, for his portfolio): `rafael-sanchezf/another-round`. In:
    code, docs, tests, the song list and remixer spellings. Out: everything in `data/`, and
    `server/names/overrides.txt`, which quotes his file names as they sit on disk. No license
    file yet, so all rights are reserved until he picks one.

## Risks

- **Messy file names:** how the songs inside a mashup get read. Most name both songs; the rest
  need a tag from him or audio matching later.
- **Pre-made mixes:** no tracklist, no contents. He pastes one, or the mix shows as one block.
- **Now playing:** Rekordbox offers no official way to ask what is on a deck when driven by a
  controller. Phase 3 is an experiment and may end at "about a minute late."
- **Writing into Rekordbox:** through its import file, a few clicks each time, not live.
- **SoundCloud access:** whether its developer access is open to new apps is unchecked.
- **Upkeep:** the map is only as good as what he adds. Adding has to take seconds.
- **Beat from the mic:** a loud room, or salsa and merengue with no hard kick, may lock less
  cleanly than reggaeton. Knowing the song's BPM leaves the mic only the beat's position to find,
  which helps; the tap stays.

## Where the music is (moved 2026-12-02, on Rafa's yes)

Rekordbox 7 is installed, library last changed 2026-07-13, 277 analysed tracks.

| Where | Audio files | What |
|---|---|---|
| `~/Music/DJ/Rekordbox library` | 243 | Was `~/Desktop/Remixes Spotify`, the folder Rekordbox plays from. Rekordbox needs its tracks relinked to this path once. |
| `~/Music/DJ/New, not in Rekordbox` | 255 | Was in `~/Downloads`: 14 pack folders, and 127 loose songs now in `Singles/` |
| `~/Music/Music/Media.localized/Music` | 7 | What is left of the Music app's library: songs with no copy in `~/Music/DJ` |

- 88 byte-for-byte duplicates went to the Trash (2.26 GB), each checked against the copy that stays;
  58 of them were Music app copies of Rekordbox's files, so the Music app lists those songs with no
  file behind them.
- Every change is logged old path to new path in `data/music-moves-2026-12-02.csv`; the plan it
  ran from is `data/music-plan-2026-12-02.json`.
- 287 more Music app files went to the Trash on Rafa's yes the same day (2.0 GB): identical sound
  to a file in `~/Music/DJ`, different label, each pair re-checked first. The Music app now lists
  345 songs with no file behind them. The list is `data/duplicates-to-review-2026-12-02.md`.
- Left alone: 13 voice recordings and the pack zip files in `~/Downloads`, game sounds under
  `~/code/gamedev`, Zoom audio, Rekordbox's sampler sounds.
- **Rechecked 2026-12-02, evening:** the three counts hold. Rekordbox is 7.2.14 and its library
  was last changed 2026-07-13, so its tracks still point at the old Desktop folder and need
  relinking before he plays or exports. No XML export exists yet. Rekordbox lists 277 tracks
  against 243 files in its folder; the export will show where the other 34 point. "Me Rehúso" is
  in 7 files under three spellings, none of them the plain original.

## How it is built

`ARCHITECTURE.md`: the planned stack, the tables, and how Rekordbox is read and written.
