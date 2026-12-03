# Sequencing and next-track learning: what research and data exist for "which song follows which"

Researched 2026-12-02 for Another Round. Every finding cites the page it came from. "Read" means the page or PDF was opened in this session. "Snippet" means only a search-result summary or abstract was seen, so treat the detail as less certain. Work from before 2020 is marked **background**.

## 1. Playlist sequencing research: does order matter, and what did Spotify and the RecSys challenges learn?

### Takeaway
For ordinary streaming playlists the evidence says the surrounding songs matter more than their exact order. For DJ mixes, the one empirical study found order does matter, with smooth steps in timbre, tempo and loudness (key did not reach significance). The strongest reusable industry pattern is a two-stage system: generate candidates broadly, then re-rank a short list. Spotify's consumer features (AI DJ in 2023, Mix in 2025) publish no sequencing method. Mix blends songs in the order the user sets and does not choose the next song.

### Cited Findings
**Does order matter (streaming playlists)**
- **Background.** Vall, Quadrana, Schedl and Widmer compared popularity, song-based collaborative filtering and an RNN on two datasets of hand-curated playlists. Knowing more of the preceding songs ("context") improved next-song prediction, but popularity bias could mask the gain. Song order did not look crucial: they shuffled the order inside playlists and the RNN's accuracy held. Read (abstract): [arXiv 1807.04690](https://arxiv.org/abs/1807.04690). The 2019 journal version ("Order, context and popularity bias in next-song recommendations") reaches the same conclusion. Snippet: [Springer IJMIR 2019](https://link.springer.com/doi/10.1007/s13735-019-00169-8).
- Schweiger, Parada-Cabaleiro and Schedl (ISMIR 2021) analysed 704,166 user-generated playlists from a major streaming service. Some audio and metadata features varied up to 16% less between adjacent tracks than between tracks paired regardless of position, so playlist makers do smooth transitions somewhat. The paper also gives 17% for recommender-personalised playlists and 15% for professionally curated ones. Snippet (abstract and full-text excerpts): [Zenodo 5624369](https://zenodo.org/record/5624369).
- **Background.** The RecSys Challenge 2018 analysis says Markov-chain transition models beat order-agnostic models on log-likelihood. It also says there is little evidence that exact order matters to users, while the set of songs and direct song-to-song transitions seem to. Read (PDF intro): [Zamani, Schedl, Lamere, Chen, arXiv 1810.01520](https://arxiv.org/pdf/1810.01520).
- **Background.** In a 2024 study of albums, songs high in valence, energy and loudness tended to open the album. Between consecutive tracks, valence and energy tended to alternate up and down rather than climb steadily. The authors built an automatic album sequencer from these patterns; the abstract does not give a dataset size. Read (abstract): [Neto, Hartmann, Luck, Toiviainen, arXiv 2408.04383](https://arxiv.org/abs/2408.04383).

**Does order matter (DJ mixes)**
- **Background.** Kell and Tzanetakis (ISMIR 2013) analysed 114 BBC Essential Mix sets from 2009 to 2011 and compared them with the same sets shuffled, with 100 random sets of dance tracks and with 189 albums. Read (PDF): [archives.ismir.net/ismir2013/paper/000210.pdf](https://archives.ismir.net/ismir2013/paper/000210.pdf). Findings:
  - Timbre was the dominant factor. On the Echo Nest features, the mean timbre change between consecutive two-minute excerpts was 1.09 in DJ sets, 1.20 in the same sets shuffled, 1.44 in random dance tracks and 0.86 in albums.
  - Order mattered: the original sets differed significantly from their shuffles on timbre, tempo and loudness, but not on key. The authors conclude these DJs did not treat key as a primary concern.
  - The standard playlist method of ranking songs by similarity to the first track was not the best ordering. "Median" and "equal-step" orderings came closer to what the DJs actually played. The authors suggest transitions of roughly equal size work better than nearest-first, which drifts by the end of the set.
- **Background.** Bonnin and Jannach's survey of automated playlist generation (ACM Computing Surveys 47(2), 2014) is the standard map of approaches and evaluation designs. The full text was not available here. Snippet: [DOI 10.1145/2652481](https://www.springerprofessional.de/doi/10.1145/2652481). The same authors' ISMIR 2013 paper notes that a listener's next track may or may not depend only on the previous one. Snippet: [ISMIR 2013 paper 114](https://archives.ismir.net/ismir2013/paper/000114.pdf).
- **Background.** Kamehkhosh and Jannach (UMAP 2017) ran a user study of next-track recommenders. They found little evidence that offline accuracy measures track what users perceive, and they treat coherence with the most recent tracks (for example genre) as a quality dimension. Snippet: [UMAP 2017 PDF](https://web-ainf.aau.at/pub/jannach/files/Conference_UMAP_2017.pdf).

**Million Playlist Dataset and the RecSys Challenge 2018 (background)**
- The task was to continue a playlist with up to 500 tracks using Spotify's one million user-made playlists. The main track had 113 teams and 1,228 runs; the creative track had 33 teams and 239 runs. The best main-track scores were R-precision 0.2241 and NDCG 0.3946. Read: [arXiv 1810.01520](https://arxiv.org/abs/1810.01520).
- Several top-10 teams (vl6, Avito, HAIR, BachPropagate, IN3PD) used two stages: a high-recall first stage returns a small candidate set, and a high-precision second stage re-ranks it, mostly with pairwise learning-to-rank on gradient-boosted trees (XGBoost, GBDT, LambdaMART). The re-rankers used features from the first-stage models plus hand-crafted heuristics. Simple neighbourhood collaborative filtering was also competitive. Read (PDF, section on winning approaches): [arXiv 1810.01520](https://arxiv.org/pdf/1810.01520).
- One team gave the last tracks of a long seed playlist more weight. Overall, models did best when seed tracks were sampled at random from the playlist rather than taken from its start, and teams could not make good use of playlist titles. Read (PDF): [arXiv 1810.01520](https://arxiv.org/pdf/1810.01520).

**Spotify Sequential Skip Prediction and session modelling (background)**
- WSDM Cup 2019 released the Music Streaming Sessions Dataset: about 130 million public listening sessions, plus about 30 million held back for the leaderboard. The task was to predict whether a listener skips each track in the second half of a session (the `skip_2` label). Snippets: [MSSD paper, arXiv 1901.09851](https://arxiv.org/pdf/1901.09851); [AIcrowd challenge rules](https://www.aicrowd.com/challenges/spotify-sequential-skip-prediction-challenge/challenge_rules).
- Bittner et al., "Automatic Playlist Sequencing and Transitions" (Spotify, ISMIR 2017, pp. 442–448). The full text was not retrieved. Snippet: [dblp](https://dblp1.uni-trier.de/rec/conf/ismir/BittnerGHHJMM17.html). A 2025 paper describes it as keeping key, tempo and timbre continuous between tracks; that summary is secondhand. Snippet: [Sabancı AI DJ 2025 PDF](https://research.sabanciuniv.edu/52373/1/AI_DJ_AM2025.pdf). A related Spotify patent picks transition points between pairs of tracks. Snippet: [Justia patent 10803118](https://patents.justia.com/patent/10803118).
- Hansen et al. (Spotify, RecSys 2020, CoSeRNN) represent each user as a sequence of per-session embeddings. Recent listening plus session context (time of day, device) predicted what users stream better than static average taste did, and the model beat the prior state of the art by more than 10% on session and track ranking metrics. Code is public. Snippets: [KU research profile](https://researchprofiles.ku.dk/da/publications/contextual-and-sequential-user-embeddings-for-large-scale-music-r/); [GitHub spotify-research/cosernn](https://www.github.com/spotify-research/cosernn).
- A 2024 sequential music recommender used skips as negative signals in training, so that the next track a user actually kept sits closer to the session in embedding space. Snippet: [arXiv 2309.11623](https://arxiv.org/pdf/2309.11623).

**Spotify AI DJ (2023) and Mix (2025)**
- AI DJ launched in February 2023. Spotify describes it as its personalisation technology plus generative-AI commentary written with editors (OpenAI technology) and an AI voice, and says it improves with the user's feedback. No public description explains how it orders tracks. Snippets: [Spotify newsroom 2023-02-22](https://newsroom.spotify.com/2023-02-22/spotify-debuts-a-new-ai-dj-right-in-your-pocket/); [TechCrunch 2023-02-22](https://techcrunch.com/2023/02/22/spotify-launches-dj-a-new-personalized-music-lineup-that-includes-ai-powered-commentary/).
- Mix launched in beta for Premium on 2025-08-19 and adds transitions between tracks already in a playlist. "Auto" blends them instantly. Custom transitions adjust volume, EQ and effects with presets such as Fade and Rise, and use waveform and beat data to find transition points. The app shows each track's key and BPM so the user can reorder the playlist. The article describes no automatic choice or reordering of songs. A 2026-05-19 update extends Mix to desktop. Read: [Spotify newsroom 2025-08-19](https://newsroom.spotify.com/2025-08-19/mix-your-favorite-playlists-seamlessly-by-adding-your-own-transitions/).
- In September 2025 Spotify added "Mixed by" playlists from artists including Martin Garrix and PinkPantheress. A search summary also says Premium libraries became usable inside rekordbox, Serato and djay. Snippet: [Spotify newsroom 2025-09-22](https://newsroom.spotify.com/2025-09-22/mixed-playlists-debut-martin-garrix-pinkpantheress-sofi-tukker/).

### Inferences
- The two lines of evidence fit together. Streaming listeners mostly care which songs are in the playlist; DJ sets show measurable sequencing structure, and DJ-MC (section 2) found listeners rewarded transitions specifically. A DJ tool should model the pair (A, then B) directly and not only "songs like A."
- Kell's equal-step result argues against filling all lanes with A's nearest neighbours. A mix of step sizes (one close option, one bigger move) is closer to what DJs did. This was measured on EDM; nobody has tested whether it holds for Latin open format.
- Spotify Mix overlaps with the mixing steps, not with next-song selection. No consumer product found picks the next song from the DJ's own transition history.

### Gaps
- No study found measures sequencing in Latin, reggaeton or open-format sets. All DJ-set evidence is house, trance, techno or other EDM.
- The full text of Bittner et al. 2017 and of the Bonnin and Jannach survey was not read, so their exact methods are not confirmed here.
- No 2025–2026 Spotify Research paper on next-track or transition modelling was confirmed; the search of research.atspotify.com returned nothing relevant.
- AI DJ's 2025 voice requests appeared only as a headline ([Fast Company](https://www.fastcompany.com/91332823/spotify-ai-dj-voice-request)); the article was not opened.

## 2. DJ-specific sequencing: DJ-MC, learning from tracklists, energy arcs, set building

### Takeaway
DJ-MC (2015) is the closest academic precedent. It learns a listener's song preferences and transition preferences separately from like/dislike feedback and replans after every song. Its gains came from transitions, within a 50-song session. Tracklist studies (Kim et al. 2020, Raveform) analyse how DJs mix, not which track follows which. The only tracklist-trained next-song model found is a hobby repository on house music. The newest work (DJustify, October 2026) plans sets with an LLM, including pop. No rigorous large-scale study of energy arcs exists.

### Cited Findings
**DJ-MC (Liebman, Saar-Tsechansky, Stone; AAMAS 2015; background)**. All details below were read: [arXiv 1401.1880 (ar5iv)](https://ar5iv.labs.arxiv.org/html/1401.1880); [Stone publication page](https://www.cs.utexas.edu/~pstone/Papers/bib2html/b2hd-AAMAS2015-eladlieb.html).
- **Framing.** Playlist building is treated as a Markov decision process whose reward is the sum of a song reward and a transition reward.
- **Song reward.** Each song has 34 descriptors from the Million Song Dataset (tempo, loudness, pitch and timbre statistics). Each descriptor is split into 10 percentile bins, giving 340 binary features. The song reward is linear in per-listener weights.
- **Transition reward.** For each descriptor, the 10×10 combinations of (bin of A, bin of B) give 3,400 binary features. Cross-descriptor interactions are left out. Earlier songs also count: a song i steps back is weighted 1/i². Each listener has 3,740 parameters.
- **Cold start.**
  - Songs: the listener names a few favourites.
  - Transitions: the listener repeatedly picks a preferred next song from a diverse set of representatives, chosen with δ-medoids among the top half of songs.
- **Online learning.** One like/dislike signal per song. Credit is split between song and transition in proportion to their predicted shares of the reward, with a decaying learning rate.
- **Planning.** The model samples random trajectories over the top 50% of songs, plays only the first song of the best one, and replans after every song. Optionally, it plans over k-means song clusters.
- **Human study** (47 business-school graduate students: 23 on DJ-MC, 24 on a greedy song-only agent). Songs 1–25 explored and 26–50 exploited, each played for 60 seconds with a crossfade.
  - Song rewards were comparable between the two agents.
  - DJ-MC earned significantly more transition likes (p < 0.01).
  - The authors claim personalisation within one session of 25–50 songs starting from no knowledge.

**Learning from DJ tracklists**
- Kim, Choi, Sacks, Yang and Nam (ISMIR 2020). Read: [project page](https://mir-aidj.github.io/djmix-analysis); [arXiv 2008.10267](https://arxiv.org/abs/2008.10267).
  - **Data:** 1,557 mixes, 13,728 unique tracks and 20,765 transitions after filtering (1,564 mixes and 24,344 transitions before filtering), mostly house and trance. The metadata came from direct personal communication with 1001Tracklists.
  - **Tempo:** 86.1% of tempo adjustments were under 5% and 94.5% under 10%.
  - **Key:** only 2.5% of played tracks were transposed, 94.3% of those by one semitone.
  - **Transitions and cue points:** transition lengths peaked at multiples of 32 beats, and 40.4% of cue points fell within one bar of other DJs' cues for the same track.
  - The page does not analyse which tracks follow which.
- Raveform provides structure annotations for dance tracks in DJ mixes. Mix and tracklist metadata come from MixesDB, track IDs are YouTube video IDs, and 1,423 tracks have human-annotated beats, downbeats and segments. It is distributed as JSON Lines on Hugging Face; the example mix is techno and tech house, and no licence is stated. Read: [mir-aidj.github.io/raveform](https://mir-aidj.github.io/raveform). A search summary cites a TISMIR 2026 paper with 4,902 mix links and 56,873 track links, but the project page lists the paper as "TBA". Conflicting: [reference-global TISMIR 10.5334/tismir.288](https://reference-global.com/article/10.5334/tismir.288) vs the project page.
- gmeehan96/tracklist-generator: house-music tracklists scraped from 1001Tracklists in April 2021, a library of more than 30,000 songs, with DJs treated as users. Read: [README](https://github.com/gmeehan96/tracklist-generator/blob/main/README.md). Its parts:
  - A graph collaborative filter (Multi-Graph Convolution CF, with artists added as a third node type).
  - A next-song model trained like a language model, together with a hierarchical clustering of songs (Deep Modularity Networks).
  - Generation from a seed song, a seed DJ or a list of liked songs.
  - No evaluation is reported, and the data is not included because it belongs to 1001Tracklists.
- Nexxtrack, a hobby service for beginner DJs, suggests what follows a track using about 7,000 popular professional mixes. Snippet: [Medium](https://k5trismegistus.medium.com/for-dj-beginners-having-trouble-selecting-songs-use-nexxtrack-8a3cfdd1d5a0).

**Newest work (current)**
- DJustify (arXiv 2610.33434, submitted 2026-10-24; Hsu, Lin, Lai, Huang, Liu, Li Su, Yi-Hsuan Yang) targets vocal-rich pop. Read (abstract): [arXiv 2610.33434](https://arxiv.org/abs/2610.33434).
  - An LLM chooses the next track, the cue points and the mixing technique together in a loop of reasoning, proposing, verifying with an acoustic checker on the rendered audio, and repairing.
  - A planner orders whole sets along an emotion arc. It improved story coherence over a version without the arc.
  - In blind tests, its transitions beat Mosaikbox and crossfade baselines, mostly because of cue placement. Story and transition ratings showed no measurable gap from a human DJ.
  - The planner is non-deterministic. The abstract does not say whether it learned from tracklists.

**Energy arcs and set building**
- No large-scale empirical study of energy or tempo arcs across many tracklists was found.
- Practitioner guides describe warm-up, peak and cool-down phases or a ramp. Mixgraph says there is no single correct arc. These are vendor or blog sources, not research. Snippets: [mixgraph.io energy flow guide](https://www.mixgraph.io/learn/energy-flow-guide); [DJ.Studio](https://dj.studio/blog/anatomy-great-dj-mix-structure-energy-flow-transition-logic).
- A hobby scrape of 1001Tracklists sets by 10 well-known DJs found tempo near 128 BPM throughout most sets. Snippet: [Medium](https://medium.com/@jcamagong/data-science-for-djing-b4c7a422c197).

### Inferences
- DJ-MC's design maps onto Another Round almost directly: a per-song "do I like playing this" score, a separate per-transition score, a single feedback tap credited to both, and replanning after every song. Its binned-feature transition model is how it generalises from few ratings to pairs never rated. That is the problem Rafa will have.
- Kim et al.'s numbers (tempo changes mostly under 5%, key shifts rare) set a plausible prior for "mixable" pairs in house and trance. Latin open format often jumps tempo between genres (for example merengue to reggaeton), so these priors should not be copied over as fact.
- The DJ-tracklist sequencing literature is thin. "Learn which song follows which from many DJs' tracklists" is mostly unpublished hobby work, and none of it covers Latin.

### Gaps
- Kell's study, Kim et al. and Raveform are all EDM. No Latin, reggaeton or open-format equivalent was found.
- No study measures whether beginners benefit from transition suggestions. DJ-MC's subjects were listeners, not DJs.
- The "track transition graphs" and "Kim et al. datasets" named in the brief: only the ISMIR 2020 mix-analysis set and Raveform were found. Neither publishes a next-track evaluation.

## 3. Learning from sparse personal feedback: bandits, Bayesian methods, Elo, cold start, combining priors

### Takeaway
A one-tap "worked or rough" rating is a Bernoulli reward. The textbook tool is a Beta–Bernoulli model per option with Thompson sampling, where crowd and content evidence can set the prior. Spotify's Bart showed that the explanation shown beside a recommendation can be part of what the system learns. With tens to hundreds of ratings, most pairs will never be rated twice. Some generalisation over features (DJ-MC style) or shrinkage toward groups is needed. That last point is inference; no source tests these methods at this scale.

### Cited Findings
- **Thompson sampling, Beta–Bernoulli case.** Each option's success rate has a Beta(α, β) prior with mean α/(α+β), which tightens as α+β grows. A success adds 1 to α and a failure adds 1 to β. The next option is chosen by drawing one value from each posterior and taking the largest. The tutorial includes recommendation examples and discusses when the method fails. Snippet (search summary of the tutorial): [Russo, Van Roy, Kazerouni, Osband, Wen, arXiv 1707.02038](https://arxiv.org/abs/1707.02038).
- **Background.** Spotify's Bart (McInerney et al., RecSys 2018) is a contextual bandit that treats the explanation shown with a recommendation as part of the treatment, so it learns which item and which reason to show together. It was evaluated on logs and live traffic on Spotify's home page, where each shelf carries an explanation, and it improved engagement. Snippets: [BibSonomy entry](https://bibsonomy.org/bibtex/28398b26af8d86e48cb457e0931a8c1f7/brusilovsky); [slides](https://static1.squarespace.com/static/5ae0d0b48ab7227d232c2bea/t/5ba85dac7817f764cdda68f4/1537760712983/bart_recsys.pdf); patent [US11301513](https://patents.google.com/patent/US11301513).
- **Background.** DJ-MC handled sparse feedback in three ways:
  - Features generalise across songs: 340 song features and 3,400 transition features per listener.
  - A short elicitation at the start: favourite songs, plus choices of the preferred next song.
  - Each single reward is split between song and transition.

  The authors report useful personalisation within 25–50 songs. Read: [ar5iv 1401.1880](https://ar5iv.labs.arxiv.org/html/1401.1880).
- **Background.** Skips can serve as explicit negatives in sequential music models. Snippet: [arXiv 2309.11623](https://arxiv.org/pdf/2309.11623).
- **Background.** Offline accuracy measures have limited demonstrated link to what users perceive, which is an argument for collecting direct ratings. Snippet: [Kamehkhosh and Jannach, UMAP 2017](https://web-ainf.aau.at/pub/jannach/files/Conference_UMAP_2017.pdf).

### Inferences
- **Simplest method that should work with tens to hundreds of ratings** (inference, not tested by any source found):
  1. Keep one Beta(α, β) per directed pair A→B.
  2. Seed it with pseudo-counts from the evidence that produced the candidate:
     - His own drawn line: a strong prior.
     - A mashup or edit "A x B": a strong prior.
     - Appearances in DJ tracklists: weight by count, and more for DJs he follows.
     - A saved TikTok or Instagram clip: medium.
     - Audio compatibility only: weak, around 50/50.
  3. Each "worked" adds 1 to α; each "rough" adds 1 to β. Plays without a rating could count fractionally.
  4. Rank the lanes by posterior mean, plus at most one Thompson-sampled exploration lane, so the screen stays predictable during a set.
- **Shrinkage for unrated pairs** (inference): back off to a parent estimate, such as genre pair → genre pair with BPM gap → artist pair. Equivalently, fit a small logistic regression on a few features: same artist, BPM gap, key distance, genre pair, energy change, and one flag per source. This is a reduced form of DJ-MC's feature model and can be fit from about a hundred labels.
- **Elo or Bradley–Terry** (inference; no source on music pairs was read): useful only if the app records "chose B over the other lanes shown" as an implicit comparison. That signal is noisier than the explicit tap, because the choice also reflects crowd mood. Use it as a secondary signal.
- Bart's result supports showing where each lane came from (his line, a tracklist, a mashup, a clip, audio). Logging which source he picks lets the system learn how much to trust each source for him. That is a per-source Beta, a natural first version.

### Gaps
- No paper was found that evaluates bandits or Bayesian ranking on a single expert user with fewer than 500 feedback events in music. The scale claims above are reasoning, not citations.
- The full Bart paper and the Thompson sampling tutorial were not opened. Their details come from abstracts, slides and summaries.

## 4. Data access and legality: 1001Tracklists, Mixcloud, SoundCloud, MixesDB, public datasets, Latin coverage

### Takeaway
No crowd source of DJ tracklists offers a clear, permitted bulk route.
- **1001Tracklists:** no public API, rate limits and captchas, and it blocks named bots. Researchers obtained its data by direct contact.
- **SoundCloud:** its API terms forbid scraping and using its content to train AI.
- **Mixcloud:** documents tracklists only as upload fields.
- **MixesDB:** changed hands, and its terms were not found.
- **Public datasets:** all EDM. No Latin or open-format tracklist dataset was found.

The realistic route is manual, per-set import of tracklists for DJs he follows, plus asking 1001Tracklists directly.

### Cited Findings
**1001Tracklists. Flag: treat as do-not-scrape without written permission.**
- No public developer API or documented data-access programme. Snippet, from a vendor with a commercial interest: [parse.bot listing](https://parse.bot/marketplace/ec03e43b-6798-40ce-86c9-02832adedc4c/1001tracklists-com-api).
- No terms-of-use page was found: `/legal/` and `/info/terms.html` both returned 404. The site has a privacy policy at [1001tracklists.com/info/privacy.html](https://www.1001tracklists.com/info/privacy.html), not read in full.
- robots.txt allows most paths for general crawlers, with an 8-second crawl delay. It disallows `/user/`, `/action/`, `/projects/` and `/js/`, and blocks a list of named bots from the whole site, including GPTBot, OAI-SearchBot, Amazonbot and a user agent named "CPython". Read: [robots.txt](https://www.1001tracklists.com/robots.txt).
- A third-party tool documents rate-limit responses that end with the user solving a captcha on 1001Tracklists. Snippet: [CrateDigger docs](https://rouzax.github.io/CrateDigger/docs/tracklists/). Note: automated captcha bypass is off-limits for this project regardless.
- Kim et al. obtained their research dataset by direct personal communication with 1001Tracklists. Read: [djmix-analysis](https://mir-aidj.github.io/djmix-analysis). The gmeehan96 project scraped it and does not redistribute the data. Read: [README](https://github.com/gmeehan96/tracklist-generator/blob/main/README.md). An unofficial MIT-licensed Python scraper exists. Snippet: [1001-tracklists-api](https://github.com/leandertolksdorf/1001-tracklists-api).

**Mixcloud**
- The official developer page documents tracklists ("sections": artist and song, or a chapter) only as fields for uploading and editing. It does not document reading a show's sections. Every API action is rate-limited, with a Retry-After header. Audio streams are not available through the API. The terms page is linked but was not read. Read: [mixcloud.com/developers](https://www.mixcloud.com/developers/).
- Community scripts read sections (track or chapter, with start times) through Mixcloud's unofficial GraphQL endpoint. Snippet: [gist](https://gist.github.com/redraw/cc7b1ef71179b855014fb65d15a005bc). Unofficial, so it may break and may conflict with the terms, which were not checked.

**SoundCloud. Flag: API terms forbid scraping and AI training on content.** Read: [developers.soundcloud.com/policies](https://developers.soundcloud.com/policies), effective 30 March 2024.
- Scraping or similar techniques to copy, aggregate or republish content are not allowed.
- Copying user content to train or develop AI technology is not allowed.
- Apps must not include file-save functionality. Caching is per session only and must end with the session.
- The uploader and SoundCloud must be credited, and apps must be registered.
- Separately, SoundCloud's 2024 change to its general terms caused a 2025 row over AI training. The company says it does not let third parties scrape content for AI training. Snippet: [TechCrunch 2025-05-09](https://techcrunch.com/2025/05/09/soundcloud-changes-policies-to-allow-ai-training-on-user-content).

**MixesDB**
- Relaunched on a new site, Mixes.wiki, under a new team. Snippet: [The Quietus](https://stage1.thequietus.com/?p=249818). A DJ Mag tag page carries a headline about MixesDB shutting down after 20 years, which conflicts with the relaunch report; the article was not read: [DJ Mag](https://djmag.com/tags/track-ids). No terms or API reuse policy was found. Raveform's metadata comes from MixesDB. Read: [Raveform](https://mir-aidj.github.io/raveform).

**Spotify datasets**
- The Million Playlist Dataset is no longer downloadable from AIcrowd; researchers are told to contact Spotify Research. The challenge licence allowed use only to prepare a challenge entry, no commercial use and no redistribution. Snippets: [AIcrowd rules](https://aicrowd.com/challenges/spotify-million-playlist-dataset-challenge/challenge_rules); [AIcrowd forum](https://discourse.aicrowd.com/t/spotify-million-playlist-dataset-challenge-access/17398).
- Skip-challenge entrants had to open-source their solutions under Apache 2.0, and the dataset licence was not verified. Snippet: [challenge rules](https://www.aicrowd.com/challenges/spotify-sequential-skip-prediction-challenge/challenge_rules).

**Public DJ-mix datasets**
- Kim et al. (house and trance; 1001Tracklists data by permission): [djmix-analysis](https://mir-aidj.github.io/djmix-analysis).
- Raveform (techno and house; MixesDB; no licence stated): [raveform](https://mir-aidj.github.io/raveform).
- UnmixDB: synthetic mixes built from Creative Commons dance tracks, for reverse-engineering DJ mixes. Snippet: [Zenodo 1422385](https://zenodo.org/record/1422385).
- A small `djmix` organisation dataset on Hugging Face (beats-mixes, 1K–10K rows). Snippet: [huggingface.co/datasets/djmix/beats-mixes](https://huggingface.co/datasets/djmix/beats-mixes/tree/main).
- No Kaggle DJ-tracklist dataset was found.

**Latin and open-format coverage**
- None of the datasets above reports Latin or reggaeton coverage.
- Latin tracklists exist publicly in non-dataset form:
  - DJcity Latino podcast mixes, mostly reggaeton and moombahton, with tracklists. Snippet: [DJcity](https://news.djcity.com/tag/djcity-latino-mix/page/7).
  - Serato's public played-history pages, including reggaeton sessions with timestamps. Snippet: [serato.com/playlists example](https://serato.com/playlists/Nitelife_DJ/2025-02-16_1).
  - Timestamped tracklists of Latin party mixes on set79. Snippet: [set79](https://set79.com/tracklist/soundcloud.com/bavikon/fiesta-latina-mix-2024-latin-party-megamix-2024-latin-party-hits-para-bailar-bavikon-221).
- The terms of DJcity, Serato and set79 were not checked.

### Inferences
- Serato played-history pages are the closest thing found to the real played order of open-format DJs. Unlike a curated tracklist, they are a log of what actually played. They are worth a terms check before any import.
- Rafa's own Rekordbox history is the cleanest sequence data available: his, legal, and in his genres. It should rank first, as planned.
- For DJs he follows, a manual "paste a tracklist" or "import one Mixcloud or 1001Tracklists page I'm looking at" flow fits his "manual first" rule. It needs no bulk scraping and keeps volumes small.

### Gaps
- The text of 1001Tracklists' own terms was not found, so it is unconfirmed whether they explicitly prohibit scraping. robots.txt and the captchas signal it is unwelcome for named bots.
- The Mixcloud API terms and MixesDB or Mixes.wiki terms were not read.
- YouTube (tracklists in descriptions or comments) and TikTok or Instagram terms were not researched here.
- How many Latin or reggaeton sets 1001Tracklists holds could not be measured without browsing the site's genre pages.

## 5. Graph approaches: songs as nodes, transitions as edges

### Takeaway
Treating a playlist corpus as a weighted song-transition graph and predicting links works well offline. A Poisson model on transition counts with 8-dimensional embeddings clearly beat co-occurrence counting on radio playlists. Simple first-order Markov or co-occurrence counts are already strong baselines. Graph embeddings pay off when edges are numerous. A personal library with sparse edges mostly needs edge counts plus a two-hop walk; that last point is inference.

### Cited Findings
- **Background.** Romero and De Bie (ESANN 2022) turn playlists into a song graph with transition counts w_ij and model w_ij ~ Poisson(exp(b_ij − d(z_i, z_j))), where z are song embeddings and b_ij is an optional prior term for known similarity. Direction can be modelled by duplicating embeddings. Read (PDF): [ESANN 2022 ES2022-28](https://www.esann.org/sites/default/files/proceedings/2022/ES2022-28.pdf).
  - Data: Yes.com radio playlists, 41,480 for training and 500 test playlists sampled from 389,728.
  - Results with 8-dimensional embeddings, ranking the true next song against 10 random others:

    | Method | MRR | Recall@5 |
    |---|---|---|
    | Poisson embedding | 0.815 | 0.979 |
    | Co-occurrence | 0.730 | 0.747 |
    | Popularity | 0.547 | 0.745 |
    | Tag metadata | 0.536 | 0.731 |

  - Ranking against only 10 random others is an easy test.
- **Background.** Markov-chain transition models beat order-agnostic models on log-likelihood. Read: [arXiv 1810.01520](https://arxiv.org/pdf/1810.01520).
- gmeehan96 combines a graph collaborative filter over DJ, song and artist nodes with a next-song sequence model and learned song clusters, trained on 1001Tracklists house sets. Read: [README](https://github.com/gmeehan96/tracklist-generator/blob/main/README.md).
- **Background.** Word2vec-style track embeddings trained on playlists treated as sentences are common. One 2022 study found next-song quality from such embeddings was anti-correlated with song popularity, and that optimising for it can hurt other metrics. Snippets: [arXiv 2208.12724](https://arxiv.org/pdf/2208.12724v1.pdf); [GitHub song-playlist-recommendation](https://www.github.com/lbdeoliveira/song-playlist-recommendation). A 2021 ISMIR paper compares collaborative filtering, word2vec, node embeddings and graph embeddings on Spotify playlist-track graphs. Snippet: [Zenodo 5624379](https://zenodo.org/records/5624379/files/000075.pdf).
- Node2vec (Grover and Leskovec, KDD 2016) extends word2vec to graphs through biased random walks. It was not opened in this session; cited for identification only: [arXiv 1607.00653](https://arxiv.org/abs/1607.00653).

### Inferences
- **A typed, directed multigraph fits Another Round's provenance requirement.** Each edge A→B carries its source (his line, his play plus rating, a tracklist with the DJ's name, a mashup file, a saved clip) and a count. The lanes come from A's out-edges, and the label on each lane is the edge type, which fits "each option says where it came from."
- **Two-hop suggestions** (A→X→B in crowd data, where he owns B) give him candidates nobody has played directly from A. They should be marked as weaker, and this is where audio features break ties.
- **Embeddings come later.** Romero and De Bie's gain over co-occurrence came from tens of thousands of playlists. With a few hundred edges, embeddings would mostly overfit. Map positions already come from a separate embedding (per the project's CLAUDE.md), and the transition graph should stay separate from that similarity map.

### Gaps
- No graph-based next-track evaluation on DJ tracklists (as opposed to radio or streaming playlists) was found.
- No study compares graph methods for a single user's sparse personal transition graph.

## What this means for Another Round

**Can be borrowed now**
1. **Two-stage ranking** (RecSys 2018 winners). Pool candidates from every source for high recall, then re-rank the short list. The re-ranker can start as a weighted sum and later become the per-pair Beta posterior. ([arXiv 1810.01520](https://arxiv.org/pdf/1810.01520))
2. **Separate "song" and "transition" scores, credit one tap to both, replan every song** (DJ-MC). Its human study is the best evidence that modelling transitions, not just songs, is what listeners reward. ([ar5iv 1401.1880](https://ar5iv.labs.arxiv.org/html/1401.1880))
3. **Beta–Bernoulli per pair, priors from the sources, Thompson sampling for at most one exploratory lane.** This matches the "worked or rough" tap exactly ([arXiv 1707.02038](https://arxiv.org/abs/1707.02038)). Showing the source on each lane has Spotify precedent in Bart ([BibSonomy](https://bibsonomy.org/bibtex/28398b26af8d86e48cb457e0931a8c1f7/brusilovsky)).
4. **Mixed step sizes across lanes**, not all nearest neighbours: equal-step ordering came closer to what DJs played than similarity ranking. Measured on EDM. ([Kell and Tzanetakis 2013](https://archives.ismir.net/ismir2013/paper/000210.pdf))
5. **Typed transition graph with counts** as the store, with link-prediction embeddings only once edges number in the thousands. ([Romero and De Bie 2022](https://www.esann.org/sites/default/files/proceedings/2022/ES2022-28.pdf))

**Already solved elsewhere (do not rebuild)**
- Playlist continuation at streaming scale, and transition-count or Markov baselines (MPD challenge, MSSD).
- The mechanics of blending two songs on a phone (Spotify Mix, which shows key and BPM). Another Round's edge is choosing the next song from his own history, which Mix does not do.

**Open (no source found)**
- Sequencing evidence for Latin, reggaeton or open format, including genre-switch transitions with large tempo jumps. Every DJ-set study found is EDM.
- A legal, bulk source of crowd tracklists. 1001Tracklists has no API and no terms page was found; it rate-limits, shows captchas and blocks named bots, and researchers got its data by asking. SoundCloud's API terms forbid scraping and AI training. Mixcloud's read access to tracklists is undocumented.
- Learning from one expert's 10–500 ratings across several provenance types. No paper evaluates this; the method above is reasoned, not tested.
- Whether suggestions help a beginner DJ, as opposed to a listener. DJ-MC and DJustify measured listener ratings.
