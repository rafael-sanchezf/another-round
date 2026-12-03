"""Serve the sketch to the iPad and iPhone on the same wifi, with caching off.

Python's built-in server lets browsers cache files, so an edit would not show on the iPad until
its cache expired. This one tells every browser to fetch fresh each time. Standard library only.

    python3 apps/web/serve.py            # http://<this Mac's address>:8420
"""

import functools
import http.server
import pathlib
import socket
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8420
ROOT = pathlib.Path(__file__).resolve().parent / "sketch"
# Album covers and artist photos from fetch_art.py live in data/ (never committed), served at /art/.
ART = (pathlib.Path(__file__).resolve().parents[2] / "data" / "art").resolve()


class NoCache(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        clean = urllib.parse.unquote(path.split("?", 1)[0].split("#", 1)[0])
        if clean == "/layout/neighbours.json":  # the placement model's nearest songs, read only
            layout = ART.parent / "layout"
            v2 = layout / "neighbours-v2.json"  # map v2 (2026-12-03), when it has been built
            return str(v2 if v2.exists() else layout / "neighbours.json")
        if clean.startswith("/art/"):
            target = (ART / clean[len("/art/"):]).resolve()
            return str(target if ART in target.parents else ART / "missing")
        return super().translate_path(path)

    def end_headers(self):
        images = self.path.startswith("/art/") and not self.path.endswith(".json")
        self.send_header("Cache-Control", "max-age=86400" if images else "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):  # quieter log: one short line per request
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))


def lan_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # no packet is sent; this only picks the wifi interface
            return s.getsockname()[0]
    except OSError:
        return "localhost"


if __name__ == "__main__":
    handler = functools.partial(NoCache, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("0.0.0.0", PORT), handler) as httpd:
        print(f"Sketch on this Mac:  http://localhost:{PORT}")
        print(f"On the iPad/iPhone: http://{lan_address()}:{PORT}", flush=True)
        httpd.serve_forever()
