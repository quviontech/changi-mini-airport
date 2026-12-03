"""Local test server for the Changi mini airport DEMO (same idea as Footprint's tools/serve.py).

Like `python -m http.server`, but sends Cache-Control: no-cache so an iPhone / iPad always picks up edited files,
and prints the LAN addresses to open on a device on the same Wi-Fi.

    python tools/serve.py                 # port 8123 on all interfaces (LAN)
    python tools/serve.py 8124 127.0.0.1  # this PC only
Standard library only.
"""
import http.server
import os
import socket
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


def lan_ips():
    ips = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    return sorted(ip for ip in ips if not ip.startswith(("127.", "169.254.")))


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8123
    bind = sys.argv[2] if len(sys.argv) > 2 else "0.0.0.0"
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    print("Serving %s on http://%s:%d" % (ROOT, bind, port))
    if bind == "0.0.0.0":
        for ip in lan_ips():
            print("  iPhone / iPad (same Wi-Fi): http://%s:%d/" % (ip, port))
    sys.stdout.flush()
    http.server.ThreadingHTTPServer((bind, port), Handler).serve_forever()
