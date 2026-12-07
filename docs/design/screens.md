# Screens

The two screens as sketched in chat on 2026-12-02. Rafa's reaction: "You captured exactly my
idea." A sketch, not a spec: sizes, colors and wording are open.

## Home: the map

- A 2D canvas. Style groups are dashed regions with a label (Reggaeton, Merengue, Salsa in the
  sketch; his full list adds trap, old school, new school).
- Each song is a pill with its title, placed by him inside a group.
- A line between two songs means one goes well into the other. Lines cross between groups.
- The selected song is highlighted; so is the line to the song he is looking at, with a small
  label for its recipe ("3 steps").
- A mashup he owns sits on the line between its two songs as a small tag in a second color:
  a ready-made link.
- Legend, two entries: selected song and its recipe link; a file he owns that already joins two
  songs.

## Second pass (Rafa, 2026-12-02 night), built in `apps/web/sketch/`

- **Play mode is horizontal.** The playing song's title sits on a horizontal line, artist, BPM and
  versions under it. Played songs sit further left on the same line, fading. The line splits into
  lanes, one per next song, each title on its lane with artist and BPM under it. The selected lane
  lists its steps. On each beat a wave leaves the playing song and runs down the line into the
  lanes; beat 1 is bigger. Replaces the fan of branches below.
- **The map is genre bubbles** around the color wheel. Inside a bubble, songs by the same artist
  sit together, then songs from close years, then close BPMs. Drags stick.
- **Search bar** at the top of both screens.

## Third pass (Rafa, 2026-12-02 night)

- **Album covers and artist photos** on every song: a cover beside each title in play mode
  (sitting on its line, so lanes start with a thumbnail), a round cover inside each map pill, the
  artist's photo beside the playing song's artist, covers in search results and on the map card.
- **Three screens, switched top left: Map, Play, Song.**
- **The song page:** big cover, title, artist; BPM, key, year, length, album; his history (times
  played, last played, played tonight); versions he owns; songs it goes into, most used first,
  each with its cover, artist, BPM, how (steps or mashup) and "used N×"; "More online" waiting for
  phase 4. Tapping a song in "Goes into" opens its page.

## Fourth pass (Rafa, 2026-12-02 night)

- **Focus view.** Tapping a lane no longer advances. The other lanes fold away, the line lifts and
  runs straight from the playing song into the chosen one, and under it: BPM from and to with the
  gap, the style change, "How to mix in" (his steps, or the mashup to play), suggestions marked as
  such, "Mashups and versions" he owns, and "Or instead" (three other next songs, closest in tempo;
  tapping one focuses it). Pinned at the bottom: "All options" and "It's playing", the only way the
  set moves on. On a phone the same view stacks under the playing song.
- **Mashup covers.** A mashup shows both covers in one tile: the first song bottom left, the second
  top right, split by a wavy seam (default), a straight diagonal, or a soft fade; the switch sits in
  the focus view while he compares. Used on mashup lanes, in the focus view and on the song page.

## Fifth pass (Rafa, 2026-12-02 night)

- **Double tap plays.** The "It's playing" button is gone; a double tap on a song (a lane, the
  focused song, or a song in the cloud) says it is playing now. A single tap opens or closes focus.
- **Lanes show no steps.** Title, artist and BPM only; how to mix in appears in the focus view.
- **Cloud view**, switched with Lanes at the bottom right. Many songs float on both sides of the
  playing song's line (below it on a phone), cover and title only, nearest the line fitting best.
  Solid: his lines and mashups. Dashed ring: a guess. Songs played tonight are dimmed. Tap to
  shortlist (numbered, with a thin thread to the line); "Compare" turns the shortlist into lanes,
  with "Shortlist of 3 · Show all" to go back to every option.
- **Focus view order** (Rafa, same night): "Mashups and versions" first, then "How to mix in"
  with its suggestions. "Or instead" is gone; picking a different song is what the lanes and the
  cloud do. How to mix in moves back to the top once the steps are trusted.
- **Honesty about placeholders.** Steps Claude wrote carry a "sample steps" tag; songs with no line
  yet say "No line between these two yet". See `ROADMAP.md`, "Where the next songs come from".

## Map v2 in the sketch (Rafa picked map v2, 2026-12-03)

- **His genres, from the server**, in wheel order with their names ("EDM/House", "Gringada",
  "Merengueton") and colors. Reggaeton is a river around the wheel from old school (bottom, 2002)
  to new school (top, 2024), its color shifting along the way; each end is labelled with its era.
  The other genres are the server's bubbles, fixed: dragging a song no longer reshapes them.
- **English switch**, bottom left on the iPad (across from the song card), bottom right on a phone.
  Off by default and remembered on the device. Off hides songs at least half English, the
  Gringada bubble and lines touching hidden songs; the count says how many are hidden. Hidden
  songs keep their spots, so turning it on moves nothing.
- **Search still finds English songs**, tagged "English, hidden" on the map; choosing one shows it
  and its lines while it is selected. Play mode's lanes show any song. The Cloud leaves out English
  guesses but keeps his own lines and mashups, so it never drops a song the lanes show.
- **Names like a road map** (Rafa, 2026-12-03: "it doesn't show every single name… a limited
  number of handpicked ones… plus a couple logos"). At any zoom, a few songs get their title, some
  more their cover, and the rest are small dots in their genre's color. On the iPad's whole map: at
  most 16 titles and 29 covers, about 315 dots; a phone about a third of that; zoomed in, up to two
  and a half times as many, as room allows. Who gets a name: the selected song first, then the
  songs it goes into, then how much a song matters to him (his lines, plays, files, mashups). No
  name ever overlaps another, the song card, or a genre name. Names keep one size on screen at any
  zoom, and what showed keeps a head start so names do not flicker while he pans. Songs with no
  cover get a dot, never a blank disk. Proposed, waiting on his reaction.
- **Song card:** a song between two genres names both ("Reggaeton / Pop"); with no release year,
  the era the model placed it in, marked "around 2022".

## The fix screen (built 2026-12-03, phase 1)

Fixing by hand what the name reader got wrong. Inside the Song tab, opened with **Fix** beside
"Play from here" on a song page, so the three screens stay three. `apps/web/sketch/fix.js`.

- **Left, "Needs a look":** the 152 files the name reader was unsure of, grouped by why: sets with
  no tracklist (2), which song is this (102), a song with no artist, check how it was read. Two
  files with the same name say which folder each sits in. A second tab, **Your fixes**, lists every
  fix newest first, each with Undo.
- **Right, a file:** what the name reader was unsure of, quoted; the songs in it (for a set, its
  tracklist in order), each with move up or down, remove, "It's a different song" and "Fix this
  song"; a search to add a song; what kind of file it is (original to other). Songs are staged and
  saved with one button; the kind saves on tap. **It looks right now** clears the note and opens
  the next file.
- **Right, a song:** title, artists, year and genre (saved with one button); its files, tap one to
  fix it, tick some to split them off into another song (one already in the library, or a new one
  named on the spot); and "Same song as another?", a search and a confirm to merge.
- Every fix goes to the Mac at once, is kept through every re-import, and shows a toast with Undo.
  The map and play mode were built before the fix, so they are drawn again from the Mac when he
  goes back to them.
- Phone: the list or the file, one at a time; "Needs a look" in the top row goes back to the list.
- Not yet: a song not in his library cannot be added to a set's tracklist (the server only takes
  songs it knows); naming one inside a file works through a split.

## Play mode, revised: the branch view (Rafa, 2026-12-02 evening, replaced the same night)

Chosen from three layouts drawn in chat. Replaces the three columns below.

```
 played          NOW PLAYING              NEXT
                                   ╭━━━━ Yonaguni
 Dakiti · Tusa ── ME REHÚSO ━━━━━━━╋──── Give Me Everything
  (dim)           7 versions       ╰──── Ley Seca

 1. Loop the last 4 beats at the out marker
 2. Start deck 2 from pad 1
```

- Now playing on the left: title, artist, how many versions he owns.
- Its lines fan out to the right, one per next song, best on top. The top one is open with its
  numbered steps. A mashup option reads "Mashup, play the file".
- Songs played tonight trail off to the left, dimmed.
- The lines out of the playing song pulse and flow to the beat of the music. Each line carries the
  colors of its two songs' styles.
- Extremely clean and colorful, dark background, big text, no typing. Drawn for the iPad Pro.
- Color is a spectrum by genre (Rafa, 2026-12-02): one wheel, cool to warm. On the map the genre
  columns run along it left to right, so the map itself reads as a spectrum.
- On a narrow screen (iPhone, Duo closed) play mode turns 90 degrees: now playing on top, the
  lines fall down to the options listed beneath.
- Built as a running sketch the same day: `apps/web/sketch/`. Waiting on his yes.

## Practice and play: the timeline (morning sketch, replaced)

Three columns, left to right.

1. **Played:** the songs already played tonight, small and dimmed.
2. **Now playing:** one card. Title, artist, and a line with how many versions of the song he owns
   ("4 versions in your library").
3. **Where you can go next:** options, best first.
   - The top option is open: song, style, and the numbered steps of its recipe ("Loop the last 4
     beats at the out marker", "Start deck 2 from pad 1", "Cut the bass, swap on the chorus").
   - A mashup option reads "Mashup, play the file".
   - Other options are one line each: song, style, number of steps.

## Added after the sketch (not yet drawn)

- Search: a song lists every version that contains it, by kind.
- "Played 2 hours ago" on search results and on play-mode options; songs played tonight are dimmed.
