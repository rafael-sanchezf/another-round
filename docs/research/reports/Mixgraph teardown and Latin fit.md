# Copy Mixgraph's Loop, Rebuild Its Engine

Mixgraph, from a one-person UK company (NC Digital Limited), is a set planner for iPhone, Android and web. It gives every ordered pair of tracks a 0 to 100 "chemistry" score and shows that number, with a one-line reason, on about a dozen surfaces: track pages, a set builder, an AI set builder, a live next-track mode and a weekly discovery pack ([How it works](https://www.mixgraph.io/how-it-works); [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)). Underneath sits a hand-tuned rule table over a **479,388-track catalogue** built from store and streaming metadata. The mixing notes are templated, the ratings are pooled across all users, and the paid tier is scoring the DJ's own library (Pro, **$9.99 a month**). The site counts **10,755 accounts**, with monthly sign-ups down about 70% since September ([Home](https://www.mixgraph.io/); [Pricing](https://www.mixgraph.io/pricing)). Three differences matter most:

1. **What it scores.** Mixgraph scores a shared catalogue and sells the DJ's own files as a paid beta add-on. Another Round starts from his library, versions and mashups, on his Mac.
2. **What it tells him.** Mixgraph says *whether* a pair works, in stock phrases written for no particular controller. Another Round's job is *how*: timed DDJ-FLX4 steps for that one pair.
3. **Whose rules.** Mixgraph is tuned for electronic music. It looks about 3 BPM either side of the stored tempo, scores merengue, bachata and reggaeton as one genre, and its vocal check returned the same value on 238 of 239 sampled pairs. Another Round learns from one DJ's plays and taps, on music that jumps tempo families and is sung from bar one.

**Strategy: mirror Mixgraph's loop and its explainable score (a number, a reason, an energy intent, backups per slot, a rating after each transition, a recap), and beat it on Latin rhythm, his own history and steps on his controller.** The engine findings come from the page source of **12 public track pages (239 recommendation records)**, read on 3 December 2026 without an account. They are a sample, not a specification.

## Mixgraph on one screen: one score, three moments, four prices

The company sells "one engine, three surfaces": Flow Builder mid-week, Live Mode on show day, Discovery Weekly on Sunday ([How it works](https://www.mixgraph.io/how-it-works)). The live loop:

1. **Pick what is playing:** search, browse, or (Pro, iPhone only) identify it by microphone through Shazam ([Live Mode](https://www.mixgraph.io/live-mode); [Privacy](https://www.mixgraph.io/privacy)).
2. **Set a direction:** Build, Steady, Ease or Mix up, plus an optional crowd-energy slider.
3. **Read ranked rows:** a score ring, BPM, Camelot key, genre, a 30-second preview, and a reason such as "Tempo lock · same key" ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)).
4. **Pick one:** it becomes now playing and the list refreshes; the store copy says each transition can be rated.
5. **Save and refine:** five or more played tracks save as a flow, which Flow Builder rescores pair by pair as tracks are dragged, naming set chemistry, the weakest link and the energy shape ([Flow Builder](https://www.mixgraph.io/flow-builder)).

| Tier | Price | What it adds |
|---|---|---|
| Free | $0, no card | 5 matches per slot, 3 live suggestions per track, 15 matches per track page, 3 AI builds a month, Discovery 10 tracks, text export |
| Lite | $3.99/month, web only | Every match, filters (key, genre, era, popularity), unlimited flows |
| Pro | $9.99/month or $69.99/year | Own Rekordbox library through the Bridge desktop app, unlimited AI, 2 backups per slot, Discovery 30, Rekordbox XML/M3U/CSV export, iPhone Listen mode, cross-set memory |
| Gig pass | $5.99 once, web only | 72 hours of full Pro, no renewal |

Source: [Pricing](https://www.mixgraph.io/pricing). The site contradicts itself on free live suggestions: 3 on pricing, 5 in the Live Mode FAQ. *Inference:* the paywall sits on volume and on the DJ's own records, never on the score, which stays free and explained everywhere. That is how the product teaches.

## Of 33 Mixgraph features, mirror 10 and adapt 14

**Mirror** means copy as is; **Adapt** means keep the idea and change the inputs for Latin music or a personal tool; **Skip** means leave out; **His call** means mirroring it would break something Rafa decided. The tally: 10 mirror, 14 adapt, 4 skip, 2 his call, 3 already covered. Phases are the ROADMAP's; "Today" is the ROADMAP as of 3 December 2026.

**Score and explanation**

| Mixgraph feature | What it does | Another Round today | Recommendation | Phase |
|---|---|---|---|---|
| Chemistry score | 0–100 per ordered pair; six sub-scores, genre factor, texture; capped at 93 ([Glossary](https://www.mixgraph.io/glossary/chemistry)) | No score; a placeholder lane order | **Adapt for Latin:** best-move score (engine section) | 2 |
| Reason line | One short reason per row ([Home](https://www.mixgraph.io/)) | Lanes show title, artist, BPM; provenance planned | **Adapt:** the why goes in the focus view; anything more on the lane is **his call** | 2 |
| Intent chips, crowd slider | Four directions re-rank; a slider re-ranks for the room ([Live Mode](https://www.mixgraph.io/live-mode)) | None | **Mirror** the chips as one tap; **skip** the slider | 2 |
| Risk labels, key tiers | Safe, Moderate, Adventurous; Camelot tiers ([How it works](https://www.mixgraph.io/how-it-works)) | Solid vs dashed lines; key for 1 of 277 tracks | **Adapt:** label by move; key weighted by move | 2 |
| Best match vs By score | Printed number is the pure pair score; order adds popularity and era ([Glossary](https://www.mixgraph.io/glossary/chemistry)) | Each option to say where it came from | **Mirror:** his history shows beside the number, never inside it | 2 |
| Mixing notes, key-pair guides | About ten stock phrases; 264 guides with common mistakes and best moments ([Key pair](https://www.mixgraph.io/key-pairs/1b-to-4b)) | Sample steps; timed FLX4 steps planned | **Adapt:** per-pair FLX4 steps with those two fields | 2 |

**Pair and song pages**

| Mixgraph feature | What it does | Another Round today | Recommendation | Phase |
|---|---|---|---|---|
| Score My Transition | Two tracks in, six-row breakdown and technique out; share image ([Tool](https://www.mixgraph.io/tools/score-my-transition)) | Focus view | **Adapt:** sub-scores under the recipe; no share image | 2 |
| Track page | Matches, "the feel" bars, where it lives in a set ([Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix)) | Song page | **Adapt:** set position from when he plays it, not loudness | 2 |
| Played into, charted together | Transitions from real sets and flows; Beatport chart pairs; beside the score ([ACRAZE](https://www.mixgraph.io/tracks/acraze-do-it-to-it-extended-mix)) | Real DJ sets are source 2; Rekordbox history in phase 3 | **Adapt:** "you played this into" | 3 |
| Report an issue | Wrong BPM, key, genre or energy, with a source ([Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix)) | Fix screen; corrections never overwritten | **Mirror**, plus a felt-tempo flip | 1 |
| Artist pages, compare | Genre radar; bridge pairs between two artists ([Compare](https://www.mixgraph.io/compare)) | The map groups each artist | **Skip** | — |

**Set prep**

| Mixgraph feature | What it does | Another Round today | Recommendation | Phase |
|---|---|---|---|---|
| Flow Builder | Drag, live rescoring, weakest link, energy shape ([Flow Builder](https://www.mixgraph.io/flow-builder)) | Set mode planned, sketched first | **Mirror** | 2 |
| Slot backups (Pro) | Two backups per slot, scored against both neighbours ([Flow Builder](https://www.mixgraph.io/flow-builder)) | Branch view one tap from set mode | **Mirror** | 2 |
| Previews, "Hear the transitions" | 30-second preview per row; a set plays as crossfaded previews ([AI builder](https://www.mixgraph.io/build)) | Plays no audio until phase 5 (decided) | **His call;** recommend skip | — |
| AI Set Builder | The model proposes, the engine vetoes, the model picks among survivors ([AI builder](https://www.mixgraph.io/build)) | Plain-English mashups in Later | **Adapt** later; the scorer keeps the last word | Later |
| Ask AI | Chat about the open set, 3 a day free ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)) | None; no typing in play mode | **Skip** | — |

**Live**

| Mixgraph feature | What it does | Another Round today | Recommendation | Phase |
|---|---|---|---|---|
| Now playing | A picked suggestion becomes now playing; Pro iPhone identifies by mic ([Live Mode](https://www.mixgraph.io/live-mode)) | Double tap marks playing (decided); no-tap routes in phase 3 | Single-tap pick: **his call**, keep the double tap. Shazam: skip (*inference:* it cannot name edits or mashups) | 3 |
| Session history, energy chart | Energy bar per track played; save as a flow ([Live Mode](https://www.mixgraph.io/live-mode)) | Played songs trail left; log saves as a set | **Mirror** an energy strip | 2 |
| Rate each transition | Promised in store copy; rating screen not public ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)) | One-tap worked or rough | **Mirror,** logging what was shown | 2 |
| Set memory | Recaps, dated notes, cross-set evidence ([Pricing](https://www.mixgraph.io/pricing)) | Post-set report | **Mirror** | After prototype |
| Stats, style card | Genre share, BPM histogram, average chemistry ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)) | Times and last played | **Adapt:** worked rate by move and genre pair | After prototype |
| Favourites | A tab in Live Mode ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)) | Cloud shortlist | Already covered | 2 |

**Library and discovery**

| Mixgraph feature | What it does | Another Round today | Recommendation | Phase |
|---|---|---|---|---|
| Rekordbox import, Bridge | Watches an XML export; local analysis; paths never leave; stale-export warning ([Bridge](https://www.mixgraph.io/bridge)) | Reads a copy of Rekordbox's database, read-only | **Mirror** the stale warning | 1 |
| "BPM + key" badge | Unmatched tracks scored on BPM and key only, labelled ([Guide](https://www.mixgraph.io/learn/why-your-rekordbox-library-didnt-fully-match)) | Never present a guess as a fact | **Mirror** as measured or guessed per number | 1 |
| Export | Rekordbox XML, M3U, CSV on Pro; Bridge round trip "has not shipped" ([Bridge](https://www.mixgraph.io/bridge)) | Playlists and hot cues via an import file | Already covered | 3 |
| Discovery Weekly | Sunday pack, a reason per pick, save or skip ([Discovery](https://www.mixgraph.io/discovery-weekly)) | Crate partner | **Adapt:** weekly remixes and edits of songs he owns | 4 |
| Requests, onboarding | Request missing tracks; sign-up seeds taste ([Requests](https://www.mixgraph.io/learn/cant-find-a-track-request-it)) | His library is the seed | **Skip** | — |

**Free tools and content**

| Mixgraph feature | What it does | Another Round today | Recommendation | Phase |
|---|---|---|---|---|
| Harmonic path finder | 3 to 6 records between two tracks ([Tool](https://www.mixgraph.io/tools/harmonic-path-finder)) | None | **Adapt:** a route across bubbles through bridge songs, moving no song | Later |
| Library health check | Reach, dead ends, tempo gaps ([Tool](https://www.mixgraph.io/tools/library-health-check)) | "Gaps in his crate" | **Adapt:** a map overlay | 3 |
| Energy arc planner | Set shapes: peak, build, cooldown ([Tool](https://www.mixgraph.io/tools/energy-arc)) | None | **Adapt** as a set-mode option | 2 |
| Mashup finder | Candidate mashups ([Tool](https://www.mixgraph.io/tools/mashup-finder)) | Real pairs from his files | Already covered | — |
| Practice tools | Beatmatch trainer, phrase counter ([Sitemap](https://www.mixgraph.io/sitemap/0.xml)) | None | **Skip** | — |
| Learn hub, genre pages | 52 guides, 415 terms, 55 genre-to-genre guides, none Latin ([Sitemap](https://www.mixgraph.io/sitemap/0.xml)) | None | **Adapt** as Latin notes inside recipes | Later |

Pricing, the gig pass and the creator programme are in the business section.

## The engine is a rule table that breaks on Latin tempo, rhythm and vocals

### How chemistry is built

The score is banded rules with fixed weights, not a learned model. The reconstruction below combines Mixgraph's method pages with the records embedded in 12 public track pages (9 Latin, 3 tech house), read without an account. The sample stayed small because the terms forbid scraping, and track pages carry no intent, so intent's effect on the weights was never observed.

1. **Shortlist.** An intent-dependent BPM window, compatible keys, an energy window and genre pairings graded same, close, workable or risky; features come from the track's most energetic section ([How it works](https://www.mixgraph.io/how-it-works)). No sampled candidate sat more than about **3 to 4 BPM** from the anchor.
2. **Banded sub-scores (sample).** Harmonic: same key 1.0, one step 0.90, diagonal 0.89–0.96, relative or two steps 0.85, further 0.64–0.78. Rhythmic: 0 BPM gap 1.0, 1 BPM 0.97–0.99, 3 BPM 0.86–0.93. Genre context 1.0, 0.95 or 0.85. Vocal **0.9 in 238 of 239 records**.
3. **Weights and cap.** Fixed weights, a genre adjustment and a rescale **capped at 93**; only 0.0917% of about 3 million random pairs reach 85 ([Glossary](https://www.mixgraph.io/glossary/chemistry)). *Inference:* a linear fit reproduced the score to an RMSE of 0.009, with slopes near harmonic 0.20, rhythmic 0.20, energy 0.23, groove 0.17, mood 0.05, genre 0.35, texture 0.15. A genre step from 1.0 to 0.85 costs about 5 points; a 3 BPM gap costs 1.5 to 3. These are estimates, not published weights.
4. **Order.** A popularity boost (0.03–0.06) and an era boost (0.02 or 0.04) re-rank the list, which is why a Live Mode screenshot runs 84, 80, 78, 81 ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)).
5. **Notes and logging.** Notes are stitched from about ten stock phrases; 26 combinations covered all 99 Latin records. Each record logs a 21-number feature vector and an empty community-feedback slot ([Gasolina](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)).

Ratings are pooled: the privacy policy says the algorithms improve through "aggregated feedback" ([Privacy](https://www.mixgraph.io/privacy)), and no page says a DJ's ratings re-rank that DJ's own list. Counters disagree on the same day (**11,992** rated transitions on the home page, **14,089** on pricing), which is **1.1 to 1.3 ratings per account**. *Inference:* the logging for re-weighting is in place, but no learned ranker is visible, and almost no pair among 479,000 tracks has been rated twice. The data is borrowed: records carry Spotify and Beatport IDs and Spotify's audio-feature names, though Spotify closed those endpoints to new apps in November 2024 ([Spotify](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api)), and key confidence reads 1.000 on 442,719 of 443,242 tracks ([Glossary](https://www.mixgraph.io/glossary/key-confidence)).

### Five places it breaks on Latin, worst first

1. **Tempo octaves split each genre in two.** Reggaeton and salsa sit at about 96 and about 165: Gasolina 96, Callaita 165, Conteo Regresivo (salsa) 164 ([Callaita](https://www.mixgraph.io/tracks/bad-bunny-callaita); [Conteo Regresivo](https://www.mixgraph.io/tracks/gilberto-santa-rosa-conteo-regresivo-salsa-version)). The half-time fix is display-only, only doubles, and corrected **zero** reggaeton tracks ([87 BPM article](https://www.mixgraph.io/learn/why-is-drum-and-bass-87-bpm); [Reggaeton](https://www.mixgraph.io/bpm-for/reggaeton)). *Inference:* despite marketing that half time is not penalised, a reggaeton record stored at 165 never meets one stored at 96.
2. **Rhythm pattern is invisible.** Salsa at 164 drew mostly hip-hop, R&B and trap at 161–164, scored rhythmic 0.96–1.0, with only the 0.85 genre factor against them (sample).
3. **"Latin" is one genre.** Merengue into reggaeton or bachata scores genre context 1.0, while tech house into house pays 0.85 (sample).
4. **The vocal check does nothing.** Vocal presence was empty on all nine Latin tracks; instrumentalness read 0.57–0.92 on sung records ([Gasolina](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)).
5. **Energy reads old masters' loudness.** La Bilirrubina (−19.9 dB) reads energy 0.17 ([page](https://www.mixgraph.io/tracks/juan-luis-guerra-440-la-bilirrubina)); Gasolina reads 0.28, so its page calls it a warm-up record.

Coverage is thin underneath: **319 reggaeton tracks against 45,896 techno** ([Techno](https://www.mixgraph.io/bpm-for/techno)), no salsa, merengue, bachata or dembow page, and a bio that files Elvis Crespo under salsa ([Elvis Crespo](https://www.mixgraph.io/artists/elvis-crespo)).

### A Latin chemistry score: rate the best move, not the pair

This is a proposal; every element is inference until tested on his library. It keeps Mixgraph's strengths (explainable sub-scores, day-one rules, logged features, usage beside the score) and replaces the inputs that fail. Each version stores:

1. **Two tempos:** grid BPM from Rekordbox and felt BPM, with the pulse it counts, both flippable by him; retrieval folds half and double time together.
2. **Rhythm family:** dembow loop, trap half-time, merengue 2/4, salsa clave, bachata, cumbia, four-on-the-floor. A gate, not a weight.
3. **Vocal windows** from stems separated on the Mac; more than 2 seconds of overlap is a clash ([Mosaikbox](https://zenodo.org/records/14877463)).
4. **Section anchors:** intro, coro, montuno or jaleo, outro, on phrase downbeats from Rekordbox's grid and his hot cues; by hand first.
5. **Energy relative to genre and era,** overridden by a one-time crowd-energy tag and by where in a night he plays the song. Key comes from Rekordbox, flagged low-confidence on band recordings.

The score asks which move the pair allows, and the best one sets the number:

| Move | What it needs | Key matters? |
|---|---|---|
| Blend | Compatible families; felt tempo within about ±8–10% ([Ishizaki 2009](https://zenodo.org/records/1418231/files/IshizakiHT09.pdf); [Mosaikbox](https://zenodo.org/records/14877463)); vocals that do not collide | Yes |
| Cut | A phrase-aligned entry; energy moving the way his intent asks | Barely |
| Echo-out | A clean last phrase in A, a strong first phrase in B | No |
| Acapella over | A vocal-only window in A over an instrumental window in B | A lot |
| Bridge edit | A version he owns that crosses the gap, such as a "128-95" edit ([Digital DJ Pool](https://digitaldjpool.com/blog/dj-edits-explained/)) | No |
| Mashup | He owns "A x B" | Already solved |

The reason names the move ("Cut on the coro · 95 → 126") and the recipe starts from it. Score and recipe come from one computation, and the 95-to-125 jumps Latin DJs make become ordinary scored moves instead of falling outside a 3 BPM window. Genre context comes from his genre graph, every edge a starting guess for him to correct: reggaeton to dembow close, reggaeton to merengue a deliberate jump, salsa to bachata adjacent, trap to new-school reggaeton close. Learning copies Mixgraph's logging, not its pooling. Each suggestion is stored with its sub-scores, move, provenance and lane position, and each double tap and worked-or-rough tap joins to it. Rules carry the ranking while taps are few; per-pair counts take over as they build. His Rekordbox history and owned mashups count as positive examples.

## Business: cheap tiers, slowing growth, no Latin search pages

Prices have not changed in any capture from 19 August to 3 December 2026 ([Wayback](https://web.archive.org/web/20260819173105/https://www.mixgraph.io/pricing)). The web sells in four currencies (Pro is £7.99, €8.99, A$12.99), with no peso or real, and the app stores sell Pro only ([Pricing](https://www.mixgraph.io/pricing)). *Inference:* web-only cheap tiers dodge the app-store fee. Acquisition is mostly programmatic search pages: **91,791 URLs**, including 56,793 track and 33,893 artist pages and 76 free tools ([Sitemap](https://www.mixgraph.io/sitemap.xml)). A creator programme pays 30% of new web revenue for 12 months ([Creators](https://www.mixgraph.io/creators)). Social reach is tiny: 23 YouTube subscribers, 29 TikTok followers ([YouTube](https://www.youtube.com/@mixgraphio/videos); [TikTok](https://www.tiktok.com/@mixgraphio)).

| Home-page counter | 19 Aug | 20 Sep | 26 Oct | 3 Dec |
|---|---|---|---|---|
| DJs on Mixgraph | 4,439 | 7,298 | 9,825 | 10,755 |
| Joined in the trailing month | 1,959 | 2,701 | 1,916 | 727 |
| Rated transitions | 5,508 | 8,068 | 10,813 | 11,992 |
| Tracks analysed | 443,714 | 455,614 | 473,072 | 479,388 |

Sources: [19 Aug](https://web.archive.org/web/20260819173056/https://www.mixgraph.io/?_rsc=2KL1Z59l3IHvwg2r), [20 Sep](https://web.archive.org/web/20260920073810/https://www.mixgraph.io/?_rsc=LUvWKQ1pgCtn4tY3), [26 Oct](https://web.archive.org/web/20261026134216/https://www.mixgraph.io/?_rsc=GmrtU-DBFIrsQ7Kv), [live](https://www.mixgraph.io/). *Inference:* from the pricing-page counter, ratings slowed from about 100 a day in September to about 37 a day in November.

Reception is close to silent: 4 App Store ratings (3 UK, 1 Germany, all five stars, none in the US), no written reviews, 500+ Google Play installs, and no app update since the end of August ([Apple lookup](https://itunes.apple.com/lookup?id=6762545406&country=gb); [Google Play](https://play.google.com/store/apps/details?id=io.mixgraph.app)). The one outside view, a rival's comparison, credits the catalogue and faults the Pro-only, Rekordbox-only beta path to a DJ's own library, adding that nothing helps with the mix itself ([SetFlow](https://www.setflow.app/blog/setflow-vs-mixgraph)). The company has £1 of share capital, one director and first accounts due 28 January 2027 ([Companies House](https://find-and-update.company-information.service.gov.uk/company/16413452)).

The Latin market is large; its DJs are uncounted. US Latin recorded-music revenue was **$1.009 billion in 2025**, 8.8% of the US total ([RIAA](https://www.riaa.com/wp-content/uploads/2026/04/RIAA-US-Latin-Year-End-Revenue-2025.pdf)), and grew 8.6% in the first half of 2026 against 6.9% for the whole market ([MBW](https://musicbusinessworldwide.com/us-latin-recorded-music-revenues-reached-542-2m-in-h1-2026-up-8-6-yoy-outpacing-the-overall-us-market)). Willingness to pay shows in pools and library tools: BPM Supreme's Latin & Global library costs $24.99 to $34.99 a month ([BPM Supreme](https://www.bpmsupreme.com/pricing)); Crate Hackers costs $30 and claims 35,000+ DJs ([Crate Hackers](https://cratehackers.com)).

If Another Round were ever released, five things carry over, ranked:

1. **A free tier metered where value bites:** options per song, with the score free.
2. **An event pass** like the $5.99, 72-hour gig pass.
3. **Web checkout** for the cheap tiers.
4. **Spanish-language search pages:** Mixgraph has none for salsa, merengue or bachata, and ships in English only.
5. **The message:** it suggests and never decides; it is not a chatbot guessing a tracklist ([Home](https://www.mixgraph.io/)).

The catalogue-first free tier does not carry over. *Inference:* Latin sets run on record-pool edits that streaming catalogues lack. Platform reach is a further unknown: the only software-share figure found, from 2017, puts Serato at 40% and Rekordbox under 20% ([Digital DJ Tips](https://www.digitaldjtips.com/?p=2737894), search summary).

## Five risks and open questions, ranked

1. **The Latin tables are his knowledge, not data.** No source says which rhythm families blend, which genre edges sit close, or which pulse a salsa BPM counts. The first score rests on guesses, each to be labelled as one.
2. **Ratings stay sparse.** Mixgraph gets 1.1 to 1.3 per account. *Inference:* one DJ makes tens of taps a week at most, so Rekordbox history (phase 3) and his mashups must carry most of the learning.
3. **Measurement on Latin audio is untested.** Stems on band recordings, felt tempo and salsa downbeats are unproven; salsa beat trackers near Western accuracy only when trained on salsa ([Rapini and Jordanous](https://kar.kent.ac.uk/108524)), and Rekordbox has a key for 1 of his 277 tracks.
4. **A public version has no market size and a fast follower.** Mixgraph could add Latin pages cheaply, and the pools own the Latin DJ relationship.
5. **Unread evidence.** A NeurIPS 2026 listing, "In the Mix: AI Support for Live DJ Track Selection", surfaced in search and was not read ([NeurIPS](https://neurips.cc/virtual/2026/160626)). Mixgraph's logged-in screens (rating UI, recap, intent weights) were not seen.

## Conclusion

Mixgraph's lead is its catalogue and its 91,791 search pages, not its engine. A personal Latin tool needs neither, but it needs a different engine, one that answers "does this pair work?" by finding which move works. The asset Mixgraph's pooled loop has not produced, and Another Round can, is a log of rated Latin transitions, each tied to the move used and the features shown.

## Proposed roadmap changes

Proposals for ROADMAP.md, each named by its section.

1. **"Where the next songs come from":** Add a Latin fit score per directed pair, set by the best available move (blend, cut, echo-out, acapella, bridge edit, mashup), as the prior that orders lanes and the cloud until his own lines and taps outweigh it. His history shows beside the number, never inside it, and the rhythm and genre tables are marked as guesses.
2. **"Phase 1: library and map":** Store grid BPM, felt BPM (with the pulse it counts) and a rhythm family per version, flippable on the fix screen. Mark every number measured or guessed, with its source.
3. **"Mixing steps that actually help":** Mark vocal windows and section anchors (intro, coro, montuno or jaleo, outro) per version, by hand first, then from stems on the Mac. Give each recipe "common mistakes" and "best moments".
4. **"Phase 2: recipes and play mode":** Add four one-tap energy directions (Build, Steady, Ease, Switch) that re-rank the lanes; no slider.
5. **"It learns":** Log what each suggestion showed (sub-scores, move, provenance, lane position) and join every double tap and worked-or-rough tap to it, so the weights can be refit on his data later.
6. **"Phase 2", prepared sets:** Copy Flow Builder: rescore every adjacent pair on reorder, name the weakest link and the energy shape, and keep one or two backups per slot scored against both neighbours.
7. **"Phase 4: crate partner":** Deliver finds as a weekly pack of remixes and edits of songs he owns, each with a one-line reason and save or skip, ranked by the gaps a phase 3 health overlay finds (songs with no way out, empty tempo bands).

**Needs his call** (each conflicts with something decided):

8. **"The look", play mode lanes:** Mixgraph puts a score ring and a reason on every option; the lanes were decided as title, artist and BPM, with how to mix only in the focus view. For him to accept or reject: a small score ring and a provenance tag per lane, the why kept in the focus view.
9. **"Phase 5: plays from the phone" (no audio before it):** Mixgraph lets every row and planned set be heard through 30-second previews. Mirroring it breaks the no-audio rule before phase 5; the recommendation is to skip it and audition in Rekordbox.
10. **"It learns", history kept on his Mac:** Mixgraph pools ratings and "played into" data across users. A public version would need opt-in sharing or would stay personal; the recommendation is personal-only until he decides to release.
