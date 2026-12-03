# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["python-rtmidi>=1.5,<2"]
# ///
"""Rafa's 2-minute check: can a second program read the DDJ-FLX4 while Rekordbox has it open?

    uv run --script server/midi/check.py

Read only, like the listener: it opens the controller's MIDI input and never sends anything.
Prints whether the FLX4 is visible, whether messages arrive while Rekordbox runs, and the live
deck as the faders move. Saves the outcome to data/midi/check-<date>-<time>.json.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from listen import LOG_DIR, PORT_MATCH, Listener, close_input, find_port, open_input

CHECKLIST = [
    (("load", 1), "LOAD deck 1"),
    (("load", 2), "LOAD deck 2"),
    (("play", 1), "PLAY deck 1"),
    (("play", 2), "PLAY deck 2"),
    (("channel_fader", 1), "fader 1"),
    (("channel_fader", 2), "fader 2"),
    (("crossfader", None), "crossfader"),
]
NAMES = {"deck1": "deck 1", "deck2": "deck 2", "both": "BOTH (a transition)", "none": "none"}

VERDICTS = {
    "works": (
        "WORKS. The FLX4 talks to a second program while Rekordbox has it open.",
        "Phase 3, route 2 is open: the listener can run beside Rekordbox during a set.",
    ),
    "works_without_rekordbox": (
        "The listener hears the FLX4, but Rekordbox was not open, so sharing is still untested.",
        "Open Rekordbox, let it find the controller, and run this again.",
    ),
    "silent": (
        "NOTHING ARRIVED while Rekordbox was open.",
        (
            "If you moved a fader, Rekordbox keeps the controller to itself: route 2 is closed as "
            "built, and phase 3 leans on route 1 (play history) and route 3 (matching the sound). "
            "If you did not, run it again and move fader 1."
        ),
    ),
    "silent_no_rekordbox": (
        "NOTHING ARRIVED, even without Rekordbox.",
        "Was anything moved? If so, the input listed above is not the controller; tell Claude its name.",
    ),
    "not_visible": (
        "The FLX4 is not in this Mac's MIDI inputs.",
        (
            "Plug it in by USB and run again. If Rekordbox sees it and this still does not, macOS is "
            "hiding it from other programs: route 2 is closed as built."
        ),
    ),
    "open_failed": (
        "macOS refused to let a second program open the FLX4.",
        "Route 2 is closed as built; phase 3 leans on routes 1 and 3.",
    ),
}


def rekordbox_running() -> bool:
    """True if a process named rekordbox is running. Reads the process list only."""
    out = subprocess.run(["ps", "-axo", "comm="], capture_output=True, text=True, check=False).stdout
    return any(Path(line.strip()).name.lower() == "rekordbox" for line in out.splitlines())


def bar(v: float) -> str:
    n = round(v * 10)
    return "#" * n + "." * (10 - n)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seconds", type=int, default=90, help="how long to listen (default 90)")
    ap.add_argument("--port", default=PORT_MATCH)
    ap.add_argument("--crossfader-thru", action="store_true", help="Rekordbox's crossfader assign is THRU")
    args = ap.parse_args(argv)

    import rtmidi

    stamp = datetime.now().strftime("%Y-%m-%d-%H%M")
    result: dict = {"at": datetime.now().astimezone().isoformat(timespec="seconds")}
    print("Another Round: FLX4 check. Read only: nothing is sent to the controller.\n")

    rb_start = rekordbox_running()
    result["rekordbox_running_at_start"] = rb_start
    print(f"1. Rekordbox open: {'yes' if rb_start else 'NO (open it first for the real test)'}")

    probe = rtmidi.MidiIn(name="Another Round check")
    inputs = probe.get_ports()
    probe.delete()
    result["midi_inputs"] = inputs
    found = find_port(inputs, args.port)
    print(f"2. FLX4 visible to a second program: {'yes, ' + repr(found[1]) if found else 'NO'}")
    print(f"   All MIDI inputs: {', '.join(inputs) if inputs else '(none)'}")
    if not found:
        return finish(result, "not_visible", stamp)

    t0 = time.time()
    last_shown: dict = {}
    live_path = ["none"]

    def echo(ev, records):
        dt = time.time() - t0
        key = (ev.control, ev.deck)
        if ev.value is not None and ev.coarse:
            if abs(ev.value - last_shown.get(key, -1)) >= 0.1 or ev.value in (0.0, 1.0):
                last_shown[key] = ev.value
                who = "crossfader" if ev.deck is None else f"{ev.control.replace('_', ' ')} {ev.deck}"
                print(f"   {dt:5.1f}s  {who:<17} {bar(ev.value)} {ev.value:.2f}")
        elif ev.pressed:
            what = f"{ev.mode} pad {ev.pad}" if ev.pad else ev.control
            print(f"   {dt:5.1f}s  deck {ev.deck}  {what.replace('_', ' ').upper()}")
        for rec in records:
            if rec["kind"] == "live":
                live_path.append(rec["live"])
                print(f"   {dt:5.1f}s  >>> LIVE: {NAMES[rec['live']]}")
            elif rec["kind"] == "transition":
                print(f"   {dt:5.1f}s  >>> transition {rec['from_deck']} -> {rec['to_deck']}, "
                      f"{rec['seconds']}s, {rec['outcome']}")

    listener = Listener(LOG_DIR / f"check-{stamp}.jsonl", args.crossfader_thru, echo=echo)
    try:
        midi_in, name = open_input(args.port, listener.on_message)
    except Exception as exc:  # noqa: BLE001  any refusal from CoreMIDI is the finding itself
        result["open_error"] = repr(exc)
        return finish(result, "open_failed", stamp)
    listener.port, listener.connected = name, True
    listener.note("check_start", port=name, rekordbox_running=rb_start)

    print(f"\n3. Listening for {args.seconds} seconds. On the controller, volume low:")
    print("   a. LOAD a song on deck 1 and on deck 2, then PLAY both")
    print("   b. Fader 1 up, fader 2 down             expect: LIVE deck 1")
    print("   c. Fader 2 up                           expect: LIVE BOTH")
    print("   d. Crossfader all the way right         expect: LIVE deck 2")
    print("   Watch that Rekordbox still follows every move. Ctrl-C ends early.\n")
    try:
        end = time.time() + args.seconds
        while time.time() < end:
            time.sleep(0.2)
            if all(listener.seen[k] for k, _ in CHECKLIST) and "deck2" in live_path and "both" in live_path:
                end = min(end, time.time() + 3)  # all done: stop shortly after
    except KeyboardInterrupt:
        pass
    finally:
        close_input(midi_in)

    rb_end = rekordbox_running()
    seen = {label: bool(listener.seen[k]) for k, label in CHECKLIST}
    result.update(
        port=name,
        rekordbox_running_at_end=rb_end,
        messages=listener.messages,
        seconds_listened=round(time.time() - t0, 1),
        seen=seen,
        live_path=live_path,
        transitions=listener.state.transitions,
    )
    listener.note("check_end", messages=listener.messages, rekordbox_running=rb_end)
    listener.close()

    print("\nResult")
    print(f"   Messages received: {listener.messages}   Rekordbox open the whole time: "
          f"{'yes' if rb_start and rb_end else 'no'}")
    print("   Seen: " + ", ".join(f"{label} {'yes' if ok else 'no'}" for label, ok in seen.items()))
    print("   Live deck went: " + " -> ".join(NAMES[x] for x in live_path))
    if listener.messages and rb_start and rb_end:
        verdict = "works"
    elif listener.messages:
        verdict = "works_without_rekordbox"
    elif rb_start:
        verdict = "silent"
    else:
        verdict = "silent_no_rekordbox"
    return finish(result, verdict, stamp)


def finish(result: dict, verdict: str, stamp: str) -> int:
    headline, meaning = VERDICTS[verdict]
    result.update(verdict=verdict, headline=headline, meaning=meaning)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    path = LOG_DIR / f"check-{stamp}.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nVerdict: {headline}\n   {meaning}\n   Also tell Claude whether Rekordbox kept following "
          f"the controller.\n   Saved: {path}")
    return 0 if verdict == "works" else 1


if __name__ == "__main__":
    sys.exit(main())
