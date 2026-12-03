# Learning which songs go together, and how, at scale

Quick read of 2026-12-02: sixteen web searches seen through search summaries, one live check of
Mixcloud's public API, and counts from his library database. Rafa's ask that night: he would
teach the app with Instagram, TikTok, YouTube and SoundCloud mixes he likes, and his worry is that
this cannot reach the scale needed to make the next-song options robust.

## The read

The worry is right about his clips and wrong about the problem. "Learning transitions" is three
questions, and only one of them needs scale:

| Question | Needs | Where the volume comes from |
|---|---|---|
| Which song goes into which (the lines) | Thousands of real transitions | Tracklists and identified songs from other DJs' full sets, not from his clips |
| How to mix the two (the recipe) | A small set of moves, chosen by the two songs' structure | The songs themselves (Rekordbox's beats, phrases, vocals), plus examples |
| What he likes | Only what he shows it | His clips, his own sets, his worked-or-rough taps |

His clips answer the third question. One clip is one transition; ten a week is about 500 a year.
That will never be the dataset, and it does not have to be: clips are the taste signal that tells
the app which of the thousands of transitions from other sets to put first.

**On "teaching Claude":** Claude does not learn between sessions. Nothing he shows a session
changes the model. The learning has to live in his library database and a small model on his Mac,
retrained in seconds when new evidence arrives. Claude's part is building the pipes, reading and
labelling what comes in, and drafting recipes from it.

## How much scale the problem needs

- His library today: 548 songs (171 reggaeton, 116 open format, 110 new school, 37 old school, 14
  trap, 1 merengue, 99 with no style yet) and 505 files, of which 213 are mashups and 26 are
  transition edits. Each mashup and transition edit already names a pair.
- 548 songs make about 300,000 ordered pairs. No source will ever show most of them. That is
  normal: next-song models learn a position for each song from the sequences it appears in
  (word2vec trained on playlists instead of sentences) and score pairs they never saw. Two papers
  on music: tuning matters by an order of magnitude (Caselles-Dupré et al., 2018), and quality drops
  for less popular songs (Quadrana et al., Apple, 2022), so rare songs need a fallback.
- For a sense of size: the main study of real DJ mixes used 1,557 mixes from 1001Tracklists, with
  20,765 transitions, about 13 per mix (Kim et al., 2020; electronic music). Latin open-format sets
  change songs every one to two minutes (Claude's read, not measured), so 30 or more an hour.
- Claude's estimate, unchecked: a few thousand real transitions in his styles make the ordering
  meaningful for his most-played songs.

## Where transitions can come from

| Source | Gives | Volume for Latin | Allowed | Checked |
|---|---|---|---|---|
| His own sets: play log, Rekordbox history, the controller listener | Exact pairs, and the exact moves (fader, EQ, timing) | Small, grows every set | Yes | Being built in other sessions |
| Mashup and transition files he owns | 239 named pairs | In hand | Yes | Counted today |
| YouTube mix descriptions and comments | Timestamped tracklists people post | Not measured; likely the largest text source for Latin | The Data API reads descriptions and comments; free quota 10,000 units a day, about 1 unit per video read, 100 per search | Quota checked; coverage not |
| 1001Tracklists | Timestamped tracklists, the source of the 2020 study | Electronic-heavy; Latin not measured | No official API; open-source scrapers report rate limits and captchas; terms not read | Partly |
| Serato and DJcity published playlists | Lists DJs publish straight from their software | Latin mixshows appear in search | Not read | Seen in search only |
| Mixcloud | Many Latin mix shows | **None:** the API returned no tracklist for 0 of 16 Latin shows, and no tracklist in their descriptions | Yes | Live check today |
| Songs identified in the audio of a mix | A timestamped tracklist for any mix, posted or not | As much as can be listened to | Depends on how the audio is reached (below) | Tools checked |

## Naming the songs in a mix's audio

- **Against his own library, on his Mac, free.** Only his songs matter, since he can only play what
  he owns. Two candidates: Panako (open source, built to survive tempo and pitch changes, the
  ones DJs make; Java plus ffmpeg) and ShazamKit custom catalogs (Apple's framework: signatures
  made from his own files, matched on the device; macOS 12 and later; working offline not
  confirmed). Songs it cannot match go to the missing-songs list.
- **Paid services for whole mixes:** ACRCloud File Scanning (scans a file for many songs, also
  takes YouTube links; priced per scanned hour behind a login), AudD's long-file endpoint (billed
  per 12 seconds of audio, 300 requests an hour; one third-party listing says $5 per 1,000, about
  $1.50 an hour, unconfirmed), TrackSniff (free for 50 songs a month, mixes up to 90 minutes).
- **Then the how:** the 2020 study's code (`mir-aidj/djmix-analysis`) aligns each song inside the
  mix with the song's own file, which gives where the DJ came in and out, how long both played, and
  any tempo change. It needs the exact file, which he has for his own songs.

## The line on getting the audio (Claude's call, his to overrule)

YouTube's terms bar downloading except where YouTube offers it. TikTok and Instagram, from memory
and not checked, the same, apart from their own save buttons where the creator allows them. The
common downloader, yt-dlp, breaks those terms. Same line as SoundCloud: no downloader in this repo.
Routes that stay inside:

1. **Listen, do not download.** The Mac plays a mix in the browser and the fingerprinter listens
   to the sound output, keeping only the matches, as Shazam does on a phone. It is the same
   machinery as phase 3's "match the sound coming out of the Mac". It runs at one hour per hour:
   eight sets overnight is roughly 250 transitions a night at the rate above, a few thousand in a
   month of nights.
2. **Clips:** the app's own save button, or a screen recording on his phone, shared to the
   inbox.
3. **A paid service that takes the link** (ACRCloud). Its licensing, not ours; price unknown.

## What his clips are for

Pipeline per clip: he shares the link and the saved clip; the songs are named from the caption or
matched against his library; the switch point and the move (cut, blend, echo out, vocal over the
other beat) are read from the audio; it lands on the line with the link, marked "from a clip you
saved", with recipe steps drafted for him to fix. Phase 4 already has "paste a TikTok link on a
line". Three uses:

1. **The line itself,** trusted right after his own.
2. **Which DJs to trust:** the DJ in a clip he likes gets their sets weighted up when tracklists
   are counted. The roadmap already says "weighted toward DJs he follows"; clips make that list.
3. **Examples of moves:** a recipe draft borrows the move from the closest clip (same pair of
   styles, a similar BPM gap).

Claude cannot watch a video. The audio and the caption can be read; the hands on the controller
cannot, and reading them is research, not planned.

## How it turns into the order of his options

1. **Count:** a pair seen in N sets, by which DJs; his own uses; worked or rough.
2. **Positions learned from sets:** songs that sit near each other in sets land close, so pairs
   never seen still get a score. At this size it trains in seconds on the laptop.
3. **The music, for songs no set has:** BPM gap, key, style, the map's positions.
4. **His feedback on top:** taps and clips reorder the rest. Every option keeps saying where it
   came from: "in 14 DJ sets", "a clip you saved", or "a guess".

The how side needs examples more than volume. A recent paper on an AI DJ (DJustify, arXiv,
October 2026, excerpts only) uses the same small range of moves, from a long blend to a hard cut
with echo, brake, backspin or filter, picked from the two songs' structure and vocals. A 2024
model estimates cue points from 21,461 cue points placed by professional DJs (CUE-DETR,
electronic music only; whether it carries over to reggaeton is unknown). The recipe drafts
session owns this side.

## Not known yet

- How many Latin sets on YouTube and 1001Tracklists have a usable tracklist. This decides whether
  text is enough or the listening route is needed.
- Whether fingerprinting holds up on Latin sets full of edits, intros and DJ drops.
- Whether ShazamKit matches offline on the Mac; how long Panako takes to set up.
- ACRCloud's and AudD's real prices.

## Next step, if he wants it: a one-evening pilot

1. Twenty Latin sets on YouTube with a tracklist in the description, from DJs he names.
2. Read the tracklists through the YouTube Data API. He creates the free key himself, about ten
   minutes.
3. Count how many of those transitions touch his 548 songs.
4. Listen to two of the sets with the fingerprinter and compare with the posted tracklists.

Done when there are two numbers: the share of transitions in Latin sets that touch his songs, and
how many posted tracks the fingerprinter found. About three hours of work.

## Sources

- [Kim et al., A Computational Analysis of Real-World DJ Mixes, ISMIR 2020](https://arxiv.org/abs/2008.10267) and [its code](https://github.com/mir-aidj/djmix-analysis)
- [Schwarz and Fourer, Methods and Datasets for DJ-Mix Reverse Engineering](https://hal.archives-ouvertes.fr/hal-02172427)
- [Caselles-Dupré et al., Word2vec applied to Recommendation: Hyperparameters Matter, RecSys 2018](https://arxiv.org/abs/1804.04212)
- [Quadrana et al., Multi-objective Hyper-parameter Optimization of Behavioral Song Embeddings, ISMIR 2022](https://archives.ismir.net/ismir2022/paper/000052.pdf)
- [Argüello et al., Cue Point Estimation using Object Detection, ISMIR 2024](https://arxiv.org/abs/2407.06823)
- [DJustify: Reason-and-Verify DJ Planning, arXiv 2026](https://arxiv.org/abs/2610.33434)
- [Chen et al., Automatic DJ Transitions with Differentiable Audio Effects and GANs](https://arxiv.org/pdf/2110.06525)
- [Panako](https://github.com/JorenSix/Panako) and [its JOSS paper](https://joss.theoj.org/papers/10.21105/joss.04554.pdf)
- [ShazamKit custom catalogs, WWDC 2021](https://developer.apple.com/videos/play/wwdc2021/10045)
- [ACRCloud, recognize music](https://docs.acrcloud.com/tutorials/recognize-music); [AudD enterprise endpoint](https://docs.audd.io/enterprise); [TrackSniff review](https://www.digitaldjtips.com/tracksniff-shazam-alternative/)
- [Mixcloud API](https://www.mixcloud.com/developers/), checked live at `api.mixcloud.com`
- [YouTube Data API quota costs](https://developers.google.com/youtube/v3/determine_quota_cost); [YouTube Terms of Service](https://www.youtube.com/static?gl=US&template=terms)
- [1001Tracklists scraping notes, CrateDigger](https://rouzax.github.io/CrateDigger/docs/tracklists/)
