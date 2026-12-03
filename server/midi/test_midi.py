# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["python-rtmidi>=1.5,<2"]
# ///
"""Tests for the FLX4 listener: decoder, live-deck state machine, log, endpoint, virtual port.

    uv run --script server/midi/test_midi.py

Plain unittest, so it needs nothing from server/pyproject.toml. The virtual-port test is skipped
when python-rtmidi is missing.
"""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import replay
from flx4 import Decoder
from listen import Listener, find_port, make_http
from live import LiveDecks

try:
    import rtmidi  # noqa: F401

    HAVE_RTMIDI = True
except ImportError:
    HAVE_RTMIDI = False

T0 = 1_796_000_000.0  # any fixed epoch; the set's times are added to it


def run_script(events, crossfader_thru=False):
    """Feed (t, bytes) pairs through decoder and state machine; return (state, records)."""
    dec, state, records = Decoder(), LiveDecks(crossfader_thru), []
    for t, msg in events:
        ev = dec.feed(msg)
        if ev:
            records += state.feed(ev, T0 + t)
    return state, records


def live_timeline(records):
    return [(r["live"], round(r["ts"] - T0, 3)) for r in records if r["kind"] == "live"]


class DecoderTest(unittest.TestCase):
    """Spot checks against AlphaTheta's table (fig. numbers in flx4.py)."""

    def setUp(self):
        self.d = Decoder()

    def test_buttons(self):
        cases = {
            (0x90, 0x0B, 0x7F): ("play", 1, True),
            (0x91, 0x0B, 0x00): ("play", 2, False),
            (0x90, 0x0C, 0x7F): ("cue", 1, True),
            (0x91, 0x36, 0x7F): ("jog_touch", 2, True),
            (0x96, 0x46, 0x7F): ("load", 1, True),
            (0x96, 0x47, 0x7F): ("load", 2, True),
            (0x90, 0x54, 0x7F): ("headphone_cue", 1, True),
            (0x91, 0x66, 0x7F): ("fader_start_play", 2, True),
        }
        for msg, (control, deck, pressed) in cases.items():
            ev = self.d.feed(list(msg))
            self.assertEqual((ev.control, ev.deck, ev.pressed), (control, deck, pressed), msg)

    def test_note_off_form_is_a_release(self):
        ev = self.d.feed([0x80, 0x0B, 0x40])
        self.assertEqual((ev.control, ev.deck, ev.pressed), ("play", 1, False))

    def test_pads(self):
        ev = self.d.feed([0x99, 0x03, 0x7F])
        self.assertEqual((ev.control, ev.deck, ev.pad, ev.mode), ("pad", 2, 4, "hot_cue"))
        ev = self.d.feed([0x98, 0x27, 0x7F])
        self.assertEqual((ev.control, ev.deck, ev.pad, ev.mode), ("shift_pad", 1, 8, "beat_jump"))

    def test_fourteen_bit(self):
        ev = self.d.feed([0xB0, 0x13, 0x40])
        self.assertEqual((ev.control, ev.deck, ev.coarse), ("channel_fader", 1, True))
        self.assertAlmostEqual(ev.value, 8192 / 16383)
        ev = self.d.feed([0xB0, 0x33, 0x7F])
        self.assertAlmostEqual(ev.value, (0x40 << 7 | 0x7F) / 16383)
        self.assertFalse(ev.coarse)
        ev = self.d.feed([0xB6, 0x1F, 0x7F])
        self.assertEqual((ev.control, ev.deck), ("crossfader", None))
        ev = self.d.feed([0xB1, 0x00, 0x00])
        self.assertEqual((ev.control, ev.deck, ev.value), ("tempo", 2, 0.0))

    def test_lsb_before_any_msb_says_nothing(self):
        self.assertIsNone(self.d.feed([0xB1, 0x33, 0x10]))

    def test_jog_rotation_is_relative(self):
        self.assertEqual(self.d.feed([0xB0, 0x22, 0x43]).delta, 3)
        self.assertEqual(self.d.feed([0xB1, 0x21, 0x3E]).delta, -2)

    def test_unknown_is_unmapped(self):
        self.assertEqual(self.d.feed([0x90, 0x10, 0x7F]).control, "unmapped")  # loop IN
        self.assertEqual(self.d.feed([0xF8]).control, "unmapped")


class ShortSetTest(unittest.TestCase):
    """The scripted set in replay.py through the state machine, no MIDI involved."""

    def setUp(self):
        self.state, self.records = run_script(replay.short_set())

    def test_live_timeline(self):
        self.assertEqual(live_timeline(self.records), replay.EXPECTED_LIVE)

    def test_transition_logged_with_start_and_end(self):
        trs = [r for r in self.records if r["kind"] == "transition"]
        self.assertEqual(len(trs), 1)
        tr = trs[0]
        for key, value in replay.EXPECTED_TRANSITION.items():
            self.assertEqual(tr[key], value, key)
        self.assertEqual(round(tr["ts"] - T0, 3), 32.0)  # logged when it ended
        self.assertLess(tr["start"], tr["end"])
        starts = [r for r in self.records if r["kind"] == "transition_start"]
        self.assertEqual([(s["from_deck"], round(s["ts"] - T0, 3)) for s in starts], [(1, 21.0)])

    def test_loads_mark_a_new_song_coming(self):
        loads = [(r["deck"], round(r["ts"] - T0, 3)) for r in self.records if r["kind"] == "load"]
        self.assertEqual(loads, replay.EXPECTED_LOADS)

    def test_final_state(self):
        d1, d2 = self.state.decks[1], self.state.decks[2]
        self.assertFalse(d1.playing)
        self.assertTrue(d2.playing)
        self.assertEqual(self.state.live, "deck2")
        self.assertFalse(d2.headphone_cue)  # toggled on at 11, off at 26
        self.assertEqual(d2.last_hot_cue["pad"], 1)
        self.assertAlmostEqual(d2.tempo, 0.02, places=3)
        self.assertEqual(d1.loads, 2)

    def test_moves_are_logged_once_per_step(self):
        moves = [r for r in self.records if r["kind"] == "move" and r["control"] == "channel_fader" and r["deck"] == 2]
        self.assertEqual(len(moves), 8)  # 0.0 at the start, then 7 fade steps

    def test_snapshot_is_json(self):
        snap = self.state.snapshot(T0 + 45)
        json.dumps(snap)
        self.assertEqual(snap["live"], "deck2")
        self.assertEqual(snap["live_decks"], [2])
        self.assertEqual(len(snap["recent_transitions"]), 1)
        self.assertIsNone(snap["transition"])


class EdgeCaseTest(unittest.TestCase):
    def base(self):
        ev = []
        ev += replay.slide(0xB6, 0x1F, 0.5, 0.0)
        ev += replay.slide(0xB0, 0x13, 1.0, 0.0)
        ev += replay.slide(0xB1, 0x13, 0.0, 0.0)
        ev += replay.press(0x90, 0x0B, 1.0)  # deck 1 playing
        ev += replay.press(0x91, 0x0B, 2.0)  # deck 2 playing, fader down
        return ev

    def test_pulled_back(self):
        ev = self.base()
        ev += replay.slide(0xB1, 0x13, 0.6, 5.0)  # deck 2 in
        ev += replay.slide(0xB1, 0x13, 0.05, 8.0)  # and back out
        _, recs = run_script(ev)
        self.assertEqual(live_timeline(recs), [("deck1", 1.0), ("both", 5.0), ("deck1", 8.0)])
        tr = next(r for r in recs if r["kind"] == "transition")
        self.assertEqual((tr["from_deck"], tr["to_deck"], tr["outcome"]), (1, 1, "pulled back"))

    def test_hysteresis_no_flicker(self):
        ev = self.base()
        for i, v in enumerate([0.30, 0.22, 0.28, 0.18, 0.24]):  # above ON, then wobbling above OFF
            ev += replay.slide(0xB1, 0x13, v, 5.0 + i)
        ev += replay.slide(0xB1, 0x13, 0.10, 12.0)
        _, recs = run_script(ev)
        self.assertEqual(live_timeline(recs), [("deck1", 1.0), ("both", 5.0), ("deck1", 12.0)])

    def test_cue_preview_and_play_during_hold(self):
        ev = []
        ev += replay.slide(0xB0, 0x13, 1.0, 0.0)
        ev += [(1.0, [0x90, 0x0C, 0x7F]), (2.0, [0x90, 0x0C, 0x00])]  # hold CUE while paused
        ev += [(3.0, [0x90, 0x0C, 0x7F]), (3.5, [0x90, 0x0B, 0x7F]), (3.6, [0x90, 0x0B, 0x00]),
               (4.0, [0x90, 0x0C, 0x00])]  # hold CUE, press PLAY, let go: keeps playing
        ev += replay.press(0x90, 0x0C, 6.0)  # CUE while playing: back to the cue point, paused
        state, recs = run_script(ev)
        self.assertEqual(live_timeline(recs), [("deck1", 1.0), ("none", 2.0), ("deck1", 3.0), ("none", 6.0)])
        self.assertFalse(state.decks[1].playing)

    def test_crossfader_thru_ignores_crossfader(self):
        ev = self.base()
        ev += replay.slide(0xB1, 0x13, 1.0, 5.0)
        ev += replay.slide(0xB6, 0x1F, 1.0, 6.0)
        _, recs = run_script(ev, crossfader_thru=True)
        self.assertEqual(live_timeline(recs), [("deck1", 1.0), ("both", 5.0)])

    def test_load_stops_the_deck(self):
        ev = self.base() + replay.press(0x96, 0x46, 5.0)  # load onto live deck 1
        state, recs = run_script(ev)
        self.assertFalse(state.decks[1].playing)
        load = next(r for r in recs if r["kind"] == "load")
        self.assertIn("warning", load)
        self.assertEqual(live_timeline(recs)[-1], ("none", 5.0))


class ListenerTest(unittest.TestCase):
    def test_jsonl_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "midi" / "session-test.jsonl"
            listener = Listener(path)
            listener.note("start", t=T0)
            for t, msg in replay.short_set():
                listener.on_message(msg, T0 + t)
            listener.close()
            lines = [json.loads(x) for x in path.read_text().splitlines()]
        kinds = {r["kind"] for r in lines}
        self.assertTrue({"start", "load", "live", "transition", "transition_start", "move", "press"} <= kinds)
        self.assertTrue(all("t" in r and "ts" in r for r in lines))

    def test_find_port_prefers_exact(self):
        names = ["DDJ-FLX4 something else", "DDJ-FLX4", "IAC Driver Bus 1"]
        self.assertEqual(find_port(names, "ddj-flx4"), (1, "DDJ-FLX4"))
        self.assertEqual(find_port(["x DDJ-FLX4 y"], "DDJ-FLX4"), (0, "x DDJ-FLX4 y"))
        self.assertIsNone(find_port(["IAC Driver Bus 1"], "DDJ-FLX4"))

    def test_endpoint_is_get_only(self):
        listener = Listener()
        for t, msg in replay.short_set():
            listener.on_message(msg, T0 + t)
        server = make_http(listener, "127.0.0.1", 0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}"
        try:
            with urllib.request.urlopen(base + "/state") as resp:
                self.assertEqual(resp.headers["Access-Control-Allow-Origin"], "*")
                snap = json.load(resp)
            self.assertEqual(snap["live"], "deck2")
            self.assertEqual(snap["messages"], len(replay.short_set()))
            for method in ("POST", "PUT", "DELETE"):
                req = urllib.request.Request(base + "/state", data=b"{}", method=method)
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(req)
                self.assertEqual(ctx.exception.code, 501, method)
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(base + "/other")
            self.assertEqual(ctx.exception.code, 404)
        finally:
            server.shutdown()
            server.server_close()


class ReadOnlyTest(unittest.TestCase):
    def test_listener_code_never_sends(self):
        """Nothing that runs beside Rekordbox can create a MIDI output or send a message."""
        for name in ("flx4.py", "live.py", "listen.py", "check.py"):
            src = (HERE / name).read_text()
            for banned in ("MidiOut", "send_message", "open_virtual_port"):
                self.assertNotIn(banned, src, f"{banned} in {name}")


@unittest.skipUnless(HAVE_RTMIDI, "python-rtmidi not installed")
class VirtualPortTest(unittest.TestCase):
    """End to end through CoreMIDI: a virtual source plays the set, the listener reads it."""

    def test_replay_through_virtual_port(self):
        from listen import close_input, open_input

        port = f"AR replay test {time.time_ns()}"
        vc = replay.VirtualController(port)
        labels: list[str] = []
        listener = Listener(echo=lambda ev, recs: labels.extend(r["live"] for r in recs if r["kind"] == "live"))
        midi_in = None
        try:
            for _ in range(20):  # CoreMIDI can take a moment to list a new source
                midi_in, name = open_input(port, listener.on_message)
                if midi_in:
                    break
                time.sleep(0.05)
            self.assertIsNotNone(midi_in, "virtual port never appeared")
            self.assertEqual(name, port)
            speed = 30.0
            vc.play(replay.short_set(), speed=speed)
            time.sleep(0.3)
        finally:
            close_input(midi_in)
            vc.close()
        self.assertEqual(listener.messages, len(replay.short_set()))
        self.assertEqual(labels, [label for label, _ in replay.EXPECTED_LIVE])
        tr = listener.state.transitions
        self.assertEqual([(x["from_deck"], x["to_deck"], x["outcome"]) for x in tr], [(1, 2, "handover")])
        self.assertAlmostEqual(tr[0]["seconds"], 11.0 / speed, delta=0.15)


if __name__ == "__main__":
    unittest.main(verbosity=2)
