# Architecture

Planned on 2026-12-02, before any code. Everything here is from memory and is checked in phase 1;
when a line is verified or changed, say so with the date.

## Shape

```
Rekordbox 7 (laptop screen)          iPad Pro browser
        |  export file                     ^
        v                                  |  same wifi
   server/  on the Mac  ----------->  apps/web
   importers, database, Rekordbox      map and play mode
   in and out
        |
     data/   library database, exports, play log (never committed)
```

One small server on the Mac owns the database. The tablet opens a page that server sends. Nothing
runs on the tablet except the page.

## Stack (planned)

- **Server:** Python. Rekordbox's library tooling (pyrekordbox) and the later audio work (stem
  splitting, tempo and key) are Python, so one language covers every phase.
  Checked 2026-12-02: the Mac has Python 3.15.2, uv and Node 26; pyrekordbox is not installed.
  Pin the server's Python with uv to a version pyrekordbox supports.
- **Database:** SQLite, one file in `data/`.
- **Front end:** a web page drawing the map and play mode on a canvas, at the iPad Pro's 120 Hz.
  One line drawing serves both screens; it moves only in play mode. Library choice is made in
  phase 1 after the sketch runs on the iPad. Layouts for three shapes: wide (iPad, Duo open on its
  side), near square (Duo open upright), narrow (Duo closed, iPhone).
- **The sketch (2026-12-02):** `apps/web/sketch/`, plain JavaScript modules and one canvas, no
  build step. `apps/web/serve.py` serves it on port 8420 with caching off, so an edit shows on the
  iPad on reload. From memory, unchecked: Safari may hold a page to 60 frames a second unless a
  setting allows more; check on his iPad.

## The beat line (phase 2)

- **Tempo:** the playing version's BPM from the Rekordbox export.
- **Where the beat falls:** the page listens through the iPad's microphone and finds the kick.
  Knowing the tempo leaves only the beat's position to find. Fallback: a tap on a downbeat.
- **Secure connection:** iPad Safari gives a page the microphone only over HTTPS (from memory, the
  standard browser rule), so the Mac serves the page with a local certificate the iPad trusts,
  installed once.
- **From Rekordbox itself (searched 2026-12-02):** Rekordbox's Ableton Link support syncs its decks
  to Link; nothing found says it shares its own deck's beat, and users ask for that, so Link is not
  a source. rkbx_link reads the beat and the track from Rekordbox's memory; its Mac support listed
  only 7.2.8. `docs/research/beat-sync-2026-12-02.md`.

## Tables

| Table | Holds |
|---|---|
| `song` | The composition: title, artists, style group |
| `version` | A file he owns: path, kind (original, remix, edit, mashup, mix), BPM, key, Rekordbox id |
| `version_song` | Which songs a version contains; for a mix, also the position |
| `link` | Song to song: "goes well into" |
| `recipe` | On a link: out marker, in marker, steps, note, source URL |
| `placement` | Where a song sits on the map: x, y, group |
| `play` | A version played, when, in which set, and the song it came from (the transition taken) |
| `feedback` | One tap after a transition: worked or rough, with the time; feeds the learning loop |
| `art` | Per song: cover file, artist photo file, length, source track id (Deezer) |
| `correction` | What he fixed about how a file was read; wins over any re-import |

## Artwork

`apps/web/fetch_art.py` fetches each song's album cover and artist photo from Deezer's public API
(no account) into `data/art/`, keyed by the library's song ids, reading the song list from
`/api/library`; `apps/web/serve.py` serves them at `/art/`, and the placement model's
`data/layout/neighbours.json` at `/layout/neighbours.json` (read only). Only the title and artist
name leave the Mac. Later, fetching can move behind the library server and fill the `art` table.
`docs/research/artwork-2026-12-02.md`.

## The sketch and the library server

The page (port 8420) reads and writes the server (port 8421, same host) through `data.js`:
`/api/library` at load, `/api/songs/{id}` for a song's files, `/api/search`, `PUT
/api/placements/{id}` on a drag (positions 0 to 1; the map draws them in a 1600 by 1200 world),
`POST` and `DELETE /api/links` for his one-way lines, `GET` and `POST /api/plays` for the play log.
With the server down it uses the sample in `data.js` and says so on the map.

Map v2 (2026-12-03): `/api/library` also carries `map` (genres in wheel order with name, hue and
`english_only`; `english_cutoff`; `wheel`; `bubbles`, reggaeton's being a river with its timeline),
and each song its `english` share, `between` genre and `era`. The page takes its genre list and
colors from it; with no `map` it falls back to the old style names. The English switch is kept in
the browser (`djmap.sketch.english`), not on the Mac. `/layout/neighbours.json` serves
`neighbours-v2.json` when it exists. `?api=http://host:port/api` points the page at another server
for testing.

A mashup is a `version` with two rows in `version_song`, so it shows up as a ready-made link
between its two songs without a `link` row.

## Rekordbox

- **In:** `rekordbox.xml` from File, Export Collection in xml format. Songs, BPM, key, cue points,
  playlists.
- **Out (phase 3):** the same XML shape with `POSITION_MARK` hot cues and playlist nodes, loaded
  through the rekordbox xml bridge in Preferences. He loads it; nothing is written into Rekordbox
  directly.
- **Live history (phase 3):** `master.db` is an encrypted SQLite file (SQLCipher) that pyrekordbox
  can read. Read from a copy, never the original.

## File names to songs

A model pass reads each file name and its tags into songs and a kind. Its guesses are suggestions;
`correction` rows are the truth.

## Controller (phase 3)

The DDJ-FLX4 (confirmed by Rafa, 2026-12-02) is a MIDI device. macOS lets a second program listen to the same
device while Rekordbox uses it, which gives play, cue and fader moves but not the song on a deck.

## SoundCloud (phase 4)

Track fields `downloadable`, `download_url`, `purchase_url`. Whether developer access is open to
new apps is unchecked.
