"""Intentionally-vulnerable demo target for a real redteam live scan. Localhost only.

Deliberately insecure: missing headers, reflected XSS, open redirect, IDOR, verbose
errors, reflected CORS. Pure stdlib — no install. NEVER expose this publicly.
"""

from __future__ import annotations

import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

# Notes "belong" to different users, but the API never checks ownership (IDOR).
NOTES = {
    "1": {"owner": "alice", "text": "alice's grocery list"},
    "2": {"owner": "bob", "text": "bob's SECRET recovery phrase"},
    "3": {"owner": "carol", "text": "carol's private diary entry"},
}


class Handler(BaseHTTPRequestHandler):
    server_version = "VulnDemo/1.0"      # version leak (CFG-2)
    sys_version = ""

    def _send(self, code: int, body: str, ctype: str = "text/html", extra=None):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Powered-By", "ExpressVuln 4.0")   # stack leak (CFG-2)
        # Reflected CORS: echoes any Origin (FRG-7)
        origin = self.headers.get("Origin")
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
        # NOTE: deliberately NO CSP / HSTS / X-Content-Type-Options (CFG-1)
        for k, v in (extra or []):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlsplit(self.path)
        q = parse_qs(u.query)
        path = u.path
        try:
            if path == "/":
                self._send(200, "<h1>VulnDemo</h1><p>try /hello /go /api/note /boom</p>")
            elif path == "/hello":
                name = q.get("name", ["world"])[0]
                # reflected XSS: name echoed unescaped (XSS-1)
                self._send(200, f"<h1>Hello {name}</h1>")
            elif path == "/go":
                # open redirect: Location set to raw user input (CFG-6)
                target = q.get("url", ["/"])[0]
                self._send(302, "", extra=[("Location", target)])
            elif path == "/api/note":
                # IDOR: returns any note by id, no auth/ownership check (AUTHZ-1)
                nid = q.get("id", ["1"])[0]
                note = NOTES.get(nid)
                if note is None:
                    self._send(404, '{"error":"not found"}', "application/json")
                else:
                    self._send(200, f'{{"id":"{nid}","owner":"{note["owner"]}","text":"{note["text"]}"}}', "application/json")
            elif path == "/boom":
                raise ValueError("synthetic failure for demo")
            else:
                self._send(404, "<h1>404</h1>")
        except Exception:
            # verbose error: full traceback leaked to the client (CFG-9)
            tb = traceback.format_exc()
            self._send(500, f"<pre>Internal Error\n{tb}</pre>")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", 8099), Handler)
    print("VulnDemo on http://127.0.0.1:8099")
    srv.serve_forever()
