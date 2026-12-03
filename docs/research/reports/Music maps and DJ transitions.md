# Everything Exists Except the Latin Transition Coach

Yes: both halves of Another Round have been studied academically for two decades and both shipped commercially in 2026, so neither the library map nor the learn-from-ratings next-track loop is new on its own. Researchers have drawn music collections as maps since Islands of Music (2001). MusicRainbow (2006) already laid artists around a circular rainbow. In March 2026 MusicMapper put an on-device similarity map of a DJ's library on the Mac, with Rekordbox playlist sync ([MusicMapper](https://musicmapper.app)). On transitions, DJ-MC (2015) learned a listener's transition preferences apart from song preferences. Auto-DJ systems from Mosaikbox to DJustify choose cue points and techniques. Since April 2026, Mixgraph has suggested the next track live, scored transitions with plain-language notes and taken ratings that "improve future suggestions", on iPhone ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)).

No source shows anyone building the combination at Another Round's core:

- timed steps a person performs on a specific controller for one specific pair of songs, with the reason;
- learning from one DJ's own plays and taps rather than from a pooled model;
- a pinned, DJ-owned genre map with drawn transition lines, on a tablet beside Rekordbox;
- grounding in Latin open format, where no dataset, beat benchmark or mix study covers reggaeton, dembow or merengue.

The research also shows where effort pays. A human DJ still beats the best machine on single transitions, and cue placement explains most of the machine's quality. A recipe that gets the entry point right therefore matters more than one that gets the fade curve right. The defensible pitch concedes the loop and claims the narrow part no one serves: a coach that makes a Latin open-format DJ better at their own transitions, not a recommender that mixes for them.

## Five findings, ranked

1. **The learning next-track loop already ships, so it cannot be pitched as new.** Mixgraph is made by NC Digital Limited, UK, Companies House 16413452 ([Companies House](https://find-and-update.company-information.service.gov.uk/company/16413452)). Version 1.0 shipped on 27 April 2026 for iPhone, Android and web. Pro costs $9.99 a month or $69.99 a year ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406); [pricing](https://www.mixgraph.io/pricing)). It does five things:
   - suggests the next track live, by energy direction;
   - scores transitions on six dimensions, with mixing notes;
   - takes transition ratings that "improve future suggestions";
   - imports a Rekordbox collection;
   - exports Rekordbox XML.

   Its limits leave the opening. The catalogue is mostly electronic: 45,896 techno tracks against 319 reggaeton, and no salsa, merengue or bachata page ([genre page](https://www.mixgraph.io/bpm-for/reggaeton)). It has no iPad version. Its ratings are documented as tuning a model pooled across all DJs, not as re-ranking one DJ's own options.
2. **Music maps are 25 years old, and a DJ version already runs on the Mac.** MusicMapper is a free Mac beta; version 1.0.0 shipped on 16 March 2026. It places songs by audio similarity, computed on the laptop, and syncs playlists to Rekordbox through XML. It has no transition lines, no genre colours, no way to pin a song, and no tablet version ([changelog](https://musicmapper.app/changelog)). The case that maps beat lists is thin: in user studies maps made browsing more enjoyable and novel, not faster ([Vad et al. 2015](https://www.dcs.gla.ac.uk/~rod/publications/VadBolMur15.pdf)). No study shows that DJs think of their library spatially.
3. **Machines still lose single transitions to a human, and the cue point is the lever.** DJustify (October 2026) scored 5.6 against a human DJ's 6.7 on single transitions (p=.0003). Fed another system's cue points, it dropped to 4.8. Its "no detectable gap" result holds only for whole story-driven sets, and its authors say that is not proof of no gap ([arXiv 2610.33434](https://arxiv.org/abs/2610.33434)). Every research system renders the audio itself; none tells a person what to do on a controller. That is where recipes fit.
4. **Latin open format is a blank in the research.** The record has four holes:
   - Every real-mix dataset is house, trance or other EDM. The largest is 1,557 mixes averaging 127 BPM ([Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)).
   - No beat-tracking benchmark exists for reggaeton or dembow.
   - The best open genre model has no Dembow or Latin trap style ([Essentia discogs400](https://essentia.upf.edu/models/classification-heads/genre_discogs400/genre_discogs400-discogs-effnet-1.json)).
   - Published BPMs for salsa and merengue disagree by about 2x.

   *Inference:* the DJ's own rated transitions would be the first rated Latin transition data in anything these sources found.
5. **Learning from one DJ's sparse taps has a textbook design but no test.** DJ-MC (UT Austin, 2015) kept a song score and a transition score, credited each like or dislike to both, and replanned after every song. In a 47-person study it earned significantly more transition likes than a song-only agent (p<0.01) ([DJ-MC](https://ar5iv.labs.arxiv.org/html/1401.1880)). No paper tests any method on one expert with fewer than 500 ratings. Beginner self-ratings are also known to be inaccurate unless paired with a reference ([Frontiers 2025](https://frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2025.1568021/full)).

*How to read this report.* Every factual claim links to a public source. Sentences that begin with *Inference* are reasoning from those sources, not findings. "Search summary" marks a claim seen only in a search result, not on the page itself. Unless a sentence says otherwise, every transition study cited used electronic dance music or Western pop. No product was tested hands-on; capabilities are as vendors, listings and reviewers describe them.

## Mixgraph and MusicMapper already ship half the idea

A reviewer who searches for ten minutes will find that most single features of Another Round exist somewhere. The closest threat is **Mixgraph**. It covers most of play mode's loop, as listed in finding 1. It also reports session history and an energy curve, and offers a weekly discovery pack and "set memory" across sets. Its site counts **11,983 to 14,089 rated transitions** and **479,314 analysed tracks** ([mixgraph.io](https://www.mixgraph.io); [pricing](https://www.mixgraph.io/pricing)). Tracks outside its catalogue get only basic BPM and key scoring ([App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)).

The primary-source check corrects two common readings. Mixgraph is not electronic-only: its 58 genre pages include pop (2,379 tracks), hip-hop (1,205) and **reggaeton (319, with Daddy Yankee and Bad Bunny tagged Latin)**. It is still overwhelmingly techno and house, and has **no salsa, merengue or bachata page** ([reggaeton page](https://www.mixgraph.io/bpm-for/reggaeton)). Nor do its ratings personalize per DJ, as far as anything published shows. The site says scores are "tuned against transitions rated by real DJs" ([mixgraph.io](https://www.mixgraph.io)), and no page says one DJ's ratings re-rank that DJ's own options. On iOS it is **iPhone only**; the App Store does not list iPad.

**MusicMapper** covers the map. The laptop analyses every song with an unnamed on-device model and places it "next to the most similar songs". Version 1.2.6 (21 March 2026) added a Rekordbox XML bridge that syncs playlists only; cue points are never mentioned. It needs an Apple-silicon Mac on macOS 15 or later. Dots are coloured by a chosen attribute such as BPM; genre is not shown as an option. The map restores its own layout after a restart, but nothing lets the user drag or pin a song. The only edges are a debug-mode "Show Edges" menu item ([MusicMapper](https://musicmapper.app); [changelog](https://musicmapper.app/changelog); [Rekordbox workflow post](https://musicmapper.app/blog/how-musicmapper-fits-into-a-rekordbox-workflow)).

Rekordbox itself is the next-closest. Its Track Suggestion can show five recommendation types next to the loaded track:

- Era: similar year and BPM;
- Mood: similar genre and BPM;
- Association: similar label and composer;
- Collection Radar: audio similarity from "AI learning";
- Streaming Radar: the same, over a streaming catalogue.

Its CUE analysis learns "personal CUE tendency data" from about 30 tracks the DJ has marked. That is the only per-DJ learning found in any DJ software, and it covers where cues go, not which transitions work ([rekordbox FAQ](https://rekordbox.com/en/support/faq/operation-hints-7/)).

Beyond these three:

- **djay** has Match (key and tempo).
- **VirtualDJ**'s GeniusDJ draws on "what hundreds of thousands of other DJs play" ([VirtualDJ manual](https://virtualdj.com/manuals/virtualdj/interface/database/geniusdj)).
- **Mixed In Key 12 Pro** has a mashup finder with saved "Favorite Mashups" ([MIK](https://mixedinkey.com/pro)).
- **Lexicon** sells Mixable Tracks and History ([Lexicon pricing](https://lexicondj.com/pricing)).
- **Djoid** has a Scatter Map of the whole library plus "Graph Playlists". A reviewer lists transition auditioning and music-theory guidance as missing ([Evermix review, 2026-06-17](https://evermix.fm/blogs/2026/djoid-changed-how-we-prep-sets)).

Coaching is the other near miss. **Harmovio** is a full DJ app for iPhone, iPad and Mac. Its Assist mode suggests the next track and "how to transition", its Academy gives controller lessons, and it integrates the **DDJ-FLX4**. Pro costs $9.99 and Max $14.99. It had 4 ratings when checked, and no Rekordbox integration is mentioned ([App Store](https://apps.apple.com/us/app/id6752530143)). **Transition Finder** gives the BPM adjustment, semitone shift and key change for two tracks ([App Store](https://apps.apple.com/us/app/-/id6504779282)). Studio.com's "Zero to Hero" gives feedback on uploaded transitions, partly from an AI coach and partly from personal video feedback ([studio.com](https://studio.com/apps/dj)).

Automatic mixing is now free inside streaming. **Spotify Mix** (August 2025) blends playlist tracks with Fade and Rise presets and shows key and BPM ([TechCrunch](https://techcrunch.com/2025/08/19/spotifys-latest-feature-lets-you-add-your-own-transitions-to-playlists)). Apple Music AutoMix ships with iOS 26 ([Apple Support](https://support.apple.com/guide/iphone/aside/iphcba31c44b/ios), search summary).

| Another Round feature | Already shipped by | Still open |
|---|---|---|
| Next-track options from the playing song | rekordbox Track Suggestion; djay Match; VirtualDJ GeniusDJ; Mixgraph Live Mode; Harmovio Assist | Nothing structural. The branching-lane layout is a UI choice, not something rivals cannot copy |
| "Mixes well" links between songs | rekordbox; MIK 12 Pro; Lexicon Mixable Tracks; Mixgraph scores; Djoid Graph Playlists | A persistent, drawn, DJ-owned graph with typed links (blend, cut, mashup) |
| Learning from ratings | Mixgraph (pooled, as documented); rekordbox (cue placement only); VirtualDJ and PulseDJ (crowd plays) ([DJ.Studio guide](https://dj.studio/blog/dj-software-ai-music-suggestions)) | Learning only from one DJ's own plays and taps |
| 2D map of the DJ's library | MusicMapper (Mac); Djoid Scatter Map | Genre wheel, pinned positions, drawn transition lines, tablet |
| Transition explanation or steps | Mixgraph notes; Transition Finder numbers; Harmovio Assist (inside its own DJ app); rekordbox Mix Point Link (where to mix, not how) | Per-pair steps for a named controller, with the reason, in a Rekordbox companion |
| Automatic transitions | Spotify Mix; Apple AutoMix; djay Automix | Not a target: Another Round plays no audio |
| Versions linked to the songs inside them | Not found. MIK saves mashup pairs; Lexicon and Crate Hackers find duplicates | A song and version graph |
| iPad companion beside Rekordbox that plays no audio | Not found. rekordbox for iPad is itself a DJ app; Mixgraph is iPhone-only on iOS | The form factor |
| Latin open-format depth | Mixgraph has 319 reggaeton tracks; Beatsource, the open-format store, is being folded into Beatport ([Beatportal](https://www.beatportal.com/articles/1291036-beatport-and-beatsource-to-unite-into-one-premium-dj-platform)) | Genre- and tempo-aware rules for merengue, salsa, reggaeton eras, Latin trap |

**A framing that holds up with recruiters and reviewers** names the competitors first and concedes what they do:

- compatibility scoring by key, BPM and energy;
- next-track lists;
- library similarity maps;
- automatic transitions;
- a rating loop that feeds suggestions.

Then it claims the narrow part they leave open: a Rekordbox companion for the Latin open-format beginner on a Pioneer controller who wants to learn, not be replaced.

One honest sentence carries it: *Mixgraph tells electronic DJs what mixes well; Another Round teaches a Latin open-format DJ how to mix it on their own controller, and remembers what worked for them.*

*Inference:* the risk is that Mixgraph adds Latin coverage, or Harmovio adds Rekordbox, and both are small, recent teams. No entrant shows meaningful traction: Harmovio has 4 ratings, Mixgraph too few to display and 500+ Android installs. Crowd-based next-track suggestion has been tried since at least Kado in 2016 ([DJ TechTools](https://djtechtools.com/2016/12/06/kado-suggest-tracks-based-thousands-dj-sets/), search summary). Today it survives as a feature inside VirtualDJ rather than as a business.

## Music maps date to 2001 and help browsing more than speed

The research thread is long and well documented:

- **Islands of Music** (Elias Pampalk, OFAI, 2001–2002) placed 359 pieces on a self-organizing map, with islands for genres ([Pampalk summary](https://www.ofai.at/~elias.pampalk/music/pampalk_summary.pdf)).
- **GenreSpace** (2001) coloured pieces by genre.
- **Artist Map** (2005) coloured a 2D artist projection by genre, tempo or year.
- **MusicGalaxy** (2010) added a fisheye lens ([Knees, Schedl, Goto 2020](https://transactions.ismir.net/articles/10.5334/tismir.60)).
- **MusicRainbow** (Pampalk and Goto, AIST, 2006) is the direct precedent for a genre wheel. It arranged 558 artists on "a circular rainbow (with no beginning or end)", with similar artists adjacent and genre terms inside the ring ([paper](https://staff.aist.go.jp/m.goto/PAPER/ISMIR2006pampalk.pdf); details from search summaries, since the PDF timed out).

The 2020 survey states the problem plainly: user evaluations are "scarce and often only anecdotal", and map interfaces "see no adoption in current commercial systems". Users "initially expect to find genre-like structures on maps", which supports genre bubbles ([Knees et al. 2020](https://transactions.ismir.net/articles/10.5334/tismir.60)).

The best field study is Vad et al. (Glasgow with Moodagent, ISMIR 2015). It mapped each of **8 participants'** own collections in 2D and ran an in-home trial over several weeks ([Vad et al. 2015](https://www.dcs.gla.ac.uk/~rod/publications/VadBolMur15.pdf)):

- Users built playlists from a map neighbourhood **more than three times as often** as from a drawn path.
- 6 of 8 preferred highlighting that showed where a mood or genre lives.
- **Text search** was the most requested missing feature.
- Users learned locations ("most older jazz pieces were clustered in the uppermost corner").
- A month later, 3 of 8 still used it every few days.

A 2023 study found a map scored higher than a list or treemap on hedonic experience and perceived novelty ([Kunkel and Ziegler](https://eld.bl.uk/catalog/100177614165_0x000001), search summary). The strongest null result is not about music: 65 science teachers searching a library did no better on a map than on a list in retrieval, time or perceived usefulness ([Reitsma et al. 2016](https://business.oregonstate.edu/faculty-and-research/research/publications-list/map-or-listbased-recommender-agents-does-map)). The DJ studies point the same way. Ethnographers found DJs working from crates of about 30 tracks, sorted by tempo, key, energy and genre, with no sign of a spatial mental model ([Ahmed, Benford, Crabtree, CHI 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)). *Inference:* the map suits planning and rediscovery. The ranked lanes suit the live moment. Whether the map helps a DJ find songs faster is a hypothesis to test.

**Keeping a map stable is a solved pattern.** Visualization research calls it "mental map preservation". There are three families of fix:

- Freeze old points and place new ones into the frozen layout. UMAP's `transform` returns the existing embedding unchanged ([umap-learn docs](https://umap-learn.readthedocs.io/en/latest/transform.html)), and HUMAP places finer levels from already-placed points ([arXiv 2106.07718](https://arxiv.org/pdf/2106.07718)).
- Align a new layout to the old one with a Procrustes transform ([arXiv 1905.04000](https://arxiv.org/pdf/1905.04000)).
- Trade some accuracy for stability with guide points ([Vernier et al., EuroVis 2021](https://webspace.science.uu.nl/~telea001/uploads/PAPERS/EuroVis21/paper.pdf)).

Pinning a dragged node is routine: d3-force resets a node with `fx` set to that value on every tick ([d3-force](https://d3js.org/d3-force/simulation)). *Inference:* Another Round freezes positions and places new songs from their nearest neighbours. That belongs to the first family: a known-good pattern, not an invention.

On colour, guidance caps categorical colours at about **seven**. Colour-blind-safe categorical palettes are "rare and hard to design" ([data.europa.eu guide](https://data.europa.eu/apps/data-visualisation-guide/colour-for-categories)); Okabe-Ito is a palette "designed to be very robust under color vision deficiencies" ([R Journal](https://journal.r-project.org/articles/RJ-2023-071/)). The commercial map successes are drum-sample browsers. XLN XO colours one-shots by drum type and places them by timbre ([XLN XO](https://www.xlnaudio.com/products/xo)). That is the same split as genre colour plus placement within a bubble.

For edges, bundling reduces clutter but makes it ambiguous which nodes connect ([Gansner et al.](https://www.sci.utah.edu/images/people/Alumni/scheidegger/gansner_edge_bundling.pdf)). The closest music precedent for user-made links is **Songrium** (AIST), described in search summaries ([WWW 2014](https://staff.aist.go.jp/m.goto/PAPER/WWW2014hamasaki.pdf); [docs](https://docs.songrium.jp/en/?p=70)). It has a similarity "Star Map". Derivative works orbit their original song, coloured by type. Users draw "Arrow Tags": named, directional links from one song to another. No DJ tool was found that draws transition edges on a map. Rekordbox keeps relations in lists.

## Transition research converges on one skeleton and still trails humans

### Real mixes: small tempo nudges, 32-beat phrases, rare key changes

The anchor dataset is Kim, Choi, Sacks, Yang and Nam (ISMIR 2020): **1,557 real mixes, 13,728 unique tracks and 20,765 transitions** from 1001Tracklists, "mostly House and Trance" ([Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267); [code](https://github.com/mir-aidj/djmix-analysis)). Four findings matter here:

- DJs changed tempo by under 5% on **86.1%** of played tracks, and under 10% on 94.5%.
- They transposed only **2.5%** of tracks, 94.3% of those by one semitone.
- Transition lengths peak every **32 beats**.
- Different DJs' cue points for the same track fall within 8 bars of each other **73.6%** of the time.

A follow-up estimated fader and 3-band EQ moves across 50,742 transitions, but it reports reconstruction error, not statistics on how DJs use the EQ ([Kim, Yang, Nam, DAFx 2022](https://mac.kaist.ac.kr/pubs/KimYangNam-dafx2022.pdf)). On order, Kell and Tzanetakis compared 114 BBC Essential Mix sets with shuffled versions. They differed significantly in timbre, tempo and loudness steps, **but not in key**. "Equal-step" orderings came closer to real sets than nearest-first ordering ([ISMIR 2013](https://archives.ismir.net/ismir2013/paper/000210.pdf)).

### Systems: snap to phrases, gate tempo and key, guard vocals

Every system that sounds good restricts transitions to downbeats at phrase boundaries:

- **Vande Veire and De Bie** (drum and bass, 2018) define three transition types: double drop, rolling and relaxed ([author blog](https://lenvdv.github.io/2018-03-20-autodj)).
- **Mosaikbox** (Sowula and Knees, TU Wien, ISMIR 2024) caps time-stretch at ±8% and blends over 16 downbeats with a bass swap. Vocals "clash" if they overlap more than 2 s, using HT Demucs stems. Picking the highest-scoring beat put transitions on 7, 9, 15 or 17 downbeats, so the authors restricted candidates to segment boundaries ([Zenodo](https://zenodo.org/records/14877463)).
- **DJtransGAN** (ICASSP 2022) learns fader and EQ curves but picks cue points by rule, with a fixed 8-bar overlap ([arXiv 2110.06525](https://arxiv.org/abs/2110.06525)).
- **DJustify** (Academia Sinica, National Taiwan University, Taiwan AI Labs and Carnegie Mellon; arXiv, 24 October 2026) is the newest ([arXiv 2610.33434](https://arxiv.org/abs/2610.33434); [code](https://github.com/ddman1101/DJustify)). One local LLM (Qwen3.6-35B-A3B) chooses the next track, cue-out, cue-in, overlap length and technique, from long blends to cuts with echo, brake, backspin or filter. It renders the plan and checks the audio against named failures: a vocal cut mid-phrase, colliding vocals, an energy hole, a bad entry point, a mood mismatch. Each failure sends a specific repair back to the planner, for up to four rounds. Its test pool was 400 English and Mandarin pop tracks at 75–140 BPM. **The words Latin, reggaeton, salsa and merengue appear nowhere in the paper.**

### Listeners: the human wins, and cue choice matters most

| System (DJustify test, single transitions, 1–10 scale) | Mean rating |
|---|---|
| Human DJ | 6.7 |
| DJustify | 5.6 |
| DJustify with Bittner/Spotify cue points | 4.8 |
| Bittner/Spotify-style crossfade | 4.7 |
| Mosaikbox | 4.0 |

DJustify trailed the human significantly (p=.0003, N=103), and the **28 listeners with DJ experience put the human further ahead**. With another system's cue points it fell from 5.6 to 4.8 (p=.013), so cue choice drives most of its margin. Removing the reasoning or the checker made no significant difference to the average (5.7, 5.5, 5.6). The checker's value is rescuing rare audible errors such as a cut vocal. Only on whole story-driven sets (N=99) did ratings show "no detectable gap", which the authors stress is "not that none exists" ([arXiv PDF](https://arxiv.org/pdf/2610.33434)).

Two earlier tests agree. In Mosaikbox's, 30 participants rated stem handling as a significant improvement (3.08 to 3.46 on a 1–5 scale), and the lyric and mood context brought no significant gain. In DJtransGAN's, 136 valid participants rated the human highest, and the GAN, linear and rule systems did not differ. Experienced listeners blamed unsuitable pairings and wrong cue choices. A 2025 review concludes that "no automatic DJ transition generation system has matched the performance of human DJs" ([Williams et al., TIME 2025](https://drops.dagstuhl.de/storage/00lipics/lipics-vol355-time2025/html/LIPIcs.TIME.2025.20/LIPIcs.TIME.2025.20.html)). *Inference:* recipe effort should go first to the pair and the cue point, then to vocal handling, and last to the fade shape.

### Tempo has better evidence than key

Ishizaki et al. stretched pop songs for **96 listeners** ([ISMIR 2009](https://zenodo.org/records/1418231/files/IshizakiHT09.pdf)):

- Discomfort peaked at **±10%**.
- Slowing down was noticed sooner than speeding up.
- Splitting a change across both songs, or using a 2:1 tempo ratio, reduced discomfort.

Key is weaker. In press tests, key detection was right 69.2% of the time for Rekordbox, 73.8% for Traktor and 76.5% for Mixed In Key ([Digital DJ Tips 2020](https://www.digitaldjtips.com/2020/10/best-dj-key-detection-2020/)). No peer-reviewed validation of the Camelot wheel was found. Gebhardt, Davies and Seeber's listeners preferred overlaps tuned for measured consonance over a commercial key-based system's suggestions ([INESC TEC](https://repositorio.inesctec.pt/handle/123456789/3896); from abstracts). Automatic cue prediction is unsolved even on EDM. The best system, CUE-DETR, reaches F1 0.46 within one beat, against Mixed In Key's 0.22 ([arXiv 2407.06823](https://arxiv.org/html/2407.06823v1)).

### Learning which song follows which

DJ-MC (Liebman, Saar-Tsechansky and Stone, AAMAS 2015) is the closest academic precedent for "it learns" ([ar5iv](https://ar5iv.labs.arxiv.org/html/1401.1880)):

- It treats a set as a Markov decision process whose reward is a song reward plus a transition reward. That gives 340 song features and 3,400 transition features per listener.
- It splits each like or dislike between the two rewards.
- It replans after every song.
- Its gains came from transitions.

At streaming scale, the RecSys Challenge 2018 winners used two stages: a high-recall candidate pool, then a re-ranker ([Zamani et al.](https://arxiv.org/pdf/1810.01520)). Graph embeddings beat co-occurrence counts on radio playlists (MRR 0.815 against 0.730) but needed tens of thousands of playlists ([Romero and De Bie 2022](https://www.esann.org/sites/default/files/proceedings/2022/ES2022-28.pdf)).

Crowd data is hard to get legally:

- 1001Tracklists has no public API and blocks named bots in its robots.txt ([robots.txt](https://www.1001tracklists.com/robots.txt)).
- SoundCloud's API terms forbid scraping and using its content to train AI ([SoundCloud policies](https://developers.soundcloud.com/policies)).
- The public DJ-mix datasets found are all EDM.

The academic taxonomy of techniques runs from beat-matched crossfades and 3-band EQ to loop-outs, echo-outs and power-downs ([Williams et al. 2025](https://drops.dagstuhl.de/storage/00lipics/lipics-vol355-time2025/html/LIPIcs.TIME.2025.20/LIPIcs.TIME.2025.20.html)). It has no entry for wordplay or acapella transitions, or for the reggaeton rewind.

## Latin open format breaks the EDM defaults every study assumes

The genres on the wheel split into two families. Reggaeton, dembow, Latin trap and moombahton are loop music, and they mix like electronic music. Salsa and merengue are band music with sectional forms. Salsa runs a verse, then a montuno of call-and-response that "the tempo may rise during" ([Wikipedia, salsa structure](https://en.wikipedia.org/wiki/Salsa_%28musical_structure%29), search summary). Merengue runs paseo, merengue and jaleo, and is technically 2/4. Digital DJ Tips says the real difficulty is "spotting the downbeats, counting the bars and knowing where to mix". Its founder admits he does not mix Latin music and advises: "practise!" ([Digital DJ Tips](https://www.digitaldjtips.com/over-to-you-struggling-to-mix-latin-music)).

Published tempos disagree widely:

| Genre | BPM as stated | Source |
|---|---|---|
| Reggaeton | about 90; "Reggaeton's production spec is 90 BPM" | [Digital DJ Pool](https://digitaldjpool.com/blog/dj-bpm-guide/) |
| Dominican dembow | 120s, often up to 140; rarely below 110 | [TIDAL](https://tidal.com/magazine/article/the-rise-of-dominican-dembow/1-56634) (search summary) |
| Moombahton | about 108 | [Digital DJ Pool](https://digitaldjpool.com/blog/dj-bpm-guide/) |
| Merengue | 160–200 / 128–140 | [Dance Dojo](https://thedancedojo.com/blog/how-to-tell-the-difference-salsa-bach); [DJ TechTools forum](https://forum.djtechtools.com/t/spanish-music-and-some-things-to-note/64763) |
| Salsa | 150–250 / 120–130 | [Dance Dojo](https://thedancedojo.com/blog/how-to-tell-the-difference-salsa-bach); [DJ TechTools forum](https://forum.djtechtools.com/t/spanish-music-and-some-things-to-note/64763) |

*Inference:* the roughly 2x spread for salsa and merengue most likely comes from sources counting different pulse levels. Analyzers also misread half-time tracks: Digital DJ Pool warns of 170 being "read as 85" ([Digital DJ Pool](https://digitaldjpool.com/blog/dj-bpm-guide/)).

Several more *Inferences* follow from the arithmetic on these ranges:

- Reggaeton at 90–100 against merengue or house at 120–130 is about 1.3x, so half and double time do not apply.
- Dembow and moombahton sit in the gap between them, which makes them natural stepping stones.
- Kim et al.'s "86% under 5%" describes house sets near 127 BPM. An open-format Latin set lives in the tail that data barely covers.

Machine analysis is weakest exactly here. The Beat This! authors say their tracker "can still fail, especially for difficult and underrepresented genres" ([arXiv 2407.21658](https://arxiv.org/pdf/2407.21658)). On a 40-song salsa set, trackers approached their Western accuracy only when trained with salsa, and downbeats stayed harder than beats ([Rapini and Jordanous, LAMIR 2024](https://kar.kent.ac.uk/108524)). No reggaeton or dembow benchmark exists. The closest work formalizes the tresillo (3+3+2 on a 16-step bar) and the reggaeton rhythm ([Jajoria et al., SMC 2024](https://www.lsv.uni-saarland.de/wp-content/uploads/2025/07/SMC2024_Tresillo.pdf)).

According to user and support reports, not official documentation, Rekordbox's phrase analysis classes each track as HIGH, MID or LOW "mood". Only HIGH tracks get Up and Down labels, and users call the detection "highly error prone" ([Pioneer community](https://community.pioneerdj.com/hc/en-us/community/posts/22978558473113-Phrase-editing)). For genre labels:

- Discogs-400 has 35 Latin styles, including Reggaeton, Salsa, Merengue and Cumbia. It has **no Dembow, Moombahton or Bachata, and no Latin trap**; trap exists only as Hip Hop---Trap ([Essentia metadata](https://essentia.upf.edu/models/classification-heads/genre_discogs400/genre_discogs400-discogs-effnet-1.json)).
- The one Latin genre dataset, LMD (2008), has no reggaeton and documented faults ([Sturm](https://www.ismir2015.uma.es/LBD/LBD7.pdf)).
- Global South genres make up **14.6%** of AI-music data hours ([Mehta et al.](https://arxiv.org/abs/2412.04100)).

Practice fills some of the gap that research leaves. Record pools sell edits that move a tempo change into the file: intro edits of "8, 16, or 32 bars", and transition edits such as "a 16-bar transition from 100 BPM hip-hop into 124 BPM house" ([Digital DJ Pool, "DJ Edits Explained"](https://digitaldjpool.com/blog/dj-edits-explained/)). Their titles name the bridge, as in "Merengue 128-95 Transition" ([DJcity](https://news.djcity.com/listen-to-dj-m-freshs-djcity-podcast-mix/), search summary). Digital DJ Tips teaches seven ways to change tempo ([Digital DJ Tips](https://www.digitaldjtips.com/how-to-change-tempo-dj-sets/)):

1. play a track with a built-in tempo change;
2. ride the pitch;
3. slow down fast with key lock on, then beatmatch;
4. use double or half speed near an exact 2:1 ratio;
5. bridge with a percussion loop;
6. cut on a shared word or riff;
7. enter at a break.

Open-format practitioners add more. DJ88 advises building "a bridge" through vibe or wordplay rather than BPM, and letting a song "breathe" for about two verses and a chorus ([Mixcloud blog](https://www.mixcloud.com/blog/2025/11/14/how-to-master-open-format-dj-sets-with-dj88)). Remixes of known songs in another style are a standard way to cross genres ([Digital DJ Tips](https://www.digitaldjtips.com/2021/07/how-to-be-a-genre-fluid-dj/)).

No store or pool found treats old school and new school reggaeton as genres. Sources describe a 2015 shift to slower, softer reggaeton, with J Balvin's "Ginza" as the marker ([Fuse](https://www.fuse.tv/2016/09/j-balvin-future-hispanic-history-month), search summary). Beatport lists Dembow separately from Reggaeton ([Beatport](https://www.beatport.com/audioexamples-openformat), search summary).

Academic work on these genres is cultural history, such as the Duke volume *Reggaeton* (2009) ([Duke UP](https://www.dukeupress.edu/reggaeton)) and Wayne Marshall's history of the dembow loop ([RBMA](https://daily.redbullmusicacademy.com/2013/07/dembow-a-loop-history)). None of it studies DJ transitions. The key HCI study of DJs explicitly excluded wedding and function DJs ([Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)).

## Twenty-five parts to borrow, each tied to a feature

Each group is ranked, with the most useful item first. Several have public code. The non-commercial licences on most audio models suit a personal tool. In a public repository, model weights and per-song outputs stay out of version control.

**A. Transition recipes**

| # | Borrow | Source | Feature |
|---|---|---|---|
| 1 | Cue-in and cue-out only on downbeats that start a phrase; overlaps of 8 or 16 bars | Zehren et al.: a switch point "always occurs on the downbeat at the start of a period" ([arXiv](https://arxiv.org/abs/2007.08411)); 32-beat peaks ([Kim 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)); DJustify's anchor shortlist | "Start on bar N" step, with anchors from the Rekordbox grid, phrase markers and the DJ's hot cues |
| 2 | Named failure checks, each mapped to a repair: mid-phrase vocal cut, vocal collision, energy hole, late entry, entry still in the intro | [DJustify](https://arxiv.org/abs/2610.33434), [code](https://github.com/ddman1101/DJustify) | The "why" sentence and the "watch out" line of each recipe |
| 3 | Default blend: a bass swap over 16 downbeats, 8 before and 8 after the switch. Vocals clash above 2 s of overlap. Split vocal segments on 1 s of silence below −40 dBFS, from HT Demucs stems | [Mosaikbox](https://zenodo.org/records/14877463), code at github.com/robaerd/mosaikbox | Per-song facts such as "drums-only intro" and "vocals until bar N"; blend steps on a 3-band EQ |
| 4 | Tempo gate near ±10%, with slowing down noticed sooner; split the change across decks. Beyond that, use the seven tempo techniques | [Ishizaki 2009](https://zenodo.org/records/1418231/files/IshizakiHT09.pdf); [Digital DJ Tips](https://www.digitaldjtips.com/how-to-change-tempo-dj-sets/) | Choosing between blend, ride, cut and edit |
| 5 | Key as a labelled, low-confidence hint, never a gate | 69–77% detection accuracy ([Digital DJ Tips](https://www.digitaldjtips.com/2020/10/best-dj-key-detection-2020/)); key not significant in set order ([Kell 2013](https://archives.ismir.net/ismir2013/paper/000210.pdf)) | Key line in the focus view |

**B. Next-track learning and play mode**

| # | Borrow | Source | Feature |
|---|---|---|---|
| 1 | A separate song score and transition score; one tap credited to both; replan after every song | [DJ-MC](https://ar5iv.labs.arxiv.org/html/1401.1880) | Lane order after each "playing" double tap |
| 2 | One Beta(α, β) per directed pair, seeded by evidence source (a drawn line or mashup file strong, an audio match weak). Add 1 to α per "worked" and 1 to β per "rough". At most one Thompson-sampled exploration lane | [Russo et al. tutorial](https://arxiv.org/abs/1707.02038); the design is *inference*, untested at this scale | The "worked or rough" tap |
| 3 | Two stages: pool candidates from every source, then re-rank a short list | [RecSys Challenge 2018](https://arxiv.org/pdf/1810.01520) | Cloud view (the pool) and Lanes (the re-ranked list) |
| 4 | Mixed step sizes across lanes, not all nearest neighbours | Equal-step orderings matched real sets ([Kell 2013](https://archives.ismir.net/ismir2013/paper/000210.pdf)) | Lane variety |
| 5 | Short provenance on each lane, plus cheap override (pin, dismiss) | Spotify's Bart learns which reason to show ([BibSonomy](https://bibsonomy.org/bibtex/28398b26af8d86e48cb457e0931a8c1f7/brusilovsky)); more explanation can lower confidence ([Millecamp 2019](https://lirias.kuleuven.be/retrieve/525282)); adjustable algorithms get used ([Dietvorst 2018](https://repository.upenn.edu/marketing_papers/389)) | Lane label ("3 of 4 worked", "guess: BPM") |

**C. The map**

| # | Borrow | Source | Feature |
|---|---|---|---|
| 1 | Freeze positions, place new songs into the frozen layout, Procrustes-align any rare full relayout, pin dragged songs | [UMAP transform](https://umap-learn.readthedocs.io/en/latest/transform.html); [d3-force](https://d3js.org/d3-force/simulation) | Never moving what the DJ placed |
| 2 | A ring with no start or end; at most 7 colours; vary lightness between neighbours; keep text labels | [MusicRainbow](https://staff.aist.go.jp/m.goto/PAPER/ISMIR2006pampalk.pdf); [EU guide](https://data.europa.eu/apps/data-visualisation-guide/colour-for-categories) | Genre wheel and colours |
| 3 | Show only the playing or selected song's edges; store links as named, directional and typed | [Songrium](https://staff.aist.go.jp/m.goto/PAPER/WWW2014hamasaki.pdf); bundling trade-off ([Gansner](https://www.sci.utah.edu/images/people/Alumni/scheidegger/gansner_edge_bundling.pdf)) | Lines on the map; blend, cut and mashup edges |
| 4 | Open dense regions with a lens or a per-genre drill-down, not a relayout | MusicGalaxy ([DAGA 2010](https://www.pub.dega-akustik.de/DAGA_2010/data/articles/000443.pdf)); [Every Noise](https://everynoise.com/) | Crowded eras inside a bubble |
| 5 | A gig crate of about 30 songs with known-good fallback sections; search on every screen | [Ahmed 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf); [Vad 2015](https://www.dcs.gla.ac.uk/~rod/publications/VadBolMur15.pdf) | Pre-gig crate; lanes drawn from the crate first |

**D. Latin rules**

| # | Borrow | Source | Feature |
|---|---|---|---|
| 1 | Old and new school as eras on a time axis, not genres | [Fuse](https://www.fuse.tv/2016/09/j-balvin-future-hispanic-history-month), [Remezcla](https://remezcla.com/features/music/tu-pum-pum-colombian-reggaeton/) (search summaries) | Year axis inside the reggaeton bubble |
| 2 | Dembow (110–140) and moombahton (about 108) as bridges between reggaeton and 120–130 genres | [TIDAL](https://tidal.com/magazine/article/the-rise-of-dominican-dembow/1-56634) (search summary); [Digital DJ Pool](https://digitaldjpool.com/blog/dj-bpm-guide/) | Bridge slot on the wheel; two-step routes |
| 3 | Store which pulse a BPM counts, and let the DJ flip it | Sources disagree by about 2x on salsa and merengue | Tempo math in salsa and merengue recipes |
| 4 | Transition edits and cross-genre remixes as bridges, detected from names like "128-95 Transition" or "Intro" | [Digital DJ Pool edits](https://digitaldjpool.com/blog/dj-edits-explained/); [DJ88](https://www.mixcloud.com/blog/2025/11/14/how-to-master-open-format-dj-sets-with-dj88) | Scoring versions as bridges; a "use the 128-95 edit" step |
| 5 | Genre blocks as a loose ordering prior: merengue, bachata and cumbia as a tradition block, reggaeton at the peak | Party-planning guides (weak sources) | Default lane order while history is thin |

**E. Models, datasets and code**

| # | Borrow | Source | Feature |
|---|---|---|---|
| 1 | Discogs-EffNet embeddings (1280 dimensions) plus heads for genre, danceability, party and arousal/valence; CC BY-NC-SA | [Essentia models](https://essentia.upf.edu/models.html) | Audio cross-check of the genre mix; replaces Spotify audio features, closed to new apps on 27 Nov 2024 ([Spotify](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api)) |
| 2 | Beat This! and `allin1` for beats, downbeats and section labels | [Beat This!](https://arxiv.org/pdf/2407.21658); [all-in-one](https://github.com/mir-aidj/all-in-one) | Phrase anchors where Rekordbox's grid or labels fail |
| 3 | Salsa beat sets of 40 and 124 songs | [Rapini and Jordanous](https://kar.kent.ac.uk/108524); [TISMIR](https://reference-global.com/article/10.5334/tismir.183) | Checking the downbeat before a recipe says "bar 1" |
| 4 | CUE-DETR code, checkpoints and the 4,710-track EDM-CUE set | [ETH-DISCO/cue-detr](https://github.com/ETH-DISCO/cue-detr) | Candidate cue points, labelled as guesses |
| 5 | Tresillo template, with code | [Jajoria et al.](https://www.lsv.uni-saarland.de/wp-content/uploads/2025/07/SMC2024_Tresillo.pdf) | A continuous "how dembow is it" axis |

If Another Round ever became a product, LAION-CLAP is the only strong audio model found with a clean licence (CC0). It also adds text-to-music search, with 71% zero-shot accuracy on GTZAN ([LAION-CLAP](https://github.com/LAION-AI/CLAP)).

## The real gap is a coach that knows Latin, not a recommender

Ranked by how defensible each gap is:

1. **Steps a person performs, not rendered audio.** Every research system renders the transition itself: Mosaikbox, DJtransGAN, DJustify. The commercial near misses give scores and notes (Mixgraph), numbers (Transition Finder), or "how to transition" hints inside a DJ app that replaces Rekordbox (Harmovio). No source documents a Rekordbox companion that says, for one pair of songs, which bar to start on, which knob to move on which beat, and why. The "why" can come straight from DJustify's failure list. This is an absence of evidence from listings, not a hands-on check. Harmovio's Assist is the first product to test.
2. **Latin open-format transition knowledge.** Several things remain unstudied:
   - cross-genre tempo jumps;
   - where to mix in and out of band music;
   - wordplay and acapella transitions;
   - which techniques suit reggaeton, merengue or salsa.

   No Latin DJ-mix dataset, rated-transition set or beat benchmark exists. *Inference:* the natural mix-in point for salsa or merengue is the montuno or jaleo entry, not the intro. No source says so, and the DJ's own "worked or rough" log is how to test it.
3. **Learning only from one DJ's own history.** Mixgraph's documented learning is pooled, and Rekordbox learns only cue placement. No paper evaluates a ranker on one expert with fewer than 500 ratings. With no legal bulk tracklist source, the DJ's own Rekordbox history is the cleanest sequence data available: it is theirs and it is in their genres.
4. **A pinned genre map with drawn transitions, on a tablet.** MusicMapper has none of lines, genre colours, pins or a tablet version. Whether Djoid positions persist is unknown. No tablet DJ map app was found. "Now playing" without a tap is also unsolved for this setup. Beat Link Trigger reads Pro DJ Link data from networked Pioneer players ([GitHub](https://github.com/brunchboy/beat-link-trigger), search summary). *Inference:* a laptop with a USB controller likely exposes no such feed.
5. **Songs as separate from versions.** No product links a remix, edit or mashup file to the songs inside it. Songrium's derivative works orbiting their original is the nearest precedent.

The research also questions five of the product's premises:

1. No study shows DJs think of their library spatially ([Ahmed 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)).
2. A tablet adds a third place to look. 75% of 20 surveyed DJs already dislike switching gaze between screen and hardware. Projecting track information onto the record did not reduce four professionals' glances at the laptop ([Heller and Borchers 2014](https://hci.rwth-aachen.de/publications/heller2014b.pdf)).
3. Beginner self-ratings are noisy. Self-evaluation helps most when paired with a model performance ([Hewitt](https://repository.arizona.edu/handle/10150/289182)), so a "rough" should sit beside a reference such as a recording or the DJ's best past version of the pair.
4. Every numeric default above comes from house, trance or pop.
5. Latin party sets are described as genre blocks. *Inference:* lines across bubbles may matter less, night to night, than good order within a block.

## Conclusion

The novelty has moved from **what to play** to **how to play it**. Choosing a compatible next song is now a commodity in Rekordbox, djay, VirtualDJ and Mixgraph. Executing a transition is done either by machines for listeners (Spotify, Apple) or by research systems that render audio. The listening tests say quality lives in the pair, the cue point and vocal handling. All three can be written as steps a person follows, and nobody writes them that way for Latin music.

The most valuable asset Another Round can build is the data it collects: rated Latin open-format transitions, each tied to the steps that were followed. These sources found no such data anywhere, and every model above would need it to say anything about merengue to reggaeton. Two cheap tests would show whether the product's own premises hold. First, does the DJ find songs faster on the map than through search and crates? Second, do recipes that state a reason earn more "worked" taps than recipes without one?
