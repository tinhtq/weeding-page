#!/usr/bin/env python3
"""Static server for ./site plus a tiny JSON API:
  POST /api/rsvp    -> appends to data/rsvp.jsonl
  GET  /api/wishes  -> latest 100 guestbook wishes
  POST /api/wishes  -> appends to data/wishes.jsonl
shortcut: single process, JSONL files, in-memory rate limit. Move to a real DB if guests > a few thousand."""
import json, os, time, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")
DATA = os.path.join(ROOT, "data")
PORT = int(os.environ.get("PORT", "8081"))
lock = threading.Lock()
hits = {}  # (ip, route) -> [timestamps]

CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; "
       "connect-src 'self'; media-src 'self'; frame-src https://www.google.com https://maps.google.com; frame-ancestors 'none'")


def read_jsonl(name, limit):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    return rows[-limit:][::-1]


def append_jsonl(name, rec):
    os.makedirs(DATA, exist_ok=True)
    with lock, open(os.path.join(DATA, name), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


class H(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".ics": "text/calendar; charset=utf-8",
                      ".woff2": "font/woff2", ".wav": "audio/wav", ".svg": "image/svg+xml"}

    def __init__(self, *a, **k):
        super().__init__(*a, directory=SITE, **k)

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Content-Security-Policy", CSP)
        p = self.path.split("?")[0]
        if p.startswith(("/fonts/", "/img/")) or p.endswith(".wav"):
            self.send_header("Cache-Control", "public, max-age=604800")
        else:
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _json(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _limited(self, route, n=5, window=60):
        key = (self.client_address[0], route)
        now = time.time()
        recent = [t for t in hits.get(key, []) if now - t < window]
        hits[key] = recent + [now]
        return len(recent) >= n

    def _body(self):
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > 4096:
            raise ValueError("size")
        return json.loads(self.rfile.read(n))

    def do_GET(self):
        if self.path.split("?")[0] == "/api/wishes":
            return self._json(200, read_jsonl("wishes.jsonl", 100))
        return super().do_GET()

    def do_POST(self):
        route = self.path.split("?")[0]
        if route not in ("/api/rsvp", "/api/wishes"):
            return self._json(404, {"error": "not found"})
        if self._limited(route):
            return self._json(429, {"error": "too many"})
        try:
            d = self._body()
            if d.get("website"):  # honeypot: pretend success
                return self._json(200, {"ok": True})
            name = str(d.get("name", "")).strip()[:60]
            if not name:
                raise ValueError("name")
            ts = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            if route == "/api/rsvp":
                att = d.get("attending")
                guests = int(d.get("guests", 1))
                side = d.get("side", "both")
                if att not in ("yes", "no") or not 1 <= guests <= 10 or side not in ("groom", "bride", "both"):
                    raise ValueError("fields")
                append_jsonl("rsvp.jsonl", {"ts": ts, "name": name, "attending": att, "guests": guests, "side": side,
                                            "diet": str(d.get("diet", ""))[:200], "message": str(d.get("message", ""))[:500]})
                return self._json(200, {"ok": True})
            msg = str(d.get("message", "")).strip()[:400]
            if not msg:
                raise ValueError("message")
            rec = {"ts": ts, "name": name, "message": msg}
            append_jsonl("wishes.jsonl", rec)
            return self._json(200, {"ok": True, "wish": rec})
        except (ValueError, TypeError, json.JSONDecodeError):
            return self._json(400, {"error": "invalid"})

    def log_message(self, fmt, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
