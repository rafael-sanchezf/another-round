# Mixgraph: how the transition scoring and next-track engine work, and where the data comes from (as of 3 Dec 2026)

How this was gathered (3 Dec 2026): Mixgraph's own pages (how-it-works, glossary, learn articles,
pricing, privacy, terms, bridge, genre pages), the App Store and Google Play listings, and Wayback
Machine captures of the home and pricing pages from August to December 2026. Mixgraph's public
track pages are server-rendered, and the page source of each one carries the full recommendation
records behind the visible list: sub-scores, the mixing note, risk label and a feature vector. I
read 12 track pages (9 Latin, 3 tech house), which held 239 distinct recommendation records. All
statistics marked "sample" come from those 239 records. Mixgraph's terms forbid scraping, so the
sample was kept small. Quotes from Mixgraph are a few words at most; the rest is paraphrase.
Earlier notes in `../Music maps and DJ transitions/` are not repeated except where corrected.

## 1. What each dimension measures, how it is computed, weights and mixing notes

### Takeaway
Mixgraph's "chemistry" is a rule-based score, not a learned model. It takes six sub-scores
(harmonic, rhythmic, energy, groove, mood, vocal), adds a genre-relationship factor and a texture
modifier, combines them with fixed weights, and rescales so the printed number tops out at 93.
Popularity and era boosts then re-rank the list. In the sample, every sub-score takes one of a few
set values, and the mixing notes are glued together from about ten fixed phrases. On all 239
sampled pairs the vocal dimension was a constant.

### Cited Findings
**What the company says each dimension is**
- The engine starts from the playing track (or the last track in a flow) and reads BPM, Camelot key, energy and genre, plus a "texture layer": groove, mood, drive, brightness, bass weight and vocal character. Audio features are computed on the track's most energetic section, not averaged over the whole track. If a feature is missing, the score leans on the others. — [How it works](https://www.mixgraph.io/how-it-works)
- The DJ picks an intent: Maintain, Ramp Up, Cool Down or Surprise. Intent biases the results without forcing them, and each intent weights the dimensions slightly differently: Maintain is stricter, Surprise tolerates more contrast. — [How it works](https://www.mixgraph.io/how-it-works)
- Before scoring, a shortlist is cut by a BPM range that depends on intent, compatible keys (if harmonic matching is on), an energy window, and genre pairings ranked same, close, workable or risky. — [How it works](https://www.mixgraph.io/how-it-works)
- Per-dimension definitions. Harmonic: Camelot-wheel logic, with exact matches highest but some key moves allowed. Rhythmic: how close the BPMs are, and how realistic the adjustment is for the intent. Energy: whether the energy change fits the intent. Groove: whether groove and floor energy hold steady. Mood: brighter versus darker. Vocal: whether vocals complement or clash; it flags overlapping vocals or speech. Texture (brightness, bass weight, drive, warmth) is applied as a modifier to the total. — [How it works](https://www.mixgraph.io/how-it-works)
- Flow Builder describes groove as consistency of the kick-and-bass pattern, mood as valence matching, and rhythm as BPM closeness. — [Flow Builder](https://www.mixgraph.io/flow-builder)
- Score My Transition says the rhythm check recognises half-time and double-time, so a slow track is not penalised against a fast one. Vocal is described as whether lead vocals clash or trade off, or whether both tracks are instrumental. — [Score My Transition](https://www.mixgraph.io/tools/score-my-transition)
- Naming is not consistent: the Live Mode page lists "danceability" where other pages say groove. — [Live Mode](https://www.mixgraph.io/live-mode)
- Chemistry glossary: six dimensions combined with fixed weights, adjusted for how closely the two genres relate, then rescaled to read like a grade. The scale is capped at 93. Only 0.0917% of 2,999,426 random cross-artist pairs reach 85 (measured 11 Aug 2026). The score has a direction (A into B can differ from B into A). The printed number is the pure pair score; the order of the list also weighs popularity and position in the set. — [Glossary: chemistry](https://www.mixgraph.io/glossary/chemistry)
- Energy is a 0–100 reading built from loudness, spectral drive and percussive weight. Catalogue median 56 across 443,242 analysed tracks, range 5–100. — [Glossary: energy](https://www.mixgraph.io/glossary/energy)
- Groove is a 0–100 reading of swing and rhythmic pull, which also picks up the weight and regularity of the percussion. Median 71; correlation with energy −0.11, with danceability 0.47. — [Glossary: groove](https://www.mixgraph.io/glossary/groove)
- Valence (mood), 0–100: median 45, observed range only 18–79. — [Glossary: valence](https://www.mixgraph.io/glossary/valence). Danceability: median 73, range 27–96. — [Glossary: danceability](https://www.mixgraph.io/glossary/danceability)
- Texture medians: bass weight 88, brightness 59, percussive ratio 44, warmth 37. The analyser scores percussive ratio on 0–1 (median 0.44). — [Glossary: texture](https://www.mixgraph.io/glossary/texture); [Glossary: percussive ratio](https://www.mixgraph.io/glossary/percussive-ratio)
- Key tiers on the home page wheel: Safe (one step or the relative key), Energy shift (two steps), Advanced (three or four steps), Tritone, Distant. Suggestion rows use only three labels: perfect match, adjacent or relative, and "creative key move". — [mixgraph.io](https://www.mixgraph.io)
- Home-page example: 10A to 11A, same tempo, energy 0.54→0.46, groove 0.90→0.93, mood 0.52→0.39, both instrumental, score 86. The page says key and tempo come from the release metadata, while energy, groove, mood and vocals are Mixgraph's own read of the audio. — [mixgraph.io](https://www.mixgraph.io)
- Risk labels: Safe, Moderate, Adventurous. Mixing notes cover long blend versus quick mix, when to use a breakdown or FX, and when to expect a big energy or genre shift. — [How it works](https://www.mixgraph.io/how-it-works)
- Live Mode scores the whole catalogue (440,000+) against the playing track, filters by energy goal and key, genre and era preferences, ranks by chemistry, and answers in under 200 ms. — [Live Mode](https://www.mixgraph.io/live-mode)

**What the recommendation records show (sample: 239 records from 12 public track pages)**
- Each record holds: `scoring_details` {harmonic, rhythmic, energy, groove, vocal, contextual}; `dimensional_score`; `compatibility_score`; `signals` (e.g. "popular", "era_match"); `match_reason`; `key_relationship`; `bpm_difference`; `energy_difference`; `transition_quality` (smooth, good, creative); `risk_level` (safe, moderate, adventurous); `mixing_notes`; `community_feedback`; and `learningFeatures` {schemaId "core-v1", 21 numbers}. — page source of [Gasolina](https://www.mixgraph.io/tracks/daddy-yankee-gasolina) and the 11 other track pages listed under question 4
- The printed chemistry equals `dimensional_score` × 100, rounded (0.857 prints 86; 0.851 prints 85). — [Gasolina page](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)
- In every record, `compatibility_score` minus `dimensional_score` equals the sum of two `learningFeatures` slots: a popularity boost (about 0.03–0.06, flagged "popular") and an era boost (0.02 or 0.04, flagged "era_match"). Six other boost slots were 0 in all 239. — sample, track pages listed under question 4
- The other `learningFeatures` slots: 0–6 are the sub-scores in the order harmonic, rhythmic, energy, groove, mood, vocal, contextual; 7–9 repeat the dimensional and compatibility scores; 18 is popularity ÷ 100; 19 is days since release (e.g. 308 for a 28 Jan 2026 release, 6,809 for an 11 Apr 2008 one); 20 is always 1. — sample
- Vocal sub-score: 0.9 in 238 of 239 records and 0.95 in one. Every sampled track had `vocal_presence` null. — sample
- Contextual (genre-relationship) values: 1.0 (131), 0.95 (21), 0.85 (87). Any two tracks sharing the "Latin" tag scored 1.0, including merengue→reggaeton, merengue→bachata and dembow→Latin. Reggaeton→Caribbean/Reggae and salsa→reggaeton scored 0.95. Latin→Hip-Hop, R&B or Trap/Future Bass scored 0.85, and so did Tech House→House. — sample
- Rhythmic by BPM gap: 0 BPM → 1.0 (45 of 45); 1 BPM → 0.97–0.99; 2 BPM → 0.91–0.96; 3 BPM → 0.86–0.93. No sampled candidate was more than about 3–4 BPM from the anchor's stored BPM. — sample
- Harmonic by Camelot move: same key 1.0; one step, same letter 0.90; one step plus letter change (the "diagonal") 0.89–0.96; relative key 0.85; two steps 0.85; three to five steps 0.64–0.78. The `key_relationship` label is unreliable: the relative key is labelled "Adjacent", and some distant moves "Relative". — sample
- Energy and mood sub-scores fall into a few bands (energy: 0.6, 0.7, 0.78, 0.85, 0.9, 0.94, 0.97, 1.0; mood: 1.0 when valence is near equal, 0.8 at a gap of 0.14–0.18, 0.72 at 0.23). — sample
- Mixing notes are built from a fixed phrase bank: a tempo phrase ("Beatmatch and blend" or "Nudge tempo during the intro"), an optional key phrase, an energy phrase ("Energy stays level" or "Use filters to hype the lift"), and a genre phrase ("Keeps the genre locked in", "Smooth genre handoff" or a sibling-subgenre line). 26 distinct combinations covered all 99 Latin records. The longer `match_reason` follows the same pattern. — sample
- The track page's "Mixing out of this track" box (hold the groove, push the energy, change direction) is a template filled with numbers. For Gasolina it gives the groove percentage, says bass-heavy tracks suit long blends with a bass cut, and says the 3:12 runtime leaves a phrase of outro. — [Gasolina page](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)
- The free-tier flags embedded in every page include `transition_explanations: false`, `rate_transitions: true`, `session_analytics: false` and `spotify_export: false`. — page source, [Fisher, Losing It](https://www.mixgraph.io/tracks/fisher-losing-it)
- The AI layer is separate. In the set builder, the language model proposes tracks and the engine validates them. The model chooses only among candidates that pass, judging arc, artist spread and scene feel. — [AI set builder](https://www.mixgraph.io/build). The privacy policy names Anthropic as the AI provider. — [Privacy](https://www.mixgraph.io/privacy)

### Inferences
- The engine is a hand-tuned lookup-and-weights scorer. Every sub-score in the sample is a banded value from a small set, which points to rule tables, not a learned model.
- Approximate weights (inference only). I fitted a linear model on the 239 records, using the five varying sub-scores, the contextual value and my own texture-similarity proxy (1 minus the mean absolute gap in brightness, warmth, bass weight and drive). It reproduced `dimensional_score` to an RMSE of 0.009, with a maximum error of 0.026. Implied sensitivities: harmonic ≈ 0.20, rhythmic ≈ 0.20, energy ≈ 0.23, groove ≈ 0.17, mood ≈ 0.05, genre context ≈ 0.35, texture ≈ 0.15, with a negative intercept. Vocal was constant, so its weight cannot be estimated. These are slopes from a narrow, high-scoring, Latin-heavy sample, not Mixgraph's published weights. In practice: a genre step from 1.0 to 0.85 costs about 5 chemistry points, and a 3 BPM gap about 1.5–3 points.
- The diagonal key move scoring as high as 0.96, above a plain one-step move (0.90), matches Mixgraph's own finding that DJs choose the diagonal at 1.6 times chance ([learn article](https://www.mixgraph.io/learn/do-djs-actually-mix-in-key)). The harmonic table may have been tuned to observed DJ behaviour. This is unconfirmed.
- The vocal dimension does nothing on public track pages: `vocal_presence` is unfilled and the score is a constant default. Either vocal detection is not deployed for most of the catalogue or it was not run on the sampled tracks. In the sample, the "vocals" claim is marketing, not a working check.
- Mixing notes are templated, not written by AI. The `transition_explanations` flag points to a richer, gated explanation, possibly the AI assistant (Anthropic), but no page confirms this.

### Gaps
- No published weights, formulas or calibration curve for the 93 cap. The fit above is an estimate.
- How intent changes the weights is described only qualitatively. All sampled records came from track pages, which run with no intent set.
- How the texture modifier enters the formula (multiplied or added) is not published; my proxy is a guess at its inputs.
- Whether logged-in or Pro users get a different scorer was not checked, because no account was created.

## 2. How ratings feed suggestions: who rates, what is rated, pooled or personal

### Takeaway
Ratings are pooled. Every statement says DJ ratings tune the scores for everyone, and the privacy
policy says algorithms improve through "aggregated feedback". The records carry a per-pair
`community_feedback` slot and a logged feature vector (`learningFeatures`, schema "core-v1"),
which looks built for training. But `community_feedback` was null on every sampled pair, even
popular tech house tracks. No page says one DJ's ratings change that DJ's own transition
suggestions. Personalisation that does exist sits in Discovery Weekly, set memory and the mixing
style card. Ratings are also sparse: about 1.1 rated transitions per registered account.

### Cited Findings
- Live Mode asks the DJ to rate each transition, which the store copy says improves future suggestions. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- When DJs rate transitions, Mixgraph learns what works and uses that signal to refine suggestions over time. — [How it works](https://www.mixgraph.io/how-it-works). The About page says this learning draws on real DJs and real sets. — [About](https://www.mixgraph.io/about)
- The privacy policy lists transition feedback, ratings and Live Mode session data among the data collected. It uses aggregated feedback to improve the mixing algorithms and also generates personalised recommendations. — [Privacy](https://www.mixgraph.io/privacy)
- Every track page says matches are refined using 14,000 community-rated transitions. — [Gasolina page](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)
- Free accounts can rate (`rate_transitions: true` in the embedded flags). — page source, [Fisher, Losing It](https://www.mixgraph.io/tracks/fisher-losing-it)
- `community_feedback` was null in all 239 sampled records, including tech house pages that show real usage data. — sample, e.g. [ACRAZE, Do It To It](https://www.mixgraph.io/tracks/acraze-do-it-to-it-extended-mix)
- A "How DJs actually play it" block lists transitions out of a track drawn from live sets, built flows and DJ ratings, and calls this real usage, not chemistry. Example: 9 DJs played ACRAZE "Do It To It" into Biscits "Freak". The Latin pages sampled had no such data. — [ACRAZE page](https://www.mixgraph.io/tracks/acraze-do-it-to-it-extended-mix); [Gasolina page](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)
- A "Charted together by DJs" block lists tracks that appear in the same Beatport charts, with counts of charts and of "owners". — [Gasolina page](https://www.mixgraph.io/tracks/daddy-yankee-gasolina); [El Alfa, 4 PA 4](https://www.mixgraph.io/tracks/el-alfa-4-pa-4)
- Pooled flows are mined. A Mixgraph study counted 7,055 adjacent pairs from 703 saved sets by 508 DJs, excluded 449 sets the AI made, and used DJs who switched harmonic matching off as a control. It says a database flag that marks AI-built sets is broken (it defaults to true). — [Do DJs actually mix in key?](https://www.mixgraph.io/learn/do-djs-actually-mix-in-key)
- Personal features. Discovery Weekly starts from the artists and genres picked at signup, then refines a taste profile each week from saves, skips, flows and mixing history. — [Discovery Weekly](https://www.mixgraph.io/discovery-weekly). Pro adds set memory (evidence across sets) and a shareable mixing style card. — [Pricing](https://www.mixgraph.io/pricing). The privacy policy also mentions a per-account engagement score used to personalise. — [Privacy](https://www.mixgraph.io/privacy)
- Counters on the same day do not agree. On 3 Dec 2026 the home page said 11,992 rated transitions ([mixgraph.io](https://www.mixgraph.io)), the pricing page 14,089 ([Pricing](https://www.mixgraph.io/pricing)), and track pages "14,000". The chemistry glossary said 5,622 on 11 Aug 2026 ([Glossary: chemistry](https://www.mixgraph.io/glossary/chemistry)).

### Inferences
- `learningFeatures` (schema "core-v1") reads like a log of the features shown with each suggestion, so later ratings or plays can be regressed against them to re-tune the weights or train a re-ranker. That is the likely meaning of "tuning", but nothing public says a model has been trained or shipped.
- With about 12,000 ratings across about 10,750 accounts and 479,000 tracks, almost no single pair has more than one rating. A per-pair adjustment would rarely fire, which fits `community_feedback` being null everywhere. The more plausible use is global re-weighting of the sub-scores.
- "Played into" (from live sessions, flows and ratings) and "charted together" (Beatport charts) are the actual behavioural signals shown to users. They sit beside the chemistry list and do not re-rank it.

### Gaps
- Unknown: the rating scale (thumbs, stars or worked/rough) and whether Flow Builder pairs can be rated too, since the rating screen sits behind a login.
- Unknown: whether a DJ's own ratings ever re-rank that DJ's Live Mode list. No page says so either way.
- Unknown: why the home and pricing counters differ (different definitions, or ratings versus rating events).

## 3. Where the catalogue and audio analysis come from, and how the counters changed

### Takeaway
The catalogue is built from store and streaming metadata. Each track carries a Spotify ID and a
Beatport ID. Artwork comes from Spotify and Beatport, previews from Apple/iTunes, and genre labels
follow Beatport's (and former Beatsource's) taxonomy. Key and tempo come "off the release". Its
key-confidence column is imported and reads 1.000 on almost every track. On top of that, Mixgraph
runs its own analyser for drive, groove, brightness, warmth, bass weight and percussive ratio.
Several fields carry Spotify's exact audio-feature names. Requests add tracks, and the Mac and
Windows Bridge app analyses a DJ's own files locally. Growth from 19 Aug to 3 Dec 2026: tracks
443,714→479,388, accounts 4,439→10,755, rated transitions 5,508→11,992 (home page counters).
Sign-ups slowed sharply in November.

### Cited Findings
**Sources named by Mixgraph**
- Footer on every page: album artwork via Spotify and Beatport; music previews from iTunes. — [mixgraph.io](https://www.mixgraph.io)
- Terms §6: track metadata and audio features are supplied through Spotify and other third parties. — [Terms](https://www.mixgraph.io/terms)
- Home page: key and tempo come from the release; energy, groove, mood and vocals are Mixgraph's own read of the audio. — [mixgraph.io](https://www.mixgraph.io). The builder page instead says all 440,000+ tracks are analysed in-house, each with its own key, tempo, energy and texture. — [Build](https://www.mixgraph.io/build). The App Store says every track is audio-analysed for BPM, key, energy, groove, brightness, warmth, bass weight and vocal character. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Mixgraph's own imported key-confidence column reads exactly 1.000 on 442,719 of 443,242 tracks, so it is never published. — [Glossary: key confidence](https://www.mixgraph.io/glossary/key-confidence)
- The engine reasons on the raw stored tempo. A half-time fix (shipped 10 Aug 2026) runs only in the display layer of genre pages. The catalogue stores drum & bass the way Beatport, Rekordbox, Traktor and Serato show it, and fixing the analyser itself "is not done". Of 443,201 tracks, 46,678 (10.5%) are stored under 95 BPM, including 81.9% of drum & bass. The article says the audit SQL lives in the site's source repository. — [Why is drum & bass 87 BPM?](https://www.mixgraph.io/learn/why-is-drum-and-bass-87-bpm)
- Track requests: search results come from Apple Music's catalogue, and Pro users can paste a Spotify or Apple Music link. A request is sourced, analysed and reviewed before it goes live. — [Request a track](https://www.mixgraph.io/learn/cant-find-a-track-request-it). Pricing says most requests land within a week (3 Dec 2026). — [Pricing](https://www.mixgraph.io/pricing). On 31 Aug it said two days. — [Wayback, pricing 31 Aug 2026](https://web.archive.org/web/20260831052442/https://www.mixgraph.io/pricing)
- Requests that come up repeatedly decide which artists are added next. — [Help us decide who to add](https://www.mixgraph.io/learn/help-us-decide-who-to-add-next)
- iOS track identification uses Apple's ShazamKit on the device. Only the matched title and artist reach Mixgraph, which logs them "for catalogue improvements". — [Privacy](https://www.mixgraph.io/privacy)
- Previews: 30-second clips streamed from Apple's iTunes CDN. — [Privacy](https://www.mixgraph.io/privacy). The App Store copy adds that previews are provided for track-identification purposes. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Bridge (beta 0.1.7, macOS 11+ and Windows 11) reads a Rekordbox XML export, matches what it can, and analyses unmatched files (promos, edits, white labels) on the user's computer. Audio never leaves the machine. — [Bridge](https://www.mixgraph.io/bridge)
- Infrastructure named in the privacy policy: Supabase (database and auth), Stripe, Postmark, Google Cloud, Cloudflare, Anthropic, Sentry and Expo push. The app is React Native (AsyncStorage). — [Privacy](https://www.mixgraph.io/privacy)

**What the page source shows (sample)**
- Track records hold `spotify_id`, `beatport_id`, `key` (0–11) and `mode` (0/1), `energy`, `valence`, `danceability`, `instrumentalness`, `loudness`, `duration_ms`, `popularity` (0–100), `release_date`, `original_release_year` and `genre_tags`. These match the field names and encodings of Spotify's track and audio-features objects. A second group (`drive`, `groove`, `brightness`, `warmth`, `bass_weight`, `percussive_ratio`, `vocal_presence`) is stored at 6-decimal precision, against 9 decimals for the Spotify-named fields. Artwork URLs point at i.scdn.co (Spotify's CDN) and geo-media.beatport.com; previews go through Mixgraph's own `/api/preview/` path. — page source, [Gasolina](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)
- All 12 sampled tracks, Latin and electronic, carried a Beatport ID. — sample
- Genre tags use Beatport's labels: "140 / Deep Dubstep / Grime", "Hard Dance / Hardcore / Neo Rave", "Trap / Future Bass", "Bass / Club", "Psy-Trance". — [87 BPM article](https://www.mixgraph.io/learn/why-is-drum-and-bass-87-bpm). The home page shows "Techno (Peak Time / Driving)" and "Melodic House & Techno". — [mixgraph.io](https://www.mixgraph.io). Latin tags seen: Latin, Reggaeton, Dembow, Latin Pop, Latin Hip-Hop, Latin Dance, Latin House, Latin Tech, Salsa, Merengue, Bachata, Regional Mexican, Caribbean, Dancehall. — sample

**Outside context**
- On 27 Nov 2024 Spotify closed the Audio Features and Audio Analysis endpoints to new Web API use cases. Apps with existing extended access were not affected. — [Spotify for Developers blog](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api). NC Digital Limited was incorporated on 28 Apr 2025. — [Companies House](https://find-and-update.company-information.service.gov.uk/company/16413452) (via `../Music maps and DJ transitions/verification.md`)

**Counters over time (Wayback Machine; the home captures are of the page's data payload)**

| Date (home page) | Tracks analysed | Artists | New per day | DJs on Mixgraph | Joined last month | Rated transitions |
|---|---|---|---|---|---|---|
| 19 Aug 2026 | 443,714 | 98,739 | 257 | 4,439 | 1,959 | 5,508 |
| 30 Aug 2026 | 448,417 | 99,724 | 307 | 5,627 | 2,528 | 6,488 |
| 20 Sep 2026 | 455,614 | 100,819 | 343 | 7,298 | 2,701 | 8,068 |
| 11 Oct 2026 | 466,392 | 102,431 | 341 | 9,041 | 2,509 | 9,904 |
| 26 Oct 2026 | 473,072 | 103,116 | 305 | 9,825 | 1,916 | 10,813 |
| 1 Dec 2026 | 476,821 | 105,045 | 300 | 10,707 | 714 | 11,975 |
| 3 Dec 2026 (live) | 479,388 | 105,162 | ~310 | 10,755 | 727 | 11,992 |

Sources: [19 Aug](https://web.archive.org/web/20260819173056/https://www.mixgraph.io/?_rsc=2KL1Z59l3IHvwg2r), [30 Aug](https://web.archive.org/web/20260830191822/https://www.mixgraph.io/?_rsc=fR1EFY1tzeGM4sKq), [20 Sep](https://web.archive.org/web/20260920073810/https://www.mixgraph.io/?_rsc=LUvWKQ1pgCtn4tY3), [11 Oct](https://web.archive.org/web/20261011171408/https://www.mixgraph.io/?_rsc=94M2Uh9mqBL9SPxv), [26 Oct](https://web.archive.org/web/20261026134216/https://www.mixgraph.io/?_rsc=GmrtU-DBFIrsQ7Kv), [1 Dec](https://web.archive.org/web/20261201181332/https://www.mixgraph.io/?_rsc=aJZhXg5BVk2EtAum), [live](https://www.mixgraph.io)

| Date (pricing page) | Catalogue line | Added last month | Joined last month | "DJ-rated transitions" |
|---|---|---|---|---|
| 19 Aug 2026 | 445,418 tracks, 97,998 artists | 7,802 (~260/day) | 1,958 | 6,358 |
| 31 Aug 2026 | 449,711 tracks, 98,980 artists | 9,446 (~310/day) | 2,510 | 7,415 |
| 20 Sep 2026 | 456,054 tracks, 100,009 artists | 10,328 (~340/day) | 2,688 | 9,407 |
| 11 Oct 2026 | 465,049 tracks, 101,579 artists | 11,278 (~380/day) | 2,525 | 11,617 |
| 26 Oct 2026 | 469,238 tracks, 102,231 artists | 9,964 (~330/day) | 1,972 | 12,701 |
| 3 Dec 2026 (live) | not shown | 9,409 (~310/day) | 727 | 14,089 |

Sources: [19 Aug](https://web.archive.org/web/20260819173105/https://www.mixgraph.io/pricing), [31 Aug](https://web.archive.org/web/20260831052442/https://www.mixgraph.io/pricing), [20 Sep](https://web.archive.org/web/20260920073820/https://www.mixgraph.io/pricing), [11 Oct](https://web.archive.org/web/20261011171600/https://www.mixgraph.io/pricing), [26 Oct](https://web.archive.org/web/20261026134226/https://www.mixgraph.io/pricing), [live](https://www.mixgraph.io/pricing)

- From August to October the pricing page described the catalogue as "scored on key, tempo and energy" and as 440,000+ tracks "across electronic and dance genres". — [Wayback, pricing 19 Aug 2026](https://web.archive.org/web/20260819173105/https://www.mixgraph.io/pricing)
- The How it works page did not change between 20 Sep and 3 Dec 2026. — [Wayback, 20 Sep 2026](https://web.archive.org/web/20260920073820/https://www.mixgraph.io/how-it-works); [live](https://www.mixgraph.io/how-it-works)
- Google Play still shows 500+ installs, last updated 30 Aug 2026. — [Google Play](https://play.google.com/store/apps/details?id=io.mixgraph.app)

### Inferences
- Catalogue spine: Beatport (with former Beatsource Latin and open-format content) supplies release, BPM, key and genre, given the IDs, the genre names, the Beatport-chart feature and the statement that drum & bass is stored the way Beatport shows it. Spotify supplies IDs, artwork, popularity and release dates. Apple supplies previews and request search. Treat this as likely, not confirmed: no page names Beatport as the BPM and key source.
- The Spotify-named features (energy, valence, danceability, instrumentalness, loudness) have three possible origins: (a) an older Spotify developer app that kept audio-features access after November 2024; (b) a third-party dataset or API that mirrors Spotify's features; or (c) Mixgraph's own models trained to output Spotify-style values. The terms point to (a) or (b). The differing decimal precision points to two separate pipelines. Not resolved.
- Mixgraph's own analyser (drive, groove, texture) most likely runs on 30-second previews, not full tracks. The "most energetic section" wording fits a preview window, since previews are usually cut from the chorus. Mixgraph does not hold users' files, and only Bridge analyses full local audio. This is a hypothesis; the site's "analysed in-house" claims do not say which audio is used.
- New accounts fell from about 2,500 a month (Sept–Oct) to about 720 (November), while ratings grew by only about 1,160 over the five weeks to 1 Dec. The rating loop is thinning as growth slows.

### Gaps
- No page names the BPM and key source outright. The Beatport track page for Gasolina (ID 20890090) returned 403 and could not be compared.
- The earliest Wayback capture (17 Jul 2026) was unreadable, and the bare home URL was never captured, so pre-August counters are missing.
- Whether the full audio or a preview is analysed is not stated anywhere.

## 4. Genre list, Latin and Latin-adjacent track counts, and how Latin tracks actually score

### Takeaway
The /bpm-for index lists 58 "editorial" genres. Reggaeton is the only Latin genre with a page (319
tracks, median 95 BPM). There are no pages for Latin, Latin house, dembow, moombahton, cumbia,
bachata, salsa, merengue or dancehall. Underneath, the catalogue does tag salsa, merengue,
bachata, dembow and other Latin styles: 1,378 tracks were tagged "Latin" on 11 Aug 2026. The
sampled Latin pages show four problems. Tempo is stored at two octaves inside one genre, and
retrieval does not fold them together. The "Latin" umbrella tag makes merengue, bachata,
reggaeton and dembow count as the same genre. Salsa gets matched to hip-hop and trap at the same
BPM number. And the vocal and instrumentalness readings are meaningless for vocal-led Latin
songs.

### Cited Findings
- All 58 genre pages, grouped as on the index: House (deep, soulful, melodic, afro, disco, acid, house, tech, progressive, tribal, garage, bass); Techno (dub, melodic, minimal, Detroit, techno, acid, industrial, hard); Trance (progressive, vocal, trance, uplifting, tech, psy); Bass/Breaks (UK garage, breakbeat, dubstep, brostep, trap EDM, future bass, jungle, liquid DnB, drum & bass, neurofunk); Hardstyle/Hardcore (hardstyle, rawstyle, happy hardcore, UK hardcore, gabber, frenchcore); Hip-hop/Soul (R&B, hip-hop, trap hip-hop); Disco/Funk (funk, nu-disco, disco); Ambient/Downtempo (ambient, downtempo, chillout, trip-hop); Other (reggaeton, synthwave, afrobeats, amapiano, pop, electro). — [BPM by genre](https://www.mixgraph.io/bpm-for); [sitemap](https://www.mixgraph.io/sitemap.xml)
- Track counts per page (measured 2–3 Dec 2026): reggaeton 319 (median 95); afro house 13,316 (122); amapiano 6,566 (113); afrobeats 244 (110); hip-hop 1,205 (105, 46% of tempos flagged for review); R&B 885 (108, 40% flagged); pop 2,379 (120); trap (hip-hop) 180 (144); trap (EDM) 180 (144, identical to the hip-hop trap page); tribal house 64 (130). For scale: techno 45,896, tech house 27,073, house 21,732. — [reggaeton](https://www.mixgraph.io/bpm-for/reggaeton), [afro house](https://www.mixgraph.io/bpm-for/afro-house), [amapiano](https://www.mixgraph.io/bpm-for/amapiano), [afrobeats](https://www.mixgraph.io/bpm-for/afrobeats), [hip-hop](https://www.mixgraph.io/bpm-for/hip-hop), [R&B](https://www.mixgraph.io/bpm-for/r-b), [pop](https://www.mixgraph.io/bpm-for/pop), [trap hip-hop](https://www.mixgraph.io/bpm-for/trap-hip-hop), [trap EDM](https://www.mixgraph.io/bpm-for/trap-edm), [tribal house](https://www.mixgraph.io/bpm-for/tribal-house), [techno](https://www.mixgraph.io/bpm-for/techno), [tech house](https://www.mixgraph.io/bpm-for/tech-house), [house](https://www.mixgraph.io/bpm-for/house)
- No /bpm-for page exists for Latin, Latin house, dembow, moombahton, cumbia, bachata, salsa, merengue or dancehall. Tribal house's blurb mentions Latin American roots. — [sitemap](https://www.mixgraph.io/sitemap.xml); [BPM by genre](https://www.mixgraph.io/bpm-for)
- Reggaeton page (3 Dec 2026): median 95, middle half 90–98, 9 in 10 between 87 and 102. 64 tempo outliers were removed with a Tukey IQR fence, no track was half-time corrected, and 26 (8.2%) were flagged for review. Across 139 tracks from 2020–2026 the median drifted from 92 to 94. Keys: 73% minor, 1A most common (9.1%). Top artists: Daddy Yankee 22, Bad Bunny 17, J Balvin 17, Don Omar 13. The "why this tempo" and production tips read as generic editorial copy. — [Reggaeton](https://www.mixgraph.io/bpm-for/reggaeton)
- The half-time fix only ever doubles: a track is doubled if it sits under 95 BPM and twice its value lands in the genre's range. Reggaeton took zero corrections. — [87 BPM article](https://www.mixgraph.io/learn/why-is-drum-and-bass-87-bpm)
- Gasolina's track page compares it with 1,378 Latin-tagged tracks (measured 11 Aug 2026). It rates Gasolina's energy at 28%, gentler than 94% of Latin, so the page files it as a warm-up record. — [Gasolina](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)
- Sampled Latin tracks, with Mixgraph's stored values (page source):

| Track page | Tags | Stored BPM | Key | Energy | Instrumentalness | Groove | Loudness |
|---|---|---|---|---|---|---|---|
| [Gasolina, Daddy Yankee](https://www.mixgraph.io/tracks/daddy-yankee-gasolina) | Latin, Reggaeton | 96 | 7B | 0.28 | 0.76 | 0.59 | −14.2 dB |
| [Callaita, Bad Bunny](https://www.mixgraph.io/tracks/bad-bunny-callaita) | Latin, Reggaeton | 165 | 10B | 0.43 | 0.87 | 0.78 | −10.3 dB |
| [4 PA 4, El Alfa](https://www.mixgraph.io/tracks/el-alfa-4-pa-4) | Latin, Dembow | 125 | 6A | 0.63 | 0.68 | 0.75 | −6.7 dB |
| [S91, Karol G](https://www.mixgraph.io/tracks/karol-g-s91) | Latin | 96 | 6A | 0.63 | 0.92 | 0.25 | −10.8 dB |
| [Suavemente, Elvis Crespo](https://www.mixgraph.io/tracks/elvis-crespo-suavemente) | Latin, Merengue | 124 | 5A | 0.42 | 0.78 | 0.56 | −11.5 dB |
| [La Bilirrubina, Juan Luis Guerra 4.40](https://www.mixgraph.io/tracks/juan-luis-guerra-440-la-bilirrubina) | Latin, Merengue | 97 | 4B | 0.17 | 0.72 | 0.05 | −19.9 dB |
| [Conteo Regresivo (Salsa), Gilberto Santa Rosa](https://www.mixgraph.io/tracks/gilberto-santa-rosa-conteo-regresivo-salsa-version) | Latin, Salsa | 164 | 5A | 0.33 | 0.91 | 0.46 | −13.8 dB |
| [Despacito (Versión Salsa), Victor Manuelle](https://www.mixgraph.io/tracks/victor-manuelle-despacito-versin-salsa) | Latin Pop, Salsa | 97 | 10A | 0.52 | 0.71 | 0.27 | −10.1 dB |
| [Bachata Rosa (2025 Remastered), Juan Luis Guerra 4.40](https://www.mixgraph.io/tracks/juan-luis-guerra-440-bachata-rosa-2025-remastered) | Bachata | 117 | 9B | 0.41 | 0.57 | 0.35 | −12.5 dB |

  `vocal_presence` was null on all nine. Gasolina's record shows release date 8 Jan 2025 with original year 2005, so the catalogue keeps a re-release and the original year.
- What the top candidates looked like (page source):
  - Salsa at 164 (Conteo Regresivo): candidates at 161–164 BPM, mostly hip-hop, R&B and trap, plus one salsa track.
  - Salsa at 97 (Despacito salsa): candidates at 94–99, a mix of salsa, Latin pop, hip-hop, merengue and reggaeton.
  - Reggaeton at 165 (Callaita): 162–168 (reggaeton, Latin, hip-hop, dancehall).
  - Reggaeton at 96 (Gasolina): 93–96 (Latin and reggaeton).
  - Merengue at 124 (Suavemente): 122–127 (bachata, Latin, R&B, trap, Latin dance).
  - Merengue at 97 (La Bilirrubina): 94–100 (regional Mexican, R&B, afrobeats, hip-hop).
  - Dembow at 125 (4 PA 4): 122–128 (Latin house, afro house, merengue, regional Mexican).
- Earlier research found merengue BPMs on Beatport clustered around 124–130, while dance sources give 160–200, and salsa ranges from 120–130 to 150–250. Those notes read the spread as sources counting different pulses. — `../Music maps and DJ transitions/latin_open_format_djing.md`, citing [The Dance Dojo](https://thedancedojo.com/blog/how-to-tell-the-difference-salsa-bach), [DJ TechTools forum](https://forum.djtechtools.com/t/spanish-music-and-some-things-to-note/64763), [Beatport listing](https://www.beatport.com/track/-/20881616)

### Inferences
- Reggaeton and salsa are each stored at two tempo octaves (about 96 and about 165). Candidate retrieval uses a narrow window on the raw number, and the display fix never halves. So a reggaeton track stored at 165 never meets one stored at 96, and the 64 reggaeton "outliers" dropped from the genre page are most likely the double-stored ones. For a Latin DJ this splits each genre into two islands.
- Matching on the BPM number alone pairs salsa with hip-hop and trap stored at the same number, with rhythmic 0.96–1.0 and only a 0.85 genre factor. Nothing in the scorer models the rhythm pattern (clave, dembow, 2/4 merengue, half-time trap).
- Because the "Latin" umbrella counts as the same genre (factor 1.0), merengue→reggaeton or merengue→bachata pays no genre penalty, while Tech House→House pays 15%. The genre factor is tuned for electronic sub-genres and is blind inside Latin.
- The energy and groove readings look like loudness-driven artefacts on older Latin masters. La Bilirrubina at −19.9 dB reads energy 0.17 and groove 0.05, and Gasolina reads 0.28, which the page turns into a "warm-up" record. Instrumentalness of 0.57–0.92 on vocal-led songs suggests the vocal signal cannot work for this music, even if it were switched on.
- Latin coverage is thin and lopsided: hundreds of reggaeton tracks against tens of thousands of techno and house tracks. Some match lists (salsa at 164) are filled mostly with non-Latin tracks.

### Gaps
- The full list of Latin genre tags and their counts is not published. Only the 1,378 "Latin" figure appears, and it dates from 11 Aug.
- The sampled BPMs could not be checked against Beatport or Rekordbox here. Which octave is "right" for each song was not established, only that both octaves coexist within a genre.
- Twelve pages is a small sample; another Latin page may behave differently.

## 5. Rekordbox import and export

### Takeaway
Import reads a Rekordbox collection XML (File → Export Collection), either uploaded on the web
(Pro) or watched by the Bridge desktop app. Tracks are matched to the catalogue on title, artist
and mix version. Unmatched tracks get key and BPM scoring only on the web; Bridge analyses them
locally for all six dimensions. Mixgraph also reads star ratings, play counts and comments, and
publishes daily statistics pooled across every imported library. Nothing says cues, hot cues,
beatgrids or history playlists are read. Export to Rekordbox XML, M3U and CSV is listed as a Pro
feature, but the Bridge page says the round trip back into Rekordbox "has not shipped".

### Cited Findings
- Bridge: export the collection as XML once, point Bridge at the file, and it matches tracks to the catalogue, analyses the rest on the computer, and re-syncs whenever the file changes. It never changes files, and file paths never leave the machine. It flags when Rekordbox has moved on and the export is stale. Rekordbox only, on Mac and Windows; Serato, Traktor and Engine DJ are not supported. Pairing is free, syncing is Pro. — [Bridge](https://www.mixgraph.io/bridge)
- The Bridge page says that turning sets built in Mixgraph back into something Rekordbox can open "has not shipped". — [Bridge](https://www.mixgraph.io/bridge). In contrast, pricing lists flow export as Rekordbox XML, M3U and CSV for Pro, plus "USB export", and Pro copy mentions export for Rekordbox or Serato. — [Pricing](https://www.mixgraph.io/pricing); [mixgraph.io](https://www.mixgraph.io)
- Matching checks title, artist and mix version together, not file names. Original, extended, remix and radio edit count as different tracks. Unmatched tracks stay in the library as first-class entries, scored on BPM and key only, and upgrade on their own if a request later lands. Common reasons for a miss: bootlegs, white labels, promos, regional exclusives, vinyl rips. — [Why your Rekordbox library didn't fully match](https://www.mixgraph.io/learn/why-your-rekordbox-library-didnt-fully-match)
- Flow Builder labels unanalysed tracks "BPM + key". — [Flow Builder](https://www.mixgraph.io/flow-builder). Bridge, per pricing, scores the whole Mac library on all six dimensions, including tracks Mixgraph has never seen. — [Pricing](https://www.mixgraph.io/pricing)
- Glossary pages publish stats "updated daily from Rekordbox collections DJs have imported": 83.2% of tracks have no star rating and 2.3% have five stars; 74.4% have never been played, with a median of 2 plays among those that have; 27.2% carry a comment, with a median length of 18 characters. — [Star rating](https://www.mixgraph.io/glossary/star-rating); [Play count](https://www.mixgraph.io/glossary/play-count); [Comment field](https://www.mixgraph.io/glossary/comment-field)
- The hot cue and memory cue glossary pages carry no such library statistics. — [Hot cue](https://www.mixgraph.io/glossary/hot-cue); [Memory cue](https://www.mixgraph.io/glossary/memory-cue)
- The "My Library" toggle in Flow Builder and Live Mode limits suggestions to the DJ's own tracks. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)

### Inferences
- The import reads at least title, artist, mix name, rating, play count and comments from the XML, and aggregates the per-track metadata across users. Cue and beatgrid data is probably not used, since nothing in the scoring or the notes refers to cue positions.
- The web export is most likely a file the DJ imports into Rekordbox by hand. The "not shipped" line probably refers to automatic sync back through Bridge.

### Gaps
- No field list for the import is published; whether `TEMPO`/beatgrid, `POSITION_MARK` (cues) or history playlists are read is unknown.
- What the exported Rekordbox XML contains (a playlist only, or cue points too) was not verified, because export needs a Pro account.

## 6. Privacy policy, terms and store labels: what is collected, pooled, or used for training

### Takeaway
Mixgraph collects account details, usage (browsing, favourites, flows, Live Mode sessions),
transition ratings and first-party analytics, and uses aggregated feedback to improve its
algorithms. Imported Rekordbox metadata is pooled into public statistics. Nothing says user data
trains a machine-learning model, and nothing rules it out. Library paths stay on the device;
microphone audio is processed on the device. The store labels are lighter than the policy.

### Cited Findings
- Collected: email, encrypted password, DJ preferences; tracks browsed and favourited; playlists; Live Mode session data; transition feedback and ratings. First-party analytics (page and screen views, sessions, feature use, prompt interactions) is stored on Mixgraph's own infrastructure and used to compute a per-account engagement score and acquisition source that shape personalisation and communications. Raw events are kept 12 months; anonymous device IDs are dropped after 90 days. Email opens and clicks are tracked. Last updated 16 Sep 2026. — [Privacy](https://www.mixgraph.io/privacy)
- Uses: provide and improve the service, generate personalised recommendations, save sessions, and improve mixing algorithms "through aggregated feedback". — [Privacy](https://www.mixgraph.io/privacy)
- Sharing: no selling. Processors: Supabase, Stripe, Postmark, Google Cloud, Cloudflare, Anthropic (for AI features), plus Sentry for crash reports. Optional ad measurement (Google Ads, OpenAI pixel) is off until the user consents, and DJ searches and library contents are not sent as conversion data. — [Privacy](https://www.mixgraph.io/privacy)
- Spotify connection: username, email, and playlist reads at import time. — [Privacy](https://www.mixgraph.io/privacy)
- Mobile: the microphone is used only for "Identify track", on device via ShazamKit; only the matched title and artist are sent, and the request is logged for catalogue improvements. No advertising or hardware IDs are collected. — [Privacy](https://www.mixgraph.io/privacy)
- Terms (19 Aug 2026): algorithms and recommendations are proprietary; users keep ownership of their playlists and grant a licence to store and display them; track metadata and audio features come from Spotify and others; scraping is prohibited; minimum age 16; English law. — [Terms](https://www.mixgraph.io/terms)
- Flows stay private unless shared later. — [About](https://www.mixgraph.io/about)
- App Store labels. Data linked to the user: usage data (product interaction) for analytics, personalisation and app functionality; user ID; email; user content (customer support). Not linked: search history, crash data. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Google Play data safety: no data shared with third parties. Collected: photos (optional), app interactions, other user content and actions, crash logs, diagnostics, device IDs, name, email, user IDs. Encrypted in transit; deletion on request. — [Google Play data safety](https://play.google.com/store/apps/datasafety?id=io.mixgraph.app)
- Pooled reuse in practice: library statistics from imported Rekordbox collections ([Star rating](https://www.mixgraph.io/glossary/star-rating)) and a published study of users' saved flows ([Do DJs mix in key?](https://www.mixgraph.io/learn/do-djs-actually-mix-in-key)).

### Inferences
- "Aggregated feedback" plus the logged `learningFeatures` makes pooled model tuning on user ratings and flows likely, and the policy does not forbid it. Imported library metadata is clearly pooled for statistics, and possibly for catalogue priorities, though only requests are named as a priority signal.
- For a privacy-minded Latin DJ, the trade is plain: Mixgraph pools ratings and library metadata across all users. Another Round's local-only design (`data/` never leaves the Mac) is a real difference.

### Gaps
- No statement about model training, retention of ratings, or whether pooled data is anonymised before analysis.
- No data processing agreement or sub-processor list beyond the named vendors.

## 7. Public engineering posts, interviews and founder commentary

### Takeaway
No Reddit thread, Product Hunt launch, Indie Hackers post, podcast or LinkedIn engineering post
about Mixgraph turned up in the searches run. The best technical material is Mixgraph's own
"Learn" articles and glossary "measured in our catalogue" blocks, which disclose the half-time
rule, the 93 cap and the flow-mining study. The App Store lists the developer and seller as an
individual (the founder), and the company is a one-person UK limited company as far as public
records show. No interview with the founder about the technology was found.

### Cited Findings
- Searches for Mixgraph on Reddit, Product Hunt, Indie Hackers and LinkedIn returned only Mixgraph's own pages and store listings (search summary). — [App Store](https://apps.apple.com/us/app/id6762545406); [mixgraph.io](https://mixgraph.io/)
- A third-party app directory lists the app as "Mixgraph: DJ Mixing Assistant", an earlier store name (search summary). — [mwm.ai](https://mwm.ai/apps/mixgraph-dj-mixing-assistant/6762545406)
- The App Store names an individual as developer and seller. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406). Search summaries describe the founder as a DJ who built the tool for himself (search summary; no primary interview found).
- Technical disclosures in Mixgraph's own articles: the half-time rule and its SQL audit ([87 BPM](https://www.mixgraph.io/learn/why-is-drum-and-bass-87-bpm)); the flow-mining study ([mix in key](https://www.mixgraph.io/learn/do-djs-actually-mix-in-key)); chemistry calibration ([glossary](https://www.mixgraph.io/glossary/chemistry)); feature distributions ([groove](https://www.mixgraph.io/glossary/groove), [texture](https://www.mixgraph.io/glossary/texture)).
- A NeurIPS 2026 listing titled "In the Mix: AI Support for Live DJ Track Selection" came up in one search. It was not opened, and no link to Mixgraph is shown. — [NeurIPS 2026](https://neurips.cc/virtual/2026/160626) (search summary)

### Inferences
- The company publishes its methods openly to win search traffic ("Citing this" blocks, measured dates, SQL mentions). These pages are the most reliable view of the engine and are worth re-checking monthly.

### Gaps
- No user reviews: still too few App Store ratings to display.
- The NeurIPS 2026 paper was not read; it may be relevant to Another Round's play mode and should be checked separately.

## 8. Reconstructed engine (inference only, built from the findings above)

### Takeaway
Mixgraph is best understood as a Beatport/Spotify metadata catalogue, plus a preview-based feature
analyser, plus SQL candidate retrieval, plus a banded rule scorer, plus small popularity and era
boosts. Pooled usage signals sit beside it, and an LLM front end proposes and explains. Nothing in
the public evidence shows a learned ranker in production. The logging that one would need is in
place.

### Cited Findings
- Every component below rests on findings cited in questions 1–6: [How it works](https://www.mixgraph.io/how-it-works), [Glossary: chemistry](https://www.mixgraph.io/glossary/chemistry), [87 BPM article](https://www.mixgraph.io/learn/why-is-drum-and-bass-87-bpm), [Build](https://www.mixgraph.io/build), [Privacy](https://www.mixgraph.io/privacy), and the page source of the sampled track pages (e.g. [Gasolina](https://www.mixgraph.io/tracks/daddy-yankee-gasolina)).

### Inferences
1. **Ingest.** A catalogue row per release version (title, artist, mix name), keyed by Beatport and Spotify IDs. BPM, key and genre come from release metadata (Beatport-style genres). Popularity, release date and artwork come from Spotify. Previews come from Apple. New rows arrive daily from requests, new releases and artist back catalogues, about 300 a day.
2. **Features.** Spotify-style energy, valence, danceability, instrumentalness and loudness (origin unresolved, see question 3). Mixgraph's own drive, groove, brightness, warmth, bass weight, percussive ratio and vocal presence, probably computed on the 30-second preview (the "most energetic section"). Stored raw, with no tempo-octave correction.
3. **Retrieve.** A SQL query (Supabase Postgres) over the raw BPM window (about ±3–4 BPM, set by intent), a compatible Camelot set, an energy window and the genre tier (same, close, workable, risky), with user filters for key, genre, era, familiarity and "My Library". This is how the full catalogue can be "scored" in under 200 ms.
4. **Score.** Banded sub-scores. Harmonic from a Camelot lookup: 1.0 same key, 0.9 one step, up to 0.96 for the diagonal, 0.85 relative or two steps, 0.64–0.78 further. Rhythmic falls about 1–3 points per BPM of gap, steeper at slower tempos. Energy is banded by the gap versus the intent. Groove and mood are banded similarity. Vocal is a constant default when vocal data is missing. Contextual is 1.0, 0.95 or 0.85 by genre tier. Texture modifies the total. The weighted sum is rescaled and capped at 93.
5. **Rank.** Add a popularity boost and an era boost (other boost slots exist but are zero) and sort. Attach a templated `match_reason`, `mixing_notes`, `transition_quality` and `risk_level`.
6. **Log.** Store the 21-number `learningFeatures` vector with each suggestion, so ratings, Live Mode plays and flow adjacencies can later be joined to what was shown.
7. **Side signals.** "Played into" counts (from live sessions, flows and ratings) and "charted together" counts (Beatport charts), shown separately. Discovery Weekly per user from seeds plus saves and skips.
8. **LLM layer.** Anthropic-backed chat and set builder: the LLM proposes, the engine filters, the LLM picks among survivors and explains.

### Gaps
- Each numbered step is reconstructed; none is documented end to end by Mixgraph.

## 9. How Another Round could build the Latin equivalent

### Takeaway
Copy Mixgraph's structure (explainable sub-scores, intent, banded rules, logged features, usage
signals beside the score) but replace the inputs that fail on Latin music. Store two tempos per
track (grid and felt) and treat the rhythm family as a gate. Replace the "Latin = same genre"
umbrella with Rafa's own genre graph. Normalise energy by era and genre. Make vocals the
first-class risk, measured over time. Phrase recipes as techniques (cut, echo, acapella,
mashup), not only as BPM-window blends. In place of pooled ratings, use his own Rekordbox
history, his one-tap ratings, and the mashups he owns, over a rule-based prior.

### Cited Findings
- Mixgraph's retrieval uses the raw stored BPM; its octave fix is display-only and only doubles; reggaeton and salsa appear at both about 96 and about 165. — [87 BPM article](https://www.mixgraph.io/learn/why-is-drum-and-bass-87-bpm); sample pages in question 4
- Latin trap is felt at half its grid tempo, and analysers can tag half-time tracks an octave off. — `../Music maps and DJ transitions/latin_open_format_djing.md`, citing [TIDAL](https://tidal.com/magazine/article/what-makes-trap-trap/1-72722) and [Digital DJ Pool](https://digitaldjpool.com/blog/dj-bpm-guide/)
- Merengue is technically 2/4, and DJs struggle to find the downbeat and count bars in salsa, merengue and bachata. — [Digital DJ Tips](https://www.digitaldjtips.com/over-to-you-struggling-to-mix-latin-music) (via the same note)
- Salsa is built on a two-bar clave and runs verse, then montuno with call-and-response; tempo can rise during it. — [Wikipedia, Salsa (musical structure)](https://en.wikipedia.org/wiki/Salsa_(musical_structure)) (via the same note)
- Reggaeton is built on the looped dembow rhythm (3+3+2); Dominican dembow is a faster, harder derivative. — [RBMA, Dembow: a loop history](https://daily.redbullmusicacademy.com/2013/07/dembow-a-loop-history); [Berklee](https://www.berklee.edu/berklee-now/news/what-is-dembow-tracing-the-roots-of-a-global-phenomenon) (via the same note)
- DJ edits can bridge tempo inside a file, e.g. 16 bars from 100 BPM hip-hop into 124 BPM house; record pools are the main source of such edits. — [Digital DJ Pool, DJ edits explained](https://digitaldjpool.com/blog/dj-edits-explained/) (via the same note)
- Mixgraph shows usage ("played into" from live sets, flows and ratings) beside the score, not inside it. — [ACRAZE page](https://www.mixgraph.io/tracks/acraze-do-it-to-it-extended-mix)
- Rekordbox imports play histories from USB or SD exports. — [rekordbox FAQ](https://rekordbox.com/en/support/faq/operation-hints-7/) (via `commercial_dj_tools_landscape.md`)
- In DJustify's listening tests, quality depended on cue choice, and its checker's failure list was vocal cut mid-phrase, vocal collision, energy hole, bad entry point and mood mismatch. — [arXiv 2610.33434](https://arxiv.org/abs/2610.33434) (via `verification.md`)

### Inferences
**Per dimension: what Latin needs that Mixgraph's approach misses**
- **Rhythm (the biggest change).**
  - Store `grid_bpm` (what Rekordbox shows) and `felt_bpm` (what the dancer feels), plus a rhythm family: dembow loop, trap half-time, merengue 2/4, salsa clave, bachata, cumbia, four-on-the-floor house.
  - Retrieve on felt tempo with half and double folded together, so reggaeton at 96 and 165 meet.
  - Score rhythm in two parts: same-family tempo closeness, and a family-to-family table that says which pairs can blend at all (dembow↔Latin house can; salsa↔trap cannot), whatever the number says.
  - Allow big tempo jumps (reggaeton 95 → merengue 125+) as normal moves, scored by technique (cut on the one, echo out, acapella over, drop swap). Mixgraph's ±3 BPM window hides exactly the moves open-format Latin DJs make.
- **Vocals (first-class, not a constant).**
  - Latin tracks are vocal-led from bar 1: coros, pregón, DJ drops, ad-libs. Compute vocal activity over time (stem separation, run locally) and mark vocal-free windows near the intro and outro.
  - Score whether two windows can overlap without lyrics colliding, and steer recipes to cut or swap when they cannot. Mixgraph's `instrumentalness` (0.57–0.92 on vocal songs) shows a generic model will not do this.
- **Energy.**
  - Normalise by era and genre before comparing. Old merengue and classic reggaeton masters are quieter, which pushed Mixgraph to call Gasolina a warm-up record and La Bilirrubina "17% energy".
  - Let Rafa's plays and taps correct it: if he opens peak time with a record, it is a peak record. A per-track "crowd energy" he can set once is cheap and beats any acoustic estimate for hits.
- **Groove.** Replace one continuous groove number with rhythm family plus within-family similarity (dembow density, kick pattern, perc). Mixgraph's groove ranged 0.05–0.46 on salsa and merengue, which only says the measure was built for four-on-the-floor.
- **Harmony.**
  - Keep Camelot, with Mixgraph's finding that the diagonal move is common and safe.
  - Weight harmony by technique: it matters for blends and acapella overlays, barely for cuts. Many Latin transitions are cuts.
  - Use Rekordbox's or Mixed In Key's key, but flag band recordings (salsa, merengue) where tuning drifts and the key may change mid-song.
- **Mood.** Valence models trained on Western audio compress club music into 18–79. For Latin, era and sub-style are better mood proxies (old school vs new school, romantic vs perreo, tropical vs urban), and those already sit in Another Round's six genre bubbles.
- **Genre context.** Do not let an umbrella tag ("Latin") mean "same genre". Use Rafa's genre graph with explicit edge weights: reggaeton↔dembow close; reggaeton↔merengue a deliberate jump; salsa↔bachata adjacent; Latin trap↔new-school reggaeton close. Let his history move those weights.
- **Texture.** Keep it as a minor modifier, measured on the full local file, not a preview. Band recordings and electronic productions differ mostly in brightness and bass weight.
- **Structure (missing from Mixgraph entirely).** For salsa and merengue the natural entry and exit points are the montuno or jaleo and the coro repeats, not "the intro". Marking these once per track (manual first, then assisted) is what turns a score into a recipe.

**What can stand in for pooled ratings in a personal tool**
- **His Rekordbox history** (exported playlists and history): every consecutive pair he actually played is a positive example, his own version of Mixgraph's "played into". Read-only from an export, as the project rules require.
- **One-tap "worked / rough" per transition**, logged with a feature vector at suggestion time, the way Mixgraph logs `learningFeatures`, so the weights can be refit on his data later.
- **His mashups and edits**, which are pairs he already proved; per the project notes, the sketch's real mashup pairs come from his files.
- **A rule prior that is good on day one**, because ratings will be sparse. Mixgraph itself has about 1.1 ratings per account and still runs on rules. Blend his counts with the prior using shrinkage (more weight to his data as a pair or family accumulates plays).
- **Optional outside co-occurrence** (Mixgraph's "charted together" idea): Beatport (ex-Beatsource) Latin charts, read by hand or through an allowed API. Check terms before any automated use. No bulk scraping of tracklist sites.

### Gaps
- Which rhythm-family pairs blend versus need a cut is DJ knowledge, not published. It should come from Rafa's own judgement and history, then be tested.
- Stem-separation quality on Latin band recordings, and the run time on his Mac, are untested.
- Whether Rekordbox XML export carries the beatgrid and cue fields needed for structure marks is from memory and needs checking against a real export in `data/`.
