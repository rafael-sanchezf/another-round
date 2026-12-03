"""Serve the beat lab over HTTPS on port 8443, so the iPad's Safari will give the page its microphone.

    python3 apps/web/beat/serve.py            # https://<this Mac's address>:8443/beat/
    python3 apps/web/beat/serve.py --plain    # http on localhost:8443 only, for checks on the Mac

Serves apps/web/ (so play mode can later import ../beat/), with caching off. Standard library plus
the openssl command. Certificates live in data/certs/ (never committed):

    dj-map-local-ca.crt / .key   a small certificate authority, made once. The iPad trusts it once.
                                 It is limited to local names and private addresses (name
                                 constraints), so it cannot vouch for any public website.
    server.crt / .key            this Mac's certificate, signed by it, naming localhost, the Mac's
                                 .local name and its wifi address. Re-issued here whenever the
                                 wifi address changes; the iPad needs nothing new.

Nothing is added to the Mac's keychain. The iPad steps are in apps/web/beat/README.md.
"""

import functools
import http.server
import os
import pathlib
import socket
import ssl
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]  # apps/web
REPO = ROOT.parents[1]
CERTS = REPO / "data" / "certs"
CA_KEY, CA_CRT = CERTS / "dj-map-local-ca.key", CERTS / "dj-map-local-ca.crt"
KEY, CRT = CERTS / "server.key", CERTS / "server.crt"
PORT = 8443


def lan_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # no packet is sent; this only picks the wifi interface
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def local_name():
    try:
        name = subprocess.run(["scutil", "--get", "LocalHostName"], capture_output=True, text=True).stdout.strip()
    except OSError:
        name = ""
    return f"{name or socket.gethostname().split('.')[0]}.local"


def openssl(*args):
    subprocess.run(["openssl", *args], check=True, capture_output=True)


def make_ca():
    CERTS.mkdir(parents=True, exist_ok=True)
    openssl(
        "req", "-x509", "-new", "-newkey", "rsa:2048", "-sha256", "-days", "1825", "-nodes",
        "-keyout", str(CA_KEY), "-out", str(CA_CRT), "-subj", "/CN=dj-map local CA",
        "-addext", "basicConstraints=critical,CA:TRUE,pathlen:0",
        "-addext", "keyUsage=critical,keyCertSign,cRLSign",
        "-addext", "nameConstraints=critical,permitted;DNS:localhost,permitted;DNS:local,"
        "permitted;IP:127.0.0.0/255.0.0.0,permitted;IP:10.0.0.0/255.0.0.0,"
        "permitted;IP:172.16.0.0/255.240.0.0,permitted;IP:192.168.0.0/255.255.0.0",
    )
    CA_KEY.chmod(0o600)


def server_names():
    return ["localhost", local_name()], sorted({"127.0.0.1", lan_address()})


def cert_covers(dns, ips):
    if not CRT.exists():
        return False
    out = subprocess.run(["openssl", "x509", "-in", str(CRT), "-noout", "-ext", "subjectAltName", "-checkend", "86400"],
                         capture_output=True, text=True)
    if out.returncode != 0:  # expires within a day
        return False
    text = out.stdout
    return all(f"DNS:{d}" in text for d in dns) and all(f"IP Address:{ip}" in text for ip in ips)


def make_server_cert(dns, ips):
    san = ",".join([f"DNS:{d}" for d in dns] + [f"IP:{ip}" for ip in ips])
    with tempfile.TemporaryDirectory() as tmp:
        csr, ext = pathlib.Path(tmp) / "server.csr", pathlib.Path(tmp) / "ext.cnf"
        ext.write_text(
            "basicConstraints=critical,CA:FALSE\n"
            "keyUsage=critical,digitalSignature,keyEncipherment\n"
            "extendedKeyUsage=serverAuth\n"
            f"subjectAltName={san}\n"
        )
        openssl("req", "-new", "-newkey", "rsa:2048", "-nodes", "-keyout", str(KEY), "-out", str(csr),
                "-subj", "/CN=dj-map")
        # 397 days: inside Apple's limit for server certificates
        openssl("x509", "-req", "-in", str(csr), "-CA", str(CA_CRT), "-CAkey", str(CA_KEY), "-set_serial",
                str(int.from_bytes(os.urandom(8), "big")), "-days", "397", "-sha256",
                "-extfile", str(ext), "-out", str(CRT))
    KEY.chmod(0o600)


def ensure_certs():
    if not (CA_KEY.exists() and CA_CRT.exists()):
        make_ca()
        print(f"Made the local certificate authority: {CA_CRT.relative_to(REPO)}")
    dns, ips = server_names()
    if not cert_covers(dns, ips):
        make_server_cert(dns, ips)
        print(f"Issued this Mac's certificate for {', '.join(dns + ips)}")
    return dns, ips


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", "/beat/")
            self.end_headers()
            return
        if self.path == "/ca.crt":  # for the iPad: Safari offers to install it as a profile
            body = CA_CRT.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/x-x509-ca-cert")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def log_message(self, fmt, *args):  # quieter log: one short line per request
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))


def main():
    plain = "--plain" in sys.argv
    port = PORT
    if "--port" in sys.argv:
        port = int(sys.argv[sys.argv.index("--port") + 1])
    handler = functools.partial(Handler, directory=str(ROOT))
    host = "127.0.0.1" if plain else "0.0.0.0"
    with http.server.ThreadingHTTPServer((host, port), handler) as httpd:
        if plain:
            print(f"Beat lab on this Mac only: http://localhost:{port}/beat/", flush=True)
        else:
            dns, ips = ensure_certs()
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(str(CRT), str(KEY))
            httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
            print(f"Beat lab on this Mac:  https://localhost:{port}/beat/")
            print(f"On the iPad:           https://{dns[1]}:{port}/beat/  or  https://{lan_address()}:{port}/beat/")
            print(f"Certificate for the iPad, once: https://{lan_address()}:{port}/ca.crt  (or AirDrop {CA_CRT.relative_to(REPO)})",
                  flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
