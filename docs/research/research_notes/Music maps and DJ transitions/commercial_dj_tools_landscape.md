# Commercial landscape: DJ software and companion apps that categorize a library, suggest the next track, explain transitions, or learn from the DJ (as of 2026-12-02)

Research run of 2026-12-02. About 55 web searches and page fetches. How to read the citations:
an unmarked citation means the page itself was opened and read. **[S]** means the claim comes from
a search-engine summary of that URL and the page was not opened, so it is weaker. "Accessed
2026-12-02" means the page showed no date of its own. Prices appear only where an official page or
an official App Store listing showed them.

## 1. DJ software built-ins: what each one does for "what to play next" and "how to mix it in"

### Takeaway
Every major DJ program can now filter or suggest the next track. They do it by matching metadata
(BPM, key, genre, year, label), by "AI-learned" audio similarity (rekordbox Radar), or from the
crowd (VirtualDJ GeniusDJ). None explains how to mix two particular songs. "How to mix in" is
either stored by hand as cue points (rekordbox Mix Point Link) or handled automatically (djay
Automix, Crossfader FX). The one built-in that learns from the individual DJ is rekordbox's CUE
analysis, and it learns where to put cue points, not which transitions work.

### Cited Findings

**rekordbox (AlphaTheta / Pioneer DJ)**
- Track Suggestion is "a recommendation function that displays recommended tracks as a list", based on the loaded track and the tracks in the current list. Up to five recommendation types can be selected: **Era** (similar year and BPM), **Mood** (similar genre and BPM), **Association** (similar label and composer), **Collection Radar** (similar musical characteristics from "unique algorithms developed using AI learning"), and **Streaming Radar** (the same, over a streaming catalogue). — [rekordbox FAQ, operation hints 7, accessed 2026-12-02; mentions "as of January 2026"](https://rekordbox.com/en/support/faq/operation-hints-7/)
- Radar needs Radar Analysis switched on in Preferences, and tracks need "recommendation analysis data". Tracks without that data are never recommended. Recommendations "may not appear if your library is small or the conditions are narrow", and a busy recommendation server can return an "API call limit" message, so the feature is server-backed. — [rekordbox FAQ, operation hints 7](https://rekordbox.com/en/support/faq/operation-hints-7/)
- CUE (auto) analysis places hot cues and memory cues from Phrase analysis. Accuracy improves if the DJ adds about 30 or more tracks with phrase-separator cues to a "CUE Analysis Playlist", which generates "personal CUE tendency data". This is the only per-DJ learning found in any built-in, and it covers cue placement only. — [rekordbox FAQ, operation hints 7](https://rekordbox.com/en/support/faq/operation-hints-7/)
- Play history: histories are imported automatically from USB or SD devices, but only in EXPORT mode. — [rekordbox FAQ, operation hints 7](https://rekordbox.com/en/support/faq/operation-hints-7/)
- Related Tracks filters the library by BPM, key, genre, artist or combinations of them and shows the results during play (third-party description, from a vendor that competes with rekordbox; updated 2026-04-03). — [DJ.Studio, "2026 Guide to DJ Software With AI Music Suggestions"](https://dj.studio/blog/dj-software-ai-music-suggestions)
- Mix Point Link: the DJ sets MIX IN and MIX OUT points, links them, and rekordbox starts the next track automatically at the chosen point. With a MIDI or HID device connected it works only by mouse unless the DJ has a supported plan. **[S]** — [rekordbox FAQ, mixpoint link 7](https://rekordbox.com/en/support/faq/mixpoint-link-7/). Reported as added in 6.7.0, March 2023. **[S]** — [Softpedia changelog](https://www.softpedia.com/progChangelog/rekordbox-Changelog-246937.html)
- 2026 release notes: 7.2.10 (2026-02-03) fixed Apple Music tracks missing from Related Tracks and Track Suggestions **[S]** ([release info](https://rekordbox.com/en/2026/02/rekordbox-v7210-release-information/)). 7.2.14 (April 2026) added SMART CUE and Spotify playlist editing **[S]** ([release info](https://rekordbox.com/en/2026/04/rekordbox-v7214-release-information/)). 7.2.16 (2026-07-09) made AI vocal-position detection available on every subscription plan **[S]** ([release info](https://rekordbox.com/en/2026/07/rekordbox-v7216-release-information/)).
- Plans and prices on the official page (accessed 2026-12-02, USD): Free $0; Core $10/mo billed yearly ($120/yr) or $12 monthly; Creative $15/mo yearly ($180) or $18 monthly; Professional $30/mo yearly ($360) or $36 monthly; Cloud Option add-ons from $9/mo. The page lists "New mixes that use STEMS", AI vocal detection, Mix Point Link and "Automatic configuration of personalized Cue points" on every plan, Free included. Track Suggestion and Related Tracks are not named in the plan table. — [rekordbox Plans & pricing](https://rekordbox.com/en/plan/)
- rekordbox for iOS supports iPad from app version 4. It is free with optional in-app subscriptions and is a DJ app that plays audio, not a second screen. **[S]** — [rekordbox iOS FAQ](https://rekordbox.com/en/support/faq/ios/); [App Store listing](https://apps.apple.com/us/app/id1487048203)

**Algoriddim djay / djay Pro**
- Match gives "intelligent recommendations based on key and tempo" across the library and connected streaming services. The DJ selects a track, taps the Match tab, and can add tracks to the Match playlist to steer the results. "Match is a starting point, not a rulebook." — [djay iOS manual, Match](https://help.algoriddim.com/user-manual/djay-ios/mixing-basics/match)
- Automix makes "automatic, beat-matched mixes" from a queue or playlist. Transitions use Crossfader FX (for example Neural Mix Echo Out) and a 4-beat sync interval. Neural Mix separates vocals, drums and instrumentals in real time but not for Apple Music or Spotify tracks. The latest version is 5.6.11, dated Nov 10 (year not shown). Pro in-app purchases are listed at $6.99, $29.99 and $49.99, with billing periods not stated. — [djay App Store listing, accessed 2026-12-02](https://apps.apple.com/us/app/djay-dj-app-ai-mixer/id450527929)
- In the community feature-request thread of 2021 to 2024, users say Match "doesn't seem to update as you play". They ask for manual "tracks that work together" matches on iOS (said to exist on desktop only), custom BPM and key ranges, playlist and genre filters, and more artist variety. Staff replied "shared this with the dev team" (2024-01-08). No one in the thread mentions learning from mixing history. — [Algoriddim community thread](https://community.algoriddim.com/t/full-blown-match-feature-like-related-tracks-in-rekordbox/23883)
- A separate request thread asks for a "Match" button to save tracks that work well together (thread date not checked). **[S]** — [Algoriddim community](https://community.algoriddim.com/t/match-button-to-save-tracks-that-work-well-together/42162)

**VirtualDJ (Atomix)**
- GeniusDJ "offers smart track suggestions based on what thousands of DJs play". Its algorithm "is based on the feedback of what hundreds of thousands of other DJs play around the world". It returns a folder of candidates from the local library and from online catalogues, and it needs an internet connection. The manual does not say that it learns from the individual user. — [VirtualDJ manual, GeniusDJ](https://virtualdj.com/manuals/virtualdj/interface/database/geniusdj)
- LiveFeedback suggests songs that other VirtualDJ users commonly played after the current one, a few seconds into the track. — [DJ.Studio 2026 guide](https://dj.studio/blog/dj-software-ai-music-suggestions). A forum reply says suggestions appear only once the track has been logged as played, about 45 seconds in. **[S]** — [VirtualDJ forum](https://virtualdj.com/forums/266614/VirtualDJ_Technical_Support/Recommend_Next.html)
- The VirtualDJ 2026 teaser shows AI lyric extraction, a prompt-based playlist builder ("build me a 90s hip-hop set") and an FX overhaul. The article does not mention next-track suggestions or transitions (based on a teaser video, last updated 2026-04-17). — [Digital DJ Tips](https://www.digitaldjtips.com/virtualdj-2026/)

**Serato DJ Pro**
- No official Serato next-track or related-tracks feature was found. The closest hit is a 2017 forum post quoting a Serato "Matching" feature, which this research could not verify against current documentation. **[S]** — [Serato forum](https://serato.com/forum/discussion/1597091)
- Serato DJ Pro 5.0.0's headline features are Lucid Beatgrids (automatic tempo tracking), Open Streaming and Cue Loops. 5.1.0 added DJM-A7 support and macOS 27 compatibility. **[S]** — [Serato 5.0.0 release notes](https://serato.com/dj/pro/downloads/5.0.0/releasenotes); [DJ Mag](https://djmag.com/news/serato-dj-50-adds-intuitive-beatgrid-technology-lucid-beatgrids)

**Traktor Pro (Native Instruments, now part of inMusic)**
- Traktor Pro 4.5.0 (2026-04-22) added Numark controller support, fixed a crash, and "prepares the browser for the deprecation of the Beatsource streaming service". No suggestion features were found. **[S]** — [NI community update status](https://community.native-instruments.com/discussion/43/official-update-status-traktor-pro-4-current-version-4-5-0)
- A community thread asks whether Traktor Pro will "implement track recommendations like Traktor DJ 2", which implies the discontinued mobile Traktor DJ 2 had them (thread title only, not opened). **[S]** — [NI community](https://community.native-instruments.com/discussion/21724/will-traktor-pro-3-implement-track-recommendations-like-traktor-dj-2-please)
- inMusic and Native Instruments have announced that they are uniting. **[S]** — [inMusic press](https://www.inmusicbrands.com/press/serato-for-system-one/)

**Engine DJ (inMusic: Denon DJ, Rane, Numark)**
- Engine DJ 5.0 (2026-05-13) is a free update. It adds on-device stem rendering on the RANE SYSTEM ONE, plus RGB waveforms, track star ratings and FX improvements. No next-track features were found. **[S]** — [Engine DJ news](https://enginedj.com/news/articles/introducing-engine-dj-5-0); [The Fader](https://www.thefader.com/2026/05/13/engine-dj-50-update)
- From 2026-06-02, Engine DJ hardware shows only Beatport as a streaming service, because Beatsource has moved into Beatport. **[S]** — [Engine DJ support](https://support.enginedj.com/en/support/solutions/articles/69000878066-engine-dj-beatsource-has-transferred-to-beatport)

**User sentiment**
- In djay forum threads, users praise rekordbox's track pairing ("the only thing keeping me in Rekordbox"). They also say automatic matching is "absolutely useless" for multi-genre DJs because it suggests similar BPM and key "from completely different genres", and that rekordbox shows only the tracks paired with the playing one, with no list of all pairs. These are a few posts, not a survey, and they come from djay users. **[S]** — [Algoriddim community threads](https://community.algoriddim.com/t/full-blown-match-feature-like-related-tracks-in-rekordbox/23883?page=2); [Pioneer DJ community](https://community.pioneerdj.com/hc/en-us/community/posts/22976571886873/comments/22984084881177) (the latter returned HTTP 403 when fetched)

### Inferences
- In rekordbox, the DJ's built-in software, the "lines between songs" idea already ships as a list next to the playing track. Era, Mood, Association and Radar cover genre, year, label and audio similarity. What is missing is a persistent, visible graph and any input from the DJ's own judgement about whether a transition worked.
- The complaint that matching mixes genres is the open-format problem in a nutshell. A Latin open-format DJ moving between merengue, salsa and reggaeton needs suggestions aware of genre and tempo family, and BPM-plus-key matching does not give him that.
- Mix Point Link stores where a transition happens. It does not say how or why. That leaves the recipe layer open.
- The Beatsource deprecation shows up in Traktor and Engine DJ alike, so streaming catalogues inside DJ software are being consolidated.

### Gaps
- The official rekordbox page describing Related Tracks, and which plan includes Track Suggestion and Related Tracks, was not found. The plan table does not list them.
- Whether rekordbox's "pairing" lets the user save their own pairs could not be confirmed. The Pioneer community page returned 403.
- No official Serato or Traktor statement on recommendations was found. "Neither ships one" is an absence of evidence only.
- What djay's "Automix AI" uses to choose transition points is not documented on the listing.

## 2. Library and prep tools

### Takeaway
Prep tools have converged on the same mechanics: key, BPM and energy matching (Mixed In Key,
DJ.Studio, Lexicon), playlist ordering (DJ.Studio Harmonize), and natural-language library chat
(Crate Hackers v12, VirtualDJ 2026). Djoid is the one prep tool found with a visual **map** of the
whole library: a similarity scatter plot plus graph playlists. B2B similarity engines (Cyanite,
AIMS) serve catalogues and record pools, not individual DJs. Musiio's API is closing. Beatsource,
the open-format and Latin-focused store, is being folded into Beatport in 2026.

### Cited Findings

**Mixed In Key (now version 12)**
- The official Pro page now describes **Mixed In Key 12 Pro**. Its mashup finder suggests tracks to pair with a chosen one; pairs can be auditioned on two decks and saved to "Favorite Mashups". DJ Mix mode plays the transition between two tracks. Dynamic Playlist suggests tracks matching the loaded track's **key and energy**. It offers four stems per deck with stem export, and builds gig playlists. The page does not say the software learns from user choices, and shows no prices. — [mixedinkey.com/pro, footer © 2026, accessed 2026-12-02](https://mixedinkey.com/pro)
- The Energy Level scale runs 1 to 10, and the vendor says it holds a patent on it. Mixed In Key 11 came out in 2024. 11 Pro (2025) added DJ Mix Mode next-song suggestions by key, energy level and BPM, and a June 2025 update added stems. Both are sold as one-time purchases, not subscriptions. **[S]** — [Digital DJ Tips, MIK 11 Pro](https://www.digitaldjtips.com/mixed-in-key-11-pro/); [MIK energy guide](https://mixedinkey.com/harmonic-mixing-guide/sorting-playlists-by-energy-level/)

**Lexicon DJ**
- Plans (no amounts shown, accessed 2026-12-02): Free (library conversion, all DJ apps); Essential (editing, iOS and Android app, **Mixable Tracks**, Smartlists, Energy, Danceability, Popularity and Happiness fields); Ultimate (adds **Discover New Tracks** recommendations, **History**, cue generation and duplicate finding). Lexicon writes to the DJ app only when the user presses Sync, and backs up the library first. — [Lexicon pricing](https://lexicondj.com/pricing)
- In a forum post, the Lexicon developer calls Mixable Tracks "similar" to Djoid but "less flashy". A user says it builds a full mixable playlist rather than suggesting tracks one at a time. **[S]** — [Engine DJ community, "Djoid any experiences"](https://community.enginedj.com/t/djoid-any-experiences/61052)
- Lexicon was formerly called Rekordcloud. A 2020 post describes a "Track Discovery" feature that recommends new tracks similar to a playlist while excluding tracks already owned. **[S]** — [Rekordcloud blog](https://rekordcloud.firebaseapp.com/blog/the-best-way-for-djs-to-discover-new-tracks)

**DJ.Studio**
- Harmonize analyses a crate's BPM, key and energy and proposes playlist orders weighted towards key, tempo or both. When it finds a harmonic clash it suggests replacement tracks. It also offers timeline editing and export (vendor's own description, updated 2026-04-03). — [DJ.Studio 2026 guide](https://dj.studio/blog/dj-software-ai-music-suggestions)
- The pricing page sells Pro and Ultimate as a one-time licence (two machines, 12 months of updates) or as a monthly subscription. No amounts were visible to the fetcher. — [DJ.Studio pricing, accessed 2026-12-02](https://dj.studio/pricing)

**Djoid** (official site not found)
- A **Scatter Map** shows the whole uploaded library in one view, "similar tracks close together and outliers on the fringes". The user can filter by BPM, key and energy and draw a lasso around a group to export a playlist. **Graph Playlists** give "smart suggestions based on track compatibility", and hovering previews a section the tool picks. **Chapter Builder** groups a set into mood chapters, and **Auto Group** marks drops and breakdowns. The tool has no transition auditioning and no music-theory guidance; the reviewer lists both as wished-for improvements. Platform and price are not stated. — [Evermix review, 2026-06-17](https://evermix.fm/blogs/2026/djoid-changed-how-we-prep-sets)
- Djoid can find new music on Beatport based on the tracks and playlists the user already has in Djoid. **[S]** — [Beatportal, "Djoid × Beatport"](https://www.beatportal.com/articles/1710216-djoid-beatport-music-discovery-powered-by-your-dj-library)
- An Engine DJ forum user calls Djoid's graph playlists intuitive but "not perfect yet". **[S]** — [Engine DJ community](https://community.enginedj.com/t/djoid-any-experiences/61052)

**Crate Hackers** (open-format and wedding-DJ curation)
- Crate Hackers v12 is a desktop app (macOS 12+, Windows 11+), "100% offline-capable". It includes library cleaning, a duplicate finder, Spotify and tracklist matching, and **Library Chat**, which takes natural-language requests and offers "ideas for what fits" a crowd. It adds curated crates each month from named open-format DJs, record-pool downloads, and export to Serato, VirtualDJ and rekordbox. It claims "35,000+ DJs". Price: $30/mo (first month $15), or $297/yr with a promotional first year at $148.50. No dedicated next-track tool. — [cratehackers.com, Black Friday/Cyber Monday 2026 page, accessed 2026-12-02](https://cratehackers.com)

**Rekord Buddy**
- Became free on 2020-10-09, with the developer promising to open-source it by the end of 2020 and offer only "minimal and sporadic" support. At the time it could not convert rekordbox 6 libraries. No later status was found. **[S]** — [Digital DJ Tips](https://www.digitaldjtips.com/rekord-buddy-library-conversion-utility-is-now-free-open-source/)

**B2B similarity and tagging engines**
- Cyanite runs audio similarity search over an API. References can be the customer's own track IDs, MP3 uploads, or Spotify and YouTube links. An "Advanced Search" add-on handles up to 50 reference tracks and returns up to 500 results with scores. Pricing is a base fee plus volume, with no amounts given. The same page says Musiio is "closing its API service soon" (published 2026-02-24, updated 2026-09-04). — [Cyanite, Musiio migration](https://cyanite.ai/blog/musiio-to-cyanite-migration-search/)
- Cyanite's FAQ suggests a catalogue of at least 1,000 songs for useful similarity results. A Cyanite case study says BPM Supreme, a DJ record pool, used its API for tagging and similarity search across its back catalogue. **[S]** — [Cyanite FAQ](https://cyanite.ai/faq/)
- SoundCloud acquired Musiio in May 2022 (TechCrunch, 2022-05-03). Tuned Global reports that Musiio will stop operating as a B2B service. **[S]** — [TechCrunch](https://techcrunch.com/2022/05/03/soundcloud-acquires-musiio-ai-music-discovery); [Tuned Global blog](https://blog.tunedglobal.com/how-to-replace-musiio-ai-music-tagging-provider-what-to-consider-and-whats-possible)
- AIMS is an AI music search API for catalogues and sync: natural-language, lyrical-theme, audio-similarity and video-match search. **[S]** — [CB Insights](https://www.cbinsights.com/company/musiio/alternatives-competitors)

**Beatport and Beatsource**
- Beatsource confirmed it is shutting down as a standalone platform and merging into Beatport. Accounts, playlists and plans transfer when the user starts the move; downloads cannot be re-downloaded from Beatport; Beatsource access ends after the transfer. Beatport's genre menu now has Open Format categories including Latin; the combined catalogue is over 14 million tracks. Entry-level subscribers face a price increase, with the old price honoured for three months (last updated 2026-03-05). — [Digital DJ Tips](https://www.digitaldjtips.com/its-official-beatsource-is-merging-into-beatport/)
- Migration started 2026-03-03. The Beatsource plan of $12.99/mo moves to $15.99/mo for most customers. **[S]** — [EDMTunes](https://www.edmtunes.com/2026/03/beatport-to-integrate-beatsource-new-beatport-openformat/)
- Beatport's help article on how track recommendations work returned 403 and could not be read. — [Beatport support](https://support.beatport.com/hc/en-us/articles/39971015802388-How-do-my-track-recommendations-work)

### Inferences
- The 2D map is not new as a concept: Djoid's Scatter Map is a similarity plot of the DJ's own library with lasso-to-playlist. What no tool was found to do is lay out by genre around a colour wheel with positions the DJ drags and keeps.
- Key, BPM and energy matching is commodity: it ships in Mixed In Key, DJ.Studio, Lexicon and djay. Competing on "which songs are compatible" alone would be competing with features that already exist.
- Mixed In Key's mashup finder and favourite mashups come closest to "versions and pairs the DJ saves". It treats a mashup as a pairing to perform live, not as a file the DJ owns that contains two songs.
- With Beatsource folded into Beatport, the open-format and Latin catalogue is now a category inside an electronic-first store. That does not, by itself, make transition tooling for Latin genres any better.

### Gaps
- Djoid's official site, company, platform, price and launch date were not found.
- Exact prices for Mixed In Key 12, Lexicon and DJ.Studio were not visible on the official pages fetched (JavaScript-rendered).
- DJcity's and BPM Supreme's own in-app suggestion features were not researched beyond the Cyanite case study.
- Whether any "Bliss"-style similarity plugin integrates with rekordbox was not researched.
- Rekordcloud as a separate product appears to be the old name of Lexicon (from the 2020 post); no current Rekordcloud product was checked.

## 3. Consumer auto-mixing: how far automatic transitions have come

### Takeaway
Automatic transitions are mainstream for listeners. Apple Music AutoMix (iOS 26) and Spotify Mix
(August 2025) blend tracks without anyone at the controls, and Spotify Mix exposes key, BPM and
waveforms to newer mixers. Both live inside the streaming app, work only on that service's
catalogue, and execute transitions rather than teach them. Pacemaker, the early consumer auto-DJ,
shut down in 2023. YouTube Music has no equivalent.

### Cited Findings
- **Spotify Mix** launched 2025-08-19 for Premium on iOS and Android. It offers automatic transitions, or custom ones with presets (fade, rise, blend) plus adjustable volume, EQ and effects. The DJ can choose transition points using waveform and beat data, and Spotify displays key and BPM, which helps newer mixers. Mixed playlists can be shared and edited collaboratively. Spotify suggests already-produced styles such as house and techno blend most smoothly. — [TechCrunch](https://techcrunch.com/2025/08/19/spotifys-latest-feature-lets-you-add-your-own-transitions-to-playlists)
- Spotify Mix sets transitions permanently inside a playlist; it is not real-time mixing. **[S]** — [Engadget](https://engadget.com/2216279/how-to-use-spotify-mix-tool)
- Spotify Premium libraries can be used inside rekordbox, Serato and djay. **[S]** — [Spotify newsroom, transitions tag](https://newsroom.spotify.com/tag/transitions)
- **Spotify AI DJ** got nine new voices on 2026-11-10, including Spanish voices "Fabi" and "Nico" in place of "Livi", plus a control to mute most of the commentary. Typed requests and personalized prompts arrived earlier in 2026, and French, German, Italian and Brazilian Portuguese support also arrived in 2026. Reviewers still flag repetitive song selection. **[S]** — [TechRepublic](https://www.techrepublic.com/article/news-spotify-ai-dj-voices-commentary-controls/); [iTechPost, 2026-11-13](https://www.itechpost.com/articles/237799/20261113/spotify-introduces-new-ai-dj-voices-personalities-more-customization.htm)
- **Apple Music AutoMix** (iOS 26 and later; iPhone, iPad, Apple-silicon Mac, Vision Pro) "automatically selects the best transition". Sometimes that is only trimming silence or a simple crossfade. It works on Apple Music catalogue tracks only, not local files, and not on albums. Heise reports mixed results, with tempo and melody matching not always succeeding. **[S]** — [Apple Support](https://support.apple.com/guide/iphone/aside/iphcba31c44b/ios); [MacRumors](https://www.macrumors.com/2025/06/12/ios-26-automix-apple-music/); [heise](https://heise.de/-11139247)
- **YouTube Music**: no AutoMix-type feature found; Android Authority only predicts one. **[S]** — [Android Authority](https://www.androidauthority.com/gemini-dj-youtube-music-3578296/)
- **Pacemaker**: Tuned Global acquired it in March 2023, and the consumer app shut down on 2023-06-26. It had relaunched in 2020 with directly licensed music after Spotify ended its DJ-app API access. **[S]** — [DJ.Studio, "Pacemaker alternative"](https://dj.studio/blog/pacemaker-app-alternative); [Complete Music Update](https://archive.completemusicupdate.com/article/pacemaker-dj-app-to-directly-license-music-after-spotify-drops-api-access/)
- A CNET comparison of consumer AI DJ products found that a real person still produced a better party (cited second-hand by a vendor page). **[S]** — [Jenova.ai guide](https://www.jenova.ai/en/resources/ai-dj-coach-guide)

### Inferences
- The "machine does the transition" half of the market is crowded and is being given away free inside streaming subscriptions. A product whose value is "it mixes for you" competes with Apple and Spotify. A product whose value is "it makes you, the DJ, better at your own transitions" does not.
- Spotify showing key and BPM to "newer mixers" means the mass market has now seen the vocabulary. The explanation of why two songs work, and the steps to take, is still absent.

### Gaps
- Mixo and Rave (and other consumer "make a mix" apps) were not researched within the call budget; their status is unknown.
- No technical description of Apple AutoMix's or Spotify Mix's transition models was found.

## 4. Companion and second-screen apps for DJs (tablet or phone, history, now playing)

### Takeaway
The closest direct competitor found is **Mixgraph** (UK, launched on iPhone in April 2026). It
has a live mode that suggests the next track, records session history, takes transition ratings
that "feed future suggestions", scores transitions on six dimensions with plain-language notes,
imports a rekordbox library and exports rekordbox XML. It targets house, techno and other
electronic genres, iPhone, Android and web, with no iPad version listed. PulseDJ reads DJ software
history files for suggestions. "Now playing" readers for rekordbox exist only as open-source
tooling for Pro DJ Link hardware.

### Cited Findings

**Mixgraph (NC Digital Limited, UK company 16413452)**
- App Store: "See What Mixes Well Together". Version history: 1.0 Apr 27; 1.0.2 Apr 28 (fixed a Live Mode crash "on iOS 26" when microphone permission was first granted); 1.0.3 May 25 (Discovery Weekly, artist pages); 1.0.4 Jul 1 (backup tracks); 1.1.0 Aug 31 (redesign). Free with in-app purchases: Pro **$9.99/month or $69.99/year**. Not enough ratings to show. Listed as iPhone, with Mac (Apple silicon) and Vision compatibility; iPad not listed. — [App Store, accessed 2026-12-02](https://apps.apple.com/us/app/id6762545406)
- Live Mode: the DJ says what is playing (or uses built-in track recognition on iOS) and picks an energy direction (build, maintain, cool down, surprise), and the app suggests what to play next. Live Mode also offers "transition ratings that feed future suggestions" and session history. — [App Store](https://apps.apple.com/us/app/id6762545406)
- Transition scoring: "Every transition is scored across six dimensions" (harmony or key, rhythm or tempo, energy, groove, mood, vocals). "Score My Transition" returns a breakdown "with mixing notes". On the website, each match "explains itself in plain words", and scores are "tuned against transitions rated by real DJs", with 11,983 transitions rated. — [App Store](https://apps.apple.com/us/app/id6762545406); [mixgraph.io, accessed 2026-12-02](https://mixgraph.io)
- Flow Builder plans sets with scored transitions, backup tracks per slot and an energy arc. An AI assistant answers "why a transition works", critiques sets and builds sets. The catalogue holds 450,000+ analysed tracks. Pro can import a rekordbox collection, and tracks outside the catalogue get basic BPM and key scoring only. Sets export as rekordbox XML, M3U or CSV. — [App Store](https://apps.apple.com/us/app/id6762545406); [mixgraph.io](https://mixgraph.io)
- The site lists House, Tech House, Deep House, Techno, Melodic Techno, Afro House, Dance and Drum & Bass, with no Latin or reggaeton. Platforms are web, iPhone and Android. Website price: Pro £7.99/month; the free tier includes three AI set builds a month. — [mixgraph.io](https://mixgraph.io)

**PulseDJ**
- PulseDJ calls itself an AI companion. It reads DJ history files from Serato, rekordbox, Traktor, VirtualDJ and djay to suggest tracks, and aggregates anonymous play data from many DJs into a "Hot 100" (company's own claims). **[S]** — [PulseDJ blog](https://blog.pulsedj.com/find-new-music)
- PulseDJ is an add-on recommendation layer for existing DJ software, using aggregated event play data to suggest tracks that tend to work before or after a song, with an optional country or scene focus. — [DJ.Studio 2026 guide](https://dj.studio/blog/dj-software-ai-music-suggestions)
- A djay user asks for "Pulse DJ in djay Pro". **[S]** — [Algoriddim community](https://community.algoriddim.com/t/pulse-dj-in-djay-pro/42396)

**Now-playing readers and history**
- Beat Link Trigger (open source) reads Pro DJ Link data from networked Pioneer players. Its docs advise against running it on the same machine as rekordbox because both compete for network ports. A community project (MIT) bridges Beat Link Trigger to a Python UI over UDP, tested with an XDJ-XZ and rekordbox 7.0. **[S]** — [Beat Link Trigger](https://github.com/brunchboy/beat-link-trigger); [nowplaying_rb_blt_udp](https://fr.github.com/hfanieng/nowplaying_rb_blt_udp)
- rekordbox imports play histories only from USB or SD in EXPORT mode. — [rekordbox FAQ](https://rekordbox.com/en/support/faq/operation-hints-7/)
- Lexicon's History and its iOS and Android app sit in its paid tiers. — [Lexicon pricing](https://lexicondj.com/pricing)

### Inferences
- Mixgraph already ships, on a phone, the core loop Another Round plans: next-track suggestions, transition ratings feeding back into suggestions, session history, plain-language transition notes and rekordbox import. Any claim that this loop is unprecedented would be false as of December 2026.
- Mixgraph's learning appears to be pooled across DJs ("tuned against transitions rated by real DJs") with personal ratings on top. The listing does not say whether one DJ's ratings change only that DJ's suggestions or everyone's.
- Mixgraph's catalogue and genre list are electronic, and off-catalogue tracks fall back to BPM and key. For a Latin open-format library, a large share of tracks would likely get only that basic scoring (inference from the genre list; not tested).
- Beat Link Trigger depends on Pro DJ Link players on a network. A laptop running rekordbox with a USB controller such as the DDJ-FLX4 would likely not expose that feed. This is inference, not verified.

### Gaps
- No user reviews of Mixgraph were found (too few App Store ratings to display). Usage and traction are unknown beyond the 11,983 rated transitions the site claims.
- PulseDJ's pricing, platforms and how it reads history files were not verified on an official page.
- 1001Tracklists' app, Serato Live Playlists and Pioneer's front-of-house "Stagehand" app were not researched within the call budget.

## 5. Startups and education apps (2023-2026): DJ copilots, next-track AI, transition coaching

### Takeaway
A wave of small 2025-2026 apps sits right around Another Round's feature set. Harmovio is an AI
copilot DJ app with DDJ-FLX4 support and an AI coach. Transition Finder computes BPM, semitone
and key changes for two tracks. Studio.com's "Zero to Hero" offers lessons and feedback on
uploaded transitions. Mixgraph, Djoid and PulseDJ are covered above. None has public funding or
traction figures. The funded music-AI companies (Hook, Aimi, Mozart AI, Tamber) make remixes,
generative music or production tools, not DJ copilots.

### Cited Findings
- **Harmovio** ("AI DJ & Music Mixer", Harmovio Inc.) is a full DJ app for iPhone, iPad and Mac that requires iOS, iPadOS or macOS 27. Manual mixing is free. **Assist** gives AI suggestions for the next track and "how to transition", with the DJ deciding. **Auto** picks tracks and performs the transitions. **Academy** offers AI DJ coach lessons ("Know Your Controller", "Your First Mix") with a 3D controller view. It integrates DDJ-SB2, DDJ-FLX2 and **DDJ-FLX4**. In-app purchases: Pro $9.99, Max $14.99. Rated 4.8 from 4 ratings. Version 3.0 is dated Oct 22; earlier versions date from November 2025. No rekordbox integration is mentioned. — [App Store, accessed 2026-12-02](https://apps.apple.com/us/app/id6752530143)
- **Transition Finder – Learn DJ** (by "Rebels", free) "finds every way you can transition two tracks together for your DJ gear". It gives a harmonic compatibility score plus the BPM adjustment, semitone shift and key change needed, and promises "precise, actionable instructions". It runs on iPhone and Mac; version 2.0 is dated Apr 10, version 1.1.0 is from 2024-06-26, and it has too few ratings to show. — [App Store](https://apps.apple.com/us/app/-/id6504779282)
- **Studio.com "Zero to Hero" DJ app** has "10+ hours" of lessons from DJ Carlo. Users upload mixes and transitions for feedback on timing, technique and song selection, partly through an AI coach and partly through personal video feedback. It works with rekordbox, Serato, djay and VirtualDJ. It is capped at 100 students at a time; no price shown. — [studio.com/apps/dj, © 2026](https://studio.com/apps/dj)
- **DJ Companion** (Flacotech SL, free, © 2026) is a beginner practice app (microphone BPM detection, pitch fader, EQ, cue practice; "NOTHING is AUTO-SYNC"). Despite the name, it has no rekordbox link, suggestions or history. — [App Store](https://apps.apple.com/app/id6760940944)
- **Hook** (AI remix and mashup app) raised a $10M Series A led by Khosla Ventures, with DJ KSHMR among its backers (round date not verified). **[S]** — [Music Business Worldwide](https://www.musicbusinessworldwide.com/ai-remix-startup-hook-secures-10m-in-series-a-led-by-khosla-ventures)
- **Aimi** (generative music) raised a $20M Series B. **Mozart AI** (AI DAW) raised a $6M seed led by Balderton on 2026-02-11. Neither is a DJ copilot. **[S]** — [MBW, Aimi](https://www.musicbusinessworldwide.com/ai-powered-music-platform-aimi-raises-20m-in-series-b-funding-round); [tech.eu, Mozart AI](https://tech.eu/2026/02/11/mozart-ai-secures-6m-to-develop-ai-tools-for-music-creation/)
- Earlier attempts at next-track suggestion include Kado, which suggested tracks "based on thousands of DJ sets" (DJ TechTools, 2016-12-06), and a Traktor auto-next-song tool (DJ TechTools, 2015-11-09). Both are known from headlines only; their status is unknown. **[S]** — [DJ TechTools, Kado](https://djtechtools.com/2016/12/06/kado-suggest-tracks-based-thousands-dj-sets/); [DJ TechTools, TraktorAutoNextSong](https://djtechtools.com/2015/11/09/traktorautonextsong-traktor-track-recommendations/)

### Inferences
- Next-track suggestion from crowd data has been tried since at least 2015-2016 (Kado, GeniusDJ). It survives as a feature inside VirtualDJ rather than as a standalone business, which is weak evidence that standalone next-track apps struggle to monetise.
- The education layer (Harmovio Academy, Studio.com) teaches controller skills generically, and Transition Finder gives numbers for a pair. None found joins the two: steps for a specific pair of songs, on the DJ's specific controller, with the reason.
- Every new entrant prices at about $8 to $15 a month or a similar one-time unlock, and none shows meaningful traction yet (four ratings, or "not enough ratings").

### Gaps
- No funding, revenue or user numbers were found for Mixgraph, Djoid, PulseDJ, Harmovio or Transition Finder.
- AlphaTheta's own DJ education offerings (e.g. Pioneer DJ tutorials for the DDJ-FLX4) were not researched.
- Hook's current product status and round date were not verified.

## What this means for Another Round

### Takeaway
Most single features are already covered somewhere. Song-to-song compatibility lists ship in
rekordbox, djay, VirtualDJ, Mixed In Key and Lexicon. A library similarity map exists in Djoid.
A phone app that suggests next tracks, takes transition ratings and explains transitions in plain
words exists in Mixgraph. What no product found combines is: an iPad companion that reads the
DJ's own rekordbox library and plays no audio; a persistent, DJ-owned genre map with drawn
transition lines; recipes for a specific pair of songs on the DJ's own controller (DDJ-FLX4),
with the reason; a version graph linking remixes, edits and mashups to the songs inside them;
and a Latin open-format focus.

### Cited Findings (feature-by-feature coverage)

| Another Round feature | Already covered by | How close |
|---|---|---|
| 2D map of every owned song | Djoid Scatter Map (similar tracks close, lasso to playlist) — [Evermix](https://evermix.fm/blogs/2026/djoid-changed-how-we-prep-sets); Mixgraph's Camelot wheel and harmonic path finder (a key wheel, not a library map) — [mixgraph.io](https://mixgraph.io) | Partial. No product found with genre bubbles around a colour wheel or positions the DJ drags and keeps |
| Lines between songs that mix well | rekordbox Track Suggestion and Related Tracks — [rekordbox FAQ](https://rekordbox.com/en/support/faq/operation-hints-7/); djay Match — [djay manual](https://help.algoriddim.com/user-manual/djay-ios/mixing-basics/match); VirtualDJ GeniusDJ — [manual](https://virtualdj.com/manuals/virtualdj/interface/database/geniusdj); MIK 12 Pro Dynamic Playlist and Mashup finder — [MIK](https://mixedinkey.com/pro); Lexicon Mixable Tracks — [Lexicon](https://lexicondj.com/pricing); Mixgraph "everything that mixes out of it, scored" — [mixgraph.io](https://mixgraph.io) | Fully covered as lists and scores. Drawn as a persistent graph only partly (Djoid graph playlists) |
| Step-by-step recipe for two specific songs, with the reason | Mixgraph "mixing notes" and "explains itself in plain words" — [App Store](https://apps.apple.com/us/app/id6762545406); Transition Finder's BPM, semitone and key changes — [App Store](https://apps.apple.com/us/app/-/id6504779282); Harmovio Assist "how to transition" — [App Store](https://apps.apple.com/us/app/id6752530143); rekordbox Mix Point Link (where, not how) — [FAQ](https://rekordbox.com/en/support/faq/mixpoint-link-7/) | Partial. None found gives controller-specific steps (FLX4 knobs and buttons) per song pair |
| Play mode: a few next options from the playing song | rekordbox Track Suggestion; Mixgraph Live Mode with energy direction; Harmovio Assist; VirtualDJ LiveFeedback (sources above) | Covered as a list. The branching-lane presentation is a UI choice, not a moat |
| "Last played" shown on suggestions | rekordbox and Lexicon keep histories; Mixgraph has session history (sources above) | History exists. No product was found that shows last-played on each suggestion (not confirmed absent) |
| Learns from every play plus a one-tap "worked or rough" | Mixgraph "transition ratings that feed future suggestions" — [App Store](https://apps.apple.com/us/app/id6762545406); VirtualDJ and PulseDJ learn from crowd plays; rekordbox learns only cue tendencies | **Covered by Mixgraph** for electronic music on iPhone. Personal-only learning from the DJ's own rekordbox history is not documented anywhere |
| Versions (remix, edit, mashup) linked to the songs inside them | Not found. MIK saves mashup pairs ("Favorite Mashups") — [MIK](https://mixedinkey.com/pro); Lexicon and Crate Hackers find duplicates — [Lexicon](https://lexicondj.com/pricing), [Crate Hackers](https://cratehackers.com) | **Gap.** No composition-to-version model found |
| iPad companion beside rekordbox that plays no audio | rekordbox for iPad is itself a DJ app — [rekordbox iOS FAQ](https://rekordbox.com/en/support/faq/ios/); Mixgraph is iPhone, Android and web — [mixgraph.io](https://mixgraph.io); Beat Link Trigger needs Pro DJ Link hardware — [GitHub](https://github.com/brunchboy/beat-link-trigger) | **Gap** for iPad with a rekordbox laptop and a USB controller |
| Latin open-format genres (merengue, salsa, reggaeton, trap, old and new school) | Mixgraph lists only electronic genres — [mixgraph.io](https://mixgraph.io); Beatsource, the open-format and Latin store, is being absorbed into Beatport — [Digital DJ Tips](https://www.digitaldjtips.com/its-official-beatsource-is-merging-into-beatport/); djay and rekordbox users complain that matching ignores genre — [Algoriddim community](https://community.algoriddim.com/t/full-blown-match-feature-like-related-tracks-in-rekordbox/23883?page=2) | **Gap.** No tool found tuned to Latin open-format transitions |

### Inferences
- **Already covered; do not pitch as novel:** compatibility by key, BPM and energy; next-track lists; automatic transitions; prompt-built playlists; a library similarity map; a rating loop that feeds suggestions (Mixgraph).
- **The real gap:** (1) recipes for a specific song pair, specific to the controller, with the reason, for someone learning on a DDJ-FLX4; (2) a version graph, where a mashup or edit is a file that contains songs and searching a song finds every version; (3) learning that is personal and local, built from the DJ's own rekordbox plays and one-tap ratings rather than crowd data; (4) Latin open-format genre and tempo awareness, where most tools are tuned to electronic music; (5) an iPad second screen that reads rekordbox and never plays audio, which keeps it out of the DJ-software war.
- **What a recruiter or product reviewer would see as differentiated:** a clear competitive read (naming Mixgraph, Djoid, rekordbox Track Suggestion and djay Match, and conceding what they already do) followed by a narrow wedge they do not serve: the Latin open-format beginner on a Pioneer controller who wants to learn, not be replaced. Respecting rekordbox (read-only, a companion, never a rival) and keeping data local are product decisions a reviewer can follow. The data model (songs and versions as separate entities, the DJ's map positions never overwritten) is the most technically distinctive piece and the hardest for list-based competitors to copy quickly.
- **Risk to state openly:** the "learns from you" loop is not unique. Mixgraph shipped a version of it in 2026. The defensible part is the personal, Latin, controller-specific layer, not the loop itself.

### Gaps
- No hands-on testing of any product was done. Every capability above is as described by vendors, listings or reviewers.
- Whether Mixgraph's ratings personalise per DJ or only tune a global model is not stated.
- Djoid's pricing, platforms and whether map positions persist or can be edited are unknown.
- Whether rekordbox lets users save their own track pairs (the "pairing" users praise) could not be confirmed from an official page.
