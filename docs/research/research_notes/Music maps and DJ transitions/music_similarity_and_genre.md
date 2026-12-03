# Music similarity and genre in MIR: what research says, and what Another Round can borrow (2026-12-02)

How to read the sources. "Read" means the page itself was fetched. "Search summary" means the claim
was seen only in a search-result summary, not on the page, so treat it as weaker. Everything under
"Inferences" is reasoning, not a finding.

## 1. Main approaches to music similarity, and which "similar" matches what listeners and DJs mean

### Takeaway
There are four families: audio content, metadata and tags, co-occurrence (collaborative filtering,
playlists, mixes) and hybrids. Current research treats similarity as multi-dimensional, with genre,
mood, instrument, era, tempo and key as separate axes. People agree so little on "how similar" that
general-purpose benchmarks hit the human ceiling around 2009. A measure fitted to one person's
judgments is therefore the realistic target.

### Cited Findings
- Lee, Bryan, Salamon, Jin and Nam (ICASSP 2020) treat music similarity as depending on several notions at once (genre, mood, instrument, tempo). They combine global and specialized similarity in one "disentangled" metric by adapting conditional similarity networks: equal slices of the embedding are each trained for one concept through dimensional masks. Their single multidimensional model beat specialized similarity spaces and other baselines, and annotators in a user study preferred it (search summary of abstract) — [arXiv 2008.03720](https://arxiv.org/abs/2008.03720); [Adobe Research page](https://research.adobe.com/publication/disentangled-multidimensional-metric-learning-for-music-similarity)
- Ribecky, Abeßer and Lukashevich (Fraunhofer IDMT, submitted to ICASSP 2022) set out to "directly model the human notion of multi-dimensional music similarity" along six dimensions: genre, mood, instrument, **era**, tempo and key. A multi-input network reads a mel-spectrogram, a CENS chromagram and a tempogram, and "outperforms a state of the art method" on triplet prediction (read, abstract) — [arXiv 2111.01710](https://arxiv.org/abs/2111.01710)
- Alonso-Jiménez, Favory, Foroughmand, Bourdalas, Serra, Lidy and Bogdanov (MTG and BMAT, ICASSP 2023) compare ways of choosing positive pairs for contrastive pre-training. Same-artist pairs were the approach of earlier work. Playlist co-occurrence pairs give "better music similarity and competitive classification results", and the best playlist-based approach gives "superior classification performance for most datasets" (read, abstract) — [arXiv 2304.12257](https://arxiv.org/abs/2304.12257)
  - In that paper each track is paired at random with one of its 10 most frequently co-occurring tracks (search summary of PDF) — [PDF](https://arxiv.org/pdf/2304.12257)
- MTG's Discogs-EffNet comes in versions trained on Discogs style labels and contrastive versions trained on artist, label, release and track associations. Metadata co-occurrence is used as supervision for audio (read) — [Essentia models](https://essentia.upf.edu/models.html)
- Flexer (ISMIR 2014) analyzed MIREX Audio Music Similarity results from 2006 to 2013. Low inter-rater agreement puts an upper bound on performance measured by subjective gradings. Algorithms reached that bound in 2009 and have not passed it since (search summary) — [ISMIR 2014 paper](https://archives.ismir.net/ismir2014/paper/000256.pdf)
- Flexer and Grill (2016) extended the analysis to 2006 to 2014. For AMS the ceiling "has very likely already been achieved years ago", and it is not meaningful to build models that go beyond human agreement (search summary) — [JNMR, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5256035/)
- A 2021 TISMIR study by Flexer and colleagues found intra-rater agreement higher than inter-rater agreement: a person agrees with themselves more than with others (search summary) — [TISMIR via DOAJ](https://doaj.org/article/d8ca3698cafe46fca30223112862c470)
- Hybrid example: Oramas et al. (ISMIR 2017) classify fine-grained genres with multiple labels from audio, text and cover images together. The MuMu dataset holds about 31k albums in one or more of 250 genre classes (search summary) — [arXiv 1707.04916](https://arxiv.org/abs/1707.04916); [ISMIR 2017 PDF](https://archives.ismir.net/ismir2017/paper/000126.pdf)
- Spotify's two public collaborative-filtering-style signals, Related Artists and Recommendations, have been restricted for new Web API apps since 27 November 2024 (read) — [Spotify developer blog](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api)

### Inferences
- The product's distance gives named axes hand-set weights: genre mix 0.40, year 0.30, BPM 0.12, energy 0.08, mood 0.06, scene 0.04, plus an 80% cut for a shared artist. This is the same idea as Lee 2020 and Ribecky 2022, one similarity split into named dimensions, and Ribecky includes "era" as a dimension just as the product uses year. The difference is that those papers learn each axis from audio, while Another Round scores the axes with an LLM working from memory. "Already studied" is a fair answer for the shape of the representation. The way it is filled is unusual.
- "Same artist first" matches the default positive pair in contrastive music learning. The MTG result suggests co-occurrence, meaning songs played next to each other, is an even better similarity signal than artist. In this product that signal is the play log.
- Because of the inter-rater ceiling, no published model can be "right" about his taste. His drags and "worked or rough" ratings are the only ground truth worth optimizing, and the intra-rater result suggests they will be fairly consistent.

### Gaps
- I did not fetch a modern survey that weighs collaborative filtering against content and hybrid methods for listening similarity. No claim is made here about which one wins.
- I did not read the numbers from Lee 2020's user study or the dataset Ribecky used (the abstract does not name it).

## 2. Pretrained audio embedding models usable on a Mac for a few thousand songs

### Takeaway
There are many options, and nearly every strong music model carries a non-commercial license (CC BY-NC or CC BY-NC-SA). The exception is LAION-CLAP (CC0). The most useful one for this product is Essentia's Discogs-EffNet: a 1280-dimension embedding with ready-made classifier heads for Discogs styles (reggaeton, salsa, merengue and cumbia among them), danceability, mood and arousal/valence. MERT, MuQ and OMAR-RQ are stronger general encoders but come with no Latin genre heads. CLAP and MuQ-MuLan add text-to-music search.

### Cited Findings

| Model | What it is | Size, rate, dimensions | License | Source |
|---|---|---|---|---|
| Discogs-EffNet (MTG, Essentia) | EfficientNet trained on Discogs-4M, an unreleased in-house set of 4M full tracks (3.3M used). Versions trained on style labels and contrastive versions (artist, label, release, track) | Embedding **1280** (input of the genre head) | CC BY-NC-SA 4.0; proprietary license "upon request" | [models page](https://essentia.upf.edu/models.html); [genre_discogs400 metadata](https://essentia.upf.edu/models/classification-heads/genre_discogs400/genre_discogs400-discogs-effnet-1.json) |
| MAEST (MTG) | Transformer on 5, 10, 20 or 30 s inputs; `discogs-maest-30s-pw-519l` trained on 4M tracks, 519 styles | Embedding size not stated on page | CC BY-NC-SA 4.0 | [models page](https://essentia.upf.edu/models.html) |
| Essentia heads on those embeddings | Genre (Discogs 400 or 519 styles; MTG-Jamendo 87); mood happy/sad/relaxed/aggressive/party; MTG-Jamendo mood and theme (56); arousal/valence regression trained on DEAM, emoMusic and MuSe, range 1 to 9; danceability; approachability; engagement | Small heads | CC BY-NC-SA 4.0 | [models page](https://essentia.upf.edu/models.html) |
| OpenL3 | Audio-visual correspondence, `music` or `env` data, 128 or 256 mel bands | 512 or 6144 dimensions | Not verified (not an MTG model) | [models page](https://essentia.upf.edu/models.html) |
| MSD-MusiCNN, AudioSet-VGGish | Tag-trained (50 Last.fm tags; YouTube tags) | Not stated | Not verified | [models page](https://essentia.upf.edu/models.html) |
| MERT-v1-95M / 330M (m-a-p) | Self-supervised transformer | 95M: 12 layers × 768, 20K hours. 330M: 24 layers × 1024, 160K hours. 24 kHz | CC-BY-NC-4.0 | [HF model card](https://huggingface.co/m-a-p/MERT-v1-95M) |
| MuQ / MuQ-MuLan (Tencent) | MuQ: self-supervised, public weights trained on Million Song Dataset. MuQ-MuLan: CLIP-like joint music-text embedding, English and Chinese text | MuQ about 300M, MuQ-MuLan about 700M parameters. 24 kHz only; fp32 advised | Code MIT; weights CC-BY-NC 4.0 | [GitHub](https://github.com/tencent-ailab/MuQ) |
| OMAR-RQ (MTG, ACM MM 2025) | BestRQ-style masked token prediction on more than 330,000 hours; authors claim open-model state of the art in tagging, pitch, chords, beat, segmentation, difficulty | Several variants on HF | Weights CC BY-NC-SA 4.0; code AGPL-3.0 (search summary) | [arXiv 2507.03482](https://arxiv.org/abs/2507.03482); [PyPI](https://pypi.org/project/omar-rq/); [HF](https://huggingface.co/mtg-upf/omar-rq-multicodebook) |
| LAION-CLAP | Contrastive audio-text. `music_audioset_epoch_15_esc_90.14.pt`: music + AudioSet + LAION-Audio-630k, **71% zero-shot GTZAN**. `music_speech` version 69%. `pip install laion-clap` | 48 kHz input; size not stated | **CC0-1.0** | [GitHub](https://github.com/LAION-AI/CLAP) |
| Music2Latent (Sony CSL) | Consistency autoencoder; 44.1 kHz audio to latents at about 10 Hz, 64 channels | | CC BY-NC 4.0 (package and HF tag) | [arXiv 2408.06500](https://arxiv.org/abs/2408.06500); [PyPI](https://pypi.org/project/music2latent/) |

- MuQ's authors report it beats the earlier self-supervised leaders MERT and MusicFM on the MARBLE tasks even when trained on only 0.9K hours. This is the authors' own claim (search summary) — [arXiv 2501.01108](https://arxiv.org/abs/2501.01108)
- Independent comparisons are mixed (search summaries only). A 2026 music-aesthetics dataset paper found MuQ- and MERT-based models significantly ahead of CLAP-based ones — [MADB, arXiv 2607.06929](https://arxiv.org/pdf/2607.06929). The YuE paper's representation table puts CLAP strongest on the genre and emotion tasks it lists, with MuQ and MERT close to each other — [YuE, arXiv 2503.08638](https://arxiv.org/html/2503.08638)
- Papaioannou, Benetos and Potamianos (ISMIR 2025) tested five audio foundation models on six corpora: Western popular, Greek, Turkish and Indian classical. Larger models generally do better on non-Western music, but performance falls for culturally distant traditions. No Latin American corpus was included (read, abstract) — [arXiv 2506.17055](https://arxiv.org/abs/2506.17055)
- Newer 2026 work seen only in search: PupuM2D/PupuJEPA (spectrograms treated as 2D, June 2026) — [arXiv 2606.25713](https://arxiv.org/abs/2606.25713); PHALAR, phasor-based representations — [arXiv 2605.03929](https://arxiv.org/pdf/2605.03929); Myna (2025) — [arXiv 2502.12511](https://arxiv.org/pdf/2502.12511). No weights, licenses or independent rankings were verified for these.

### Inferences
- For this product Discogs-EffNet beats a "better" encoder such as MuQ, because its genre head speaks in labels the map already uses (Latin---Reggaeton, Latin---Salsa, Latin---Merengue, Hip Hop---Trap). It can cross-check the LLM's genre mix from the audio itself, and its danceability, party and arousal heads stand in for the Spotify features that are now closed.
- A non-commercial license is fine for a personal tool. The repo is public, so weights and per-song embeddings belong in `data/`, which is never committed. If Another Round ever became a product, only LAION-CLAP (CC0) is clear without a deal. MTG offers a proprietary license on request.
- At this library's size (448 songs now, a few thousand later), offline extraction on a laptop looks feasible for any of these, as they all run inference only. This is not measured.

### Gaps
- File sizes in MB and inference time on Apple silicon were not found for any model.
- Not checked: whether `essentia-tensorflow` installs on current macOS arm64. This is the practical blocker to check first; the alternative is running the ONNX or TF exports directly.
- PANNs and OpenL3 licenses, MAEST and CLAP embedding sizes: not verified (from memory only, so left out).
- There is no independent, current (2026) leaderboard. The MARBLE site was not checked directly.

## 3. Genre taxonomy research: ambiguity, hierarchy, cultural bias, genre as a mix

### Takeaway
Genre labels are known to be ambiguous, overlapping and culturally skewed. Research has moved from one label per song to multi-label and fuzzy "degree of belonging" representations. A per-song genre-mix vector is established practice, but it is usually learned from audio or tags; the product has an LLM score it. The largest open taxonomy, Discogs, is a two-level hierarchy with a thin and partly misplaced Latin branch.

### Cited Findings
- An ISMIR paper argues that data with several class assignments per item is "not well suited as training data due to their inherent ambiguity". It proposes breaking multi-label genre annotations into single labels within time segments and musical domains ("multi-domain labeling") (search summary; year given as 2009) — [paper](https://typeset.io/pdf/from-multi-labeling-to-multi-domain-labeling-a-novel-two-3nd96ei9tj.pdf)
- Fuzzy membership: a CSIC paper models each artist's genre affinity as a fuzzy set with a membership degree, for example Madonna partly in Pop, R&B and Jazz (search summary) — [CSIC PDF](https://www.iiia.csic.es/media/filer_public/65/c0/65c0d6ec-c2f6-4701-90cb-91515fe433cd/3287.pdf)
- Campobello et al. (2020) build fuzzy multi-label classifiers that output each song's "degree of belonging" to ten genres (search summary) — [record](https://gpbib.cs.ucl.ac.uk/gp-html/CAMPOBELLO2020106488.html)
- MuMu (ISMIR 2017) frames genre as multi-label over 250 fine-grained classes. Its example track mixes pop, deep house and reggae (search summary) — [arXiv 1707.04916](https://arxiv.org/abs/1707.04916)
- Sturm (ISMIR 2015 late-breaking) found significant problems in the Latin Music Database: genres that overlap in confusion tables (salsa tracks predicted as other genres), watermark sounds and tracks that end early (search summary) — [ISMIR 2015 LBD7](https://www.ismir2015.uma.es/LBD/LBD7.pdf)
- The Discogs taxonomy behind Essentia uses "Genre---Style" labels: 400 styles in `genre_discogs400`, 519 in `genre_discogs519`; MTG-Jamendo has 87 genre classes (read) — [Essentia models](https://essentia.upf.edu/models.html)
- `genre_discogs400` has **35 styles under "Latin"**: Afro-Cuban, Baião, Batucada, Beguine, Bolero, Boogaloo, Bossanova, Cha-Cha, Charanga, Compas, Cubano, **Cumbia**, Descarga, Forró, Guaguancó, Guajira, Guaracha, MPB, Mambo, Mariachi, **Merengue**, Norteño, Nueva Cancion, Pachanga, Porro, Ranchera, **Reggaeton**, Rumba, **Salsa**, Samba, Son, Son Montuno, Tango, Tejano, Vallenato. Trap appears only as **Hip Hop---Trap** and dancehall as Reggae---Dancehall. **Dembow, Moombahton, Baile Funk and Bachata are absent**, and there is no Latin trap style (read) — [genre_discogs400 metadata](https://essentia.upf.edu/models/classification-heads/genre_discogs400/genre_discogs400-discogs-effnet-1.json)
- `genre_discogs519` adds Bachata (read, models page summary) — [Essentia models](https://essentia.upf.edu/models.html)
- Cultural bias: Mehta, Chauhan and Choudhury reviewed more than 1M hours of datasets and more than 200 papers. About 86% of dataset hours and over 93% of researchers focus mainly on Global North music; Global South genres make up 14.6% of the data, though about 40% of datasets include some non-Western music (read, abstract). Venue: arXiv v3 says "submitted to CACM", and an AAAI AIES listing also exists — [arXiv 2412.04100](https://arxiv.org/abs/2412.04100); [AIES](https://ojs.aaai.org/index.php/AIES/article/view/43269)
- Foundation models lose accuracy on culturally distant traditions — [Papaioannou et al., ISMIR 2025](https://arxiv.org/abs/2506.17055)

### Inferences
- "Genre as a continuous mix" has clear precedent as fuzzy and multi-label membership. What looks less common is a mix drawn as a position between genre anchors on a wheel: I found no paper doing it, but I did not search for it specifically.
- With no Latin trap style in Discogs, a Latin trap song would likely spread its activation across Hip Hop---Trap and Latin---Reggaeton. That spread is itself a usable genre-mix reading, but this is untested.
- The DJ's five functional genres (Gringa, Trap, Reggaeton, Salsa, Merengue) do not map one-to-one onto Discogs. The old school/new school split inside reggaeton has no Discogs label at all, which supports keeping year as its own axis.

### Gaps
- Classic critiques (Pachet and Cazaly 2000 on taxonomies; McKay and Fujinaga 2006; Sturm on GTZAN) were not fetched.
- How Discogs editors label reggaeton, dembow and Latin trap releases is unknown, as is how many Latin tracks Discogs-4M holds (the dataset is unreleased).

## 4. Latin music in MIR: datasets, rhythm, classification, bias

### Takeaway
Coverage is thin. There is one old Latin genre dataset (LMD, 2008), recent salsa beat-tracking datasets (2024), Afro-Cuban clave work and a Latin American MIR workshop (LAMIR). I found **no** MIR dataset or paper on dembow or reggaeton rhythm detection, reggaeton or Latin trap classification, or bachata beyond the LMD class.

### Cited Findings
- **Latin Music Database (LMD)**, Silla, Koerich and Kaestner (ISMIR 2008), was built for genre classification. It has 10 genres including bachata, merengue and salsa. Track counts differ by source: 3,227, 3,160 and 3,136. Labels came from two experts in ballroom and Brazilian music (search summary) — [ISMIR 2008](https://archives.ismir.net/ismir2008/paper/000106.pdf); [LMD page](https://sites.google.com/site/carlossillajr/resources/the-latin-music-database-lmd)
- LMD has quality problems: overlapping genres, watermarks, truncated tracks — [Sturm, ISMIR 2015 LBD](https://www.ismir2015.uma.es/LBD/LBD7.pdf)
- Salsa: LMD's 311 salsa songs (2008) were the first attempt; a CACM article describes a larger salsa dataset of over 20,000 songs with metadata (search summary; the page returned 403) — [CACM, "Understanding Salsa"](https://cacm.acm.org/research/understanding-salsa)
- A TISMIR article presents 124 expert-analyzed salsa songs for beat estimation and tests two current beat trackers on them (search summary; title and authors not confirmed) — [TISMIR, DOI 10.5334/tismir.183](https://reference-global.com/article/10.5334/tismir.183)
- Rapini and Jordanous (LAMIR 2024) release a 40-song salsa set for beat and downbeat tracking. Models trained with salsa "largely outperform" models trained without it, nearly matching their accuracy on Western music (search summary) — [Kent repository](https://kar.kent.ac.uk/108524)
- An ISMIR 2008 paper on Afro-Cuban rhythm uses clave timing from expert tap annotations as ground truth, with matched filtering and spectral-flux onsets (search summary) — [ISMIR 2008 PDF](https://web.uvic.ca/~aschloss/course_mat/MU320/Global%20Rhtyhm%20and%20Human%20Consciousness/ARTICLES%20AND%20REFS%20FOR%20320/ISMIR08_Analyzing%20Afro-Cuban%20Rhythm.pdf)
- An ISMIR 2022 meter-tracking paper on candombe and samba notes that much annotated data and CPU time are needed to get close to full-dataset performance on those styles (search summary) — [ISMIR 2022](https://archives.ismir.net/ismir2022/paper/000043.pdf)
- Dembow is described as a 3+3+2 (tresillo) cross-rhythm with a "bounce", usually used as a loop in mostly electronic production (search summary of encyclopedia and Berklee pages; not MIR sources) — [Wikipedia](https://en.wikipedia.org/wiki/Dembow_beat); [Berklee](https://www.berklee.edu/berklee-now/news/what-is-dembow-tracing-the-roots-of-a-global-phenomenon)
- Discogs labels cover Reggaeton, Salsa, Merengue and Cumbia but not Dembow, Latin trap or (in the 400-style set) Bachata — [genre_discogs400](https://essentia.upf.edu/models/classification-heads/genre_discogs400/genre_discogs400-discogs-effnet-1.json)
- Global South genres are 14.6% of AI-music data — [Mehta et al.](https://arxiv.org/abs/2412.04100). The ISMIR 2025 world-music evaluation included no Latin corpus — [Papaioannou et al.](https://arxiv.org/abs/2506.17055)
- A LAMIR workshop exists — [LAMIR poster archive](https://lamir-workshop.github.io/assets/posters/34_poster.pdf)

### Inferences
- The salsa results suggest general beat trackers are weaker on salsa than on Western pop. That matters for any tempo or beat feature on salsa (Rekordbox's beatgrid, the planned mic beat follower in `apps/web/beat/`). This is not measured on his files.
- Dembow's steady electronic loop makes it plausibly easy for standard beat trackers. That is a guess with no paper behind it.
- An open Latin genre classifier with a reggaeton/Latin trap/dembow split does not appear to exist. The LLM-from-memory genre scores fill a real gap, and the Discogs head is only a partial check.

### Gaps
- No reggaeton or dembow dataset or rhythm-detection paper was found. A direct search of the ISMIR archive and TISMIR for "reggaeton" is the next step.
- LMD's full genre list is from memory and unverified: axé, bachata, bolero, forró, gaúcha, merengue, pagode, salsa, sertaneja, tango. It probably has no reggaeton.
- The LAMIR proceedings list was not browsed.

## 5. Mood, energy, arousal-valence, danceability, and the Spotify audio features shutdown

### Takeaway
Spotify's audio features (danceability, energy, valence and others) closed to new apps on 27 November 2024. Open replacements exist in Essentia: danceability, mood_party and arousal/valence regressors. Emotion-recognition research flags ambiguous labels and poor cross-dataset generalization, and even Spotify's own features explained emotion only partly. These should stay soft, low-weight axes.

### Cited Findings
- On 27 November 2024 Spotify restricted these for new Web API use cases: Related Artists, Recommendations, **Audio Features**, **Audio Analysis**, Featured Playlists, Category's Playlists, 30-second preview URLs in multi-get responses, and algorithmic or editorial playlists. The restriction covers new apps and development-mode apps without a pending extension. Apps with extended-mode access are unaffected. Stated reason: "creating a more secure platform" (read) — [Spotify developer blog](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api)
- Forum reports describe 403 errors on audio-features for apps without prior access (search summary) — [Spotify community](https://community.spotify.com/t5/Spotify-for-Developers/Web-API-Get-Track-s-Audio-Features-403-error/td-p/6654507)
- Essentia offers danceability (2 classes, on VGGish, YAMNet, Discogs-EffNet, MusiCNN or OpenL3); mood happy, sad, relaxed, aggressive and party; arousal/valence regression trained on DEAM, emoMusic and MuSe (range 1 to 9); approachability and engagement (read) — [Essentia models](https://essentia.upf.edu/models.html)
- Panda et al. (2021) reportedly found that of 12 high-level Spotify features only energy, valence and acousticness were relevant for predicting valence and arousal (search summary of a citing paper; original not read) — [Krols et al., arXiv 2302.13321](https://arxiv.org/abs/2302.13321)
- Krols, Nikolova and Oldenburg (2023) found about 5 of 11 Spotify features contributed meaningfully to valence and arousal prediction on the Deezer Mood Detection Dataset, and adding lyrics beat audio features alone for valence (read, abstract) — [arXiv 2302.13321](https://arxiv.org/abs/2302.13321)
- Dutta and Mookherjee (2023) report that linear regression from Spotify features to valence performed poorly, with a negative R², and that energy and danceability stood out as predictors (search summary of PDF; abstract gives no numbers) — [arXiv 2310.19052](https://arxiv.org/abs/2310.19052)
- A 2024 survey names dataset quality, ambiguous emotion labels and cross-dataset generalization as persistent problems in music emotion recognition (search summary) — [arXiv 2406.08809](https://arxiv.org/html/2406.08809v3)

### Inferences
- The current weights (energy 0.08, mood 0.06) already treat these as soft signals, which fits the evidence.
- Essentia's danceability and mood heads were trained mostly on Western data (DEAM and similar). On reggaeton, where nearly everything is "danceable", they may not separate songs well. Untested; check on a sample before using them.

### Gaps
- I found no head-to-head comparison of Spotify's features against current emotion models.
- Whether arousal (energy) is predicted more reliably than valence (mood) in the literature is commonly said but not verified here.

## 6. Similarity for DJ use ("goes together in a set") versus listening similarity

### Takeaway
DJ research treats "goes together" as **mixability**: tempo, rhythm and harmony compatibility, plus cue points and the arc of the set. A 2025 framework paper says these transition-level factors are not modelled by generic recommenders. Nearly all data is house and trance, and no public corpus of DJ mixes with audio and track labels exists, so a Latin open-format tool has to learn from its own logs.

### Cited Findings
- Kim et al. (ISMIR 2020) aligned 1,557 real mixes from 1001Tracklists to their tracks: 13,728 unique tracks, 24,202 plays, 20,765 transitions, "mostly House and Trance". Results (read):
  - Tempo was adjusted by less than 5% for 86.1% of tracks, less than 10% for 94.5% and less than 20% for 98.6%.
  - Only 2.5% of played tracks were transposed, 94.3% of those by one semitone. The authors infer DJs keep key lock on.
  - Transition lengths peak every 32 beats, a dance-music phrase.
  - Annotated structure boundaries match the cue-in point most often (52%).
  - Different DJs' cue points for the same track fall within one bar 40.4% of the time and within 16 bars 86.2% of the time.
  - Source: [arXiv 2008.10267](https://arxiv.org/abs/2008.10267)
- Williams, Meehan, Lattner, Pauwels and Barthet (TIME 2025) propose three time levels for DJ work: transition, track and mix. Most systems choose the next track by mixability (tempo, rhythm, harmony). "Transition-level factors are unique to DJ mixing, and are not modelled by generic sequential music recommenders." No system works across all three levels, and "no such corpus is currently publicly available" of DJ mixes with audio and track labels (read) — [LIPIcs TIME 2025](https://drops.dagstuhl.de/storage/00lipics/lipics-vol355-time2025/html/LIPIcs.TIME.2025.20/LIPIcs.TIME.2025.20.html)
- UnmixDB (Schwarz and Fourer, ISMIR 2018 LBD) contains synthetic mixes with beat-aligned linear crossfades and ground truth for cue points and BPM (search summary) — [Zenodo](https://zenodo.org/records/1422385)
- A 2021 GAN paper on DJ transitions with differentiable effects used 7,064 two-track sections crawled from livetracklist mixes (search summary) — [arXiv 2110.06525](https://arxiv.org/abs/2110.06525). Cue-point detection for DJ mixing — [arXiv 2007.08411](https://arxiv.org/abs/2007.08411)
- Bittner et al. (Spotify; ISMIR 2017), "Automatic Playlist Sequencing and Transitions". Only the bibliographic record was confirmed — [Webis anthology](https://ir.webis.de/anthology/2017.ismir_conference-2017.55)
- DJustify (Hsu, Lin, Lai, Huang, Liu, Su and Yang; arXiv October 2026, submitted to ICASSP 2027) uses an LLM in a reason, propose, verify and repair loop. It picks the next track, cue points and technique together for vocal-heavy pop, which "fixed rules handle poorly", with an acoustic checker that repairs audible errors such as cut vocals. In blind listening tests it beat a crossfade baseline, a cue baseline and Mosaikbox, with most of the margin coming from cue placement. Ordering a set along an emotion arc improved story coherence, and ratings showed no measurable gap from a human DJ. Pop only, no Latin (read, abstract) — [arXiv 2610.33434](https://arxiv.org/abs/2610.33434)
- Playlist co-occurrence is a better similarity signal than same-artist pairs (MTG 2023, see section 1) — [arXiv 2304.12257](https://arxiv.org/abs/2304.12257)

### Inferences
- Kim's tempo numbers describe steady-tempo house and trance. Latin open-format sets jump between genres at different tempos, so "within 5%" cannot be a hard rule for lines between genres. Half-time and double-time folding, already in the product's BPM axis, is the right move. No paper measures this for Latin sets.
- Key lock on plus rare transposition means harmonic fit comes from picking the track, not shifting it. A recipe could show key compatibility as a hint, but no source here measures how much DJs pick by key.
- DJustify is the closest published match to Another Round's approach (an LLM reasoning about transitions). Its finding that cue placement drives quality argues for cue-in suggestions in the recipes.
- "Goes together" for a DJ is a different relation from "sounds similar": two songs can mix well across genres (a line across bubbles) without being close on the map. Keeping lines and map distance as separate data, as the product does, fits the literature.

### Gaps
- No DJ-mix dataset of Latin, reggaeton or open-format sets was found. 1001Tracklists' Latin coverage is unknown.
- I did not read Bittner 2017's method, so it is unknown whether it learns transition quality from Spotify data.
- Nothing was found on mixability across large tempo changes or genre switches.

## What this means for Another Round

**Borrow**
1. **Essentia Discogs-EffNet plus its heads**, run once per song offline. Use them for three things: an audio-side genre mix to cross-check the LLM's scores (Latin---Reggaeton, Salsa, Merengue, Cumbia, Hip Hop---Trap, Reggae---Dancehall); danceability, party and arousal/valence in place of the closed Spotify features; and a 1280-dimension vector for "sounds like" neighbors. CC BY-NC-SA: fine for personal use; keep weights and vectors in `data/`.
2. **Multidimensional similarity** (Lee 2020; Ribecky 2022, whose dimensions include era): keep the named axes. Later, fit their weights to his "worked or rough" ratings instead of hand-setting them.
3. **Co-occurrence as the training signal** (MTG 2023): his own logs of "A then B, worked" are DJ-set co-occurrence data. A small model on top of frozen embeddings can learn what "mixes well" means for him.
4. **Kim 2020's transition facts** for recipes: tempo matched within a few percent in most real transitions (house and trance), key lock on, transitions in 32-beat phrases, cue-in near a section boundary.
5. **LAION-CLAP (CC0)** or MuQ-MuLan, if search should take words ("dark perreo"). CLAP is the only clean license.

**Already solved:** general-purpose audio embeddings; genre as a fuzzy or multi-label mix; tempo and beat tracking for steady four-on-the-floor music; danceability and mood estimates good enough as soft signals.

**Still open:**
- Dembow and reggaeton rhythm detection.
- Splitting reggaeton from Latin trap, and old school from new school, from the audio.
- Mixability across tempo jumps and genre switches in open-format sets.
- Any public Latin DJ-mix corpus.

His play log would be new data on the last two. And because similarity judgments have a human-agreement ceiling, his ratings matter more than any benchmark score.
