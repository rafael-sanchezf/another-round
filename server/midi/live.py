"""Which deck is live: play state, channel faders and the crossfader, combined.

A deck is audible when it is playing (or held on CUE) and its channel fader times its crossfader
side reaches a level. "deck1" or "deck2" is one audible deck, "both" is a transition, "none" is
silence. Every change is a record with its time; a transition is logged with its start and end.

What this cannot know, because the controller only reports what Rafa touches:
- Play state is inferred from button presses, not read from Rekordbox. A song that runs out on its
  own still counts as playing until the next LOAD or PLAY on that deck. Started mid-set, a deck
  counts as paused until a LOAD, PLAY or CUE on it.
- A fader or the crossfader not moved since the listener started counts as up (fader) or centred
  (crossfader). Rekordbox may ask the controller for every position when it connects; if so, those
  arrive as ordinary messages and fill this in.

Rekordbox behaviour assumed from memory, unverified (see README): CUE while playing returns to the
cue point and pauses; CUE held while paused plays until let go; PLAY during that hold keeps it
playing; SHIFT+PLAY (stutter) keeps or starts playback; a LOAD leaves the deck paused; the
crossfader sends deck 1 left and deck 2 right.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from flx4 import Event

# Level = channel fader x crossfader side, 0 to 1. A guess at where a deck is heard; tune after
# Rafa's check. Two thresholds so a hand resting near one does not flicker the state.
ON = 0.25  # becomes audible at or above this
OFF = 0.15  # stops being audible below this

CONTINUOUS = {"tempo", "channel_fader", "trim", "eq_hi", "eq_mid", "eq_low", "crossfader"}
BUTTONS = {
    "play", "shift_play", "cue", "shift_cue", "jog_touch", "shift_jog_touch", "headphone_cue",
    "shift_headphone_cue", "fader_start_play", "fader_start_cue", "pad", "shift_pad", "load",
    "shift_load",
}  # fmt: skip

LABEL = {(): "none", (1,): "deck1", (2,): "deck2", (1, 2): "both"}


def iso(t: float | None) -> str | None:
    if t is None:
        return None
    return datetime.fromtimestamp(t).astimezone().isoformat(timespec="milliseconds")


@dataclass
class Deck:
    number: int
    playing: bool = False
    play_known: bool = False  # a LOAD, PLAY, CUE or fader start on this deck has been seen
    previewing: bool = False  # CUE held while paused
    keep_playing: bool = False  # PLAY pressed during that hold
    fader: float | None = None  # 0 bottom to 1 top; None until moved
    tempo: float | None = None  # slider position, -1 ("-" end) to +1; % depends on Rekordbox's range
    audible: bool = False
    loaded_at: float | None = None
    loads: int = 0
    headphone_cue: bool = False  # CH CUE toggled on, inferred from presses
    jog_touched: bool = False
    last_hot_cue: dict | None = None

    def snapshot(self) -> dict:
        return {
            "playing": self.playing or self.previewing,
            "play_known": self.play_known,
            "audible": self.audible,
            "fader": None if self.fader is None else round(self.fader, 3),
            "tempo": None if self.tempo is None else round(self.tempo, 4),
            "loaded_at": iso(self.loaded_at),
            "loads": self.loads,
            "headphone_cue": self.headphone_cue,
            "jog_touched": self.jog_touched,
            "last_hot_cue": self.last_hot_cue,
        }


class LiveDecks:
    def __init__(self, crossfader_thru: bool = False) -> None:
        self.decks = {1: Deck(1), 2: Deck(2)}
        self.crossfader: float | None = None  # 0 left to 1 right
        self.crossfader_thru = crossfader_thru  # Rekordbox's crossfader assign set to THRU
        self.live = "none"
        self.live_since: float | None = None
        self.transition: dict | None = None  # the one in progress
        self.transitions: list[dict] = []
        self._logged_coarse: dict[tuple[str, int | None], int] = {}

    # --- input ---------------------------------------------------------------------------------

    def feed(self, ev: Event, t: float) -> list[dict]:
        """Apply one decoded message at time t (seconds since the epoch). Returns log records."""
        out: list[dict] = []
        deck = self.decks.get(ev.deck) if ev.deck else None

        if ev.control in BUTTONS and ev.pressed is not None:
            rec = self._rec(t, "press" if ev.pressed else "release", control=ev.control, deck=ev.deck)
            if ev.pad:
                rec.update(pad=ev.pad, mode=ev.mode)
            out.append(rec)
        elif ev.control in CONTINUOUS and ev.value is not None and ev.coarse:
            step = round(ev.value * 127)  # log a move once per 1/128 of travel, not per message
            key = (ev.control, ev.deck)
            if self._logged_coarse.get(key) != step:
                self._logged_coarse[key] = step
                out.append(self._rec(t, "move", control=ev.control, deck=ev.deck, value=round(ev.value, 3)))

        if ev.control == "crossfader" and ev.value is not None:
            self.crossfader = ev.value
        elif deck is not None:
            self._apply(deck, ev, t, out)

        out += self._update_live(t)
        return out

    def _apply(self, d: Deck, ev: Event, t: float, out: list[dict]) -> None:
        c, down = ev.control, ev.pressed
        if c == "channel_fader" and ev.value is not None:
            d.fader = ev.value
        elif c == "tempo" and ev.value is not None:
            d.tempo = ev.value * 2 - 1
        elif c in ("jog_touch", "shift_jog_touch"):
            d.jog_touched = bool(down)
        elif c == "headphone_cue" and down:
            d.headphone_cue = not d.headphone_cue
        elif c == "pad" and ev.mode == "hot_cue" and down:
            d.last_hot_cue = {"pad": ev.pad, "t": iso(t)}
        elif c == "load" and down:
            was_live = d.audible
            d.playing = d.previewing = d.keep_playing = False
            d.play_known = True
            d.loaded_at, d.loads = t, d.loads + 1
            rec = self._rec(t, "load", deck=d.number, note=f"a new song is coming on deck {d.number}")
            if was_live:
                rec["warning"] = "loaded onto the live deck; Rekordbox may have refused it (lock playing deck)"
            out.append(rec)
        elif c == "play" and down:
            d.play_known = True
            if d.previewing:
                d.keep_playing = True
            else:
                d.playing = not d.playing
        elif c in ("shift_play", "fader_start_play") and down:
            d.playing, d.play_known = True, True
        elif c == "fader_start_cue" and down:
            d.playing, d.previewing, d.play_known = False, False, True
        elif c == "cue":
            d.play_known = True
            if down:
                if d.playing:
                    d.playing = False
                else:
                    d.previewing, d.keep_playing = True, False
            elif d.previewing:
                d.previewing = False
                d.playing, d.keep_playing = d.keep_playing, False

    # --- live state ----------------------------------------------------------------------------

    def level(self, n: int) -> float:
        d = self.decks[n]
        fader = 1.0 if d.fader is None else d.fader
        if self.crossfader_thru:
            return fader
        x = 0.5 if self.crossfader is None else self.crossfader
        side = 1 - x if n == 1 else x  # 1 at this deck's end, 0 at the far end
        return fader * min(1.0, side * 2)  # full from its end to the middle, then down to zero

    def _update_live(self, t: float) -> list[dict]:
        for n, d in self.decks.items():
            lvl = self.level(n)
            d.audible = (d.playing or d.previewing) and (lvl >= OFF if d.audible else lvl >= ON)
        label = LABEL[tuple(n for n, d in self.decks.items() if d.audible)]
        if label == self.live:
            return []

        before = self.live
        out = [self._rec(t, "live", live=label, was=before)]
        if label == "both":
            frm = int(before[-1]) if before in ("deck1", "deck2") else None
            self.transition = {"from_deck": frm, "start": t}
            out.append(self._rec(t, "transition_start", from_deck=frm))
        elif before == "both" and self.transition:
            frm = self.transition["from_deck"]
            to = int(label[-1]) if label in ("deck1", "deck2") else None
            if to is None:
                outcome = "both stopped"
            elif frm is None:
                outcome = "started together"
            elif to == frm:
                outcome = "pulled back"
            else:
                outcome = "handover"
            tr = {
                "from_deck": frm,
                "to_deck": to,
                "start": iso(self.transition["start"]),
                "end": iso(t),
                "seconds": round(t - self.transition["start"], 2),
                "outcome": outcome,
            }
            self.transitions.append(tr)
            self.transition = None
            out.append(self._rec(t, "transition", **tr))
        self.live, self.live_since = label, t
        return out

    def snapshot(self, now: float) -> dict:
        current = None
        if self.transition:
            current = {
                "from_deck": self.transition["from_deck"],
                "start": iso(self.transition["start"]),
                "seconds": round(now - self.transition["start"], 1),
            }
        return {
            "live": self.live,
            "live_decks": [n for n, d in self.decks.items() if d.audible],
            "since": iso(self.live_since),
            "transition": current,
            "recent_transitions": self.transitions[-5:],
            "crossfader": None if self.crossfader is None else round(self.crossfader, 3),
            "crossfader_thru": self.crossfader_thru,
            "decks": {str(n): d.snapshot() for n, d in self.decks.items()},
        }

    @staticmethod
    def _rec(t: float, kind: str, **fields) -> dict:
        return {"t": iso(t), "ts": round(t, 3), "kind": kind, **fields}
