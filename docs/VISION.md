# DJ transition map: product vision

Draft of 2026-12-02, written by Claude from what Rafa said that day. His to correct. Idea 9 in
`~/cbs/startup-ideas/IDEAS.md`; the build plan is `ROADMAP.md` at the repo root.

## In one sentence

A tablet next to the laptop that knows every song and file Rafa owns, shows where he can go from
the song that is playing, and tells him how to get there on his controller.

## Who it is for

Rafa first: an aspiring Latin DJ on a Pioneer DDJ-FLX4 (confirmed 2026-12-02) and Rekordbox 7,
with an iPad Pro beside the laptop. After him,
any open-format DJ who jumps between styles and tempos all night.

## The problem

- In Latin sets the craft is the choice of the next song and the jump between styles (reggaeton to
  merengue to salsa), not a long blend. Rekordbox sorts by BPM and key and does not show that.
- What a DJ knows about a pair of songs lives in their head. A beginner has nothing there yet.
- His remixes, mashups and pre-made mixes are loose files. Nothing answers "what do I own that has
  this song in it?"
- Mid-set he cannot remember what he already played.
- Finding new edits means digging through SoundCloud creator by creator and filing each download
  by hand.

## What it is

1. **A map:** every song on a 2D canvas he arranges himself, grouped by style, with a line between
   two songs when one goes well into the other.
2. **A recipe on every line:** the out marker, the in marker and the steps on his controller, with
   the clip the idea came from.
3. **A library that understands versions:** search a song and see the original, every remix and
   mashup, and every mix it sits inside. A mashup of two songs is a ready-made line between them.
4. **Play mode:** the map growing out of the song that is playing. Its lines fan out to what can
   come next, move to the beat of the music, and open into the steps. It knows what has been
   played and says so ("played 2 hours ago").
5. **A partner for building the crate:** ask it to check a SoundCloud creator for new remixes; it
   lists what it found, fetches what the creator offers for download, and files each one under the
   right songs.

## What it is not

- Not a DJ app. It plays no audio and replaces nothing in Rekordbox. (The one exception is a
  very-long-term phase 5, where his iPhone plays his queued mixes over aux; see `ROADMAP.md`.)
- Not an auto-mixer. It shows options and steps; he chooses and he plays.
- Not a recommender that picks by BPM and key. The links are his, or come from DJs he trusts.
- Not a stream ripper. It downloads what a creator has put up for download (see `ROADMAP.md`,
  phase 4).

## Principles

- **Glanceable:** in play mode every answer is one look at a tablet in a dark room. Big text, few
  words, no typing.
- **Clean and colorful:** few elements, a dark background, color as a spectrum by genre. The lines
  out of the playing song move with the music (Rafa, 2026-12-02).
- **iPad first, phone too:** built for the iPad Pro, and every screen also works on his iPhone Duo
  and iPhone.
- **Seconds to add:** a song, a link or a recipe goes in faster than he would forget it.
- **His map:** the app never rearranges what he placed.
- **Rekordbox stays the source for the music:** files, beat grids and cue points live there; the
  map reads them and writes back only what he asks for.
- **Manual first, automatic after:** each feature ships in the form he can use tonight, then loses
  its manual step.

## The working prototype

Rafa plays a 30-minute practice set with the tablet beside the laptop: he searches a song and sees
every version he owns, picks the next song from the lines moving to the beat, follows the steps on
the controller, and the app knows what he has already played. That is the end of phase 2.

## After the prototype

Wired into the gear (hot cues on the pads, play mode following Rekordbox without a tap), then
the crate partner. Whether other DJs share one map is the question that turns a personal tool into
a company; it stays open until he has used his own for a while.
