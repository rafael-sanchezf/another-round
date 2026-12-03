# DJ transitions in research: what makes one track go well into another, and how it is analyzed, modeled and automated

Research notes, current as of 2026-12-02. Work from before 2020 is tagged **[background]**. Every
paper below that used real DJ data used electronic dance music (house, trance, drum and bass, EDM)
or Western pop, unless a line says otherwise. **None used reggaeton, dembow, merengue or salsa
mixes.** Each finding names its genre so the reader can judge how far it transfers. "Read" means
taken from the source text. "Inference" means my reasoning, kept in the Inferences subsections.

---

## 1. DJ mix analysis: reverse-engineering real mixes

### Takeaway
Three things are measured well in real mixes: where DJs cut in and out, how much they change tempo,
and whether they transpose. DJs mostly keep tempo changes under 5%. They almost never transpose.
Transition lengths cluster on 32-beat (8-bar) multiples, and different DJs agree on a track's cue
points to within 8 bars about three times in four. How DJs actually move the EQ has been estimated
but not yet summarized as published statistics. All of this data is house and trance.

### Cited Findings
- **Kim, Choi, Sacks, Yang, Nam, ISMIR 2020.** The dataset is 1,557 real mixes from 1001Tracklists: 13,728 unique tracks, 24,202 played tracks, 20,765 transitions, 1,570 hours. A mix averages 60.5 min and 15.5 tracks. The collection "mostly focuses on House and Trance music". Average track tempo is 127 BPM. — [Kim et al. 2020 (ar5iv)](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Method.** They align each mix to its source tracks with subsequence dynamic time warping (DTW) on beat-synchronous features, which survive tempo and key changes. Chroma features beat MFCCs (a timbre feature) for alignment (p < 0.001). The key-invariant chroma variant "made little difference". — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Tempo change by DJs** (tempo is changed while pitch is kept): 86.1% of played tracks changed by under 5%, 94.5% by under 10%, 98.6% by under 20%. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Key transposition.** Only 2.5% of the 24,202 played tracks were transposed, and 94.3% of those by one semitone. The authors conclude DJs mostly leave "master tempo" (key lock) on. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Transition length.** The histogram (in beats) peaks every 32 beats, which the authors treat as one phrase (8 bars of 4/4). The text I read gives no median length in seconds. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Cue agreement across DJs** (pairwise deviation of cue points different DJs used on the same track): 23.6% identical, 40.4% within 1 bar, 73.6% within 8 bars (32 beats), 86.2% within 16 bars. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Cue and track boundaries.** In mix segmentation, the estimated cue-in was the candidate closest to the human-annotated track boundary in 52% of cases (cue-out 30%, cue-mid 18%). Cue-out errors peak every 32 beats. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **EQ was not analyzed in the 2020 paper.** Gain changes in the crossfade region are listed as future work. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Code and data.** The alignment, segmentation and BPM-change analysis code is public at mir-aidj/djmix-analysis. A `djmix` Python package downloads the mix and track audio. The 1001Tracklists metadata came "through direct personal communication", so access terms are unclear. — [djmix-analysis GitHub](https://github.com/mir-aidj/djmix-analysis); [djmix dataset docs mirror](https://github-cdn.pages.dev/mir-aidj/djmix-dataset); [Hugging Face djmix](https://huggingface.co/datasets/djmix/beats-mixes/tree/main)
- **Kim, Yang, Nam, NIME 2021.** They reverse-engineer the mixer moves inside transition regions with sub-band analysis and convex optimization. A 14-person listening test preferred their reconstruction ("EQ-3") over the baselines. A web demo plays the DJ's original transition beside the reconstructions. — [NIME 2021 paper](https://nime.org/proc/nime21_87); [transition-analysis demo](https://www.github.com/mir-aidj/transition-analysis)
- **Kim, Yang, Nam, DAFx 2022.** They jointly estimate time-varying fader and 3-band EQ gains on 5,040 MixesDB mixes with 50,742 transitions. The EQ is modeled on an Allen & Heath Xone:96: low shelf at 180 Hz, mid peak at 1 kHz, high shelf at 3 kHz. The model assumes the outgoing track's fader and EQ gains only fall during a transition and the incoming track's only rise. Synthetic test transitions are 64 beats long (about 30–32 s). The authors state that how DJs use audio effects "has not yet been explored much". They describe DJ technique as three steps: beat matching, cueing, then effects (crossfader or EQ). — [Kim, Yang, Nam DAFx 2022 (PDF)](https://mac.kaist.ac.kr/pubs/KimYangNam-dafx2022.pdf)
- **Schwarz & Fourer, UnmixDB (ISMIR 2018 LBD) [background].** These are synthetic, beat-synchronous mixes of Creative Commons tracks from the Mixotic netlabel. Each 3-track playlist is rendered 12 ways (4 effect variants × 3 time-scaling variants), with ground-truth start, end, cue points, BPM and speed factors. It is built to evaluate mix reverse engineering. — [Zenodo record](https://zenodo.org/record/1422385); [HAL](https://hal.archives-ouvertes.fr/hal-02010431)
- **Schwarz & Fourer, "Methods and Datasets for DJ-Mix Reverse Engineering".** A rough alignment finds where each track starts and its time-stretch factor, then a sample-precise alignment finds the exact offset. It was evaluated on UnmixDB. — [HAL](https://hal.archives-ouvertes.fr/hal-02172427)
- **André, Fourer, Schwarz (arXiv 2024).** DJ-mix transcription with multi-pass non-negative matrix factorization. — [arXiv 2410.04198](https://arxiv.org/abs/2410.04198v1)

### Inferences
- The two numbers most useful for recipes: (1) transitions sit on 8-bar multiples, and (2) DJs agree on a track's cue points to within 8 bars most of the time. So "which 8-bar phrase do I start on" is a well-posed question with a learnable answer, not pure taste. That holds for house and trance at least.
- The house and trance tempo statistics (86% under 5%) describe a genre where every track sits near 127 BPM. An open-format Latin set crosses genres with very different tempos, so his transitions likely sit in the tail these numbers barely cover. This is unmeasured.
- No published per-transition EQ statistics exist that I could find (bass-swap timing, which band moves first). The DAFx 2022 method could produce them, but the paper reports reconstruction error, not DJ behavior.

### Gaps
- No mix-analysis study on Latin, reggaeton or open-format mixes. Every real-mix dataset is house, trance or EDM (1001Tracklists, MixesDB, livetracklist).
- No published distribution of transition length in seconds or bars by genre, and no statistics on which consecutive key relationships DJs choose. The 2020 paper reports transposition, not key relationships between consecutive tracks.
- Schwarz & Fourer's alignment accuracy numbers were not checked (full text not read).

---

## 2. Automatic DJ systems: how they choose the transition point and the technique

### Takeaway
Every system that sounds good restricts transition points to downbeats at phrase or section
boundaries. Each then matches tempo (within ±5–8%) and key (within about 2 semitones, or by
pitch-shifting). Most use one fixed-length overlap (8 or 16 bars) with a bass-swap EQ, and avoid
two vocals at once. The newest work (DJustify, October 2026) uses an LLM planner that picks cue-out,
cue-in, overlap length and technique together, then checks the rendered audio against named
failure rules. In its listening test, cue placement explained most of its advantage. No system
reaches a human DJ, and none produces instructions for a human to perform.

### Cited Findings
**Background systems**
- **Cliff, "Hang the DJ" / hpDJ, HP Labs 2000–2005 [background].** It sequences and "seamlessly" mixes dance-music compilations with minimal user input. Press described it as stretching beats so they match from track to track. A 2001 press report said over a third of clubbers surveyed could not tell it from a human DJ (press claim, not peer-reviewed). — [hpDJ report, Southampton ePrints](https://eprints.soton.ac.uk/262144); [seminar slides citing HPL 2000](https://hpac.cs.umu.se/teaching/sem-mus-17/Final-slides/Hamburger.pdf); [NZ Herald](https://nzherald.co.nz/lifestyle/dj-in-the-machine/PW3XOUSCMYTLJD43JQRE2IAEOE)
- **Ishizaki, Hoashi, Takishima, ISMIR 2009 [background].** A fully automatic DJ built around a measured "user discomfort" function for tempo change (results in section 4). Its tempo method handles double/half-tempo detection errors and splits the adjustment across both songs. A 27-subject test preferred it to naive mixing (p < 0.001). The data was pop songs (RWC, Jamendo), not EDM. — [Ishizaki et al. 2009 (PDF)](https://zenodo.org/records/1418231/files/IshizakiHT09.pdf)
- **Bittner et al. (Spotify), ISMIR 2017 [background].** "Automatic Playlist Sequencing and Transitions." I did not read the full text. A related Spotify patent picks transition points from candidates at beat positions and pairs points whose similarity clears a threshold. DJustify reimplemented it as the "Bittner'17/Spotify crossfade" baseline. — [ISMIR 2017 record](https://ir.webis.de/anthology/2017.ismir_conference-2017.55); [US10803118 patent](https://patents.google.com/patent/US10803118)

**Rule-based systems**
- **Vande Veire & De Bie, EURASIP JASMP 2018 (drum and bass only).** The analysis runs bottom-up: beats, then downbeats, then structure. On 220 drum and bass songs the beat tracker was right on 98.2%, downbeats on 98.1%, structure on 94.3%, and about 90% of songs were fully correct. Three transition types:
  - **double drop:** the two drops are aligned;
  - **rolling:** main section of A into the drop of B;
  - **relaxed:** outro or breakdown of A into the intro of B.

  Boundaries must "coincide with downbeats" and be a whole number of phrases apart. Fade and EQ shapes are fixed per transition type. Next-song selection runs in four steps: filter by key and "theme", pick the most similar rhythm (onset curves), avoid vocal overlap with a vocal detector, and follow an energy progression. Code is AGPLv3. — [author blog](https://lenvdv.github.io/2018-03-20-autodj); [dnb-autodj-3 GitHub](https://github.com/lenvdv/dnb-autodj-3); [DOAJ record](https://doaj.org/article/5cd07351eb6f4beba2c26048a3fe516d)
- **Vande Veire listening test.** A search snippet of the full text says 18 drum and bass fans rated the mixes high quality. I did not read the ratings myself. — [Springer article](https://link.springer.com/article/10.1186/s13636-018-0134-8)
- **Mosaikbox (Sowula & Knees, TU Wien, ISMIR 2024; EDM focus, tested on drum and bass):**
  - **Prep:** loudness normalized to −14 LUFS, pitch-shift to a compatible key, time-stretch capped at ±8%.
  - **Transition length:** 16 downbeats, 8 before the outgoing excerpt ends and 8 after the transition point.
  - **Choosing the point:** picking the beat with the highest "mixability" put transitions on non-downbeats or at odd counts (7, 9, 15, 17 downbeats), so they restricted candidates to segment boundaries. Mixability looks at the 64 beats after the current phrase. Weights: rhythm 0.3, timbre 0.75, key 0.2, harmony 0.2, spectral balance 0.1. Minimum play time per song is 55 s.
  - **EQ:** a "bass-swap" extended to the highs, plus mid cuts on the outgoing track when timbres differ.
  - **Stems:** separated with HT Demucs. Vocals "clash" if they overlap more than 2 s, and then the outgoing vocals are attenuated. Vocal segments split on silences of at least 1 s below −40 dBFS, and segments under 400 ms are dropped. Drums are modified when rhythmic similarity is below 0.95.
  - **Key:** KeyFinder; distance is the minimum semitone distance between tonics.
  - **Code:** github.com/robaerd/mosaikbox.

  — [Mosaikbox paper PDF, TU Wien](https://repositum.tuwien.at/bitstream/20.500.12708/212628/1/Sowula-2024-Mosaikbox%20Improving%20Fully%20Automatic%20DJ%20Mixing%20Through%20Rule-ba...-vor.pdf); [Zenodo](https://zenodo.org/records/14877463)
- **Mosaikbox tempo accuracy.** Their own beat-grid method gets the tempo exactly right (0% tolerance) for only about 25% of songs. That is why they add drum-stem modification as a safety net. — [Mosaikbox PDF](https://repositum.tuwien.at/bitstream/20.500.12708/212628/1/Sowula-2024-Mosaikbox%20Improving%20Fully%20Automatic%20DJ%20Mixing%20Through%20Rule-ba...-vor.pdf)

**Learned and generative systems**
- **DJtransGAN (Chen, Hsu, Liao, Martínez Ramírez, Mitsufuji, Yang; ICASSP 2022).** A GAN whose generator only sets differentiable fader and EQ curves. It was trained on 284 livetracklist mixes cut into 7,064 two-track sections. **Cue points are not learned; rules pick them:**
  - MSAF structure plus madmom beats, downbeats and key;
  - outgoing segment of at least 30 bars;
  - candidates within 5 BPM and 2 semitones, best "mixability" by the Music Puzzle Game model;
  - pitch-shift and time-stretch to match;
  - transition fixed at 8 bars: the last 8 bars of A over the first 8 bars of B.

  Code is linked from the paper. — [arXiv 2110.06525](https://arxiv.org/abs/2110.06525)
- **DJ-AI (Kınay et al., Audio Mostly 2025).**
  - **Key:** Krumhansl-Schmuckler key from chroma, converted to Camelot. Rule: Camelot keys identical or adjacent, tempo within ±2 BPM.
  - **Order:** graph optimization over the playlist.
  - **Segments:** 2 s sliding windows scored by cosine similarity of MFCC, chroma and MERT embeddings, then time-stretched and beat-aligned, with MusicGen-generated transition audio.
  - **Evaluation:** in the sections I read, only objective metrics (chroma cosine distance, DTW) against a crossfade; I saw no listening test.

  — [DJ-AI PDF](https://research.sabanciuniv.edu/52373/1/AI_DJ_AM2025.pdf); [ACM DOI](https://doi.org/10.1145/3771594.3771640)

**The October 2026 LLM planner**
- **DJustify (Hsu, Lin, Lai, Huang, Liu, Li Su, Yi-Hsuan Yang; arXiv 2610.33434, 24 Oct 2026; vocal-rich pop, not EDM):**
  - **Planner:** one local LLM (Qwen3.6-35B-A3B, 4-bit) jointly picks the next track, cue-out, cue-in, overlap length and technique.
  - **Candidate cues:** a precomputed shortlist of "anchors": phrase ends, section boundaries, harmonic restarts, low-frequency onsets.
  - **Inputs:** beat, downbeat, structure and chords from off-the-shelf tools; a CRNN singing-voice detector; valence/arousal.
  - **Techniques:** a continuum from long "blend" overlaps (chorus over outro) to "cut" handovers with echo, brake, backspin or filter.
  - **Checks on the rendered audio**, in four families: vocal (mid-phrase cut, vocal collision), energy (silent gap, energy hole), structure (early cut, late entry, entry still in B's intro), pairing (mood mismatch). Each failure maps to a repair: move the cue to the phrase end, shorten the overlap, or switch technique. Up to 4 rounds.
  - **Tempo range:** tracks span about 75–140 BPM.
  - **Code:** github.com/ddman1101/DJustify.

  — [DJustify (arXiv HTML)](https://arxiv.org/html/2610.33434)
- **MixWeaver (ISMIR 2026 submission).** Known to me only from publicly posted peer reviews; I have not seen the paper. It treats the intro/outro overlap as a discrete optimization over stem-specific gain curves, searched with a genetic algorithm. Penalties cover stem overlap, curve smoothness and energy stability. Per reviewers, it beat Mosaikbox in a 23-person blind A/B test on everything except loudness continuity (not significant). Treat as unverified. — [posted reviews](https://cseweb.ucsd.edu/~jmcauley/reviews/ismir26c.txt)

**Commercial features** (they disclose no method)
- **Apple Music AutoMix (iOS 26):** "automatically selects the best transition"; it may just trim silence or do a simple crossfade. The method is not public, and press found tempo matching inconsistent. — [Apple Support](https://support.apple.com/guide/iphone/aside/iphcba31c44b/ios); [heise](https://heise.de/-11139247); [Mac Observer](https://www.macobserver.com/tips/automix-explained-ios-26/)
- **Spotify Mix (beta, Aug 2025):** manual, per-transition settings in your own playlists. It shows key, BPM and waveforms, with presets ("Fade", "Rise") that combine volume, EQ and effects. — [TechCrunch](https://techcrunch.com/2025/08/19/spotifys-latest-feature-lets-you-add-your-own-transitions-to-playlists); [Tom's Guide](https://www.tomsguide.com/entertainment/music-streaming/spotifys-new-mixing-feature-lets-you-dj-your-own-playlists-heres-how-it-works)
- **Spotify in rekordbox:** Spotify catalog mixing came to rekordbox and djay on iOS/Android from 11 Dec 2025, per Spotify's newsroom. — [Spotify newsroom](https://newsroom.spotify.com/tag/transitions)
- **Algoriddim djay Automix AI:** transitions such as Dissolve, Riser and Echo. Neural Mix crossfades pairs of stems (vocals, drums, bass, harmonics) independently. Press coverage only; how the timing is chosen is not disclosed. — [MusicTech](https://musictech.net/news/gear/algoriddim-free-dj-software-djay-pro-ai-automix-and-neural-mix/); [Digital DJ Tips](https://www.digitaldjtips.com/2021/05/better-neural-mix-djay-pro-ai/); [Algoriddim Neural Mix manual](https://help.algoriddim.com/user-manual/djay-ios/neural-mix)

### Inferences
- Across 2018–2026 the shared recipe skeleton is:
  1. snap candidates to downbeats at phrase or section boundaries;
  2. gate by tempo and key distance;
  3. score the overlap region (rhythm, timbre, vocals, energy);
  4. pick an overlap of 8 or 16 bars;
  5. apply a bass swap and avoid two vocals at once.

  This is close to what Another Round's recipe needs. The difference is that these systems render audio, while Another Round must turn the same decisions into steps a person does on a DDJ-FLX4.
- DJustify's failure checks (mid-phrase cut, vocal collision, energy hole, late entry, entry stuck in the intro) are a ready-made list of reasons a transition goes wrong. Each maps to a fix, which is the "why" sentence the recipes need.
- Mosaikbox's finding that a pure score-maximizer lands on 7, 9, 15 or 17 downbeats argues for hard-coding phrase alignment rather than learning it.

### Gaps
- No automatic DJ system has been built or tested on Latin genres, and none on open-format sets that cross tempos.
- The Vande Veire listening-test details and the exact transition lengths per type were not read (Springer full text was blocked). Bittner 2017's method was not read.
- Apple, Spotify and Algoriddim do not publish how they choose transition points.

---

## 3. Cue points, phrase structure and downbeats, and how reliable they are on reggaeton and salsa

### Takeaway
On EDM, cue points can be predicted moderately well: the best F1 within one beat is 0.46, against
0.22 for Mixed In Key. Real cue points sit on 8- and 16-bar multiples. Beat and downbeat trackers
are near-solved for 4/4 Western pop and dance. They are weaker on underrepresented genres.
Fine-tuning on salsa brings accuracy close to Western levels, and no reggaeton or dembow
beat-tracking benchmark exists. Rekordbox's phrase analysis has user-reported reliability problems
and a label set that depends on a "mood" class.

### Cited Findings
- **Zehren, Alunno, Bientinesi (arXiv 2020; EDM).** "Switch points" come from rules built in semi-structured interviews with DJs:
  - **Rule 1, novelty:** a switch point marks high novelty in rhythmic density, loudness, timbre or harmony.
  - **Rule 2, sections:** a switch point "always occurs on the downbeat at the start of a period". In EDM, structure is built from repetitions of 2ⁿ-bar phrases, so every 4 bars can start a section.
  - **Rule 3, salience:** the section after a switch must "stand on its own in the mix".

  The authors note a DJ may switch 4 or 8 bars before the novelty to build anticipation. Evaluation: about 96% of generated points were rated good, on a hand-annotated set of 134 tracks (M-DJCUE). The CUE-DETR paper describes M-DJCUE as 145 tracks, so the two sources disagree. Code: MZehren/Automix. — [arXiv 2007.08411](https://arxiv.org/abs/2007.08411); [M-DJCUE](https://github.com/MZehren/M-DJCUE)
- **CUE-DETR (ETH Zurich DISCO, arXiv July 2024; EDM).** It treats cue points as object detection on mel spectrograms (fine-tuned DETR).
  - **Dataset (EDM-CUE):** 4,710 tracks, 21,461 cue points (4.6 per track) from four professional DJs' rekordbox collections, 95–190 BPM.
  - **Best result:** F1 = 0.46 within one beat (r8 setting, against a 16-bar phrase reference).
  - **Baselines, cue-points only, within one beat:** Mixed In Key 10 F1 0.22; Zehren's Automix 0.13.
  - **Where cues fall:** they cluster on multiples of 16 and then 8 bars. DJs also cue at the start of irregular sections. Automix and MIK rarely predict cues in the second half of a track.
  - **Release:** code, checkpoints and data stated as public (no license stated on the page).

  — [CUE-DETR arXiv HTML](https://arxiv.org/html/2407.06823v1); [ETH-DISCO/cue-detr](https://github.com/ETH-DISCO/cue-detr)
- **All-in-one (Kim & Nam, WASPAA 2023).** One model, run on demixed audio, outputs beats, downbeats, segment boundaries and functional labels (intro, verse, chorus, bridge, outro). It reports state of the art on the Harmonix Set. It is pip-installable (`allin1`), and the pretrained models were trained on Harmonix with 8-fold cross-validation. — [arXiv 2307.16425](https://arxiv.org/abs/2307.16425); [mir-aidj/all-in-one](https://github.com/mir-aidj/all-in-one); [PyPI](https://pypi.org/project/allin1/)
- **Beat This! (Foscarin, Schlüter, Widmer, ISMIR 2024).** State-of-the-art F1 without the usual DBN post-processing step. The authors say it "can still fail, especially for difficult and underrepresented genres". The standard DBN defaults it drops (55–215 BPM, 3 or 4 beats per bar, tempo variability tuned on pop, rock and dance) mispredict music outside those assumptions. Training data includes Candombe, an Afro-Uruguayan style. — [Beat This! (ISMIR PDF)](https://zenodo.org/record/14877491/files/000107.pdf); [arXiv 2407.21658](https://arxiv.org/pdf/2407.21658)
- **Mosaikbox** compared its tempo method with Böck & Davies on GiantSteps (EDM). As noted in section 2, only about 25% of songs got an exactly correct tempo. — [Mosaikbox PDF](https://repositum.tuwien.at/bitstream/20.500.12708/212628/1/Sowula-2024-Mosaikbox%20Improving%20Fully%20Automatic%20DJ%20Mixing%20Through%20Rule-ba...-vor.pdf)
- **Salsa: Rapini & Jordanous (LAMIR 2024).** A 40-song salsa set (2 h 53 min) with beat and downbeat annotations. BeatNet trained on salsa performed best. BöckTCN had "limited downbeat tracking" on salsa. Models trained with salsa "nearly match" their Western accuracy, and downbeats stay harder than beats. — [Kent repository](https://kar.kent.ac.uk/108524); [LAMIR poster](https://lamir-workshop.github.io/assets/posters/34_poster.pdf)
- **Second salsa dataset:** Gómez-Marín et al. (TISMIR), 124 tracks with beat annotations. — [TISMIR](https://reference-global.com/article/10.5334/tismir.183)
- **Reggaeton and dembow.** I found no audio MIR benchmark. The closest work formalizes the tresillo (the 3+3+2 cell dembow is built on) and traces it in Billboard hits on a 16-step grid, excluding non-4/4 songs. — [Jajoria et al. arXiv 2109.10256](https://arxiv.org/abs/2109.10256); [SMC 2024 tresillo paper](https://www.lsv.uni-saarland.de/wp-content/uploads/2025/07/SMC2024_Tresillo.pdf); [Dembow (Wikipedia)](https://en.wikipedia.org/wiki/Dembow_beat)
- **Rekordbox phrase analysis** (user and support reports, not official documentation):
  - each track is classed by "mood" as HIGH (dance), MID (pop) or LOW (ballad);
  - only HIGH tracks get Up/Down labels; MID tracks get intro/verse/bridge/chorus/outro;
  - mood cannot be changed afterwards without editing the database;
  - users call detection "highly error prone".

  — [Pioneer community thread](https://community.pioneerdj.com/hc/en-us/community/posts/22978558473113-Phrase-editing); [Pioneer forum support reply](https://forums.pioneerdj.com/hc/en-us/community/posts/360000012063/comments/360000018943); [Disc DJ Store guide](https://thediscdjstore.com/blog/phrase-analysis.html)

### Inferences
- Cue prediction is unsolved even on EDM (F1 under 0.5 within one beat), so Another Round should not auto-generate cue points it presents as fact. The better plan is to use his own hot cues plus phrase boundaries snapped to the beat grid as anchors, the way DJustify does, and let the recipe choose among them.
- Whether a reggaeton or salsa track lands as Rekordbox "HIGH" or "MID" decides whether it gets Up/Down or verse/chorus labels. The recipe wording must handle both label sets.
- Salsa results suggest off-the-shelf trackers lose downbeats on clave-based music unless fine-tuned. Rekordbox's own downbeat on salsa and merengue tracks should be spot-checked before a recipe quotes "bar 1".

### Gaps
- No reliability data for Rekordbox's beat grid or phrase analysis on any Latin genre. Pioneer publishes no accuracy figures.
- No reggaeton or dembow beat or downbeat benchmark, and no study of reggaeton song structure (intro/verse/coro/outro conventions, phrase lengths).
- Exact all-in-one and Beat This! accuracy numbers were not extracted. The Harmonix Set's genre mix is from memory (mostly Western pop) and was not checked.
- Zehren's 2022 journal follow-up was not checked.

---

## 4. Harmonic mixing, key detection, tempo compatibility and half/double time

### Takeaway
The Camelot wheel has no peer-reviewed perceptual validation that I could find. Real DJs (house and
trance) almost never transpose, and DJ software detects key only about 70–77% correctly by
press-run tests. The best perceptual work on harmonic mixing argues for measuring consonance of the
actual overlap rather than trusting key labels. Tempo has better evidence than key: a 96-listener
study puts discomfort onset near ±10%, with slowing down noticed sooner than speeding up.

### Cited Findings
- **What real DJs do (house and trance):** 2.5% of played tracks transposed, 94.3% of those by one semitone. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Gebhardt, Davies, Seeber, DAFx 2015 and Applied Sciences 2016.**
  - **Why:** key estimation is error-prone, and one global key says little about how two specific passages sound together.
  - **Method:** pitch-shift one track ±6 semitones in 1/8-semitone steps to maximize consonance, measured by psychoacoustic roughness and pitch commonality.
  - **Result:** musically trained listeners preferred the most consonant alignments to those suggested by a commercial key-based DJ system.

  Read from abstracts and search summaries; the full text was blocked. — [DAFx 2015 record](https://dafx.de/paper-archive/details/VVCYuTXWkEB3l4VKeUZ0-A); [Applied Sciences 2016 (INESC TEC)](https://repositorio.inesctec.pt/handle/123456789/3896); [Crossref](https://api.crossref.org/works/10.3390/app6050123)
- **Key detection on EDM.** Faraldo's PhD work argues the binary major/minor vocabulary misfits dance music and proposes EDM-specific key profiles. The GiantSteps+ key set (600 two-minute excerpts) deliberately over-samples hard Beatport tracks, so accuracy on it is biased low. — [Faraldo PhD thesis](https://zenodo.org/records/1154586/files/Faraldo_PhDThesis.pdf); [GiantSteps key data (Zenodo)](https://zenodo.org/record/1095691)
- **Commercial key accuracy (press tests, not peer-reviewed):**
  - Digital DJ Tips 2020: Mixed In Key 76.5%, Traktor 73.8%, Rekordbox 69.2%.
  - DJ TechTools 2015: Rekordbox 4 at 70% against human consensus on 46 tracks.

  — [Digital DJ Tips 2020](https://www.digitaldjtips.com/2020/10/best-dj-key-detection-2020/); [DJ TechTools 2015](https://djtechtools.com/2015/11/16/key-detection-software-comparison-2015-edition)
- **Key rules in systems vary:**
  - DJtransGAN: within 2 semitones. — [arXiv 2110.06525](https://arxiv.org/abs/2110.06525)
  - Mosaikbox: minimum semitone distance between tonics, plus pitch-shifting. — [Mosaikbox PDF](https://repositum.tuwien.at/bitstream/20.500.12708/212628/1/Sowula-2024-Mosaikbox%20Improving%20Fully%20Automatic%20DJ%20Mixing%20Through%20Rule-ba...-vor.pdf)
  - DJ-AI: Camelot identical or adjacent. — [DJ-AI PDF](https://research.sabanciuniv.edu/52373/1/AI_DJ_AM2025.pdf)
  - DJustify: key only as a gate when building story sets. — [DJustify](https://arxiv.org/html/2610.33434)
- **Tempo discomfort: Ishizaki et al. 2009 [background; pop songs].** 96 subjects, 18 RWC pop songs, tempo stretched in 0.05 steps every 3 s with pitch kept.
  - Discomfort reports peak at 1.10 (speed-up) and 0.90 (slow-down).
  - "Stricter" acceptable range: 0.90–1.10. "Average" range: 0.852–1.227.
  - Listeners are more sensitive to slowing down than speeding up (discomfort weights a = 0.765 for speed-up, b = 1.000 for slow-down).
  - Splitting the change across both songs (e.g., +5% and −5% instead of +10%) and exploiting double/half relationships (e.g., 60 and 120 BPM) cuts discomfort.

  — [Ishizaki et al. 2009 (PDF)](https://zenodo.org/records/1418231/files/IshizakiHT09.pdf)
- **Tempo gates in systems:**
  - Mosaikbox: ±8% time-stretch limit, which in practice "locks in" one genre. — [Mosaikbox PDF](https://repositum.tuwien.at/bitstream/20.500.12708/212628/1/Sowula-2024-Mosaikbox%20Improving%20Fully%20Automatic%20DJ%20Mixing%20Through%20Rule-ba...-vor.pdf)
  - DJtransGAN: within 5 BPM. — [arXiv 2110.06525](https://arxiv.org/abs/2110.06525)
  - DJ-AI: within ±2 BPM. — [DJ-AI PDF](https://research.sabanciuniv.edu/52373/1/AI_DJ_AM2025.pdf)
  - Real house and trance DJs: 86.1% of tracks changed under 5%. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- **Hip-hop and open-format practice (Pioneer DJ blog, practitioner source):**
  - BPM ranges across a playlist are far wider than in dance genres, and DJs choose between tempo moves and staying in a narrow band;
  - echo, vinyl stops, backspins and short intro/outro loops are standard tools;
  - the article does not cover reggaeton or Latin.

  — [Pioneer DJ blog](https://blog.pioneerdj.com/?p=6295)

### Inferences
- **Key in recipes:** treat it as a soft, low-confidence signal and say so ("Rekordbox says 8A, which is about 70% reliable"). It should not be a hard rule. A consonance check on the exact overlap bars (Gebhardt's approach) fits his "built for these two songs" goal better than a Camelot lookup.
- **The brief's "9 BPM apart" example, checked against Ishizaki:** at about 95 BPM, 9 BPM is about 9.5% if one deck carries it all, which sits at the edge of the stricter 0.90–1.10 band. Split across both decks it is about 4.7% each. A recipe could say "close to the limit listeners notice; split the change or don't blend". This is my arithmetic, not a tested rule for reggaeton.
- **Half/double time:** Ishizaki's method is the only studied one I found. It mixes two songs at a 2:1 tempo ratio by matching every other beat. Reggaeton-to-house or reggaeton-to-merengue pairs may need it, but this is untested for Latin.

### Gaps
- No peer-reviewed listening test isolates "key-compatible vs. key-clashing" for DJ transitions, and none validates the Camelot wheel.
- No key-detection accuracy data on Latin genres. No tempo-tolerance study on Latin genres, or on tracks with prominent vocals.
- The Knees et al. ISMIR 2015 GiantSteps benchmark of commercial key and tempo tools could not be read (host down).
- No study of half/double-time transitions between genres.

---

## 5. Perceptual studies: what listeners rate as a good transition

### Takeaway
The listening tests agree on five points:
1. a human DJ still wins;
2. listeners with DJ experience rate harder and blame track pairing and cue choice before the
   effect curves;
3. two vocals at once and too-fast transitions are the most criticized failures;
4. removing or attenuating clashing stems helps measurably;
5. where the transition starts and ends matters more than the fade shape.

No public dataset of listener-rated transitions exists.

### Cited Findings
- **DJtransGAN listening test.** 136 valid of 188 participants (46 with DJ experience). Ratings: preference and smoothness on 1–5, "melodious" on 1–3. Compared: human, GAN, linear crossfade, a rule baseline (4 types: vocal→vocal, non-vocal→vocal, vocal→non-vocal, non-vocal→non-vocal) and plain summation.
  - Human was rated highest.
  - GAN, Linear and Rule did not differ significantly.
  - For inexperienced listeners, Human was not significantly better than Linear on preference.
  - Experienced listeners rated everything lower. Their comments said the "paired tracks are not suitable" and the cue and structure choice was "erroneous".
  - The GAN's high-pass use on vocal→non-vocal was praised. Fast transitions were "particularly unpleasant" for vocal→vocal.

  — [arXiv 2110.06525](https://arxiv.org/abs/2110.06525)
- **Mosaikbox listening test** (30 participants, 8 with DJ experience; transitions rated 1–5). Mean ratings: AutoMashUpper baseline 2.49, Mosaikbox base 3.08, with stem modification 3.46, with stems plus lyrics/mood context 3.03.
  - Stem modification improved ratings significantly.
  - Lyric/mood context did not.
  - Listeners with DJ experience rated the baseline significantly worse.
  - The higher the musical knowledge, the lower the ratings.

  — [Mosaikbox PDF](https://repositum.tuwien.at/bitstream/20.500.12708/212628/1/Sowula-2024-Mosaikbox%20Improving%20Fully%20Automatic%20DJ%20Mixing%20Through%20Rule-ba...-vor.pdf)
- **DJustify listening test** (103 respondents, 28 with DJ experience; 1–10 scale; same pairs for every system). Mean ratings:

  | System | Mean rating |
  |---|---|
  | Human DJ | 6.7 |
  | DJustify | 5.6 |
  | DJustify with Bittner's cue points | 4.8 |
  | Bittner/Spotify crossfade | 4.7 |
  | Mosaikbox | 4.0 |

  - Swapping in Bittner's cue points dropped DJustify from 5.6 to 4.8, so cue placement is "the source of most of" its margin.
  - Removing the reasoning and the checker made no significant difference to mean ratings (5.7, 5.5, 5.6).
  - The checker mainly rescued rare audible vocal cuts: those items rose from about 2 to about 5.

  — [DJustify](https://arxiv.org/html/2610.33434)
- **Ishizaki et al. 2009:** tempo-change discomfort thresholds (section 4). — [PDF](https://zenodo.org/records/1418231/files/IshizakiHT09.pdf)
- **Kim, Yang, Nam (NIME 2021):** 14 listeners preferred their reconstructed EQ transitions. — [NIME](https://nime.org/proc/nime21_87)
- **Williams, Meehan, Lattner, Pauwels, Barthet (TIME 2025).** Transition quality is subjective and depends on culture and context. Rule-based systems become noticeable through "predictability" on repeat listening. "No automatic DJ transition generation system has matched the performance of human DJs." — [TIME 2025 paper](https://drops.dagstuhl.de/storage/00lipics/lipics-vol355-time2025/html/LIPIcs.TIME.2025.20/LIPIcs.TIME.2025.20.html)
- **Manabe, "On the Measurability of DJ Mix Quality" (self-published preprint, March 2026).**
  - **Proposal:** signal-level scores computed from the two deck signals and the master output: loudness and true-peak headroom, spectral collision, spectral continuity, gain-curve smoothness, stereo stability, beat-phase consistency.
  - **Validation:** none against listeners; it proposes a calibration protocol against expert ratings.
  - **Scope:** it explicitly does not measure taste.
  - **Caution:** not peer-reviewed; the "institute" is the author's own.

  — [Manabe 2026 PDF](https://dm-projects-web.pages.dev/dj-mix-research-institute/paper/on_measurability_dj_mix_quality_daito_manabe_en.pdf)

### Inferences
- Across three independent tests, the strongest lever on perceived quality is choosing the pair and the cue points. Vocal handling comes next. Fade-curve shape matters least. Recipe effort should go in that order.
- Experienced listeners judge the pairing first. That supports Another Round's design of drawing a line only when a pair works, with the recipe second.
- Manabe's component scores (spectral collision, loudness dip) could score his own recorded transitions automatically, but they are unvalidated.

### Gaps
- No public dataset of rated transitions. DJtransGAN's and DJustify's test stimuli may be on their demo pages (unchecked).
- No perceptual study with Latin music or Latin-music audiences. The TIME 2025 point about cultural context suggests EDM listeners' judgments may not transfer.
- Vande Veire's 18-listener ratings were not read.

---

## 6. Taxonomies of DJ transition techniques

### Takeaway
The most complete academic taxonomy is in Williams et al. (TIME 2025):
- beat-matched crossfade;
- 3-band EQ mixing;
- vocal-clash avoidance;
- double drop, rolling and relaxed;
- loop-out and drum-roll loops;
- sample or MC voiceover;
- slam/cut/switch, echo out, power down;
- learned curves.

Others add vocal-state types (vocal→vocal, etc.), a blend-to-cut continuum, and stem-pair
crossfades. No academic taxonomy covers Latin or open-format practice. The closest source is a
practitioner blog on hip-hop and open format.

### Cited Findings
- **Williams et al. (TIME 2025).** Three time levels of DJ decisions: transition, track, mix. Techniques listed: beat-matched crossfading over fixed windows (the most common in systems); 3-band EQ mixing; avoiding vocal clashes; double drop, rolling, relaxed; looping out and drum-roll loops; sample insertion or MC voiceover; slam/cut/switch, echo out, power down; learned control curves (Chen et al. 2022). — [TIME 2025](https://drops.dagstuhl.de/storage/00lipics/lipics-vol355-time2025/html/LIPIcs.TIME.2025.20/LIPIcs.TIME.2025.20.html)
- **Vande Veire & De Bie (drum and bass):** double drop, rolling, relaxed, each with a fixed fade and EQ profile. — [author blog](https://lenvdv.github.io/2018-03-20-autodj)
- **DJtransGAN rule baseline:** four types keyed on vocal presence (vocal→vocal, non-vocal→vocal, vocal→non-vocal, non-vocal→non-vocal), each with its own fade pattern and EQ preset. — [arXiv 2110.06525](https://arxiv.org/abs/2110.06525)
- **DJustify:** a continuum from long "blend" overlaps (chorus over outro) to "cut" handovers with an effect (echo, brake, backspin, filter). — [DJustify](https://arxiv.org/html/2610.33434)
- **Mosaikbox:** the bass swap, extended to the high band, as the default EQ move over 16 downbeats; outgoing vocals attenuated on a clash; drums thinned when rhythms disagree. — [Mosaikbox PDF](https://repositum.tuwien.at/bitstream/20.500.12708/212628/1/Sowula-2024-Mosaikbox%20Improving%20Fully%20Automatic%20DJ%20Mixing%20Through%20Rule-ba...-vor.pdf)
- **Kim, Yang, Nam (DAFx 2022):** DJ technique as beat matching, then cueing, then effects (fader, crossfader, EQ, delay, reverb). — [DAFx 2022 PDF](https://mac.kaist.ac.kr/pubs/KimYangNam-dafx2022.pdf)
- **Commercial vocabularies:** djay Automix's "Dissolve", "Riser", "Echo" and Neural Mix stem-pair crossfades; Spotify Mix presets "Fade" and "Rise". — [MusicTech](https://musictech.net/news/gear/algoriddim-free-dj-software-djay-pro-ai-automix-and-neural-mix/); [Tom's Guide](https://www.tomsguide.com/entertainment/music-streaming/spotifys-new-mixing-feature-lets-you-dj-your-own-playlists-heres-how-it-works)
- **Practitioner (Pioneer DJ blog), hip-hop/R&B and open format:** vinyl stops, backspins, cutting, scratching, generous echo, short intro/outro loops used for beatmatching. Open format combines beatmatching with turntablist moves. Reggaeton and Latin are not covered. — [Pioneer DJ blog](https://blog.pioneerdj.com/?p=6295)

### Inferences
- A workable recipe vocabulary for Another Round, merged from the sources above:
  - **blend** (long overlap with bass swap);
  - **drum-intro blend** (incoming drums-only intro under the outgoing outro);
  - **cut on the downbeat**;
  - **echo out then drop in**;
  - **loop out**;
  - **filter sweep**;
  - **vocal-aware variants** (vocal→vocal: shorten the overlap or attenuate vocals).

  Each is already defined somewhere above. Which ones suit reggaeton, merengue or salsa is untested.
- His example ("starts on drums only, so it can sit under the outro without clashing") is the vocal/non-vocal and stem-overlap logic from DJtransGAN, Mosaikbox and DJustify, phrased for a person.

### Gaps
- No academic or pedagogical taxonomy of Latin open-format transitions (merengue↔reggaeton tempo jumps, acapella/wordplay transitions, the "rewind" or "pull-up" in reggaeton). Wordplay and acapella transitions are not described in any academic source I found.
- No study of how often each technique is used in real mixes. Mix-analysis work measures cue points and tempo, not technique labels.

---

## What this means for Another Round

**Borrow (cited above, ready to use)**
1. **Phrase-snapped anchors.** Candidate cue-in and cue-out points go only on downbeats at the start of a phrase (Zehren Rule 2; Mosaikbox; DJustify anchors). Overlaps of 8 or 16 bars (32-beat multiples, Kim 2020). Rekordbox's beat grid, phrase markers and his hot cues supply the anchors.
2. **DJustify's failure checks become the "why" sentences.** Mid-phrase cut, two vocals at once, energy hole or silence, late entry, entry still in the intro. Each has a stock fix: move to the phrase end, shorten the overlap, switch to a cut or echo. That is the recipe's reason sentence.
3. **Vocal-collision rule with numbers.** Clash = vocals overlapping more than 2 s. Vocal segments split on 1 s of silence below −40 dBFS (Mosaikbox, using Demucs stems). Running Demucs once per song on the Mac gives "drums-only intro" and "vocals until bar N" facts for each song.
4. **Tempo rule with a source.** About ±10% is where listeners start to notice; slowing down is noticed sooner than speeding up. Split the change across decks, and use double/half time for 2:1 pairs (Ishizaki 2009). Real DJs stay under 5% 86% of the time (house and trance).
5. **Key as a hedged hint.** DJs almost never transpose. Rekordbox-class key detection is about 70% right in press tests. Show key as "likely compatible" with a confidence note, never as a hard rule. A consonance check on the actual overlap bars is the research-backed upgrade.
6. **Bass-swap template:** over 16 downbeats, 8 before and 8 after the switch point (Mosaikbox figure 1). It is the default "blend" step list on a 3-band FLX4.
7. **Where to spend effort:** pair and cue choice matter most in listening tests (DJustify, DJtransGAN), then vocal handling. Fade-curve shape matters least.

**Already solved (use, don't build)**
- Beat and downbeat tracking and tempo for 4/4 pop and dance: Rekordbox, Beat This!, all-in-one.
- 4-stem separation: HT Demucs.
- Pop structure labels (intro/verse/chorus/outro): `allin1`.
- Time-stretch and key-lock.

**Open (nobody has published it)**
- Any of the above on reggaeton, dembow, merengue or salsa. Salsa needs fine-tuning to reach Western accuracy, and dembow has no benchmark. Rekordbox phrase labels depend on a mood class users call error-prone.
- Cross-genre tempo jumps in open format, and half/double-time transitions between Latin genres.
- A dataset of rated transitions, and any perceptual data from Latin listeners. His "worked or rough" taps would be the first such data for his genres.
- Turning a transition plan into timed steps a person performs on a controller. Every system renders audio itself. This is Another Round's genuinely new part.
- Taxonomies of Latin open-format techniques (acapella/wordplay, rewinds) do not exist in the literature.
