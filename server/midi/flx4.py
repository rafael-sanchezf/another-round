"""Decode what a Pioneer DDJ-FLX4 sends over MIDI into named controls.

Source: AlphaTheta (Pioneer DJ), "DDJ-FLX4 List of MIDI messages", Ver 1.0, 2022,
https://downloads.support.alphatheta.com/software_info/dj-controllers/DDJ-FLX4/DDJ-FLX4_MIDI_message_List_E1.pdf
read 2026-12-02. Figure numbers below ("fig. 1-1") are that PDF's. Only its MIDI-IN column is
used: the messages the controller sends to the computer. Nothing in this folder's listener builds
a message to send back.

Pure Python with no dependencies, so the state machine and its tests run without any MIDI.
"""

from __future__ import annotations

from dataclasses import dataclass

# Status bytes (fig. numbers are where the PDF lists them).
DECK_NOTE = {0x90: 1, 0x91: 2}  # deck buttons: NOTE on MIDI channel 1 and 2
DECK_CC = {0xB0: 1, 0xB1: 2}  # deck sliders, knobs and jog wheels: CC on channel 1 and 2
MIXER_NOTE = 0x96  # LOAD and the other centre buttons: NOTE on channel 7
MIXER_CC = 0xB6  # crossfader and the other centre knobs: CC on channel 7
PAD_NOTE = {0x97: (1, False), 0x98: (1, True), 0x99: (2, False), 0x9A: (2, True)}  # fig. 5-5

DECK_BUTTONS = {
    0x0B: "play",  # fig. 1-1 PLAY/PAUSE
    0x0E: "shift_play",  # fig. 1-1 with SHIFT
    0x0C: "cue",  # fig. 1-2 CUE
    0x48: "shift_cue",  # fig. 1-2 with SHIFT
    0x3F: "shift",  # fig. 1-3 SHIFT itself
    0x36: "jog_touch",  # fig. 1-4 touching the top of the jog wheel
    0x67: "shift_jog_touch",  # fig. 1-4 with SHIFT
    0x54: "headphone_cue",  # fig. 3-6 CH CUE
    0x68: "shift_headphone_cue",  # fig. 3-6 with SHIFT
    # fig. 3-7 and 3-8: SHIFT + channel fader (or crossfader) "fader start". The controller sends
    # these on the deck's channel: PLAY when the fader leaves the bottom, CUE when it returns.
    0x66: "fader_start_play",
    0x52: "fader_start_cue",
}

# 14-bit controls: the MSB on this CC, the LSB on CC + 0x20 (the PDF lists both).
DECK_14BIT = {
    0x00: "tempo",  # fig. 1-11 TEMPO; 0 at the "-" end, max at the "+" end
    0x13: "channel_fader",  # fig. 3-7 CH FADER; 0 at the bottom
    0x04: "trim",  # fig. 3-3
    0x07: "eq_hi",  # fig. 3-4
    0x0B: "eq_mid",
    0x0F: "eq_low",
}
MIXER_14BIT = {0x1F: "crossfader"}  # fig. 3-8; 0 at the left end

# Jog rotation is relative: 0x41 and up is clockwise, 0x3F and down counterclockwise (fig. 1-4).
JOG_CC = {
    0x21: "jog_side",  # turning the wheel's side
    0x22: "jog_top",  # turning the top, vinyl mode on
    0x23: "jog_top",  # turning the top, vinyl mode off
    0x29: "shift_jog",  # turning with SHIFT held
}

LOAD = {  # fig. 4-2 and 4-3
    0x46: ("load", 1),
    0x47: ("load", 2),
    0x68: ("shift_load", 1),
    0x7A: ("shift_load", 2),
}

# fig. 5-5: the pad's note is the mode's base plus the pad index 0 to 7.
PAD_MODES = {
    0x0: "hot_cue",
    0x1: "pad_fx1",
    0x2: "beat_jump",
    0x3: "sampler",
    0x4: "keyboard",
    0x5: "pad_fx2",
    0x6: "beat_loop",
    0x7: "key_shift",
}

FULL_SCALE = 16383  # 14 bits


@dataclass
class Event:
    control: str  # "play", "channel_fader", "pad", "load", ... or "unmapped"
    deck: int | None = None  # 1, 2, or None for the crossfader
    pressed: bool | None = None  # buttons and pads: True on press, False on release
    value: float | None = None  # sliders and knobs: 0.0 to 1.0
    coarse: bool = False  # this message carried the MSB (the first half of a 14-bit pair)
    delta: int | None = None  # jog rotation, signed ticks
    pad: int | None = None  # 1 to 8
    mode: str | None = None  # pad mode
    raw: str = ""  # the bytes as hex, for the log


class Decoder:
    """Turns raw MIDI bytes into an Event. Keeps the last MSB of each 14-bit control."""

    def __init__(self) -> None:
        self._msb: dict[tuple[int, int], int] = {}

    def feed(self, msg: list[int] | tuple[int, ...] | bytes) -> Event | None:
        msg = list(msg)
        if not msg:
            return None
        raw = " ".join(f"{b:02x}" for b in msg)
        if len(msg) < 3:
            return Event("unmapped", raw=raw)
        status, d1, d2 = msg[0], msg[1], msg[2]
        if 0x80 <= status <= 0x8F:  # a NOTE OFF form of a release, in case a firmware sends one
            status, d2 = status | 0x10, 0

        if status in DECK_NOTE and d1 in DECK_BUTTONS:
            return Event(DECK_BUTTONS[d1], DECK_NOTE[status], pressed=d2 > 0, raw=raw)
        if status in PAD_NOTE:
            deck, shift = PAD_NOTE[status]
            mode, index = PAD_MODES.get(d1 >> 4), d1 & 0x0F
            if mode and index < 8:
                name = "shift_pad" if shift else "pad"
                return Event(name, deck, pressed=d2 > 0, pad=index + 1, mode=mode, raw=raw)
        if status == MIXER_NOTE and d1 in LOAD:
            name, deck = LOAD[d1]
            return Event(name, deck, pressed=d2 > 0, raw=raw)
        if status in DECK_CC:
            deck = DECK_CC[status]
            if d1 in JOG_CC:
                return Event(JOG_CC[d1], deck, delta=d2 - 0x40, raw=raw)
            if d1 in DECK_14BIT or d1 - 0x20 in DECK_14BIT:
                return self._fourteen_bit(status, d1, d2, DECK_14BIT, deck, raw)
        if status == MIXER_CC and (d1 in MIXER_14BIT or d1 - 0x20 in MIXER_14BIT):
            return self._fourteen_bit(status, d1, d2, MIXER_14BIT, None, raw)
        return Event("unmapped", raw=raw)

    def _fourteen_bit(self, status, cc, data, table, deck, raw) -> Event | None:
        if cc in table:  # MSB: good to 1/128 on its own; the LSB that follows refines it
            self._msb[(status, cc)] = data
            return Event(table[cc], deck, value=(data << 7) / FULL_SCALE, coarse=True, raw=raw)
        msb = self._msb.get((status, cc - 0x20))  # LSB
        if msb is None:  # an LSB with no MSB seen yet says nothing on its own
            return None
        return Event(table[cc - 0x20], deck, value=((msb << 7) | data) / FULL_SCALE, raw=raw)
