# Mixgraph product and UX teardown, as of 3 December 2026

Method: read on 3 Dec 2026 from mixgraph.io pages that robots.txt allows (server-rendered text), the
App Store and Google Play listings, the ten App Store screenshots (viewed as images), two Wayback
Machine captures, the public script bundles of allowed marketing pages (for UI strings), and web
searches. No account was created and no credentials were entered. App routes that robots.txt closes
to automated agents (`/live`, `/flows`, `/discover`, `/library`, `/stats`, `/search`, `/onboarding`
and others) were not opened. "Search summary" marks a claim seen only in a search tool's summary.
Quotes from Mixgraph are kept to a few words; everything else is paraphrase. This builds on
`Music maps and DJ transitions/commercial_dj_tools_landscape.md` and `verification.md` and does not
repeat their company and catalogue facts except where they changed.

## 1. Every feature, screen and flow

### Takeaway
Mixgraph is one scoring engine ("chemistry", 0 to 100 per ordered pair of tracks) shown on about a
dozen surfaces: track pages, Score My Transition, Flow Builder (set planner), AI Set Builder, Ask AI,
Live Mode, Discovery Weekly, library import through Rekordbox XML and the Bridge desktop app, track
requests, a stats screen ("Your sound"), artist pages and a 63-tool free toolbox. Every surface
repeats the same row pattern: a score ring, artwork, title, BPM, Camelot key, genre, a play button
for a 30-second preview, and a one-line reason such as "Tempo lock · same key".

### Cited Findings

#### The engine and what every score shows
- The site describes "one engine, three surfaces": Flow Builder mid-week, Live Mode on show day, Discovery Weekly on Sunday, all on one scoring path. — [How it works](https://www.mixgraph.io/how-it-works)
- Scoring steps: the current track is the anchor; its features are read from the most energetic section of the track, not averaged; the DJ sets an intent (Maintain, Ramp Up, Cool Down, Surprise) that biases, not forces, results; a fast shortlist is built from BPM range, key, an energy window and genre pairings graded same, close, workable or risky; each candidate gets a weighted chemistry score. — [How it works](https://www.mixgraph.io/how-it-works)
- The six dimensions: harmonic (Camelot logic, with "tasteful key moves" allowed), rhythmic (BPM closeness and how realistic the adjustment is for the intent), energy (does the change match the intent), groove, mood (brighter vs darker), vocal (flags overlapping vocals or speech). Texture (brightness, bass weight, drive, warmth) is applied as a modifier. Intents weight these differently: Maintain is stricter, Surprise allows contrast. — [How it works](https://www.mixgraph.io/how-it-works)
- The dimension list varies by page: the Live Mode page lists "danceability" where other pages say groove, and its how-it-works step says ranking is by harmony, rhythm and energy. — [Live Mode](https://www.mixgraph.io/live-mode); contrast [How it works](https://www.mixgraph.io/how-it-works)
- Key and tempo come from the release; energy, groove, mood and vocals are Mixgraph's read of the audio; the score belongs to the pair, not to either track. — [Home](https://www.mixgraph.io/)
- Half-time and double-time relations (for example 87 next to 174) are not penalised; scoring is described as genre-aware, so a "tight tempo" differs between tech house and hip-hop. — [AI builder](https://www.mixgraph.io/build); [Score My Transition](https://www.mixgraph.io/tools/score-my-transition)
- Risk labels on suggestions: Safe (blend-friendly), Moderate (needs technique or timing), Adventurous (higher risk, higher reward). — [How it works](https://www.mixgraph.io/how-it-works)
- Harmonic tiers: the wheel page classifies moves as Safe, Energy shift, Advanced, Tritone and Distant, but a suggestion row is coarser, showing one of three phrases: perfect Camelot match; adjacent or relative key, smooth blend; or creative key move, mix quickly or use effects. — [Home](https://www.mixgraph.io/)
- Scores are said to be tuned against DJ-rated transitions. The counters disagree on the same day: 11,992 on the home page, 14,089 on pricing, "14,000 community-rated" on a track page. — [Home](https://www.mixgraph.io/); [Pricing](https://www.mixgraph.io/pricing); [Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix)
- The site says catalogue random pairs score a median of 63, and 72.6% of random pairs land under 70. — [Harmonic path finder](https://www.mixgraph.io/tools/harmonic-path-finder)

#### Mixing notes: what they say (paraphrased examples)
- Note types promised: whether to long-blend or mix quickly; when to use a breakdown or FX to bridge a gap; whether to expect a big energy or genre shift. They are framed as support for learning, "especially for beginners", without telling the DJ how to DJ. — [How it works](https://www.mixgraph.io/how-it-works)
- Short reason lines seen on rows: "Tempo lock · same key (6B)"; "Key jump — mix through a breakdown"; "+2 BPM · same key"; "Tempo lock · energy-boost key (8A → 6A)"; "relative key (1B → 1A)"; "Adjacent key · same BPM — seamless blend"; "Same key · -3 BPM — seamless blend". — [Home](https://www.mixgraph.io/); [Flow Builder](https://www.mixgraph.io/flow-builder); [App Store screenshots](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- A full pair summary, paraphrased: adjacent key, energy eases by 8%, brightness matches, takes the room darker, so a seamless blend works. It sits above a six-row breakdown (Key 10A → 11A, Tempo same, Energy 0.54 → 0.46, Groove 0.90 → 0.93, Mood 0.52 → 0.39, Vocals both instrumental). — [Home](https://www.mixgraph.io/)
- Key-pair guides give a technique paragraph, common mistakes and best moments. For 1B → 4B, paraphrased: treat it as a bridge, not a blend; use a 16 to 32 bar window with a breakdown or filter sweep; cut the incoming low end; enter on a phrase boundary; do not run both full mixes together for more than 4 to 8 bars; do not use a long crossfade; best as a mid-set reset or after a breakdown. 264 such guides exist. — [Key pair 1B to 4B](https://www.mixgraph.io/key-pairs/1b-to-4b); [Home](https://www.mixgraph.io/)
- Track-page script templates (from the page's script bundle) include advice fragments such as: with heavy bass, long blends work if the incoming bass is cut until the switch; the outro gives a full phrase to work with; use a bridge or echo-out. A pair-guide data shape lists verdict, feel paragraph, technique paragraph, common mistakes, best moments, source. — [Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix) (script bundle)
- Genre tips in a shared script bundle, paraphrased: hip-hop suits quick cuts and backspins more than long blends, and two MCs talking over each other loses the crowd; pop needs extended or club edits because radio edits end abruptly, and competing vocals should be EQ'd out early; UK garage needs its 2-step shuffle matched. — [Mixing guides](https://www.mixgraph.io/mixing-guide) (script bundle shared by guide pages)

#### Track page (web and app)
- Header: genre and year, title, artists, BPM, Camelot key and musical key, an energy role word (Sustainer, builder and similar). Actions: build a set around this track, play 30s preview, try in Live Mode, score with another track, ask AI where it fits, favourite (heart), report an issue. Preview credit to iTunes and an Apple Music badge. — [App Store screenshot "first track"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406); [Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix)
- Matches section: "653 tracks mix out of this one"; intent chips (Build, Steady, Ease, Mix up) that also set the BPM window shown (for example 129 to 135 BPM); a "Narrow the matches" filter sheet; a toggle between Best match and By score; a "Show different" button. The caption says the score is mix compatibility while the order also uses artist, era and genre context. — [App Store screenshot "matches"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- "How DJs actually play it": real transitions out of the track from live sets, built flows and DJ ratings, each shown as "Played into", with a note that real usage sometimes disagrees with the theory. — [Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix)
- "Charted together by DJs": tracks that share Beatport charts with this one, each with the pair's chemistry. — [Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix)
- "About this track": a generated paragraph (bass-heavy, groove-locked, 54% energy, a mid-set sustainer), a percentile against the genre (brighter than 93% of House), release date, length, mood %, loudness, links to Spotify and Beatport; "The feel" bars (Groove, Bass weight, Drive, Warmth) with word labels; a curve "Where it lives in a set" across Warm-up, Build, Peak, Cool. — [Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix); [App Store screenshot "the feel"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Report-an-issue choices (from the page's script bundle): BPM wrong, key wrong, genre wrong, artist or title wrong, energy feels wrong, other; plus a source list (Rekordbox, Serato, Traktor, Beatport, "Ear / counted", other). — [Track page](https://www.mixgraph.io/tracks/cloonee-free-your-mind-extended-mix) (script bundle)
- Free accounts see 15 matches per track page; Lite and Pro see every compatible track. — [Pricing](https://www.mixgraph.io/pricing)

#### Score My Transition
- Pick an outgoing and an incoming track (with a Swap control), get the six-dimension breakdown and the technique that fits; free, no login. Example pairs carry a label (Strong pair, Compatible) and a harmonic name (Perfect Harmony, Distant, Simple Mix Lower). — [Score My Transition](https://www.mixgraph.io/tools/score-my-transition)
- Each scored pair has a shareable URL and a downloadable PNG overlay meant for DJ mixing videos; the store listing calls it a "shareable score strip". — [Score My Transition](https://www.mixgraph.io/tools/score-my-transition); [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Unmatched library tracks can also be checked here on BPM and key. — [Why your Rekordbox library didn't fully match](https://www.mixgraph.io/learn/why-your-rekordbox-library-didnt-fully-match)

#### Flow Builder (the set planner)
- App screen: flow title with delete, undo and redo; a summary line (3 tracks · 16m · 125 to 128 BPM · House); an "AI Build" button; numbered slot cards (artwork, title, artist, BPM, key, genre, play button, overflow menu, drag handle, "+ Add option PRO"); between cards a score ring plus reason line (a warning icon on "Key jump — mix through a breakdown"); an empty last slot, "Add track", offering matches from the last track. — [App Store screenshot "set builder"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Dragging reorders and every adjacent pair rescores live; a click on a score opens the full breakdown; the first slot is labelled Opener. — [Flow Builder](https://www.mixgraph.io/flow-builder)
- Set summary panel: set chemistry (for example 77 or 81) with a verdict ("Locked in — this set flows"), the weakest link (02 → 03), an energy chart ("Shape of the night"), track count, average BPM, and strong transitions out of total (2/5). — [Flow Builder](https://www.mixgraph.io/flow-builder); [Home](https://www.mixgraph.io/)
- Suggestions for an open slot consider the surrounding context and flow direction, not only the previous track. — [Flow Builder](https://www.mixgraph.io/flow-builder)
- Slot options (Pro): up to two backups per slot, each scored against both neighbours (shown as ←62 and 66→); tap an option to make it primary, so the set becomes "decision points, not a fixed list". — [Flow Builder](https://www.mixgraph.io/flow-builder); [App Store 1.0.4 notes](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Also: lock tracks you love, swap a slot for scored alternates, push the flow into Live Mode, and "Hear the transitions", which plays each 30-second preview in order with a short crossfade (not beatmatched, not a mix). — [AI builder](https://www.mixgraph.io/build)
- Free: 5 suggestions per slot, 10 saved flows, 50 favourites. Flow Builder is described as responsive on phones, tablets and desktop. — [Flow Builder](https://www.mixgraph.io/flow-builder); [Pricing](https://www.mixgraph.io/pricing)

#### AI Set Builder and Ask AI
- Public page, no account: describe a set (a moment, scene, DJ style, or genre and BPM) with Length, Shape and Genre fields and "Add a constraint"; presets such as a tech house warm-up at 124 BPM. Signed out it builds up to 12 tracks (about 60 minutes); a free account goes to 24 (about 2 hours); roughly one record per five minutes. — [AI builder](https://www.mixgraph.io/build)
- Three passes: the brief becomes a subgenre, tempo band, era and shape; the engine scores every candidate against the previous record and discards clashes; the AI then picks among survivors for arc, artist spread and scene. Before building it shows what it understood, including the exact catalogue version of any record named. Constraints include an opener or closer, "no repeated artists", BPM caps. — [AI builder](https://www.mixgraph.io/build)
- A human check appears only after 5 builds a day from one connection; a free account skips it. Free accounts get 3 AI builds a month in Flow Builder; Pro is unlimited. Built sets average about 90 chemistry, per the site. — [AI builder](https://www.mixgraph.io/build); [Pricing](https://www.mixgraph.io/pricing)
- App screen: scope chips General, My Library (3,920), My Favourites (29); Length (45 min · 9 tracks), Shape (Waves), Journey (Tech House); a note that it starts a new flow; "Build 9 tracks". — [App Store screenshot "AI build"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Ask AI ("Ask about this set") sees the open flow and offers prompts: how is this set doing; why is 02 → 03 the soft spot (84 chemistry); swap track 03 for something darker; what should come next. Nothing is added without a tap. Free with a daily cap (3 a day per pricing); the store says it speaks Spanish, German, Portuguese and 20+ other languages. — [App Store screenshot "ask AI"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406); [Home](https://www.mixgraph.io/); [Pricing](https://www.mixgraph.io/pricing)

#### Live Mode
- Flow: pick the current track (search, browse by genre, or identify it), set an energy goal, get ranked suggestions, pick one; it becomes "now playing" and new suggestions appear. — [Live Mode](https://www.mixgraph.io/live-mode)
- App screen: header with a live icon, help button and "End"; a Now playing card (artwork, title, artist, BPM · key · genre, energy bar, elapsed timer); a row "Holding energy · 50% crowd" with a slider; tabs Suggestions and Favourites (29); "Tune the suggestions", a microphone button and a search button; suggestion rows with score ring, artwork, title, artist, BPM · key · genre, preview play button and a green reason line; a floating AI button. — [App Store screenshot "live mode"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- In that screenshot the rows run 84, 80, 78, 81, so the list is not strictly score-ordered. — [App Store screenshot "live mode"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Energy direction: four buttons, Build, Steady, Ease and Mix up (store copy: build, maintain, cool down, surprise). A separate "Crowd energy slider" re-ranks suggestions around the room in front of the DJ. — [Live Mode](https://www.mixgraph.io/live-mode); [Reading the room mid-set](https://www.mixgraph.io/learn/reading-the-room-mid-set)
- The site claims under 200 ms per recommendation and a glanceable interface. — [Live Mode](https://www.mixgraph.io/live-mode)
- Match preferences: key, genre, era (and popularity per pricing) filters; a "My Library" toggle (Pro) limits suggestions to owned tracks. — [Live Mode](https://www.mixgraph.io/live-mode); [Pricing](https://www.mixgraph.io/pricing)
- Session: a live bar chart of the energy of every track played; full session history; "practising" with no gig and no plan; with five or more tracks played the session can be saved as a flow and reopened in the builder. — [Live Mode](https://www.mixgraph.io/live-mode); [Home](https://www.mixgraph.io/)
- Ratings: the store says Live Mode lets you rate each transition to improve future suggestions. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406); [Google Play](https://play.google.com/store/apps/details?id=io.mixgraph.app)
- Set memory (pricing table): Free keeps "every raw recap + dated notes"; Lite adds dated transition notes; Pro adds "cross-set evidence + filters" (a script string reads cross-set comparison, reliable evidence and filters). — [Pricing](https://www.mixgraph.io/pricing) (page and script bundle)
- Free live suggestions per track: 3 on the pricing table (also on 19 Aug 2026), but 5 in the Live Mode FAQ (also on 17 Jul 2026). — [Pricing](https://www.mixgraph.io/pricing); contradicted by [Live Mode](https://www.mixgraph.io/live-mode) and [Wayback, 17 Jul 2026](https://web.archive.org/web/20260717165940/https://www.mixgraph.io/live-mode)

#### Discovery Weekly
- Every Sunday at 10am local time a pack arrives, announced by push and email. Seeds are favourite artists and genres picked at signup; later picks are refined by saves, skips, flows and mixing history. — [Discovery Weekly](https://www.mixgraph.io/discovery-weekly)
- Each pick has a chemistry score against what the user plays, a one-line reason (examples: similar to a favourite artist; fresh this week in a genre; a classic worth rediscovering), a 30-second preview that autoplays while browsing, and one-tap save to favourites. — [Discovery Weekly](https://www.mixgraph.io/discovery-weekly)
- App screen: "For you this week", "week of August 30 · 0 of 30 reviewed", a "Past packs" link, a "New this week" group, rows with Save and an X to skip, reasons such as "Released this week — Tech House". — [App Store screenshot "discovery"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Free: 10 tracks. Pro: 30 tracks, one re-roll, tuned to the imported library. — [Discovery Weekly](https://www.mixgraph.io/discovery-weekly); [Pricing](https://www.mixgraph.io/pricing)

#### Library import, Bridge and export
- Import source is Rekordbox only: the user exports the collection as XML from Rekordbox. A July 2026 guide describes dragging the XML into Mixgraph and waiting for an upload. — [Why your Rekordbox library didn't fully match](https://www.mixgraph.io/learn/why-your-rekordbox-library-didnt-fully-match)
- Matching uses title, artist and mix version together; Original, Extended, a remix and a radio edit are separate tracks. Unmatched tracks stay as first-class entries scored on BPM and key, with a "BPM + key" badge; the library view filters matched and unmatched. — [Why your Rekordbox library didn't fully match](https://www.mixgraph.io/learn/why-your-rekordbox-library-didnt-fully-match); [Flow Builder](https://www.mixgraph.io/flow-builder)
- What carries over: title, artist, remixer, label, BPM and key as tagged, genre, star ratings, play counts and playlist names (kept as filters). Colour tags, My Tag, cue points and memory cues do not. — [Rekordbox crate to set-ready tracklist](https://www.mixgraph.io/learn/rekordbox-crate-to-set-ready-tracklist)
- Bridge (beta 0.1.7): a desktop app for macOS 11+ (Apple silicon and Intel builds) and Windows 11. It reads the Rekordbox XML export, never changes files, never sends file paths, marks tracks on unplugged drives as away, watches the export and resyncs, and warns when Rekordbox has moved on. It analyses uncatalogued tracks locally so they get all six dimensions. Pairing is free; syncing is Pro. Serato, Traktor and Engine DJ are not supported yet (waitlist form). — [Bridge](https://www.mixgraph.io/bridge); [Pricing](https://www.mixgraph.io/pricing)
- Export: every account gets a plain-text setlist; Pro gets Rekordbox XML, M3U and CSV ("USB export"). The Bridge page says sets coming back out through Bridge as something Rekordbox opens "has not shipped". — [AI builder](https://www.mixgraph.io/build); [Pricing](https://www.mixgraph.io/pricing); [Bridge](https://www.mixgraph.io/bridge)
- Streaming: no Spotify, Apple Music or streaming library import was found. Pro users can paste a Spotify or Apple Music link, or a whole Spotify playlist, as track requests. — [Can't find a track?](https://www.mixgraph.io/learn/cant-find-a-track-request-it)

#### Search and track requests
- When a search comes up empty (catalogue, Flow Builder or Live Mode), a request box searches Apple Music's catalogue as you type; a tap files the request; manual entry needs artist and title. Signed-out searches still log demand. Notification by push or email when the track lands; a Track Requests page lists pending and landed. Most requests land within a week, per pricing. Artists can be requested the same way. — [Can't find a track?](https://www.mixgraph.io/learn/cant-find-a-track-request-it); [Pricing](https://www.mixgraph.io/pricing); [Help us decide who to add](https://www.mixgraph.io/learn/help-us-decide-who-to-add-next)

#### Stats, mixing style card, favourites
- Stats, "Your sound": a one-sentence summary (leans Tech House, sits at 125, transitions flow), built from tracks previewed, favourited and mixed into flows; average chemistry across flows; a genre share bar ("What you play"); a BPM histogram with median, range and the share inside a window ("Where you sit"). — [App Store screenshot "your sound"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Mixing style card ("how your mixing evolves over time"): view only on Free and Lite, shareable as an image on Pro. — [Pricing](https://www.mixgraph.io/pricing)
- Favourites feed recommendations across every surface; Live Mode and the AI builder have a Favourites scope. — [Discovery Weekly](https://www.mixgraph.io/discovery-weekly); [App Store screenshots](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)

#### Artists, browse, compare, free tools, learn hub, creators
- Artist pages: genre radar, BPM and key distributions, genre evolution, top tracks, similar artists (12,000+ pages per the store; 105,162 artists per the home page). — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406); [Home](https://www.mixgraph.io/)
- Compare two artists: a six-dimension "sound DNA" radar overlay, best bridge track pairs in both directions, and tempo and key overlap. — [Compare](https://www.mixgraph.io/compare)
- Browse by BPM, key, genre BPM pages and key pairs. The sitemap lists 128 BPM pages, 25 key pages, 265 key-pair pages, 59 genre BPM pages, 70 mixing-guide pages (about 55 genre-to-genre transitions, all electronic, hip-hop, pop or disco), 52 learn guides and 415 glossary terms. — [Sitemap 0](https://www.mixgraph.io/sitemap/0.xml)
- Free tools ("63 tools, no account" on the home page; 76 tool URLs in the sitemap; the store says 12 interactive utilities). Notables: harmonic path finder (3 to 6 records to get from one track to another, with a tempo step of 4, 6 or 9 BPM per mix); energy arc planner (shapes Journey, Peak, Build, Steady, Cooldown); library health check (runs in the browser on a Rekordbox XML, nothing uploaded; reports playable share, reach, dead ends as CSV, key coverage, tempo gaps, prep state, file quality, duplicates); mashup finder (Pro advanced filters); beatmatch trainer; DJ ear training; phrase counter; transition timer; Rekordbox USB checker; Serato crate reader. — [Home](https://www.mixgraph.io/); [Sitemap 0](https://www.mixgraph.io/sitemap/0.xml); [Harmonic path finder](https://www.mixgraph.io/tools/harmonic-path-finder); [Energy arc](https://www.mixgraph.io/tools/energy-arc); [Library health check](https://www.mixgraph.io/tools/library-health-check); [Mashup finder](https://www.mixgraph.io/tools/mashup-finder)
- Creator programme: 30% of eligible net web revenue from new paying customers for 12 months, 30-day last-touch, £25 payout threshold, "Ad" disclosure required; in-app store purchases do not earn commission. — [Creators](https://www.mixgraph.io/creators)
- Privacy stance: flows, favourites and discoveries are private; the site calls itself "a practice space, not a feed". — [About](https://www.mixgraph.io/about)

#### Onboarding and account
- Sign-up offers Google, Apple, or email and password, plus an opt-in for tips and feature updates; it shows a sample scored pair and "10,700+ DJs". — [Sign up](https://www.mixgraph.io/signup)
- During signup the user picks favourite artists and genres, which seed the first Discovery pack immediately. — [Discovery Weekly](https://www.mixgraph.io/discovery-weekly)
- One account works across web, iOS and Android. — [Pricing](https://www.mixgraph.io/pricing)

### Inferences
- The visible "learning" is mostly pooled: ratings and played-into data appear on public track pages for every user. Per-user effects that are documented are Discovery Weekly, Stats, the style card and set memory. No page says one DJ's ratings re-rank that DJ's own Live Mode list.
- "Best match" ordering mixes chemistry with artist, era and genre context, which explains the out-of-order rings in the Live Mode screenshot. Only "By score" is pure chemistry.
- Set memory looks like a post-session recap with dated notes per transition, compared across sets on Pro. The exact recap screen was not seen.
- Mixing notes are generic techniques (breakdown, filter, EQ, phrase, echo-out), keyed to the key relationship, tempo gap, bass weight and genre. None mention a specific controller.

### Gaps
- The rating UI is not shown anywhere public: no screenshot, help page or script string reveals whether it is stars, thumbs, a slider or per-dimension. Only "rate each transition" in store copy.
- The post-session recap, the set memory screen, the mixing style card and the onboarding picker were not seen; those app routes are closed to automated agents by robots.txt.
- Real Score My Transition output for a chosen pair could not be read: it renders in the browser after a request to `/api/`, which robots.txt disallows.
- No help center or support docs exist beyond the learn hub and per-page FAQs; no changelog page was found in the sitemap.

## 2. Free, Lite, 72-hour pass and Pro

### Takeaway
Free is generous on the catalogue (builder, Live Mode, all tools). Lite ($3.99) removes the
suggestion caps. Pro ($9.99 or $69.99 a year) is about the user's own library (Bridge, import,
export), unlimited AI and backups. The $5.99 gig pass gives 72 hours of Pro. Lite and the pass are
sold only on the web.

### Cited Findings
- Prices on the web: Lite $3.99/month; Pro $9.99/month or $69.99/year ($5.83/month); gig pass $5.99 once for 72 hours of full Pro, no renewal and no refund window. Prices are shown in USD, GBP, EUR and AUD; the home FAQ quotes Pro at £7.99. 30-day money-back on the first charge; cancellation through Stripe; downgrading keeps flows. — [Pricing](https://www.mixgraph.io/pricing); [Home](https://www.mixgraph.io/)
- Native stores sell only Pro ($9.99 monthly, $69.99 yearly in-app). — [Pricing](https://www.mixgraph.io/pricing); [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- Pricing table (Free / Lite / Pro): Flow Builder matches per slot 5 / unlimited / unlimited; Live Mode suggestions 3 per track / unlimited / unlimited; filters (key, genre, era, popularity) none / all / all; track page matches 15 / all / all; saved flows and favourites 10 and 50 / unlimited / unlimited; AI set builds 3 a month / 3 a month / unlimited; options per slot 1 / 1 / up to 3; Discovery Weekly 10 / 10 / 30 plus re-roll, library-tuned; AI assistant 3 a day / 3 a day / unlimited; set memory raw recaps and dated notes / plus dated transition notes / cross-set evidence and filters; own library none / none / whole library, six dimensions; flow export text / text / Rekordbox XML, M3U, CSV; Listen mode none / none / Live Mode and Search on iPhone; mixing style card view only / view only / shareable image. — [Pricing](https://www.mixgraph.io/pricing)
- Lite also adds a shuffle for a different set of matches. — [Pricing](https://www.mixgraph.io/pricing)
- The vs page FAQ lists Discovery Weekly among Pro unlocks, which conflicts with the free 10-track pack. — [vs](https://www.mixgraph.io/vs); contradicted by [Discovery Weekly](https://www.mixgraph.io/discovery-weekly)
- The tier structure (Free, Lite, Pro, gig pass) was already live on 19 Aug 2026, with Bridge described then as Mac-only. — [Wayback, 19 Aug 2026](https://web.archive.org/web/20260819173105/https://www.mixgraph.io/pricing)

### Inferences
- The paywall sits on volume (how many options) and on "your own records", not on the core score. The score and its explanation stay free everywhere, which is how the product teaches.
- The gig pass suggests that many users prepare in bursts before a booking rather than weekly.

### Gaps
- Conversion, subscriber counts and revenue are not published.

## 3. Version history and how the product evolved

### Takeaway
The iPhone app has had five releases, all between 27 April and 31 August 2026, and none since. Most
change since August happened on the web: Lite, the gig pass, Bridge on Windows, the AI builder page,
the creator programme and the learn hub.

### Cited Findings
- App Store history: 1.0 on 27 Apr 2026 (no notes); 1.0.2 on 28 Apr (fixed a Live Mode crash the first time microphone permission was granted on iOS 26); 1.0.3 on 25 May (Discovery Weekly with 10 personalised Sunday tracks, visual polish, faster recommendations, artist pages with profiles and similar artists); 1.0.4 on 1 Jul (Flow Builder slot options: up to 2 alternatives per slot scored against both neighbours, one-tap promote; visual polish); 1.1.0 on 31 Aug (a refreshed design: cleaner type, more spacing, faster access to previews, filters and flows). Size 43.8 MB; requires iOS 15.1; runs on iPhone, iPod touch, Apple silicon Macs and Vision Pro; iPad not listed. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)
- The app was earlier titled "Mixgraph: DJ Mixing Assistant" (search result title and a third-party app directory). — [App Store via search result](https://apps.apple.com/us/app/id6762545406) (search summary); [MWM](https://mwm.ai/apps/mixgraph-dj-mixing-assistant/6762545406)
- Google Play shows only the latest note (the same redesign text), updated 30 Aug 2026, 500+ downloads, rated Teen, 8 screenshots. — [Google Play](https://play.google.com/store/apps/details?id=io.mixgraph.app)
- A third-party directory reported (stale, still at 1.0.4) under 1k downloads and one 5.0 rating, outside the US top 30 free music apps, trust index computed 30 Nov 2026. — [MWM](https://mwm.ai/apps/mixgraph-dj-mixing-assistant/6762545406)
- Web counters, 19 Aug vs 3 Dec 2026: rated transitions 6,358 vs 14,089; DJs joined last month 1,958 vs 727; tracks added last month 7,802 vs 9,409 (about 260 vs 310 a day); catalogue 445,418 vs 481,321 tracks. Total users 10,755 on 3 Dec. — [Wayback, 19 Aug 2026](https://web.archive.org/web/20260819173105/https://www.mixgraph.io/pricing); [Pricing](https://www.mixgraph.io/pricing); [Home](https://www.mixgraph.io/)
- Bridge was "Mac" in August pricing; the Bridge page now offers macOS (Apple silicon and Intel) and Windows 11 builds of beta 0.1.7. — [Wayback, 19 Aug 2026](https://web.archive.org/web/20260819173105/https://www.mixgraph.io/pricing); [Bridge](https://www.mixgraph.io/bridge)
- Many learn guides carry the date 9 July 2026. — [Reading a chemistry score](https://www.mixgraph.io/learn/reading-a-chemistry-score-before-you-buy)

### Inferences
- The order of releases (live suggestions first, then weekly discovery, then backups per slot, then a redesign) shows a product that started in the booth and moved toward preparation and retention.
- Sign-ups per month fell from 1,958 to 727 between August and November while rated transitions more than doubled. Fewer new users, more active ones, if the counters are reliable. The counters disagree with each other on the same day, so treat them loosely.

### Gaps
- No changelog on the website; web feature dates are known only from two Wayback captures.
- The Android release history is not public on Google Play.

## 4. How Live Mode knows what is playing

### Takeaway
Manual by default: the DJ searches for or picks the current track, and a picked suggestion becomes
"now playing". On iPhone, Pro users can identify the track by microphone through Shazam. There is no
Rekordbox link, no Pro DJ Link and no controller integration.

### Cited Findings
- Step one is to search the catalogue or browse by genre and select what is playing; choosing a suggestion makes it the new now playing. — [Live Mode](https://www.mixgraph.io/live-mode)
- The FAQ says Mixgraph is a track selection tool, not a hardware integration: it runs beside the DJ software and the DJ plays the tracks on any CDJs, controller, vinyl or software. — [Live Mode](https://www.mixgraph.io/live-mode)
- Identify screen: hold the phone near the speaker for 5 to 10 seconds; it names the track and lists what mixes out of it. Caption: identification by Shazam, on iPhone. The AI builder page names ShazamKit. — [App Store screenshot "identify"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406); [AI builder](https://www.mixgraph.io/build)
- "Listen mode" (identify what is playing) is Pro only, in Live Mode and Search, iPhone only. — [Pricing](https://www.mixgraph.io/pricing)
- Version 1.0.2 fixed a crash on first microphone permission on iOS 26, so the microphone feature existed from launch. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)

### Inferences
- Shazam can only name released tracks in Shazam's catalogue. DJ edits, mashups and white labels would likely fail. This is inference, not tested.
- Nothing reads Rekordbox's live history, so Live Mode's session history is whatever the user tapped or identified.

### Gaps
- Whether the timer on the Now playing card advances automatically or prompts for the next track was not seen.

## 5. What the public web shows without an account

### Takeaway
A lot: every track page with its top matches, Score My Transition, the AI Set Builder (12 tracks),
interactive demos of Flow Builder and Live Mode, all free tools, artist pages and comparisons, and the
learn hub. The working app (live sessions, flows, library, stats) needs an account.

### Cited Findings
- The home page says each track page lists everything that mixes out of it, scored, with no account needed; Score My Transition is offered with no account. — [Home](https://www.mixgraph.io/)
- The Flow Builder page has a demo set to drag, with clickable scores and a Pro slot-options preview. The Live Mode page has a scripted session demo where clicking an energy goal changes the suggestions. — [Flow Builder](https://www.mixgraph.io/flow-builder); [Live Mode](https://www.mixgraph.io/live-mode)
- The AI builder runs signed out (12 tracks), and a set built that way opens in Flow Builder after sign-up. — [AI builder](https://www.mixgraph.io/build)
- robots.txt allows tracks, artists, BPM, key, key pairs, learn, mixing guides, tools and build, and disallows `/live`, `/flows`, `/my-flows`, `/flow/`, `/library`, `/discover`, `/favorites`, `/stats`, `/you`, `/requests`, `/search`, `/onboarding`, `/dashboard`, `/settings`, `/profile`, `/community`, `/dj/`, `/concept/`, `/bridge/authorize`, `/feedback`, `/api/`. — [robots.txt](https://www.mixgraph.io/robots.txt)

### Inferences
- The disallowed route names list the app's private screens: live sessions, flows, library, Discovery, favourites, stats ("you"), requests, onboarding. `/community` and `/dj/` hint at a community or DJ profile feature that no public page markets.

### Gaps
- The disallowed routes were not opened (they are closed to automated agents, including user-directed ones), so whether `/live` works signed out is unknown.

## 6. Help, FAQ, blog, video and screenshot evidence

### Takeaway
The UI evidence is the ten App Store screenshots, the per-page FAQs and the learn hub, which works as
both blog and help center. No independent reviews, Reddit threads, YouTube or TikTok demos were
found.

### Cited Findings
- App Store screenshot titles (also listed by a directory): set builder, matches, live mode, identify, first track, AI build, ask AI, discovery, your sound, the feel. All dark theme. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406); [MWM](https://mwm.ai/apps/mixgraph-dj-mixing-assistant/6762545406)
- The learn hub has 52 guides: set planning by situation (first set, warm-up, B2B, closing, residency, radio), reading the room, Camelot, energy, vocals, mashups, Rekordbox import, track requests. — [Sitemap 0](https://www.mixgraph.io/sitemap/0.xml)
- Searches for reviews returned only Mixgraph's own pages and store listings; a Reddit search returned nothing about Mixgraph; a video-platform search returned nothing. — search summaries for "Mixgraph DJ app review", "mixgraph reddit DJ", "mixgraph.io live mode youtube OR tiktok OR instagram"
- The App Store says there are not enough ratings to show an overview. — [App Store](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406)

### Inferences
- The only public UX evidence is the company's own. Nothing independent confirms how Live Mode feels in a real booth.

### Gaps
- Instagram and TikTok accounts were not found by search. A direct check of those platforms was not made.

## 7. Beginners and controller guidance

### Takeaway
It is built to teach by explaining every match in plain words, with a beginner hub and practice
tools. It gives no controller-specific steps: no DDJ-FLX4, no knob or button guidance, and no
hardware link.

### Cited Findings
- The pitch to beginners: no need to know what a key is yet, because it explains as it goes; nothing to tag or learn first. — [App Store screenshot "the feel"](https://apps.apple.com/us/app/mixgraph-dj-set-planner/id6762545406); [Home](https://www.mixgraph.io/)
- FAQ: every match explains itself in plain words, and most people learn the theory from those explanations. — [Home](https://www.mixgraph.io/)
- The about page says it is built for DJs learning on controllers with streaming-first libraries, to build beginners' confidence faster. — [About](https://www.mixgraph.io/about)
- The beginner guide says an entry-level controller (£200 to 300) plus free Rekordbox or Traktor is enough, and that using sync while learning is fine. — [DJ mixing beginners guide](https://www.mixgraph.io/learn/dj-mixing-beginners-guide)
- Practice tools: beatmatch trainer, DJ ear training, phrase counter, transition timer, cue point calculator. — [Sitemap 0](https://www.mixgraph.io/sitemap/0.xml)
- Live Mode's FAQ rules out hardware integration. No page read mentions a DDJ, FLX4 or any Pioneer controller model. — [Live Mode](https://www.mixgraph.io/live-mode)
- Latin coverage for context: the reggaeton BPM page counts 319 tracks (median 95 BPM, 1A the most common key); the sitemap has no salsa, merengue, bachata or dembow pages; the builder FAQ says the catalogue thins out fast outside electronic music. — [Reggaeton BPM](https://www.mixgraph.io/bpm-for/reggaeton); [Sitemap 0](https://www.mixgraph.io/sitemap/0.xml); [AI builder](https://www.mixgraph.io/build)

### Inferences
- Mixgraph assumes the DJ already knows how to execute a blend on their gear and teaches the "what" and "why", not the "how on this controller". That is the gap a controller-specific recipe fills.

### Gaps
- Whether the in-app mixing notes vary with skill level was not found.

## 8. What Another Round could mirror

### Takeaway
Most of Mixgraph's feature model maps onto Another Round. The differences: the score lives on map
lines and play-mode lanes; Latin dimensions and tempo families replace Camelot-first logic; learning
is personal and local, not pooled; and mixing notes become DDJ-FLX4 steps. Each line below is a
proposal (inference), not a decision.

### Cited Findings
- The Mixgraph features each line refers to are cited in sections 1 to 7 above.

### Inferences
- **Chemistry score per pair** → a 0 to 100 score on each map line and play-mode lane, with dimensions tuned for Latin open format (tempo family and half-time jumps, rhythm pattern such as dembow vs clave, vocal and hook clash, energy). Each dimension is marked as measured or guessed.
- **Reason line under every option** ("Tempo lock · same key") → one short, big-type reason under each lane in play mode, the glanceable part.
- **Intent chips (Build, Steady, Ease, Mix up)** → four one-tap energy directions in play mode that re-rank the lanes.
- **Crowd energy slider** → an optional "room" control beside the beat wave, phase 2 or later.
- **Risk labels (Safe, Moderate, Adventurous)** → line weight or dash style on the map, so a bold genre jump reads differently from a safe blend.
- **Mixing notes and key-pair technique paragraphs** → the focus view's recipe, but as FLX4 steps (which knob, which pad, how many bars), plus "common mistakes" for the pair.
- **Best match vs By score toggle** → keep the score honest and say when the order also uses his history or artist.
- **Live Mode session history and energy bar chart** → the played songs trailing left in play mode, with an energy strip.
- **Save session as a flow** → save tonight's path as a set and offer it back as a Rekordbox import file he loads himself.
- **Rate each transition** → the planned one-tap "worked or rough", stored locally and used to re-rank his own options. Mixgraph pools ratings; personal is the difference.
- **"How DJs actually play it" (played into)** → "you played this into" on the song page, from his own plays.
- **Set memory (recaps, dated transition notes, cross-set evidence)** → a post-set recap and per-transition history across sets on the song page.
- **Flow Builder with backup options per slot** → a prep view where each planned slot keeps one or two backups; this is the branching-lane idea before the gig.
- **Set summary (weakest link, strong count, energy shape)** → a one-screen set review after prep or after a gig.
- **AI Set Builder with engine veto** → a later plain-English set or mashup request in which the scorer, not the language model, has the last word.
- **Ask AI about this set** → later; low priority for a personal tool.
- **Discovery Weekly with a reason per pick** → the later SoundCloud partner: weekly finds of remixes and edits of songs he owns, each with its reason, plus save and skip.
- **Rekordbox XML import, read-only Bridge, paths never leave the machine** → already his rule; Another Round can go further because everything stays local.
- **Matched vs unmatched ("BPM + key" badge)** → mark songs with full analysis vs tags only, in line with "never present a guess as a fact".
- **Track page** → the song page: numbers, the feel, where it sits in a set, versions he owns, songs it goes into, more online.
- **"The feel" bars and "where it lives in a set"** → song-page descriptors, re-labelled for Latin floors.
- **Report an issue with a source** → his corrections, stored and never overwritten by a re-import (already decided).
- **Shazam identify** → one route to "now playing without a tap", but likely weak on edits and mashups; reading Rekordbox history would suit a laptop rig better.
- **Favourites tab in Live Mode** → the Cloud view's shortlist.
- **Harmonic path finder** → a route between two songs drawn on the map: the 3 to 6 songs that bridge, for example, salsa into reggaeton.
- **Mashup finder** → his real mashup pairs first, later his own mashups in plain English.
- **Library health check (reach, dead ends, tempo gaps)** → a map overlay showing songs with no outgoing lines and empty tempo bands between genre bubbles. This matters more in Latin sets, where tempo families sit far apart.
- **Energy arc planner** → an optional set shape drawn over the play log.
- **Stats "Your sound" and the mixing style card** → stats from his plays: tempo bands, genre share, which transitions he repeats and which worked.
- **Compare two artists (bridge tracks)** → an artist-to-artist bridge list on the map.
- **Learn hub, key-pair and genre-transition guides** → Latin genre-to-genre transition notes (merengue to reggaeton and similar) as written help inside the recipes, not a separate blog.
- **Tiers and gig pass** → not needed for a personal tool. If it ever went public, a gig pass suits DJs who prepare in bursts.

### Gaps
- None of these mappings has been tested with him; they are a menu for him to accept or reject.
