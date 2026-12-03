# Making his own mashups: where the tools are

Quick read of 2026-12-02, eight web searches, not a full research run. Rafa's question: can he
make mashups in plain English the way vibe coding works, and what is free and paid today. Prices
are as reported by vendor pages, reviews and aggregators that day; none was checked on the
vendor's own pricing page. For idea 9 (`~/cbs/startup-ideas/IDEAS.md`), filed as a later feature in `ROADMAP.md`.

## The read

Not there yet. The pieces are solved: splitting a song into vocals, drums, bass and melody, and
matching two songs' tempo and key automatically. What does not exist as a product is the vibe
coding step: typing "Me Rehúso vocal over the Dakiti beat, switch at the chorus" and getting back
a file made from the real recordings that he can load in Rekordbox.

The market has split in two, and neither half is what he wants:
- **Tools that cut real recordings** give him a file but are driven by mouse, not by English.
- **Tools driven by English** (Suno, Udio, Spotify) generate new AI audio, and the licensed ones
  that work with real songs keep the result locked inside their app.

## Works on his own files, exports a file

| Tool | Cost | What it is |
|---|---|---|
| Fadr | Free forever tier; Plus reported at $10/month or $100/year | Browser. Stems, remix and mashup maker that syncs tempo and key. Free tier: MP3 out, 10-minute uploads. Plus: WAV, more stem types. |
| Serato Studio | Free tier with stems reported; about $9.99/month or $199 once | Beat and edit maker built for DJs; the common tool for DJ edits. |
| DJ.Studio | $99 to $209 once; stems edition $169 (one listing $199) | Timeline for building mixes and mashups. One user report of stems capped at 1 minute. |
| RaveDJ | Free | Paste two YouTube links, get an automatic mashup. No control over the result. |
| Ableton Live | Paid, price not checked | What working producers use for mashups. Steepest to learn. |
| Mixed In Key Mashup | Paid, price not found | Simple two-deck mashup editor. Not confirmed current. |
| Free stem splitters (Ultimate Vocal Remover, Demucs) plus any free editor | Free | Fully manual. From memory, not searched. |

Rekordbox 7 also separates stems itself (from memory).

## Driven by English, but not a file from the real songs

- **Suno:** has a Mashup feature that combines two songs in his Suno library, uploads up to 8
  minutes free and 30 on paid plans, Studio on the Premier plan. Reported $10/month Pro,
  $30/month Premier. It generates new AI audio; it is not a cut of the two recordings (Claude's
  understanding, not confirmed in the sources). Download and licence terms changed in September
  2026 per one source, unverified.
- **Udio "Starstruck":** licensed by Universal, Warner, Kobalt and Believe. Modes reported: Cover,
  Reimagine, Remix, Create. Nothing can be exported from the app. No launch found as of this
  search.
- **Spotify remix add-on:** announced May 2026 with Universal, later Merlin and Believe; a
  Financial Times report of 2026-10-30 says launch is aimed at the first quarter of 2027, about $4
  to $5 a month on top of Premium, unconfirmed. Lives inside Spotify.
- **Google MusicFX DJ:** generates and mixes new music from prompts. Not for existing songs.

## The closest thing to vibe coding today

- **Claude driving Ableton Live:** several open-source connectors exist (ableton-mcp and forks).
  Early. They cannot trigger exports or do stem work inside Live, and the one mashup attempt found
  (a Hacker News thread) reported bad results.
- **Claude scripting it on his Mac:** split both songs with an open-source stem splitter, read
  tempo and key, stretch and shift one to match, line up the downbeats, render a file. For the
  simple case (one song's vocal over another's beat) this is buildable now and would take a plain
  request. Untested; the result would need his ear and a few rounds. This is the form the feature
  would take inside the transition map, since the map already knows which pairs he wants.

## Sources

- https://www.zipdj.com/blog/mashup-makers
- https://dj.studio/blog/ai-mashup-makers
- https://dj.studio/blog/dj-stem-separation-price-guide
- https://www.capterra.com/p/10017266/DJ-Studio/
- https://fadr.com and https://fadr.com/plus
- https://suno.com/release-notes and https://suno.com/pricing
- https://diyai.io/ai-tools/audio-generation/suno-pricing/
- https://www.musicbusinessworldwide.com/udios-licensed-ai-music-app-will-be-called-starstruck-with-four-creation-modes-for-fans-report/
- https://hypebeast.com/2025/10/umg-x-udio-settle-launch-licensed-ai-music-platform-in-2026
- https://9to5mac.com/2026/05/21/spotify-building-ai-powered-tool-that-will-let-subscribers-make-music-covers-and-remixes/
- https://hypebeast.com/2026/8/spotify-x-merlin-power-artist-approved-ai-remixes
- https://mixmag.net/read/spotify-receives-backlash-over-launch-of-paid-premium-ai-remix-tool-news
- https://github.com/ahujasid/ableton-mcp
- https://musicradar.com/news/google-musicfx-dj-daw
