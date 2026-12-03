# 2D maps and visual browsing interfaces for music collections: prior art and design lessons

Researched 2026-12-02. Pages fetched that day unless marked "search snippet", meaning the claim came
from a search result summary and the full page was not read. "Inferences" are mine, not the sources'.
Repo cross-reference: Another Round's current layout is described in `docs/research/map-layout-2026-12-02.md`
(anchors on a wheel, stress majorization, frozen positions, new songs placed from 5 nearest neighbours).

## 1. Academic prior art, and what user studies found about maps versus lists

### Takeaway
Music maps are a 25-year-old research thread (Islands of Music 2001-2002, nepTune 2006, MusicRainbow 2006,
MusicGalaxy 2010, Songrium 2013-2015, Vad et al. 2015). The evidence that maps beat lists is thin and mixed.
In the studies found, maps made browsing more enjoyable and novel, and users learned where things sat. One
controlled study found no gain in task speed or retrieval over a list, and a 2020 survey says map interfaces
"see no adoption in current commercial systems".

### Cited Findings

**Foundational systems**
- Islands of Music (Elias Pampalk, OFAI, 2001-2002) uses a "metaphor of geographic maps, where islands represent music genres"; similar genres sit close together. A self-organizing map (SOM) places pieces on a 2D grid. Features focus on rhythm ("rhythm patterns"), and PCA reduces them from 1200 to 80 dimensions before the SOM. Islands are drawn with smoothed data histograms, and mountains and hills are labelled with words describing their genres. The main test collection was 359 popular pieces. Pitched at exploring unfamiliar collections, and at music stores — [Pampalk summary](https://www.ofai.at/~elias.pampalk/music/pampalk_summary.pdf); [OeFAI TR-2002-30](https://ofai.at/papers/oefai-tr-2002-30.pdf); [abstract page](https://www.ofai.at/~elias.pampalk/music/abstract.html) (search snippet)
- Pampalk, Dixon and Widmer (2004) used aligned SOMs to give multiple, user-adjustable views (timbre, rhythm, metadata) of one collection — [Pampalk et al. 2004](https://webspace.eecs.qmul.ac.uk/s.e.dixon/pub/2004/final_Pampalk.pdf) (search snippet); [Knees, Schedl, Goto 2020, TISMIR](https://transactions.ismir.net/articles/10.5334/tismir.60)
- nepTune (Knees, Schedl, Pohle, Widmer, 2006; IEEE MultiMedia 2007) builds a navigable 3D island landscape of audio-clustered pieces; users move through it and hear nearby pieces. The search found no controlled evaluation, only public exhibition. Variants: nepDroid (2012) and a growing hierarchical SOM (2011) — [JKU project page](https://www.cp.jku.at/projects/nepTune/) (search snippet); [Knees et al. 2020](https://transactions.ismir.net/articles/10.5334/tismir.60)
- The Knees/Schedl/Goto 2020 survey lists further map interfaces:
  - GenreSpace (Tzanetakis et al. 2001): 3D, PCA layout, pieces coloured by genre.
  - Artist Map (van Gulik and Vignoli 2005): a 2D artist projection coloured by genre, tempo or year.
  - Search Inside the Music (Lamere and Eck 2007): a 3D MDS projection showing album covers.
  - Globe of Music (Leitich and Topf 2007): songs on a sphere via GeoSOM.
  - MusicGalaxy (Stober and Nürnberger 2010).
  - Songrium (Hamasaki et al. 2015).
  - MoodPlay (Andjelkovic et al. 2019): a mood space for artists.
  - SongExplorer (Julià and Jordà 2009): a tabletop interface.
  - MusicRainbow (Pampalk and Goto 2006).
  — [Knees et al. 2020](https://transactions.ismir.net/articles/10.5334/tismir.60)

**What the surveys and studies say about evaluation**
- Knees et al. 2020: "user-centric evaluations of the interfaces are scarce and often only anecdotal". Map-based interfaces "see no adoption in current commercial systems". Users "initially expect to find genre-like structures on maps", but a mood-based layout was received well once users were familiar with it (citing Vad 2015 and Andjelkovic 2019) — [Knees et al. 2020](https://transactions.ismir.net/articles/10.5334/tismir.60)
- Vad, Boland, Williamson, Murray-Smith and Steffensen (ISMIR 2015, Glasgow with Syntonetic/Moodagent) is the most useful field study found. Each song had 34 inferred mood and genre features, and nonlinear dimensionality reduction drew a 2D map of each user's own collection. They ran an in-home trial over several weeks with 8 participants (7 male, 1 female). Findings:
  - Users made a playlist from a local neighbourhood of the map "more than three times more often than path selection" (drawing a trajectory).
  - 6 of 8 preferred the mode where probabilistic highlighting showed where a mood or genre lives on the map.
  - The most requested missing feature was text search.
  - Users learned the layout. One said "I discovered that most older jazz pieces were clustered in the uppermost corner", another that "the galaxy thus became a more and more personal space". The authors conclude users "know where the favourite songs are".
  - Complaints: "stray tracks that did not fit with neighbouring songs", and playlists felt repetitive.
  - Personalising the space mattered to half the users. "Nearby songs are subjectively similar" mattered to 5 of 8. A shared map across users mattered to only 1.
  - A month after the study, 3 of 8 still used it every few days; one had made 68 new playlists.
  — [Vad et al. 2015, PDF](https://www.dcs.gla.ac.uk/~rod/publications/VadBolMur15.pdf)
- Vad et al. cite Zhu and Lu, "Perceptual Visualization of a Music Collection": a 2D scatter plot (slow to fast, dark to bright timbre) "reduces time to select suitable tracks compared to a traditional list view". I did not read Zhu and Lu itself — [Vad et al. 2015](https://www.dcs.gla.ac.uk/~rod/publications/VadBolMur15.pdf)
- Vad et al. also note "the lack of such evaluations in the field of MIR". They single out MusicGalaxy as receiving "a significant amount of user evaluation". It let users adjust the weightings in the projection and zoom with a lens — [Vad et al. 2015](https://www.dcs.gla.ac.uk/~rod/publications/VadBolMur15.pdf)
- MusicGalaxy (Stober and Nürnberger): an adaptive zoomable interface with a "non-linear multi-focal zoom lens" that works around the distortions of the projection. "An extensive user study", with eye tracking, found it helpful and easy to use. I did not read the sample size or metrics — [Springer chapter via Unpaywall](https://unpaywall.org/10.1007%2F978-3-642-23126-1_18) (search snippet); [DAGA 2010 paper](https://www.pub.dega-akustik.de/DAGA_2010/data/articles/000443.pdf) (search snippet); [Stober 2011 thesis](https://repo.bibliothek.uni-halle.de/bitstream/1981185920/11439/1/stober2011thesis.pdf) (search snippet)
- Reitsma, Hsieh, Diekema, Robson, Zarsky (Information Visualization, 2016) is the strongest null result. This study is not about music: 65 science teachers searched a digital library on a 2D Sammon map versus a list. Teachers did use the maps, and the maps captured the library's content. But retrieval rates, task time and perceived utility "do not significantly differ". Lists are "semantically poorer but easier to comprehend and navigate", and the results "put into question the usefulness of the rapidly increasing supply of information spatializations" — [Oregon State abstract page](https://business.oregonstate.edu/faculty-and-research/research/publications-list/map-or-listbased-recommender-agents-does-map)
- Kunkel and Ziegler (Int. J. Human-Computer Studies, vol. 172, 2023) showed the same music-recommendation item space as a list, a treemap and a map. The map scored higher on hedonic user experience and on perceived novelty of recommendations. I did not read the sample size or full methods — [British Library record](https://eld.bl.uk/catalog/100177614165_0x000001); [OUCI record](https://ouci.dntb.gov.ua/works/4Ly5EYKl) (search snippet; full page returned 403)

### Inferences
- The consistent pattern: a map improves enjoyment, novelty and the user's sense of the collection (Vad, Kunkel). It does not reliably improve speed or retrieval for a known need (Reitsma), with one older speed result (Zhu and Lu) read only second-hand. For Another Round, the map suits planning and rediscovery. In play mode, under time pressure, short ranked options are the safer choice, which matches the Lanes view already decided.
- Vad's "neighbourhood three times more than path" favours a play mode built around the playing song's surroundings rather than a long drawn trajectory.
- Two separate sources (Knees, summarising Vad and Andjelkovic, and Vad's own quotes) say users expect genre-like structure and learn fixed locations. That supports genre bubbles plus the never-move rule.

### Gaps
- Tovstogan, Serra and Bogdanov (UPF) compared visualization strategies on participants' own collections for playlist creation and rediscovery. The repository returned "Access Denied", so I have no findings from it — [UPF repository](https://repositori.upf.edu/server/api/core/bitstreams/9eed935a-aa7f-4cf6-a803-103389d66369/content)
- No study found tests a map with DJs, or for choosing the next track live. All the evidence is from listeners, teachers, or recommendation tasks.
- Not read in full: the MusicGalaxy study's sample and metrics, Kunkel and Ziegler's sample, and Zhu and Lu's timing result.

## 2. Layout methods for stable, incremental, user-editable maps

### Takeaway
The "new item moves everything" problem is well studied in visualization research under the names
"mental map preservation" and "stable dynamic projections". There are three families of fix:
- freeze the old layout and place new points into it (UMAP `transform`, HUMAP, nearest-neighbour placement);
- align the new layout to the old one (Procrustes);
- trade some neighbourhood accuracy for stability, with guide points (dynamic t-SNE, Guided Stable Dynamic Projections).

Pinning dragged items is routine in force layouts (d3's `fx`/`fy`).

### Cited Findings
- Vernier, Comba and Telea, "Guided Stable Dynamic Projections" (EuroVis 2021), propose PCD-tSNE and LD-tSNE, which use guide points to keep t-SNE stable across time steps. Per the search summary, this "avoids unstable movement that does not encode data dynamics while keeping t-SNE's neighborhood preservation ability". The same source describes Rauber et al.'s dynamic t-SNE as offering "a controllable trade-off" between temporal coherence and neighbourhood preservation — [EuroVis 2021 paper](https://webspace.science.uu.nl/~telea001/uploads/PAPERS/EuroVis21/paper.pdf) (search snippet); [RUG record](https://research.rug.nl/en/publications/guided-stable-dynamic-projections/)
- t-SNE run twice on the same input gives two unrelated embeddings. Stability is defined as letting users "maintain a cohesive mental map through time" (search snippet; which of these two papers the quote comes from was not verified) — [Large-scale sensitivity analysis for text spatializations](https://arxiv.org/pdf/2407.17876); [EuroVis 2021](https://webspace.science.uu.nl/~telea001/uploads/PAPERS/EuroVis21/paper.pdf)
- An incremental dimensionality-reduction method for streaming data uses a Procrustes transformation to preserve the user's mental map. It notes earlier approaches still struggle with new points because of the calculation cost — [arXiv 1905.04000](https://arxiv.org/pdf/1905.04000) (search snippet)
- HUMAP (hierarchical UMAP) places finer levels guided by the coordinates of already-projected points, rather than re-running the whole projection — [arXiv 2106.07718](https://arxiv.org/pdf/2106.07718) (search snippet)
- UMAP's `transform()` maps unseen data "into the learned space". Calling it on the training data "will simply return the `embedding_` attribute", so existing points do not move. Caveats: it is slower than other transformers, and it assumes new data shares the training distribution. The docs point to Parametric UMAP for when that fails — [umap-learn docs, transform](https://umap-learn.readthedocs.io/en/latest/transform.html)
- d3-force pins a node by setting `fx`/`fy`. "At the end of each tick... a node with a defined node.fx has node.x reset to this value and node.vx set to zero." The simulation is "reheated" with `alphaTarget` and `restart` "during interaction, such as when dragging a node" — [d3-force simulation docs](https://d3js.org/d3-force/simulation)
- Zooming without moving points: MusicGalaxy uses an adaptive multi-focus fisheye lens. It combines a user-controlled primary focus with a data-driven secondary focus, and handles projection distortion by magnifying rather than relocating — [DAGA 2010](https://www.pub.dega-akustik.de/DAGA_2010/data/articles/000443.pdf) (search snippet); [Springer chapter](https://unpaywall.org/10.1007%2F978-3-642-23126-1_18) (search snippet)
- Drill-down as semantic zoom: Every Noise at Once lets the user "Click the » on a genre to see a map of its artists", a second map per genre rather than one giant map — [everynoise.com](https://everynoise.com/) (fetched 2026-12-02)
- Vad et al. raise the incremental problem directly: "how can we adapt individual user maps as the user's musical horizons are expanded". They suggest users' preference for comparing visualisations "hints that an alignment of visualisations is a valid solution" — [Vad et al. 2015](https://www.dcs.gla.ac.uk/~rod/publications/VadBolMur15.pdf)
- Aligned SOMs (Pampalk 2004) keep several views of one collection aligned, so a song's location stays comparable across views — [Knees et al. 2020](https://transactions.ismir.net/articles/10.5334/tismir.60)

### Inferences
- Another Round's current method (freeze `positions.json`, place a new song at the mean of its nearest neighbours, then settle it alone, with dragged songs as fixed points) belongs to the same family as UMAP `transform` and HUMAP. It is a known-good pattern, not an invention, and the literature's trade-off applies: a frozen map slowly drifts from the true similarity as the library grows. A periodic, hand-run, Procrustes-aligned re-layout that never touches pinned songs (the repo's `--full`) matches what the literature offers.
- An SOM would give stability for free, since a new song drops into its best-matching cell on a fixed grid. That is standard SOM behaviour, not something read in these sources. But the grid fights the genre-wheel layout.
- A lens or drill-down (MusicGalaxy, Every Noise) lets dense areas, such as 2019-2022 reggaeton, open up without moving anything.

### Gaps
- I found no music-specific paper on user-pinned positions in a similarity map. The pinning evidence is from general graph tooling (d3), not user studies.
- I did not read the dynamic t-SNE (Rauber et al. 2016) or "mental map" (Misue et al.) papers themselves.

## 3. Commercial and public precedents

### Takeaway
- Map browsing has succeeded commercially for short sounds: drum one-shots in XLN XO and Algonaut Atlas.
- For genres, Every Noise at Once (now frozen) and Musicmap are public precedents.
- For DJ libraries, there is one new macOS beta, MusicMapper.
- Mainstream DJ software (Rekordbox, djay) and DAWs (Ableton Live 12) show "related" or "similar" results as lists, not maps.

I found no iPad DJ map app.

### Cited Findings

**Every Noise at Once (Glenn McDonald, Spotify)**
- The site is live as of 2026-12-02 (HTTP 200), and now describes itself in the past tense. It says it "was a long-running attempt at an algorithmically-generated, readability-adjusted scatter-plot of the musical genre-space, based on data tracked and analyzed for 6,291 genre-shaped distinctions at Spotify through 2023-11-19". On its axes: "The calibration is fuzzy, but in general down is more organic, up is more mechanical and electric; left is denser and more atmospheric, right is spikier and bouncier". Each genre label carries its own text colour in the page source — [everynoise.com](https://everynoise.com/) (fetched by curl 2026-12-02; WebFetch got 403)
- McDonald was among about 1,500 Spotify staff laid off on December 4, 2023. He lost the data access needed to update the site and to fix errors caused by Spotify-side changes. A Spotify spokesperson said "the current status of Every Noise was likely to remain for the foreseeable future". His book *You Have Not Yet Heard Your Favourite Song* followed in 2024 (Canbury Press) — [Wikipedia, Glenn McDonald](https://en.wikipedia.org/wiki/Glenn_McDonald_(data_engineer)); [Wikipedia, Every Noise at Once](https://en.wikipedia.org/wiki/Every_Noise_at_Once); [TechCrunch 2024-02-12](https://techcrunch.com/2024/02/12/every-noise-shut-down-spotify-layoffs)
- His genre data fed Spotify features, including Daily Mix and "Fans also like" — [Wikipedia, Every Noise at Once](https://en.wikipedia.org/wiki/Every_Noise_at_Once)
- A Spotify community thread from March 2025 says the site gets no data feeds beyond the basic API and that New Releases may not happen. A reply mentions a third-party iOS app, "EverySound", inspired by it (not verified) — [Spotify Community, "Continue Everynoise"](https://community.spotify.com/t5/Live-Ideas/Continue-Everynoise/idi-p/5732433/page/15) (search snippet)

**Musicmap**
- Musicmap.info, by Belgian architect Kwinten Crauwels with web developer Dries Crauwels, is a genealogy of 200+ popular-music genres from 1870 to 2016. Each genre has an origin note, similar genres and a playlist. It went live on June 1, 2016, after work begun in 2008 — [Open Culture](https://www.openculture.com/2018/03/behold-the-musicmap-the-ultimate-interactive-genealogy-of-music-created-between-1870-and-2016.html) (search snippet); [Big Think](https://bigthink.com/strange-maps/all-pop-music-since-1880-in-one-clickable-map/) (search snippet)
- Critic: Inverse called it a site that "distills music into stereotypes and generalities" — [Inverse](https://inverse.com/article/16528-musicmap-is-the-soulless-virtual-guide-to-music-genres-you-never-wanted) (search snippet)

**Music-Map (Gnod)**
- "Type the name of an artist to find it on the map", "part of Gnod, the Global Network of Discovery". Users can vote for missing artists. The site's info page does not explain what distance means or where the data comes from — [music-map.com](https://www.music-map.com/); [music-map.com/info](https://www.music-map.com/info)

**XLN Audio XO (drum one-shots)**
- "Visually organizes your one-shot libraries by sonic similarity" and "sorts them all - regardless of where and how they are stored". It ships 8,700+ samples. Price on 2026-12-02: $74.50 on sale, from $149; still sold — [XLN XO product page](https://www.xlnaudio.com/products/xo)
- The map is "a constellation of your sample library", with each colour denoting a kind of drum sound (red kicks, blue snares) — [Splice blog](https://splice.com/blog/?p=19305) (search snippet)
- Users call the 2D map "a stroke of genius" ([Sweetwater reviews](https://www.sweetwater.com/store/detail/XO--xln-audio-xo-plug-in/reviews), search snippet) and praise the "constellation map" UI ([Plugin Boutique](https://www.pluginboutique.com/products/5250-XO), search snippet). A KVR user asked to see the map of just one folder when many are loaded ([KVR forum](https://www.kvraudio.com/forum/viewtopic.php?p=8069476), search snippet).

**Algonaut Atlas 2 (drum one-shots)**
- Dubspot rates it 8.1 and calls the map "genuinely best-in-class for timbre-based drum discovery" ($99) — [Dubspot](https://blog.dubspot.com/de/plugins/atlas-2) (search snippet)
- Pluginerds describes "colorful, interactive maps where sonically similar samples cluster together" — [Pluginerds](https://pluginerds.com/?p=15281) (search snippet)
- Atlas's embedding method is not stated in what I found.

**Sononym and Ableton Live 12 (similarity shown as lists)**
- Sononym's core feature is a similarity search that takes a sound as input, ranked on five metrics: Overall, Spectrum, Timbre, Pitch, Amplitude — [KVR news](https://www.kvraudio.com/news/sononym-launches-machine-learning-powered-sample-browser-42264) (search snippet)
- A forum user "like[s] the map concept but it's not too good with large libraries". Whether this refers to Sononym or Atlas is unclear from the snippet — [KVR Sononym thread](https://www.kvraudio.com/forum/viewtopic.php?p=7242416) (search snippet)
- Ableton Live 12's Sound Similarity Search uses a neural network on spectral, temporal, timbre and pitch traits. It analyses only the first 2 seconds of a sample and skips files over 60 seconds. Results appear as a list via "Show Similar Files", which also powers Similar Sample Swapping, and search can slow down as the library grows — [Ableton FAQ](https://help.ableton.com/hc/en-us/articles/11386675465628) (search snippet)

**DJ-specific**
- MusicMapper (musicmapper.app) is "Music Discovery Software for DJs". "All your songs are analyzed by an AI model running right on your laptop", which "listens to each song and places it on a map, next to the most similar songs". "Nearby dots tend to share a similar vibe, energy, or sound." It exports playlists to rekordbox, Serato, TRAKTOR and others, and "can also sync with Rekordbox". It runs only on Apple Silicon Macs with macOS 15+, Windows is "in development", and it is free during beta. No mention of edges, transitions, genre colouring, pinning or an iPad version. The maker is not named, though the support email is at vibseek.com — [MusicMapper](https://www.musicmapper.app/)
- DJ Analyzer (iPadOS app) imports Rekordbox, Traktor or Apple Music data and shows similar tracks as a list, using tracks other DJs have already analysed — [App Store](https://apps.apple.com/us/app/dj-analyzer/id6763842357) (search snippet)
- Rekordbox Related Tracks filters the library by user-set rules (matching BPM, key, genre, artist, or combinations), edited from a gear icon. A separate Match feature lets the DJ manually link two tracks so one is suggested while the other plays — [Crossfader review](https://wearecrossfader.co.uk/blog/pioneer-dj-rekordbox-software-review-guide/) (search snippet); [Pioneer DJ forum](https://forums.pioneerdj.com/hc/es/community/posts/203064979/comments/203384269) (search snippet); [rekordbox.com](https://rekordbox.com/en/about-rekordbox/) (search snippet)
- Reported problems with Related Tracks: key matching returned nothing for C#m while F#m and G#m worked, and the panel stayed empty until key fields were re-entered in a recognised format — [Pioneer DJ community](https://community.pioneerdj.com/hc/en-us/community/posts/22979976348185/comments/22984322629145) (search snippet)
- djay users ask Algoriddim for a "full-blown match feature (like Related Tracks in Rekordbox)" and a "'Match' button to save tracks that work well together" — [Algoriddim community](https://community.algoriddim.com/t/full-blown-match-feature-like-related-tracks-in-rekordbox/23883/33) (search snippet); [Algoriddim community](https://community.algoriddim.com/t/match-button-to-save-tracks-that-work-well-together/42162) (search snippet)

### Inferences
- The commercial successes (XO, Atlas) are for short sounds where hearing is instant. Colour encodes a hard category (drum type) and position encodes timbre. That is the same split as Another Round's genre colour plus within-bubble placement.
- MusicMapper is the nearest competitor and covers "AI map of my DJ library" already. It differs from Another Round in platform (Mac, not tablet beside the laptop) and in having no stated pinning, drawn transitions, genre wheel or play mode. This is read from its landing page only; I have not used it.
- DJs asking djay for Rekordbox-style Match links suggests that hand-made "this goes into that" links are something DJs want, independent of any map.

### Gaps
- No "Cosmos" or other DJ-library visualizer was found. No iPad or tablet DJ map app was found, so whether one exists is unconfirmed.
- Native Instruments browsers (Komplete Kontrol, Traktor) were not researched.
- Whether Sononym has a map or projection view: unconfirmed.
- Spotify has no official genre map found other than Every Noise.
- Music-Map's distance meaning: not stated on its pages.
- Little real-usage complaint data beyond the snippets above. I found no Reddit threads on map browsers specifically.

## 4. Colour for genre: colour-wheel precedents and colour-blind safety

### Takeaway
Colouring songs by genre is common in research prototypes (GenreSpace, Artist Map) and products (XO by
drum type). MusicRainbow (Pampalk and Goto, 2006) arranged artists around a circular rainbow with no start or
end, a direct precedent for a genre wheel. Practice guidance caps categorical colours at about 7. There are
few colour-blind-safe categorical palettes, and a wheel puts similar hues next to each other by design.

### Cited Findings
- MusicRainbow (Pampalk and Goto, ISMIR 2006, AIST) arranges "artists... on a circular rainbow (with no beginning or end)". Nearby artists are more similar by audio-based similarity. "Inside the circular rainbow are high-level genre terms", with more specific terms outside, all mined from web pages. The demo used 558 artists. The paper describes colour bars per artist ("for Outkast the yellowgreen color has the largest bar"). I could not open the PDF (timeouts), so these details are from search snippets — [MusicRainbow paper](https://staff.aist.go.jp/m.goto/PAPER/ISMIR2006pampalk.pdf); [poster](https://staff.aist.go.jp/m.goto/MusicRainbow/pam_ismir06_musicRainbow_poster.pdf)
- GenreSpace (2001) coloured pieces by genre. Artist Map (2005) offered colour by genre, tempo or year — [Knees et al. 2020](https://transactions.ismir.net/articles/10.5334/tismir.60)
- XO colours samples by drum type (red kicks, blue snares) — [Splice blog](https://splice.com/blog/?p=19305) (search snippet)
- Every Noise gives each genre its own text colour, but its page does not say how colour is derived — [everynoise.com](https://everynoise.com/)
- The EU data visualisation guide says of categorical colour: "Seven is a good maximum". ColorBrewer's colour-blind-safe qualitative option is a single four-colour palette, and "colour blind safe categorical colour palettes are rare and hard to design". It recommends spacing or patterns as fallbacks — [data.europa.eu guide, colour for categories](https://data.europa.eu/apps/data-visualisation-guide/colour-for-categories); [accessible palettes](https://data.europa.eu/apps/data-visualisation-guide/accessible-colour-palettes) (search snippet)
- The Okabe-Ito palette is "designed to be very robust under color vision deficiencies" (nine colours including black, per R's documentation) — [R Journal, "Coloring in R's Blind Spot"](https://journal.r-project.org/articles/RJ-2023-071/) (search snippet)
- A 2024 EuroVis study says categorical colour guidelines are "heuristic, often grounded in intuition rather than empirical studies", and that lightness, not just hue spread, affects how well a palette works — [arXiv 2404.03787](https://arxiv.org/html/2404.03787v2) (search snippet)

### Inferences
- Five genres (the v2 layout) fits comfortably under the 7-colour guidance. Wheel order then puts neighbouring genres in neighbouring hues, the pairs most likely to be confused, especially warm reds and oranges under red-green colour blindness. Varying lightness between neighbours, not just hue, and keeping genre identity in a second channel (bubble position and a text label, which the map already has) would hedge this. This is design reasoning, not a tested result.
- Blending line colour from one genre to the other inherits the same problem: a gradient between two similar hues reads as one colour.

### Gaps
- I did not fetch the "rainbow colour map considered harmful" literature (Borland and Taylor) or any study of hue-ordered categorical wheels specifically. I found no research on mapping genres to a colour spectrum beyond the precedents above.
- I could not verify how MusicRainbow assigned hue to artists.

## 5. Map plus graph: overlaying "this goes into that" edges without a hairball

### Takeaway
The standard tools are edge bundling, at the cost of ambiguity about which nodes connect, and showing only a
focus node's edges on demand. The closest music precedent is Songrium: a similarity "Star Map", plus derivative
works orbiting their original, plus user-drawn named directional "Arrow Tags". The DJ products found
(Rekordbox Related Tracks and Match) keep relations in lists and draw no edges.

### Cited Findings
- Edge bundling is "an effective technique for alleviating clutter and revealing high-level edge patterns". It trades "clutter for overdraw" and can "introduce its own edge-ambiguity problem" — [Gansner et al., edge bundling](https://www.sci.utah.edu/images/people/Alumni/scheidegger/gansner_edge_bundling.pdf); [MLSEB](https://cse.unl.edu/~yu/research/nsf17_graph/paper/2017.MLSEB%20Edge%20Bundling%20Using%20Moving%20Least%20Squares%20Approximation.pdf) (search snippets; the summary did not attribute each quote to one of these two papers)
- Detail on demand: users "select some local areas to focus on by simply enclosing the corresponding subgraphs" — [FODAVA-12-09](https://fodava.gatech.edu/sites/default/files/FODAVA-12-09.pdf) (search snippet)
- Songrium (Goto's group, AIST) places songs on a Star Map "automatically... according to audio feature similarity". Derivative works "are visualized as planets orbiting a star (original song)", with "planet color correspond[ing] to type of derivative work". "Arrow Tag is a named directional link from one song to another song." The service analysed over 600,000 Niconico clips (2013-2015 figures) — [Songrium docs, Music Star Map](https://docs.songrium.jp/en/?p=70) (search snippet); [Songrium3D](https://docs.songrium.jp/en/map3d/) (search snippet); [WWW 2014 paper](https://staff.aist.go.jp/m.goto/PAPER/WWW2014hamasaki.pdf) (search snippet)
- Vad et al.: path playlists (a trajectory across the map) were used less than neighbourhood ones. But satisfaction with paths rose when background highlighting was on: 5 of 8 agreed paths were effective with highlighting, against 4 of 8 without — [Vad et al. 2015](https://www.dcs.gla.ac.uk/~rod/publications/VadBolMur15.pdf)
- Rekordbox Match and Related Tracks hold relations as list rules or manual links, with no drawn graph — [Crossfader](https://wearecrossfader.co.uk/blog/pioneer-dj-rekordbox-software-review-guide/) (search snippet)
- Every Noise and Music-Map show proximity only. No lines between items were found on either page — [everynoise.com](https://everynoise.com/); [music-map.com](https://www.music-map.com/)

### Inferences
- Showing only the selected or playing song's edges, as an ego network, avoids the hairball without bundling, and keeps exact endpoints, which bundling blurs. That fits Another Round's branch view and a tap-to-reveal on the home map. Bundling suits an overview of all transitions, a lower priority.
- Songrium's Arrow Tag is the closest prior art to a user-made "goes into" link that is named and directional. It also suggests a typed edge (mashup, blend, cut), coloured by type the way Songrium colours derivative types.

### Gaps
- I found no study measuring edge overlays on a music similarity map, and no DJ tool that draws transition edges on a map.
- The academic work on DJ transition graphs (mix-mining, set sequencing) is outside this note's scope.

## What this means for Another Round

**Borrow**
1. **Neighbourhood first, short options in play mode.** Users picked map neighbourhoods 3 times more than paths (Vad 2015), and lists hold up for known-need tasks (Reitsma 2016). Lanes with a few ranked options suit the live moment; the map suits planning and rediscovery.
2. **Never move what he has learned.** Users memorise locations ("older jazz... in the uppermost corner", Vad 2015). The frozen-layout, nearest-neighbour placement already built is the same pattern as UMAP `transform` and HUMAP. A rare, hand-run full re-layout should be Procrustes-aligned to the old map and leave pinned songs alone.
3. **Zoom by lens or drill-down, not by re-layout.** MusicGalaxy's fisheye and Every Noise's genre-to-artists map open dense areas (the 2019-2022 reggaeton stretch) without moving anything.
4. **Search everywhere.** It was the most requested missing feature in the one in-home study (Vad 2015). Already decided.
5. **Hand-made, typed links.** Rekordbox Match, djay users asking for one, and Songrium's named directional Arrow Tags all point the same way: store "goes into" links he makes, with a type.
6. **Colour as a category, with a backup channel.** XO and Artist Map show the pattern. Keep 5 to 7 genres, vary lightness between wheel neighbours, and keep text labels.

**Already solved elsewhere (do not rebuild for its own sake)**
- Audio-similarity maps of a DJ library: MusicMapper (macOS beta, free).
- Rule-based "related tracks" by BPM, key, genre and artist: Rekordbox.
- Genre-space overviews: Every Noise (frozen 2023-11-19), Musicmap.

**Looks open, from what was found**
- A tablet companion that combines a user-pinned, stable map, a genre colour wheel, drawn transition edges, and a live play mode that grows from the playing song. No product or paper found does all four.
- Any user study of maps for live DJ track selection.
- A tested colour-blind-safe palette for a hue-ordered genre wheel.
