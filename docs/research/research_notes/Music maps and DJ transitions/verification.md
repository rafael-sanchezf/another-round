# Verification of three load-bearing claims

Checked 2026-12-02 against primary sources: the arXiv PDF, the App Store and Google Play listings,
the vendors' own sites, and UK Companies House. Quotes are short excerpts; the rest is paraphrase.

| # | Claim | Verdict |
|---|---|---|
| 1 | DJustify: no measurable gap from a human DJ | CORRECTED: true for whole sets only; single transitions rated significantly below the human DJ |
| 2 | Mixgraph: electronic only, per-DJ learning | CORRECTED: catalogue includes pop, hip-hop and 319 reggaeton tracks; ratings are pooled, not shown to personalize |
| 3 | MusicMapper: free Mac beta, on-device map, Rekordbox export | CONFIRMED: no transition lines, no genre colors, no pinning, no tablet |

## 1. DJustify: CORRECTED

- **Title:** DJustify: Reason-and-Verify DJ Planning for Pop Transitions and Story-Driven Sets
- **Authors:** Wei-Han Hsu, Li-Jie Lin, Po-Hsuan Lai, Po-Hsiang Huang, Jeng-Yue Liu, Li Su,
  Yi-Hsuan Yang (Academia Sinica, National Taiwan University, Taiwan AI Labs, Carnegie Mellon)
- **ID and date:** arXiv:2610.33434 [cs.SD], v1 submitted 24 Oct 2026, the only version. 5 pages,
  submitted to ICASSP 2027. Code: github.com/ddman1101/DJustify.
- **What it does:** one local LLM (Qwen3.6-35B-A3B, 4-bit) picks the next track, the cue-out, the
  cue-in, the overlap length and the technique (long blends through cuts with echo, brake, backspin
  or filter). The plan is rendered to audio and checked by fixed acoustic rules: vocal cut
  mid-phrase, vocals colliding, energy hole, bad entry point, mood mismatch. A failed check sends a
  specific repair back to the LLM, up to four rounds. The same model also orders three-minute sets
  along a mood arc.
- **The "no gap from a human DJ" claim is too broad.** It holds only for the story-driven sets
  (Test2, N=99): transitions p=.42 and story coherence p=.95 against the human DJ, which the authors
  call "no detectable gap, not that none exists." For single transitions (Test1, N=103) it stayed
  significantly below the human DJ: 5.6 vs 6.7 on a 1-10 scale, p=.0003. The 28 listeners with DJ
  experience put the human further ahead.
- **"Most of the gain from cue placement": confirmed, with its scope.** Most of its margin over the
  automatic baselines comes from cue choice. With another system's cue points (Bittner 2017) fed
  into the same pipeline, the score drops from 5.6 to 4.8 (p=.013). It beats Mosaikbox (5.6 vs 4.0)
  and a Spotify-style crossfade (5.6 vs 4.7).
- **The checker adds reliability, not average quality:** the three variants are not significantly
  different (5.7, 5.5, 5.6). It fixes rare audible errors such as a cut vocal.
- **Latin music: none.** The pool is 400 self-collected full-length tracks, mostly English-language
  and Mandarin pop with some Korean and Japanese, 75-140 BPM. The words Latin, Spanish, reggaeton,
  salsa and merengue appear nowhere in the paper.
- Sources: https://arxiv.org/abs/2610.33434 , https://arxiv.org/pdf/2610.33434

## 2. Mixgraph: CORRECTED (most points confirmed, two wrong)

| Point | Verdict | What the sources say |
|---|---|---|
| NC Digital Limited, UK | Confirmed | App Store copyright NC Digital Limited, seller Nathan Cope. Companies House 16413452: England, registered in Bolton, incorporated 28 Apr 2025, software development. Google Play developer address in Peterborough, UK |
| iPhone, Android, web | Confirmed | App Store, Google Play (`io.mixgraph.app`), and the pricing FAQ says one account works on iOS, Android and web |
| v1.0 around April 27 | Confirmed, **2026** | App Store version data: 1.0 on Mon 27 Apr 2026, 1.0.2 on 28 Apr, current 1.1.0 on 31 Aug. Google Play page data shows 7 May 2026 (probably the Android release; the label does not render), updated 30 Aug 2026, 500+ installs. The App Store name is now "Mixgraph: DJ Set Planner" |
| Live mode suggests next track | Confirmed | Energy direction: build, maintain, cool down, surprise |
| Session history | Confirmed | Store text: track your session history and energy curve, save the session as a set. Pro adds "Set memory" across sets |
| Six dimensions, mixing notes | Confirmed | Harmony, rhythm, energy, groove, mood, vocals, plus mixing notes. The how-it-works page also lists texture as an extra modifier |
| Ratings feed future suggestions | Confirmed | Store text: "Rate each transition to improve future suggestions" |
| Ratings personalize per DJ | **Not established** | Every description frames them as pooled: "The scores are tuned against transitions rated by real DJs," with site counters of 11,983 (home) and 14,089 (pricing) rated transitions. No page says your own ratings re-rank your own options. Per-user features that do exist: a weekly discovery pack tuned to your library, a "mixing style card", set memory |
| Rekordbox import, XML export | Confirmed, both Pro | Store text mentions import only; the website lists export as Rekordbox XML, M3U or CSV. A desktop "Bridge" scores library tracks outside its catalogue |
| Pro $9.99/mo or $69.99/yr | Confirmed (USD) | Same in both stores and on the web. Also a $3.99/mo Lite tier and a $5.99 72-hour gig pass on the web; the home page FAQ quotes Pro at £7.99/mo |
| Electronic genres only | **Wrong** | Mostly electronic (techno 45,896, tech house 27,073, house 21,732 tracks), but its 58 genre pages also count pop 2,379, hip-hop 1,205, R&B 885, reggaeton 319 and afrobeats 244 tracks (2 Dec 2026). The reggaeton examples include Daddy Yankee and Bad Bunny, tagged Latin. No salsa, merengue or bachata page |
| No iPad version | Confirmed | App Store: "Only for iPhone"; it runs on iPhone, iPod touch, Apple Silicon Macs (as an iPhone app, not verified for macOS) and Vision Pro. iPad is not listed |

Catalogue: 450,000+ tracks (store text), 479,314 (site counter).

Sources: https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406 ,
https://play.google.com/store/apps/details?id=io.mixgraph.app , https://www.mixgraph.io ,
https://www.mixgraph.io/pricing , https://www.mixgraph.io/how-it-works ,
https://www.mixgraph.io/bpm-for/reggaeton (and /bpm-for/pop, /hip-hop, /techno),
https://find-and-update.company-information.service.gov.uk/company/16413452

## 3. MusicMapper: CONFIRMED

- **What it is:** a Mac app, free during beta. Apple Silicon only, macOS 15 (Sequoia) or later per
  the FAQ. Intel, Windows and Linux are on a waitlist. The maker is not named; support goes to a
  vibseek.com address, the same team as Vibseek Studio. Version 1.0.0 shipped 16 Mar 2026; the
  latest is 1.4.3 (19 Aug 2026).
- **The map:** an AI model on the laptop (not named) listens to each song and places it next to the
  most similar ones, one dot per song, with no cloud upload. The site text never says 2D or 3D, but
  the product screenshot shows a flat 2D scatter.
- **Rekordbox: confirmed.** In v1.2.6 (21 Mar 2026), a Rekordbox XML bridge was added, so
  playlists sync and Rekordbox can browse them. There is also copy-to-folder export with M3U, plus
  Apple Music, Serato, Traktor and Denon. It exports playlists only; cue points are never mentioned.
- **Transition lines: none.** None are shown or described. The only edges are a debug-mode "Show
  Edges" menu item (changelog 1.2.22), not a user feature. It has no next-track or transition
  feature, only similar or contrasting tracks nearby, autoplay and a play history tab.
- **Genre colors: not found.** The screenshot colors dots by a chosen attribute, set to BPM through
  a dropdown. Genre is not shown as an option.
- **Pinned positions: not found.** The map restores its own layout after a restart, but nothing
  lets the user drag or pin a song.
- **Tablet: none.** It is Mac only; no iPad or iPhone version is mentioned.
- Sources: https://musicmapper.app , https://musicmapper.app/changelog ,
  https://musicmapper.app/blog/how-musicmapper-fits-into-a-rekordbox-workflow ,
  https://musicmapper.app/compare/musicmapper-vs-rekordbox-for-dj-set-preparation

## What changes in the report

1. DJustify does not show an LLM matching a human DJ on single transitions; it matches only at
   whole-set level, on English and Mandarin pop. Nothing Latin was tested.
2. Mixgraph is the closest existing product for live next-track picks and transition ratings, but
   it is iPhone and Android only, mostly electronic with thin reggaeton coverage, and shows no
   per-DJ learning.
3. MusicMapper is a library map for a Mac with Rekordbox playlist sync. It has no transitions, no
   pinned positions and no tablet version.
