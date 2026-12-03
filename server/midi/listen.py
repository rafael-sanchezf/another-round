# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["python-rtmidi>=1.5,<2"]
# ///
"""Another Round: listen to the DDJ-FLX4 beside Rekordbox and say which deck is live.

Strictly read only. It opens the controller's MIDI input and nothing else: it never opens the
controller's MIDI output and never sends a message, so it cannot change what Rekordbox or the
controller does. macOS lets several programs read one MIDI input at once.

    uv run --script server/midi/listen.py

Logs to data/midi/session-<date>.jsonl and serves the current state at
http://<this Mac>:8431/state (GET only) for the app to poll.
"""

from __future__ import annotations

import argparse
import json
import signal
import sys
import threading
import time
from collections import Counter
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # flx4.py and live.py sit beside this

from flx4 import Decoder
from live import LiveDecks, iso

REPO = Path(__file__).resolve().parents[2]
LOG_DIR = REPO / "data" / "midi"
HTTP_PORT = 8431
PORT_MATCH = "DDJ-FLX4"
CAVEAT = "Which deck is live comes from what is pressed and moved on the controller, not from Rekordbox."


class Listener:
    """Decoder, live-deck state and the JSONL log. Safe to call from the MIDI thread."""

    def __init__(self, log_path: Path | None = None, crossfader_thru: bool = False, echo=None):
        self.decoder = Decoder()
        self.state = LiveDecks(crossfader_thru)
        self.lock = threading.Lock()
        self.messages = 0
        self.last_message: float | None = None
        self.seen: Counter = Counter()  # (control, deck) -> count
        self.port: str | None = None
        self.connected = False
        self.started = time.time()
        self.echo = echo  # called with (event, records) after each message, for the check
        self._log = None
        if log_path:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            self._log = open(log_path, "a", buffering=1, encoding="utf-8")  # noqa: SIM115  open for the whole run

    def on_message(self, msg, t: float | None = None) -> list[dict]:
        t = time.time() if t is None else t
        with self.lock:
            self.messages += 1
            self.last_message = t
            ev = self.decoder.feed(msg)
            if ev is None:
                return []
            self.seen[(ev.control, ev.deck)] += 1
            records = self.state.feed(ev, t)
            for rec in records:
                self._write(rec)
        if self.echo:
            self.echo(ev, records)
        return records

    def note(self, kind: str, t: float | None = None, **fields) -> None:
        t = time.time() if t is None else t
        with self.lock:
            self._write({"t": iso(t), "ts": round(t, 3), "kind": kind, **fields})

    def snapshot(self) -> dict:
        with self.lock:
            snap = self.state.snapshot(time.time())
            snap.update(
                port=self.port,
                connected=self.connected,
                messages=self.messages,
                last_message=iso(self.last_message),
                started=iso(self.started),
                caveat=CAVEAT,
            )
            return snap

    def close(self) -> None:
        if self._log:
            self._log.close()
            self._log = None

    def _write(self, rec: dict) -> None:
        if self._log:
            self._log.write(json.dumps(rec, ensure_ascii=False) + "\n")


# --- the GET-only endpoint ---------------------------------------------------------------------


def make_http(listener: Listener, host: str, port: int) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        # Only do_GET exists: any other method gets 501 from BaseHTTPRequestHandler.
        def do_GET(self):
            if self.path.split("?")[0] not in ("/", "/state"):
                self.send_error(404, "Only /state is served")
                return
            body = json.dumps(listener.snapshot(), ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Access-Control-Allow-Origin", "*")  # the sketch on :8420 polls it
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):  # quiet: the app polls often
            pass

    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    return server


# --- MIDI, input side only -----------------------------------------------------------------------


def find_port(names: list[str], match: str) -> tuple[int, str] | None:
    """The input whose name is `match`, else the first that contains it (case ignored)."""
    m = match.lower()
    exact = [i for i, n in enumerate(names) if n.lower() == m]
    loose = [i for i, n in enumerate(names) if m in n.lower()]
    found = exact or loose
    return (found[0], names[found[0]]) if found else None


def open_input(match: str, on_message):
    """Open the matching MIDI input for reading. Returns (midi_in, name) or (None, None).

    Only rtmidi.MidiIn is ever created here: an input reads, it cannot send.
    """
    import rtmidi

    midi_in = rtmidi.MidiIn(name="Another Round listener")
    found = find_port(midi_in.get_ports(), match)
    if not found:
        midi_in.delete()
        return None, None
    index, name = found
    midi_in.open_port(index, name="Another Round (read only)")
    midi_in.set_callback(lambda event, _data: on_message(event[0]))
    return midi_in, name


def close_input(midi_in) -> None:
    if midi_in is not None:
        midi_in.cancel_callback()
        midi_in.close_port()
        midi_in.delete()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", default=PORT_MATCH, help=f"MIDI input name to read (default {PORT_MATCH!r})")
    ap.add_argument("--http-port", type=int, default=HTTP_PORT, help=f"state endpoint port (default {HTTP_PORT})")
    ap.add_argument("--host", default="0.0.0.0", help="address to serve on (default all, so the iPad can poll)")
    ap.add_argument("--log-dir", type=Path, default=LOG_DIR)
    ap.add_argument("--crossfader-thru", action="store_true", help="Rekordbox's crossfader assign is THRU")
    args = ap.parse_args(argv)

    import rtmidi

    def stop(*_):  # a plain `kill` ends it as cleanly as Ctrl-C, with a "stop" line in the log
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    log_path = args.log_dir / f"session-{date.today().isoformat()}.jsonl"
    listener = Listener(log_path, args.crossfader_thru)
    listener.note("start", port_match=args.port, http_port=args.http_port, crossfader_thru=args.crossfader_thru)
    server = make_http(listener, args.host, args.http_port)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"State: http://localhost:{args.http_port}/state   Log: {log_path}")
    print("Read only: the controller's output is never opened. Ctrl-C stops.")

    probe = rtmidi.MidiIn(name="Another Round port watch")
    midi_in, waiting_said = None, False
    try:
        while True:
            present = find_port(probe.get_ports(), args.port)
            if midi_in is None and present:
                midi_in, name = open_input(args.port, listener.on_message)
                if midi_in:
                    listener.port, listener.connected, waiting_said = name, True, False
                    listener.note("connected", port=name)
                    print(f"Listening to {name!r}.")
            elif midi_in is not None and not present:
                close_input(midi_in)
                midi_in, listener.connected = None, False
                listener.note("disconnected", port=listener.port)
                print(f"{listener.port!r} went away; waiting for it to come back.")
            elif midi_in is None and not waiting_said:
                print(f"Waiting for a MIDI input named like {args.port!r} (plug the controller in).")
                waiting_said = True
            time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        close_input(midi_in)
        probe.delete()
        listener.note("stop", messages=listener.messages)
        listener.close()
        server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
