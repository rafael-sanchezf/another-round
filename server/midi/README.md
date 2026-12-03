# FLX4 listener: which deck is live (phase 3, route 2)

Listens to the DDJ-FLX4 beside Rekordbox and works out which deck the room hears: deck 1, deck 2,
or both (a transition), with the time of each change. It tells the deck, not the song; the song
comes from another route (Rekordbox's history, route 1) matched against the LOAD times logged here.

**Read only.** It opens the controller's MIDI input and nothing else. It never opens the
controller's MIDI output and never sends a message, so it cannot change what Rekordbox or the
controller does. A test fails if `MidiOut` or `send_message` appears in any file that runs beside
Rekordbox. Only `replay.py` sends, to a virtual port of its own, for tests.

## Rafa's check (about 2 minutes)

Plug in the FLX4, open Rekordbox and let it find the controller. Then, from the repo folder:

```bash
uv run --script server/midi/check.py
```

It prints whether Rekordbox is open, whether the FLX4 is visible to a second program, then
listens for 90 seconds while you, at low volume:

1. LOAD a song on deck 1 and on deck 2, then PLAY both.
2. Fader 1 up, fader 2 down: it should print `LIVE: deck 1`.
3. Fader 2 up: `LIVE: BOTH (a transition)`.
4. Crossfader all the way right: `LIVE: deck 2`.

Keep an eye on Rekordbox: it should follow every move as usual. The result is saved to
`data/midi/check-<date>-<time>.json`.

| It prints | What it means for phase 3 |
|---|---|
| `WORKS` | Route 2 is open. The listener can run during a set and knows the live deck within a fraction of a second. Next: join its LOAD times with Rekordbox's history to name the song. |
| `WORKS`, but Rekordbox stopped responding during the check | Stop using it and tell Claude. Reading must never disturb Rekordbox; route 2 is closed until that is understood. |
| `NOTHING ARRIVED while Rekordbox was open` | If you moved a fader: Rekordbox keeps the controller to itself, route 2 is closed as built, and phase 3 leans on route 1 (history, about a minute late) and route 3 (matching the sound). |
| `The FLX4 is not in this Mac's MIDI inputs` | Check the USB cable and run again. If Rekordbox sees it and this does not, macOS hides it from other programs: route 2 is closed. |
| `macOS refused to let a second program open the FLX4` | Route 2 is closed as built. |
| `Rekordbox was not open` | The listener works but sharing is untested. Open Rekordbox and run again. |

If the deck it calls live is wrong while everything else works, the thresholds below need tuning,
not the route.

## During a set

```bash
uv run --script server/midi/listen.py
```

- **State, for the app to poll:** `GET http://<the Mac>:8431/state` (also `/`). GET only; any
  other method gets 501. Returns `live` (`deck1`, `deck2`, `both`, `none`), `since`, the
  transition in progress, the last five transitions, and per deck: playing, fader, tempo slider,
  last LOAD time, headphone cue, last hot cue.
- **Log:** `data/midi/session-<date>.jsonl`, one JSON object per line, each with `t` (local ISO
  time) and `ts` (seconds since the epoch). Kinds: `start`, `connected`, `disconnected`, `stop`,
  `press` and `release` (buttons, pads, jog touch), `move` (faders, crossfader, tempo, EQ; once per
  1/128 of travel), `load` ("a new song is coming on deck N"), `live` (each change),
  `transition_start`, and `transition` (from deck, to deck, start, end, seconds, outcome:
  `handover`, `pulled back`, `both stopped`, `started together`).
- It waits for the controller if it is not plugged in, and picks it up again after the cable comes
  out and goes back in (tested with a virtual port, not the real cable).
- `--crossfader-thru` if Rekordbox's crossfader assign is set to THRU. `--http-port` to move the
  endpoint (never 8420 or 8421).

## How "live" is decided (`live.py`)

A deck is heard when it is playing (or held on CUE) and its channel fader times its crossfader
side reaches 0.25; it stops being heard below 0.15, so a hand resting near the line does not
flicker. The crossfader side is full from the deck's own end to the middle, then falls to zero at
the far end. Both numbers are guesses to tune after the check.

What it cannot know, because the controller only reports what is touched:

- **Play state is inferred from presses,** not read from Rekordbox. A song that runs out on its own
  counts as playing until the next LOAD or PLAY on that deck. Start the listener before the set;
  started mid-set, each deck counts as paused until its next LOAD.
- **A fader not yet moved counts as up,** the crossfader as centred.

Rekordbox behaviour assumed from memory, **not verified**: CUE while playing goes back to the cue
point and pauses; CUE held while paused plays until let go, and PLAY during that hold keeps it
playing; SHIFT+PLAY keeps or starts playback; a LOAD leaves the deck paused (if Rekordbox refuses a
load onto a playing deck, the log flags it); the crossfader sends deck 1 left and deck 2 right.
Hot cue pads are logged but do not change the play state.

## Testing without the controller

```bash
uv run --script server/midi/test_midi.py
```

23 tests: the decoder against AlphaTheta's table, the state machine on a scripted 45-second set
(load, play, fade in deck 2, crossfader across, stop deck 1), edge cases (a transition pulled back,
fader wobble, CUE hold, THRU, load on a live deck), the JSONL log, the GET-only endpoint, the
read-only rule, and the same set played through a real CoreMIDI virtual port into the listener.

To watch it by hand: run `uv run --script server/midi/replay.py` and, within 3 seconds,
`uv run --script server/midi/listen.py --port "AR replay"` in a second terminal, then open
`http://localhost:8431/state`.

## Source and what is verified

- MIDI messages: AlphaTheta (Pioneer DJ), [DDJ-FLX4 List of MIDI messages, Ver 1.0](https://downloads.support.alphatheta.com/software_info/dj-controllers/DDJ-FLX4/DDJ-FLX4_MIDI_message_List_E1.pdf),
  read 2026-12-02. `flx4.py` cites its figure numbers.
- **Verified 2026-12-02, without the controller:** the decoder, the state machine and the log on
  the scripted set, end to end through a CoreMIDI virtual port, and `check.py` against that port.
- **Only Rafa's check can settle:** whether a second program reads the FLX4 while Rekordbox has it
  open (`docs/research/checks-2026-12-02.md`, question 8), whether the real controller's messages
  match the PDF, and the Rekordbox behaviours listed above.

Files: `flx4.py` decoder, `live.py` live-deck state, `listen.py` listener and endpoint,
`check.py` Rafa's check, `replay.py` the scripted set, `test_midi.py` tests. Standalone scripts
with inline dependencies (python-rtmidi, Python 3.13); nothing here touches `server/pyproject.toml`.
