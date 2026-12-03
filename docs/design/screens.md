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
