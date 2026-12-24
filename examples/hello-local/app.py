"""Avvio: `python app.py`. Serve la schermata Benvenuto sul computer locale e apre il browser."""

import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from greetings import Refused, greet

VERSION = "Saluti 0.2"
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "static", "index.html")


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        # Screen:Benvenuto, iniziale per il Visitatore.
        if self.path in ("/", "/index.html"):
            with open(PAGE, encoding="utf-8") as f:
                self._send(200, f.read(), "text/html")
        else:
            self._send(404, "", "text/plain")

    def do_POST(self):
        # Action:Saluta
        if self.path != "/saluta":
            self._send(404, "", "text/plain")
            return
        try:
            length = min(int(self.headers.get("Content-Length") or 0), 10_000)
            body = json.loads(self.rfile.read(length) or b"{}")
            name = body.get("nome") if isinstance(body, dict) else None
            result = {"risultato": greet(name)}
        except Refused as r:
            result = {"rifiutata": r.message}
        except ValueError:
            self._send(400, "", "text/plain")
            return
        self._send(200, json.dumps(result, ensure_ascii=False), "application/json")

    def log_message(self, *args):
        pass


def serve(port=0):
    """Solo sul computer locale (profilo: senza server, senza collegamento a internet)."""
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    server = serve(port)
    url = "http://127.0.0.1:%d/" % server.server_address[1]
    print("%s: %s  (Ctrl+C per chiudere)" % (VERSION, url))
    if os.environ.get("UC_NO_BROWSER") != "1":
        threading.Timer(0.3, webbrowser.open, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
