# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["python-rtmidi>=1.5,<2"]
# ///
"""A short scripted set, as the DDJ-FLX4 would send it, for testing without the controller.

The bytes are the ones in AlphaTheta's MIDI list (see flx4.py). The set: load and play deck 1,
load deck 2 and cue it in the headphones, start it with its fader down, fade it in, move the
crossfader across, pull fader 1 down, stop deck 1, load the next song on deck 1.

    uv run --script server/midi/replay.py                      # plays it to a virtual port "AR replay"
    uv run --script server/midi/listen.py --port "AR replay"   # in a second terminal, started first

This is the only file in the folder that creates a MIDI output, and it is a virtual port of its
own: it never opens the controller.
"""

from __future__ import annotations

import sys
import time

VIRTUAL_PORT = "AR replay"


def press(status: int, note: int, t: float, hold: float = 0.1) -> list[tuple[float, list[int]]]:
    return [(t, [status, note, 0x7F]), (t + hold, [status, note, 0x00])]


def slide(status: int, cc: int, value: float, t: float) -> list[tuple[float, list[int]]]:
    """A 14-bit slider position, MSB then LSB, the order the controller sends them."""
    v = round(value * 16383)
    return [(t, [status, cc, v >> 7]), (t, [status, cc + 0x20, v & 0x7F])]


DECK1_NOTE, DECK2_NOTE, DECK1_CC, DECK2_CC = 0x90, 0x91, 0xB0, 0xB1
MIXER_NOTE, MIXER_CC, DECK2_PADS = 0x96, 0xB6, 0x99
PLAY, HEADPHONE_CUE, JOG_TOUCH = 0x0B, 0x54, 0x36
LOAD1, LOAD2 = 0x46, 0x47
FADER, TEMPO, CROSSFADER, JOG_TOP = 0x13, 0x00, 0x1F, 0x22


def short_set() -> list[tuple[float, list[int]]]:
    ev: list[tuple[float, list[int]]] = []
    ev += slide(MIXER_CC, CROSSFADER, 0.5, 0.0)
    ev += slide(DECK1_CC, FADER, 1.0, 0.0)
    ev += slide(DECK2_CC, FADER, 0.0, 0.0)
    ev += press(MIXER_NOTE, LOAD1, 1.0)  # a new song on deck 1
    ev += press(DECK1_NOTE, PLAY, 2.0)  # deck 1 live from 2.0
    ev += press(MIXER_NOTE, LOAD2, 10.0)  # the next song on deck 2
    ev += press(DECK2_NOTE, HEADPHONE_CUE, 11.0)
    ev += slide(DECK2_CC, TEMPO, 0.51, 12.0)
    ev += press(DECK2_PADS, 0x00, 13.0)  # hot cue pad 1
    ev += press(DECK2_NOTE, JOG_TOUCH, 14.0, hold=0.4)
    ev += [(14.1, [DECK2_CC, JOG_TOP, 0x41]), (14.2, [DECK2_CC, JOG_TOP, 0x3F])]
    ev += press(DECK2_NOTE, PLAY, 16.0)  # deck 2 playing, fader still down
    for i, v in enumerate([0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 1.0]):  # fade in: audible at 0.3, t 21.0
        ev += slide(DECK2_CC, FADER, v, 20.0 + 0.5 * i)
    ev += press(DECK2_NOTE, HEADPHONE_CUE, 26.0)
    for i, x in enumerate([0.6, 0.7, 0.8, 0.9, 0.95, 1.0]):  # across: deck 1 cut at 0.95, t 32.0
        ev += slide(MIXER_CC, CROSSFADER, x, 30.0 + 0.5 * i)
    ev += slide(DECK1_CC, FADER, 0.0, 40.0)
    ev += press(DECK1_NOTE, PLAY, 41.0)  # stop deck 1
    ev += press(MIXER_NOTE, LOAD1, 43.0)  # the song after that, on deck 1
    return sorted(ev, key=lambda e: e[0])  # stable: same-time messages keep their order


# What the set above must produce, for the tests.
EXPECTED_LIVE = [("deck1", 2.0), ("both", 21.0), ("deck2", 32.0)]
EXPECTED_TRANSITION = {"from_deck": 1, "to_deck": 2, "seconds": 11.0, "outcome": "handover"}
EXPECTED_LOADS = [(1, 1.0), (2, 10.0), (1, 43.0)]


class VirtualController:
    """A virtual MIDI source that plays a script, standing in for the controller."""

    def __init__(self, name: str = VIRTUAL_PORT):
        import rtmidi

        self.out = rtmidi.MidiOut(name="Another Round replay")
        self.out.open_virtual_port(name)
        self.name = name

    def play(self, events, speed: float = 1.0) -> None:
        start = time.monotonic()
        for t, msg in events:
            wait = start + t / speed - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self.out.send_message(msg)

    def close(self) -> None:
        self.out.close_port()
        self.out.delete()


def main() -> int:
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    vc = VirtualController()
    print(f"Virtual port {vc.name!r} is up. Playing a 45-second set at {speed}x in 3 seconds.")
    time.sleep(3)
    vc.play(short_set(), speed)
    time.sleep(1)
    vc.close()
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
