# DJ practice and DJ interfaces: what research says, tested against Another Round's premises

Research notes, 2026-12-02. Scope: HCI, ethnography and musicology of how DJs organize music, pick the next track and learn; DJ interface research; recommender UX for creative work; Latin, open-format and party DJs.

How to read these notes:
- **Read in full** (full text extracted and read): Ahmed, Benford & Crabtree, CHI 2012; Pfadenhauer, FQS 2009; Heller & Borchers, NIME 2014; Spagnolli et al. (preprint of the CHI 2020 paper); Thompson, JMTE 2012; Kim et al., ISMIR 2020; Williams et al., TIME 2025; Millecamp et al., IUI 2019 (abstract, method and key results).
- **Abstract or secondary only**: everything else, flagged inline as "(abstract only)" or "(secondary)".
- **Foundational (pre-2015)** work is flagged with its year. Most DJ ethnography is 2006 to 2014 and studies electronic dance music (EDM) club DJs, not Latin open-format DJs. That bias runs through every section.

---

## 1. How DJs organize and remember music, and how they choose the next track (planned versus improvised)

### Takeaway
The best-documented unit of DJ organization is the **crate**: a working subset of about 30 tracks taken from the whole library for one gig. It often holds partial orderings ("sections" of tracks the DJ knows mix together) that act as a safety net, and the DJ improvises from it in response to the crowd. DJs sort and choose by tempo first, then key, "energy", bass and genre or label metadata. They keep a running read of the crowd under heavy attention load. No study I found shows DJs holding a 2D spatial map of their library. The "web of what goes into what" has partial support: DJs keep known-good chains as fallbacks.

### Cited Findings
**Ahmed, Benford & Crabtree, "Digging in the Crates: An Ethnographic Study of DJs' Work", CHI 2012** (read in full; foundational, 2012). [PDF](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf), [DOI](https://doi.org/10.1145/2207676.2208314)
- Method: ethnomethodological fieldwork with experienced UK EDM "DJ/producers", observed at home, in the studio and at gigs, then follow-up interviews. They followed three DJs to three events in one UK city and one DJ to gigs in two European cities. Wedding and function DJs were explicitly excluded. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- The DJ's work has four parts: **collecting, preparing, performing, promoting**. Earlier HCI work had looked almost only at performing. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- A crate is a sub-collection of the archive compiled for one performance. It may be built weeks or hours before the gig. Vinyl DJs often pack the bag in the order they plan to play and change that order during the set. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Digital DJs could in principle search their whole library live, but in practice choosing from a large collection mid-set overwhelms them. So they build folder crates about the size of a record bag. One DJ loads about 30 tracks and does not deviate from them. DJs say a crate is not the same as a playlist. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- The authors say the crate matters for three reasons. (1) It cuts live selection down to a manageable size. (2) It holds partial sub-orderings that frame the performance. (3) It is a safety net: the DJ improvises above it and falls back on the pre-set order when things go wrong. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Known-good chains exist. One DJ keeps four garage tunes at the same tempo next to each other in the crate as a planned "section", so that when something goes wrong he can see at a glance a run he knows he can mix. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Ordering criteria: BPM first (one DJ allows roughly 5 to 6 BPM either way and thinks of tempo before musical content), then key, rhythmic style, genre and "energy". Energy is hard to define but central to pacing, for example playing something less upfront before a "banger". Bass was named as a key selection criterion. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- When buying, DJs value store metadata on key and tempo for predicting what will mix with what they own, such as finding a dub in the same key to bridge two vocal house tunes. One DJ warned that this metadata can mislead. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Crate-digging filters are visual and contextual: label, era, credited drummers, cover art. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Live selection is far more fluid than the crate implies and is driven largely by the crowd. Signals include cheering, hands in the air, and people getting tired, thirsty or leaving to smoke. The DJ tries to keep a core presence on the floor. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Slot and time matter. A warm-up DJ holds back the big tunes and never plays the headliner's. Heavier tracks are saved for later in the night. The first records double as a sound check. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- In EDM clubs requests are rarely granted. DJs often hide track names, for example by renaming files to their BPM so Serato does not display the title. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- The authors call the feedback loop from the floor central to the craft. Online channels fail to supply negative feedback: a chat room tells you when people like something, never when they don't. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Their design proposals: "customisable crates" grouped by tempo and key, with partial sub-orderings tied to fallback positions (technical failure, expected crowd response); recommenders based on what is already in the DJ's crate (B-sides, remixes), not on shopping-style popularity; separate "front" (public) and "back" (private) metadata. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)

**Gates, Subramanian & Gutwin, "DJs' perspectives on interaction and awareness in nightclubs", DIS 2006** (abstract only; foundational, 2006). [Record](https://www.sciweavers.org/node/107660), [DOI](https://doi.org/10.1145/1142405.1142418)
- Interview study with club DJs; search indexes quoting the abstract give eleven DJs from several cities. DJs collect a wide range of information about their crowds and use it to plan and shape the night. They gather visual information about the audience well despite poor lighting and a heavy load of selecting and mixing. They were skeptical of technology that gives crowds more control over the music. — [sciweavers abstract](https://www.sciweavers.org/node/107660); [Semantic Scholar record, 48 citations](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1145/1142405.1142418?fields=title,abstract,tldr,year,venue,citationCount)

**Pfadenhauer, "The Lord of the Loops: Observations at the Club Culture DJ-Desk", FQS 10(3), 2009** (read in full; foundational, 2009). [Article](https://qualitative-research.net/index.php/fqs/article/download/1338/2820?inline=1)
- A German club DJ's preparation is loose: he gathers information on the event, line-up, slot and expected crowd, then picks records only roughly. The set itself is improvised. — [Pfadenhauer 2009](https://qualitative-research.net/index.php/fqs/article/download/1338/2820?inline=1)
- Records sit in distinctive new sleeves so he can identify them at a glance within seconds. During the set he flips through the whole selection and swaps records. — [Pfadenhauer 2009](https://qualitative-research.net/index.php/fqs/article/download/1338/2820?inline=1)
- The DJ is both **artist** (carrying out his own idea of party music) and **service provider** (answering the crowd's diffuse, unpredictable wants). Pfadenhauer argues only that mix makes a "good" party. — [Pfadenhauer 2009](https://qualitative-research.net/index.php/fqs/article/download/1338/2820?inline=1)

**Butler, *Playing with Something That Runs*, Oxford UP, 2014** (secondary). Treats DJ and laptop performance as real-time improvisation with prerecorded material. — [OUP](https://academic.oup.com/book/10424/chapter/158245998)

**Large-scale data on real DJ mixes (EDM-heavy):**
- Kim et al., ISMIR 2020 (read via ar5iv): 1,557 mixes from 1001Tracklists, 13,728 unique tracks, 20,765 transitions, mostly House and Trance. 86.1% of played tracks were tempo-adjusted by less than 5% and 94.5% by less than 10%. Only 2.5% were key-transposed, almost all by one semitone. Transition lengths peak at multiples of 32 beats (phrases). When different DJs play the same track, 23.6% of cue-point pairs match exactly, 40.4% fall within 4 beats and 86.2% within 16 measures. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267); [data and code](https://mir-aidj.github.io/djmix-analysis)
- Kell & Tzanetakis, ISMIR 2013 (abstract only; foundational): in EDM mixes, timbre appears to be an important factor in selecting and ordering tracks, and order matters. — [ISMIR 2013](https://archives.ismir.net/ismir2013/paper/000210.pdf)
- Williams et al., TIME 2025: DJs choose from their own curatorial interests and the mix context. Sequencing balances transition compatibility against longer goals, such as easing energy after several high-tempo tracks. Most automated systems reduce selection to "mixability" (tempo, rhythm, harmony). No public corpus of mixes with audio and track labels exists for modeling long-term goals. — [Williams et al. 2025](https://drops.dagstuhl.de/storage/00lipics/lipics-vol355-time2025/html/LIPIcs.TIME.2025.20/LIPIcs.TIME.2025.20.html)

**Practitioner and vendor sources (low evidential weight):**
- A library-tool vendor says, from interviews with 40+ semi-pro DJs, that DJs spend about 5 hours of prep per hour played and that one DJ regularly played about 500 of 2,500 tracks. It also advises building gig crates from energy and key tags. The underlying study is unpublished; treat these as marketing figures. — [DaJent](https://www.dajent.co/blog/how-to-organize-dj-music-library/)
- An informal test found that of 57 track pairs Spotify metadata labelled same-key, the author's DJ software agreed on only 25. Key metadata disagrees across tools. — [Northwestern MSiA blog](https://sites.northwestern.edu/msia/2020/07/13/finding-harmonic-connections-in-my-dj-music-library)
- Rekordbox's "Related Tracks" view filters the library by rules (same BPM, key, genre, artist), and many DJs use it as a suggestion panel. — [DJ.Studio blog (vendor)](https://dj.studio/blog/dj-software-ai-music-suggestions)

### Inferences
- "Crate plus known-good sections plus live improvisation" is the most consistent picture across Ahmed 2012, Pfadenhauer 2009 and Gates 2006. A tool that holds known-good pairs and short chains, and shows them when the plan breaks, matches documented practice. A tool that plans the whole set does not.
- The evidence supports DJs reasoning about **relations between tracks** (tempo window, key, energy, "this dub bridges these two"). It does not show they think of the library **spatially**. The 2D map is a design hypothesis, not a documented mental model.
- Recognizing records "at a glance" by sleeve (Pfadenhauer) and digging by cover art (Ahmed) point to visual identity mattering for fast recognition. That supports covers on every song.
- The Kim 2020 numbers come from House and Trance mixes. Latin open-format sets cross genres with very different tempos, so small tempo adjustments and 32-beat blends may not describe them. This is unverified for his genres.

### Gaps
- I could not open the full text of Gates et al. 2006. Its specific design guidelines and its findings on planning versus improvisation are therefore missing.
- I found no study of how DJs use color tags, star ratings or cue-point labels in Rekordbox, Serato or Traktor. Only vendor blogs cover this.
- I found no peer-reviewed listening test showing that key-compatible ("harmonic") suggestions beat other criteria. [MusicRadar](https://musicradar.com/news/harmonic-mixing) reports a general sense that key is only one criterion among many.
- I did not access *DJ Culture in the Mix* (Attias, Gavanas & Rietveld, eds., 2013) or Fikentscher's *You Better Work!* (2000). Thompson 2012 cites Fikentscher as one of the few detailed accounts of DJ practice ([Thompson 2012](https://eprints.leedsbeckett.ac.uk/id/eprint/2047/)).

---

## 2. DJ interface design research: novel and touch interfaces, track visualization, glanceability, next-track suggestion and how DJs react

### Takeaway
Attention is the scarce resource in the booth. Three quarters of surveyed DJs dislike switching their eyes between screen and hardware, and "Serato face" (staring at the laptop instead of the crowd) is a named problem. Touch and tabletop DJ interfaces work for club and radio DJs on selection-type tasks but lose to physical controls for hands-on mixing. DJs are ambivalent about automation: they accept help with chores and guard selection and transitions as the core of their identity. Recent AI DJ systems claim near-human transitions in blind tests, but a 2025 review says no system yet matches human DJs. That conflict is open.

### Cited Findings
**Glanceability and split attention**
- Heller & Borchers, NIME 2014 (read in full): 20 forum DJs answered a survey (average 9 years DJing, 4 with digital vinyl systems). 75% were bothered by looking back and forth between computer screen and turntable. Projecting track info onto the vinyl was well accepted (68% would perform with it). In a lab study with four professional DJs, the projection did **not** reduce how often they glanced at the laptop: participants did it by habit, and one stared at the laptop even when playing plain vinyl. The paper names the phenomenon "Serato face" and cites hardware ("Lupa") designed to minimize looking at the laptop. The red flash when a track is within 30 seconds of ending was a participant request. — [Heller & Borchers 2014](https://hci.rwth-aachen.de/publications/heller2014b.pdf); [NIME record](https://nime.org/proc/nime2014_fheller/); [DiskPlay project](https://www.hci.rwth-aachen.de/diskplay)
- Gates et al. 2006: DJs gather visual cues on the crowd despite poor light and a heavy selecting-and-mixing load (abstract only). — [sciweavers](https://www.sciweavers.org/node/107660)
- Commercial practice: djay shows a full-track overview waveform for structure plus a zoomed, scrolling waveform colored by active frequency range. — [Algoriddim manual](https://help.algoriddim.com/user-manual/djay-ios/mixing-basics/waveforms)

**Touch, tabletop and mobile DJ interfaces**
- Lopes, Ferreira & Pereira, NIME 2011 (abstract and secondary; foundational): a multitouch tabletop DJ app built with DJ consultants, compared with traditional, virtual and hybrid setups by 10 DJs. It cut task time compared with virtual (mouse) setups and suited club and radio DJs. It failed scratch DJs' mental model for lack of haptic feedback. — [NIME 2011](https://nime.org/proc/nime2011_lopes/); [PDF](https://zenodo.org/records/1178093/files/nime2011_367.pdf)
- Heller & Borchers, reviewing that line of work: participants in another multitouch study were interested but took longer to finish the mixing task. Scratch DJs preferred turntables and digital vinyl for haptic control. — [Heller & Borchers 2014](https://hci.rwth-aachen.de/publications/heller2014b.pdf)
- Earlier HCI DJ prototypes cited by Ahmed et al. (not read): Beamish, MacLean & Fels, D'Groove haptic turntable (CHI 2004); Andersen, Mixxx (CHI 2005 EA); Slayden et al., DJammer "air-scratching" (CHI 2005 EA); Bryan & Wang, "Two Turntables and a Mobile Phone" (NIME 2011); Cliff, hpDJ, automated DJ with floor feedback (2006). — [Ahmed et al. 2012 reference list](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Laursen & Goto (ACM MM 2014, title and one line only): a multi-touch DJ interface with remote audience feedback, motivated by the direct and indirect communication between DJ and audience. — [PDF](https://staff.aist.go.jp/m.goto/PAPER/ACMMM2014laursen.pdf)

**Automation, sync and deskilling**
- Spagnolli et al., CHI 2020 (read the arXiv preprint): 7 face-to-face interviews, a survey of 102, then 25 DJs and VJs reacting to automated visual-sync software. Four controversies came up: whether software helps or hurts creativity; whether an automated performance can be art; whether intuitive software is professional or for beginners; whether automation shrinks or grows the job market. One DJ defined the DJ as the person who makes the shift between pieces seamless and regretted that software now does it automatically. Others argued that what matters is the result. — [arXiv preprint](https://arxiv.org/pdf/1807.11322); [CHI 2020](https://dl.acm.org/doi/fullHtml/10.1145/3313831.3376463)
- Montano, *Popular Music* 2010 (abstract and secondary; foundational): as audiences see DJs use tools other than vinyl, their idea of what DJ skill is shifts. Visible manipulation of vinyl had been how crowds read skill. — [Cambridge](https://resolve.cambridge.org/core/journals/popular-music/article/abs/how-do-you-know-hes-not-playing-pacman-while-hes-supposed-to-be-djing-technology-formats-and-the-digital-future-of-dj-culture/824BCD63CE7AEF2E6B463C10D5043788)
- Farrugia & Swiss, *JPMS* 2005 (secondary; foundational): a Detroit-techno mailing-list debate over Final Scratch was about value and about changing definitions of the DJ's work. — cited in [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf) and summarized in [Maloney & Schofield 2021](https://eprints.whiterose.ac.uk/181660/1/23257962.2021.pdf)
- Moriaty & Kehagia, *Dancecult* 2025 (introduction only): Final Scratch and CDJs split communities over authenticity and automation. Looping, cueing and real-time processing hide visible effort and fuel those debates. — [PDF](https://hira.hope.ac.uk/id/eprint/4826/1/4-FAT-1305-MoriatyKehagia.pdf)
- A *Dancecult* roundtable asks what automated sync means for DJing. One contributor frames it as playing an instrument versus pressing play on a software jukebox. — [Dancecult, "Off the Record"](https://distantreader.org/stacks/journals-ojs/dancecult/dancecult-319.htm). Practitioner counterpoint: DJing is about playing the right music for the people in front of you, so beginners may use sync. — [Digital DJ Tips](https://www.digitaldjtips.com/new-to-djing-sync/)

**Machine next-track selection and transitions, state of the art**
- Williams et al., TIME 2025: most automatic DJ systems are rule-based (crossfades, 3-band EQ, loops, echo-outs). The one notable neural approach performed only on par with rules. "So far, no automatic DJ transition generation system has matched the performance of human DJs." Citing Hawkins 2013, predictable rule-based transitions are more likely to be spotted as computer-made and judged negatively. — [Williams et al. 2025](https://drops.dagstuhl.de/storage/00lipics/lipics-vol355-time2025/html/LIPIcs.TIME.2025.20/LIPIcs.TIME.2025.20.html)
- Contradicting the review, in part: DJustify (Hsu et al., arXiv, 24 Oct 2026, submitted to ICASSP 2027; abstract only). An LLM reason, propose, verify and repair loop chooses the next track, cue points and technique for vocal-heavy pop. In blind listening tests it beat baselines, mostly through cue placement. Set-level "story" and transition ratings showed no measurable gap from a human DJ. An acoustic checker mainly catches rare audible errors such as cut vocals. — [arXiv 2610.33434](https://arxiv.org/abs/2610.33434). It is a preprint with a narrower task (pop, rated listening), so the two claims are not directly comparable.
- DJ AI-adoption interview study, venue and sample unconfirmed (search summary only): DJs value AI for workflow chores such as track organization and stems but protect the human-driven parts of the craft. — [CSU ScholarWorks](https://scholarworks.calstate.edu/downloads/v405sm17p) (could not open; 403)

### Inferences
- An iPad beside the laptop adds a **third** place to look (laptop, controller, iPad), on top of the crowd. Heller & Borchers suggest that moving information does not by itself change habitual gaze. The iPad has to earn each glance by showing something the laptop doesn't (what's next, what worked before), and it needs to be readable in a fraction of a second.
- Touch is supported for **selection** (choosing, marking) and is weaker for continuous **mixing** control. Another Round leaves all mixing to the controller and Rekordbox, which is the side of the evidence where touch performs well.
- The deskilling debate centers on visible effort and on who makes the transition. A tool that suggests options and coaches transitions, while the DJ still selects and mixes, sits on the side most DJs in these studies accept.

### Gaps
- I found no study of a **second-screen** companion app beside DJ software, which is Another Round's form factor, and no field study of tablets in a dark booth.
- I found no study of how DJs react to **next-track recommendations** specifically: trust, override rates, deskilling worry. The closest is Spagnolli et al. on visual automation. The CSU interview study could not be opened.
- I found no research on phrase-colored waveforms (Rekordbox's phrase analysis) or on beat-synced visual cues for DJs. Phrase colors are known only from product documentation, which I did not check here.

---

## 3. Learning the craft: how DJs build skill, feedback, reviewing sets, and self-tracking

### Takeaway
DJs learn mostly informally: listening and copying, long hours of solitary practice (sometimes with explicit goals), small peer groups, an older sibling or friend as mentor, and online tutorials. In music generally, deliberate practice matters but explains only part of the variation in skill (about 21% in one meta-analysis, disputed). Self-evaluation alone helps little and is inaccurate in novices; it works better paired with a model performance and with recordings. A personal-informatics view (collect, reflect, act) fits the "it learns" idea. Its main warning is that friction at the collection stage carries into every later stage.

### Cited Findings
- Thompson, *Journal of Music, Technology & Education* 2012 (read in full; foundational): interviews with nine electronic musicians (DJs, turntablists, hip-hop and dance producers). Five modes of learning: (1) listening and copying records; (2) **solitary practice**, the most prominent, with some setting explicit goals, such as mastering one scratch technique within a week; (3) learning in a group of friends; (4) apprenticeship, usually under an older sibling or friend, who gives immediate feedback; (5) materials, increasingly YouTube tutorials and forums for younger DJs. As skill grows, solitary practice dominates. — [Thompson 2012](https://eprints.leedsbeckett.ac.uk/id/eprint/2047/)
- "Sensilisation", *Management Learning* 2022 (abstract only): an autoethnography of learning to DJ plus interviews with 36 women DJs and producers. It frames DJ skill as sensory knowledge built through social convention. — [Portsmouth research portal](https://researchportal.port.ac.uk/en/publications/feeling-your-way-as-an-occupational-minority-the-gendered-sensili/)
- Drake Music, report on disabled DJs (secondary): learners use manuals, online resources, in-person teaching and self-teaching. Many found hands-on in-person teaching most effective and some found manuals overwhelming. — [Drake Music](https://www.drakemusic.org/?p=13236)
- A *Dancecult* 2016 study compared sensorimotor synchronization in 21 people: trained musicians, informally trained DJs and non-musicians (abstract only; results not read). — [White Rose eprints](https://eprints.whiterose.ac.uk/98781/)
- Deliberate practice: Macnamara, Hambrick & Oswald 2014 (157 effect sizes, N > 11,000) estimate it explains about 26% of performance variance in games, 21% in music, 18% in sports. — [PubMed](https://pubmed.ncbi.nlm.nih.gov/24986855/). Contested: Platz et al. 2014 find r = 0.61 on a stricter set of 13 music studies (N = 788) and object to the "variance explained" framing. — [Frontiers](https://dx.doi.org/10.3389/fpsyg.2014.00751); [Hambrick et al. reply](https://pmc.ncbi.nlm.nih.gov/articles/PMC4101876)
- Self-evaluation and self-recording: in Hewitt's study of junior-high instrumentalists (dissertation 2000; foundational), students given a model plus self-evaluation improved more in tone, accuracy and interpretation than those who self-evaluated without a model. — [Arizona repository](https://repository.arizona.edu/handle/10150/289182). Later work found weak or null effects of self-evaluation alone, partly because students judge themselves inaccurately. Accuracy improves with age. A 2025 piano study found only a small, non-significant gain. — [Frontiers 2025](https://frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2025.1568021/full). Palese & Duke argue recordings let learners check whether what they intended matches what happened. — [Palese & Duke](https://cml.music.utexas.edu/sites/default/files/documents/paleseduke2022.pdf)
- Personal informatics: Li, Dey & Forlizzi, CHI 2010 (foundational) model self-tracking in five stages: preparation, collection, integration, reflection, action. Barriers in early stages cascade into later ones. Their guidelines include balancing automation with user control. — [Li et al. 2010](https://courses.cs.washington.edu/courses/cse440/15au/readings/PersonalInformatics-Li2010.pdf)
- Practice-tracking analogues: PracLog is an open-source practice diary built for research on how conservatoire pianists practise. It follows Zimmerman's self-regulated learning cycle and exports JSON. — [PracLog](https://github.com/akiho-suzuki/PracLog). A Stanford student design project found that tasks and social support were not enough without a sense of progress, so it added progress tracking (student work; weak evidence). — [half step](https://hci.stanford.edu/courses/cs147/2017/au/projects/education/halfstep/file/assign5-writeup.pdf)
- Ahmed et al.: DJs value feedback that includes what did not work, and that is the hardest signal to collect. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)

### Inferences
- A one-tap "worked or rough" is a cheap collection step, which Li et al. would call the right place to cut friction. It also captures the negative signal Ahmed et al. say DJs lack.
- Self-ratings from a beginner are likely noisy (Hewitt line of work). The learning loop gets stronger if each rating sits next to a **reference**: a recording of the moment, or a "model" transition (how a better DJ did the same pair, or his own best version). Stats on self-ratings alone may mislead.
- Thompson's DJs set themselves small, named practice goals. "What to practice" output is best framed as one concrete, bounded drill (this transition, this technique), not a score.

### Gaps
- I found no controlled study showing that DJs who review their own recorded sets or play logs improve faster. The evidence that reviewing your own history helps comes from instrumental pedagogy and is mixed.
- I found no academic evaluation of DJ-education apps or courses. Vendors make claims; I found no data.
- I did not find research on DJ-specific deliberate practice (what an expert drill for transitions looks like).

---

## 4. Recommender UX for creative professionals: explanations, provenance, control, the human in charge

### Takeaway
People use an imperfect algorithm far more readily when they can modify its output, even slightly. Explanations help some users and hurt others: in music recommendation they raised confidence for people low in "need for cognition" and could lower it for people high in it. Domain experts (higher musical sophistication) respond differently to controls. Standard human-AI guidelines recommend showing why the system acted, supporting correction and learning from the user over time. DJs add their own constraint: they prize rarity and their own judgment over popularity.

### Cited Findings
- Dietvorst, Simmons & Massey, *Management Science* 2018: people were far more likely to use an imperfect forecasting algorithm when allowed to adjust its forecasts, even slightly. They were also more satisfied, more tolerant of its errors and performed better. — [Penn repository](https://repository.upenn.edu/marketing_papers/389)
- Millecamp, Htun, Conati & Verbert, IUI 2019 (read abstract, method and key results): a Spotify-based recommender with and without explanations (bar charts comparing a song's attributes with the user's preference sliders, plus a scatter plot); within-subject, N = 105 MTurk users. Explanations raised confidence for low need-for-cognition users and could **lower** it for high need-for-cognition users. There were main effects of visualization literacy and musical sophistication. — [KU Leuven Lirias](https://lirias.kuleuven.be/retrieve/525282)
- Jin, Tintarev & Verbert, RecSys 2018 (abstract only): between-subjects, N = 240, eight combinations of three user controls in a music recommender, measuring cognitive load and acceptance across personal characteristics. — [TU Delft repository](https://repository.tudelft.nl/record/uuid:712eedb8-60dd-46f1-85c1-dd788e651e5d). A journal extension reports that musical sophistication shaped acceptance under different controls (search summary; not opened). — [DOI](https://doi.org/10.1007%2Fs11257-021-09304-9)
- Afchar et al., *AI Magazine* 2022 (abstract): music recommenders combine collaborative and content-based parts, which makes surprising recommendations hard to explain. Explainability supports trust and "forgiveness" of errors. — [arXiv](https://arxiv.org/abs/2201.10528)
- Amershi et al., CHI 2019: 18 human-AI interaction guidelines, grouped by phase: initially, during interaction, when wrong, over time. They were validated with 49 design practitioners against 20 AI products. The authors say the guidelines are not a checklist. — [Microsoft Research](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/). (I did not verify the exact wording of individual guidelines.)
- Ahmed et al. 2012: DJ recommenders should work from the DJ's own crate and the metadata DJs value (tempo, key, label, era, artwork), and should value rarity over popularity. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Gates et al. 2006: DJs were skeptical of technology that gives crowds control over the music (abstract only). — [sciweavers](https://www.sciweavers.org/node/107660)
- Spagnolli et al. 2020: DJs and VJs argue over whether automation can be art and over intuitive tools as "for beginners". Positions are ambivalent, not simply for or against. — [arXiv preprint](https://arxiv.org/pdf/1807.11322)

### Inferences
- Reordering, pinning or dismissing a suggestion is the kind of "slight modification" that Dietvorst links to higher use of imperfect algorithms. A one-tap "not this" on a lane is cheap control.
- Explanations work best as short provenance on demand: "you played this pair 4 times, 3 worked", "same artist", "guess: same BPM". Do not put a chart on every option. Millecamp's result suggests an analytical user may lose confidence when shown more reasoning.
- Labeling a guess as a guess (provenance) matches Afchar's trust argument and the "when wrong" group in Amershi.

### Gaps
- I found no study of explanation or provenance design for **live, time-pressured** creative recommendation. All the recommender UX studies are calm listening or playlist-building tasks.
- I found no study measuring DJs' trust in, or override behavior toward, next-track suggestions.

---

## 5. Studies of Latin, open-format, wedding or party DJs (versus electronic club DJs)

### Takeaway
HCI research on DJs is almost entirely about EDM club DJs, and at least one key study explicitly excludes wedding and function DJs. Latin DJ scholarship exists in ethnomusicology and cultural history: Mexican sonideros, Puerto Rican reggaeton mixtape DJs, Chicano backyard-party crews in Los Angeles, Filipino American mobile crews. It is about community, economy and identity, not interfaces or selection. I found no study of open-format DJs' track selection or transitions.

### Cited Findings
- Ahmed et al. 2012 scoped their study to EDM club DJ/producers, excluding radio, wedding and function DJs. — [Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- Kim et al. 2020's 1,557-mix dataset is mostly House and Trance. — [Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)
- Sonideros: Aguilar studies sonideros in Chicagoland, Mexican immigrant "sound men" with powerful DJ rigs, and the weekend "baile economy" around their dances. — [Aguilar, UCLA Chicano Studies](https://www.chicano.ucla.edu/files/news/45.1_Aguilar.pdf). Iten (*Dancecult* 2021), a DJ-researcher, draws on PhD fieldwork with Mexican sonidero operators and their move online in the 2020 lockdowns. — [DOAJ](https://doaj.org/article/5b6787e45eeb498e975c83145bbd03b5)
- Reggaeton's origins run through DJ mixtapes. DJ Playero's 1990s underground cassettes in San Juan were sold and traded and launched early reggaeton artists. The scholarly anchor is the volume *Reggaeton* (Rivera, Marshall & Pacini Hernandez, eds., Duke UP). Sources disagree on mixtape dates. — [Wikipedia (weak source)](https://en.wikipedia.org/wiki/DJ_Playero); [Remezcla](https://remezcla.com/features/music/dj-playero-profile-rbma-que-bajo-barrioteca-nyc/)
- Los Angeles: Chicano youth built a DJ-based backyard-party culture on the Eastside from the 1970s. Mixtapes and compilations mattered. Gerard Meraz, a Chicano studies instructor and DJ, has an oral history of East LA DJ culture. — [PBS SoCal](https://pbssocal.org/history-society/backyard-parties-a-brief-history-of-dj-culture-in-southern-california); [PBS SoCal, Meraz](https://pbssocal.org/shows/artbound/the-meaning-of-a-mixtape-how-musical-compilations-elevate-overlooked-communities)
- Mobile crews: Oliver Wang, *Legions of Boom* (Duke UP), on Filipino American mobile DJ crews in the San Francisco Bay Area (not read). — [Duke UP](https://dukeupress.edu/legions-of-boom)
- Weddings: a 2023 ethnographic study of wedding music around Zagreb finds a competitive market split between live bands and DJs, and growing professionalization (catalog abstract only). — [CAS catalog](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.57a035e5b1ae..db77866504c4fe22ce4a9c1cdfeedb54)
- Pfadenhauer's artist and service-provider duality is the closest framework for party work. It comes from a German club, not a party context. — [Pfadenhauer 2009](https://qualitative-research.net/index.php/fqs/article/download/1338/2820?inline=1)

### Inferences
- In EDM clubs requests are rarely granted (Ahmed) and DJs hide track names. At Latin parties and weddings, service orientation is likely stronger, with requests, crowd-known hits and quick genre switches. This is my inference; I found no study confirming it.
- Every number in sections 1 and 2 about tempo changes, key changes and transition length comes from EDM. Before Another Round treats any as a default for merengue, salsa, reggaeton or old school, they need checking against his own logs.

### Gaps
- No HCI or MIR study of open-format, Latin, wedding or mobile DJs' selection, transitions or tools was found.
- Cunningham & Nichols, "Exploring Social Music Behavior: An Investigation of Music Selection at Parties" (ISMIR 2009) is cited by Ahmed et al. and may be the closest study of party music selection. I did not read it. — [Ahmed et al. reference list](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)
- López Cano and Ragland's work on sonidero performance (talking over the music, dedications) came up in search, but I could not verify the citations.

---

## What this means for Another Round

### Premises the evidence supports
1. **"This goes into that" links, kept as known-good pairs and short chains.** DJs keep sections of tracks they know mix together as a fallback, and the crate exists to make live choice manageable and to give a safety net for improvising ([Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)). The lanes out of the playing song are that idea in digital form.
2. **Glanceable, big text, few words, no typing.** Attention in the booth is scarce. 75% of surveyed DJs dislike switching their eyes between screen and hardware, "Serato face" is a named problem ([Heller & Borchers 2014](https://hci.rwth-aachen.de/publications/heller2014b.pdf)), and DJs read the crowd under heavy load ([Gates et al. 2006](https://www.sciweavers.org/node/107660)).
3. **Learning from every play, including a one-tap "rough".** The floor's feedback loop is central to the craft, and the missing signal is what didn't work ([Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)). One-tap capture cuts friction at the collection stage, where barriers cascade ([Li et al. 2010](https://courses.cs.washington.edu/courses/cse440/15au/readings/PersonalInformatics-Li2010.pdf)).
4. **Suggestions with the human in charge.** DJs are ambivalent about automation and protect selection and transitions as their identity ([Spagnolli et al.](https://arxiv.org/pdf/1807.11322)). Letting him adjust what the system offers raises use of an imperfect algorithm ([Dietvorst et al. 2018](https://repository.upenn.edu/marketing_papers/389)).
5. **Covers on every song.** DJs identify records by sleeve at a glance ([Pfadenhauer 2009](https://qualitative-research.net/index.php/fqs/article/download/1338/2820?inline=1)) and dig by cover art and label ([Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)).

### Premises the evidence questions or leaves untested
1. **The library as a 2D spatial map.** No study shows DJs think of their library spatially. They think in crates, tempo windows, key, energy and genre or label. The map may still work, but it is a hypothesis: test whether he finds songs faster on it than through search and crates.
2. **A third screen helps.** The iPad adds a gaze target beside laptop and controller. Heller & Borchers found that moving information did not change habitual laptop-staring. The iPad must show what the laptop can't (what worked before, what's next), or it will be ignored or add load.
3. **Single tap opens focus, double tap marks playing.** No study tests tap grammars in a dark booth. Touch suits selection better than mixing ([Lopes et al. 2011](https://nime.org/proc/nime2011_lopes/)), which fits. Accidental double taps are a plausible risk (inference): make "marked as playing" undoable at a glance.
4. **Self-ratings will make him better.** Beginner self-evaluation is inaccurate and helps most when paired with a model performance ([Hewitt](https://repository.arizona.edu/handle/10150/289182); [Frontiers 2025](https://frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2025.1568021/full)). Stats built only on his own "worked or rough" may mislead.
5. **Defaults borrowed from EDM research** (small tempo changes, 32-beat blends, cue agreement) come from House and Trance ([Kim et al. 2020](https://ar5iv.labs.arxiv.org/html/2008.10267)) and are unverified for Latin open format.

### Design lessons to borrow
1. **Make the crate a first-class object** ([Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)). Let him pull a gig crate of about 30 songs out of the map before a set, with pinned fallback sections ("if the floor dies, go here"). Show play mode's lanes from the crate first and the full library second.
2. **Show provenance on every option, briefly.** Mark each lane "from your history (3 of 4 worked)", "same artist", or "guess: BPM and key". Keep longer reasons in the focus view, never on the lane. That matches his rule against how-to-mix text on the lanes and Millecamp et al.'s finding that more explanation can lower confidence for some users ([Millecamp et al. 2019](https://lirias.kuleuven.be/retrieve/525282)).
3. **Give him cheap override.** Pin, dismiss and reorder lanes, and let those actions feed the ranking ([Dietvorst et al. 2018](https://repository.upenn.edu/marketing_papers/389)). Never let suggestions come from crowd input without his say ([Gates et al. 2006](https://www.sciweavers.org/node/107660)).
4. **Pair each "rough" with something to compare against.** Attach the moment's timestamp in the set recording, if he records, plus his best past version of the same pair. Turn "what to practice" into one bounded drill per session, the way Thompson's DJs set small named goals ([Thompson 2012](https://eprints.leedsbeckett.ac.uk/id/eprint/2047/)).
5. **Rank from his own history and rarity, not popularity.** DJ recommenders should work from the DJ's own crate and value what others don't play ([Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)). Treat machine "mixability" (BPM and key match) as a labeled fallback, since automatic selection still trails human DJs on longer-term goals ([Williams et al. 2025](https://drops.dagstuhl.de/storage/00lipics/lipics-vol355-time2025/html/LIPIcs.TIME.2025.20/LIPIcs.TIME.2025.20.html)). Key metadata also disagrees across tools ([MSiA blog](https://sites.northwestern.edu/msia/2020/07/13/finding-harmonic-connections-in-my-dj-music-library)).

Three more, available on request: a "near the end" warning for the playing track (DJs asked for one at 30 seconds, per [Heller & Borchers 2014](https://hci.rwth-aachen.de/publications/heller2014b.pdf)); slot and time-of-night context on options ([Ahmed et al. 2012](https://people.cs.nott.ac.uk/pszaxc/work/CHI12.pdf)); and a private "front/back" split if he ever shares set lists.
