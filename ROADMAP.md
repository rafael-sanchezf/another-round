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
  format, trap, new school, reggaeton, old school, salsa, merengue; his to reorder. Replaced the
  same night by his own genre list, below.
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
  **Built 2026-12-02, night (v1):** every song scored on genre mix, year, BPM, energy, mood, scene
  and artist. "Nearest" is measured on all of them; 2D is only the drawing (Rafa: "it just has to
  be 2D in the front end"). `docs/research/map-layout-2026-12-02.md`, `data/layout/`.
- **The genres are his words, and they change as the library grows** (Rafa, 2026-12-02, after
  the v1 map). The list lives in config, not in code; a new genre is one line and a re-score.
  Starting list: Reggaeton, Trap, Merengueton (Chino y Nacho, Joey Montana), Merengue, Bachata,
  Salsa, EDM/House, Gringada (English pop and hip-hop), and Pop: Spanish pop earns its place
  (his examples: Aitana's "Superestrella" and Quevedo's "Gran Vía", very poppy with some
  reggaeton). Every song and every version is scored on how much it adheres to each genre, so
  songs like those sit between Pop and Reggaeton. **English is its own world** (Rafa,
  2026-12-02): he plays mainly Spanish music, so Gringada and EDM/House form an English side the
  map can toggle off. Whether English stays a genre or becomes only a toggle is open. "New school" and
  "old school" are not genres: they are eras of reggaeton, which is drawn as a timeline from old
  to new, its newest end gathered in one corner. The AI scores each song's share of every genre
  and the wheel order comes from the data; he can override it.
  **Picked 2026-12-03: the app draws map v2 with English.** All 448 songs are laid out together;
  English songs (English share 0.5 or more, 88 today) and the Gringada bubble are hidden by default
  behind an "English" toggle and keep their spots when shown. Chosen over a Spanish-only layout,
  which looked cleaner but kept fewer true neighbours (22% against 27%). Gringada stays a genre
  for now. v1 stays one setting away in the library server. EDM/House stays on the map with
  English off (Rafa, 2026-12-03): only its English songs hide, so its bubble keeps 9 of 64 today.
- **Versions are scored, not only songs** (Rafa, 2026-12-02). A remix sits on a spectrum: a Boyd
  house remix of a reggaeton song is part reggaeton, part EDM/House. Whether a song's versions sit
  together or apart on the map is open ("maybe both"); first try: the song where its original
  sits, its versions as satellites pulled toward where they really sound. If 2D cannot show it
  well, the full picture stays in the back end and the screen shows the best slice of it.
- **Album covers and artist photos** (Rafa, 2026-12-02) on every song: map pills, play mode,
  search, the song card and the song page. Source: Deezer's public API, no account, the same
  official artwork as Spotify; cached on the Mac in `data/art/`. Spotify's own API is the
  alternative if he wants it, at the cost of a developer app on his Premium account.
  `docs/research/artwork-2026-12-02.md`.
- **Mashup covers show both songs** (Rafa, 2026-12-02): the first song's cover bottom left, the
  next song's top right. Three seams to choose from in the sketch: a hard wavy line (default), a
  straight diagonal, a soft fade. On mashup lanes, in the focus view and on the song page.
- **One tap looks, a double tap plays** (Rafa, 2026-12-02). A single tap on a next song opens its
  focus view: the line runs straight into that one song, and under it, in this order, every
  mashup and version he owns that helps, then how to mix in (his recipe, or "play the mashup")
  with a suggestion from the tempo and style gap. Mashups come first until the steps are trusted;
  then how to mix in moves up (Rafa, 2026-12-02). No list of other songs to go to instead: that is
  what the lanes and the cloud are for. A double tap on a song says it is playing now; there is no
  button for it. How to mix in shows only in the focus view, never on the lanes.
- **Cloud view of play mode** (Rafa, 2026-12-02), switched with Lanes at the bottom right. With a
  real library four lanes are not enough, so the cloud shows many songs (28 on the iPad, 16 on a
  phone) floating around the playing song's line, cover and title only. The closer to the line,
  the better the fit. His own lines and mashups sit nearest and are solid; every other song is a
  guess, drawn with a dashed ring. Tap songs to shortlist them, then Compare: the lanes show only
  the shortlist, and from there the focus view as usual. Double tap plays, as everywhere.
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
| His Spotify playlists and listening history, read only (Rafa, 2026-12-02) | What each playlist is for ("after party", "warm-up") becomes extra dimensions in each song's map scores; songs that share playlists count as related; draft sets from a playlist | Once his Spotify data export arrives |
| What he skips and what he searches for mid-set | Gaps in his crate: songs he reaches for that have no good line yet | 3 |
| All of the above | A short report after each practice set: what worked, what to practice, which songs he leans on too much | After the prototype |

Rules: the feedback is one tap at most and never interrupts a mix; it suggests, he decides, as
with everything on his map; and the history is his, kept on his Mac.

## Where the next songs come from: placeholders today (Rafa, 2026-12-02)

Rafa's note: the options after a song are Claude's guesses for now, not facts, and are built from
real data over time. What the sketch shows today, and how much to trust each piece:

| In the sketch | Where it comes from | Trust |
|---|---|---|
| Mashup lines (Me Rehúso to Yonaguni, Give Me Everything, Ley Seca...) | Mashup files he owns: the file name pairs the two songs | Real files; says only that a DJ made that pair |
| Drawn lines with steps (Me Rehúso to Déjala Que Vuelva, Dakiti to Me Rehúso, Ojitos Lindos to Dakiti...) | Claude made them up to fill the sketch | Placeholder. Steps are marked "sample steps" |
| The order of the lanes | A fixed rule: drawn lines, then mashups, then songs played tonight | Placeholder |
| "Suggested" tips in the focus view | Rules of thumb from the BPM gap and a genre change | Generic, labeled as suggestions |
| Songs in the cloud beyond his lines | Same artist, close year, close BPM, neighboring genre | A guess, drawn dashed |

What replaces them, most trusted first:
1. **His own lines and feedback:** what he drew, used, and marked worked (see "It learns").
2. **Real DJ sets:** pairs that follow each other in tracklists of sets on SoundCloud, YouTube and
   Mixcloud, and on 1001Tracklists, weighted toward DJs he follows.
3. **Mashups and transition edits that exist:** a creator who made "A x B" is evidence the pair
   works (the crate partner finds them, phase 4).
4. **Clips he saves:** TikTok and Instagram transition videos pasted on a line (phase 4).
5. **The music itself:** tempo, key and energy, only to break ties.

Every option will say where it came from: his line, a mashup file, "in 4 DJ sets", or a guess.

**At scale (research, 2026-12-02):** his clips are the taste signal, not the dataset; the volume
comes from other DJs' full sets. Mixcloud's API gave no tracklist for 0 of 16 Latin shows checked,
so the sources left are YouTube tracklists and naming songs in a set's audio against his own
files. Claude's call, his to overrule: no downloader in the repo; the Mac listens to a set as it
plays instead. Next step proposed, not started: a one-evening pilot on 20 YouTube sets.
`docs/research/learning-transitions-2026-12-02.md`.

## Mixing steps that actually help (Rafa, 2026-12-02)

Rafa's read, as a beginner: the steps today ("loop the last 4 beats at the out marker, start deck
2 from pad 1, cut the bass, swap on the chorus") are too generic to help. Kept as they are for now;
the goal is steps built for the two actual songs that also say why this way is better:
- **From the songs themselves:** Rekordbox's beat grid and cue points, where each song's phrases
  start and end (intro, verse, chorus, outro; Rekordbox analyses phrases, from memory, to check),
  key compatibility, and what plays in each section (vocals or drums only).
- **Timed and concrete:** "At 2:48, when Me Rehúso's last chorus ends, start Déjala Que Vuelva from
  hot cue A, its 16-bar drum intro. Fader up over 8 bars. Swap the bass at 3:04."
- **With the reason:** "9 BPM apart is too far to blend, but Déjala opens on drums only, so it can
  sit under Me Rehúso's outro without clashing. Better than a hard cut here."
- **Learned:** the worked-or-rough tap after each transition, and what DJs did with the same pair
  in recorded sets, sharpen the steps over time.
- **Phase:** phase 2 builds the first targeted steps once the Rekordbox export is read; the phrase
  and key work may need phase 3's deeper Rekordbox reading.

## Mixgraph is the model, rebuilt for Latin (Rafa, 2026-12-03)

Rafa's call after the research: Mixgraph (mixgraph.io, a UK set planner for iPhone, Android and
web, launched April 2026) is the product to follow, rebuilt for Latin open format. Personal tool
first; whether it is ever released is open. Reports: `docs/research/reports/Music maps and DJ
transitions.md` (the field and every competitor, 2026-12-02) and `docs/research/reports/Mixgraph
teardown and Latin fit.md` (Mixgraph in depth, 2026-12-03; its engine read from 12 public track
pages without an account, a sample, not a spec).

**What Mixgraph is:** one 0 to 100 "chemistry" score for every ordered pair of tracks, with a
one-line reason, on every screen: a set builder, a live next-track mode with energy directions,
and a weekly discovery pack. Underneath: a hand-tuned rule table over a 479,000-track catalogue
built from store metadata, mixing notes stitched from stock phrases, and ratings pooled across
all users (about one per account). Free, Lite $3.99 a month, Pro $9.99 a month, a $5.99 pass
for 72 hours.

| | Mixgraph | Another Round |
|---|---|---|
| What it scores | A shared catalogue; his own files are a paid beta add-on | His library, versions and mashups, on his Mac |
| What it tells him | Whether a pair works, in stock phrases for no controller | How: timed DDJ-FLX4 steps for that pair, with the reason |
| Tempo | Looks about 3 BPM either side of the stored tempo; reggaeton and salsa sit at about 96 and about 165 and never meet | Felt tempo, half and double time folded together; a tempo jump is a move, not a miss |
| Genre | "Latin" is one genre: merengue into reggaeton costs nothing | His own genres and which ones sit close |
| Learning | Pooled across users; nothing shows it reorders one DJ's list | Only his plays and taps, kept on his Mac |
| Latin coverage | 319 reggaeton tracks against 45,896 techno; no salsa, merengue or bachata page | The whole point |

**Mirrored as it is:** a number and a one-line reason for every option, energy directions,
backups per slot in a planned set, a rating after each transition, a recap after each set, and a
log of what each suggestion showed.

**What it adds to the plan** (Claude's proposals from the teardown, his to cut):
1. **A Latin fit score** per directed pair, set by the best move the pair allows: blend, cut,
   echo-out, acapella, bridge edit or mashup. It orders the lanes and the cloud until his own
   lines and taps outweigh it. The reason line and the recipe come from the same move ("Cut on
   the coro, 95 to 126"). Which rhythms and genres blend starts as his and Claude's guesses,
   marked as guesses. Phase 2.
2. **Two tempos and a rhythm family per version:** Rekordbox's BPM, the felt BPM and which pulse
   it counts, and a family (dembow, trap, merengue, salsa, bachata, cumbia, four-on-the-floor),
   each fixable by him on the fix screen. Phase 1.
3. **Vocal windows and section marks** per version (intro, coro, montuno or jaleo, outro), by
   hand first, then from stems split on the Mac. Each recipe gets "common mistakes" and "best
   moments". Phase 2.
4. **Four energy directions** in play mode, one tap each (Build, Steady, Ease, Switch), that
   reorder the lanes. Phase 2.
5. **A log of what each suggestion showed** (scores, move, source, lane position), joined to every
   double tap and worked-or-rough tap, so the scoring can later be refit on his own data. Phase 2.
6. **Set mode borrows Mixgraph's Flow Builder:** rescore each neighbouring pair when he reorders,
   name the weakest link and the energy shape, keep one or two backups per slot. Phase 2.
7. **The crate partner brings a weekly pack:** remixes and edits of songs he owns, each with a
   reason, ranked by gaps in his library (songs with no way out, empty tempo bands). Phase 4.

**Needs his call** (each would change something decided):
- A small source tag or score on each lane. Lanes show title, artist and BPM only today. Claude's
  suggestion: a short source tag on the lane, the number and the why in the focus view.
- 30-second previews to hear a song before picking it. Breaks "plays no audio". Claude's
  suggestion: skip; audition in Rekordbox.
- Learning pooled across DJs. Breaks "history kept on his Mac". Matters only if it is ever
  released, and then as opt-in.
- Dembow as a genre on the wheel: about 110 to 140 BPM, the bridge between reggaeton and
  merengue or house. His genre list, his words.

Kept as decided: Mixgraph moves on with a single pick; here a single tap only looks and a double
tap plays.

**If it is ever released:** a free tier that limits options per song while the score stays free,
a weekend gig pass, web checkout for the cheap tiers, and Spanish-language search pages (Mixgraph
has none for salsa, merengue or bachata). Mixgraph's own numbers do not show a business yet:
sign-ups per month fell from about 2,700 in September to 727 in November, and its app has not
been updated since August.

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
- **Wired to the real library, 2026-12-02 night:** the sketch reads `/api/library` from the server
  on port 8421 (448 songs, 280 mashup lines) and falls back to the sample, labelled on the map,
  when the server is down. Songs sit at the placement model's positions; a drag is saved as his
  (pinned, kept by every import); "Draw a line" on a song's card saves a one-way line, deletable
  from the same card; mashup lines are read only. Double tap in play mode logs a play on the
  Mac. Search, the song page and the focus view read the server; the cloud's guesses are the
  model's nearest songs. Checked: a drag and a line both survived a reload and `djmap import`
  (test edits removed after). Sketch test taps in the browser were not copied into his real play
  history: they were sample songs, not plays.
- **Map v2 drawn, 2026-12-03:** Rafa picked map v2 (his genre list, all 448 songs on one map,
  English hidden by default behind a toggle). The sketch draws the server's genres, bubbles and
  reggaeton river with its two eras, and has the English switch; search still finds English
  songs. Checked on the iPad and phone sizes against the real server; the sample fallback still
  works. `docs/design/screens.md`, "Map v2 in the sketch".
- **Names like a road map, 2026-12-03 (proposed):** the map names only a few songs at a time
  (the ones that matter most to him, with room around them), shows covers for some more and dots
  for the rest; zooming in names more. Rafa asked for it as the map got busy; waiting on his
  reaction to the sketch.
- The song page, fed by the real library: numbers from Rekordbox (BPM, key), versions from the
  file reading, lines from the map. Done, except key: no song has one yet.
- Read the Rekordbox library (songs, BPM, key, cue points, playlists).
- Read the remix and mashup folders.
- Sort every file into **songs** (the composition) and **versions** (a file: original, remix, edit,
  mashup, full mix). A version points at every song inside it.
- Search: type "Me Rehúso", see every version that contains it, by kind.
- A screen to fix what was read wrong: merge two songs, split one, tag a mix's tracklist.
  **Built 2026-12-03:** Fix on any song page opens it inside the Song tab. It lists the 152 files
  the name reader flagged (102 "which song is this?", 2 sets with no tracklist), and fixes a file's
  songs and kind, a song's name, artists, year and genre, merges and splits, each with undo and
  kept through re-imports. Checked on a copy of his library, iPad and phone sizes.
  `docs/design/screens.md`, "The fix screen".
- The map: canvas with his style groups; drag songs on, draw a line between two.
- A mashup of two songs appears as a ready-made line between them.
- Opens in the iPad's browser from the Mac, same wifi.

**Done when:** he has said yes to the sketch, "Me Rehúso" lists every file he owns that has it,
and 30 songs sit on the map with lines he drew.
**From Rafa:** a yes on the sketch, then his time arranging songs. **Changed 2026-12-02,
night:** the library server reads a copy of Rekordbox's own database (pyrekordbox, nothing
downloaded), so the XML export is no longer needed for phase 1. All 245 of his tracks matched a
file through the move log. The relink to `~/Music/DJ/Rekordbox library` is still needed before he
plays from Rekordbox. Rekordbox has a key for 1 of 277 tracks: running its key analysis (about 5
minutes) gives the map keys. Folders, devices (iPad Pro,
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
- **Prepared sets, set mode** (Rafa, 2026-12-02): a library of sets he builds ahead, each an
  ordered list of songs (the version to play) with the recipe on every transition. He starts one
  and it walks him through it step by step. The branch view stays one tap away, so he can leave
  the plan mid-set; afterwards it shows where he left it, and he edits the set and runs it again.
  A set built ahead and a set saved from tonight's log are the same thing. Sketched before it is
  built. The library server is keeping room for `set` and `set_step` tables. Phase 3 can send a
  set to Rekordbox as a playlist; phase 5 is a set the phone plays by itself.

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

**Spotify: read, never played or ripped** (Rafa, 2026-12-02). The app reads his Spotify data to
learn how he listens; it never plays to Spotify and never downloads audio from it (copy-protected,
the same line as SoundCloud).
- Sources: his account data export (every playlist, full listening history with times and skips;
  about 5 days, up to 30 for the full history), and Spotify's Claude connector, connected
  2026-12-02. The connector searches the catalog (track, artists, album, length, cover) and, once
  signed in, reads his playlists, liked songs, top and recent plays, 20 results a call. Neither
  gives BPM or key.
- **Missing songs, kept focused** (Rafa, 2026-12-02: every liked song is far too much). Only from
  the one or two playlists he names as the ones he would DJ from, not his liked songs; only songs
  in his styles that sit near what he already owns (same artist, or among a song's nearest in the
  placement model); ranked by how many of his songs they connect to, top 25. Each comes with where
  to get it: a store, or a free download the creator offers. That list feeds the crate partner.
  **Waiting on Rafa** (2026-12-02): he cleans up his playlists first and then names them. His
  past party playlist is "Flow Tentaculo", from college in 2023: dated now and still too broad,
  so it needs trimming before it is used. Nothing to build until he says.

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
7. The repo was created 2026-12-02 as `~/code/dj-map`. Rafa named the product **Another Round**
   the same day, "for now": "Otro Trago" (Sech, Darell) in English, the way Boyd titles his remixes.
   The GitHub repo was renamed to `another-round` that day and the folder on 2026-12-03, once the
   sessions working in it were idle; `~/code/dj-map` stays as a shortcut to it.
8. ~~The map is arranged by hand; the app suggests no positions.~~ Replaced by Rafa 2026-12-02:
   the app places songs by relatedness (artist, year, BPM; an embedding once it lands) and his
   drags win. It still suggests no lines in phases 1 and 2.
9. The motion sketch opens phase 1; the lines follow the real beat only in phase 2, with play mode.
10. On the map, outside play mode, the lines are still.
11. File names with broken accents (94 files, such as "Me Reh£so" and "Luigi Beltr†n") are shown
    fixed in the app; the files keep their names so Rekordbox does not lose them.
12. Covers come from Deezer, not Spotify: no account needed, same artwork.
13. The learning feedback is a single tap after a transition, worked or rough; nothing more
    during a set.
14. On GitHub for his portfolio (Rafa's call, 2026-12-02): `rafael-sanchezf/another-round`. Made
    private the same evening until it is presentable to a recruiter; public again on his word. In:
    code, docs, tests, the song list and remixer spellings. Out: everything in `data/`, and
    `server/names/overrides.txt`, which quotes his file names as they sit on disk. No license
    file yet, so all rights are reserved until he picks one.
15. A single tap waits about a quarter second before opening the focus view, so a double tap is
    never read as two single taps.
16. In the cloud, a tap shortlists and a double tap plays; the shortlist stays until a song is
    played, so he can go back to the cloud and change it.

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
- **The Latin rules are guesses at first** (2026-12-03): no study says which rhythm families blend,
  which genres sit close, or which pulse a salsa or merengue BPM counts (sources disagree by about
  2x). The first fit score rests on his knowledge, labelled as such, and his taps correct it.
- **Crowd tracklists are hard to get** (2026-12-03): 1001Tracklists has no public API and blocks
  named bots; SoundCloud's API terms forbid scraping. Any use of 1001Tracklists waits for its
  permission. `docs/research/learning-transitions-2026-12-02.md`.
- **Mixgraph could add Latin** (2026-12-03): it already runs the same loop and could add Latin
  pages cheaply. Matters only if this is released; the defence is his library, versions and
  steps on his controller, not a catalogue.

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
