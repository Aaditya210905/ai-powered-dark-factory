"""Stage 1: a single shared, in-memory counter HTTP service.

Public endpoints
    GET  /health             -> 200 {"status": "ok"}
    GET  /counter            -> 200 {"value": <current>}
    POST /counter/increment  -> 200 {"value": <current + 1>}
    POST /_test/reset        -> 204 (empty body), seeds <current> with {"value": n}

Design notes
    * Standard library only: there is nothing to pip-install and the running
      container never needs outbound network access.
    * All state is in memory. It starts at integer 0 on every service start.
    * One lock guards the counter so concurrent increments never lose an update
      and a completed reset is immediately visible to every subsequent read.
"""
from __future__ import annotations

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

MIN_VALUE = 0
MAX_VALUE = 1_000_000

_LOCK = threading.Lock()
_VALUE = 0

_KNOWN_PATHS = frozenset({
    "/health",
    "/counter",
    "/counter/increment",
    "/_test/reset",
})


def get_value() -> int:
    """Read the shared value under the lock."""
    with _LOCK:
        return _VALUE


def increment() -> int:
    """Add exactly one and return the new shared value."""
    global _VALUE
    with _LOCK:
        _VALUE += 1
        return _VALUE


def reset_value(value: int) -> None:
    """Replace the shared value; completed before the 204 is sent."""
    global _VALUE
    with _LOCK:
        _VALUE = value


class Handler(BaseHTTPRequestHandler):
    """Small, explicit router. Anything unrouted is a stable JSON error."""

    protocol_version = "HTTP/1.1"

    def log_message(self, *args):  # silence per-request access logs
        pass

    # ---------- response helpers ----------
    def send_json(self, status: int, payload) -> None:
        body = b"" if payload is None else json.dumps(
            payload, separators=(",", ":")
        ).encode("utf-8")
        self.send_response(status)
        if body:
            self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)

    def fail(self, status: int, code: str) -> None:
        self.send_json(status, {"error": {"code": code, "message": code}})

    # ---------- request helpers ----------
    def read_body(self) -> bytes:
        """Drain the body so HTTP/1.1 keep-alive connections stay in sync."""
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except (TypeError, ValueError):
            length = 0
        return self.rfile.read(length) if length > 0 else b""

    def json_object(self):
        """Return a dict body, or None when empty / malformed / not an object."""
        raw = self.read_body()
        if not raw:
            return None
        try:
            parsed = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            return None
        return parsed if isinstance(parsed, dict) else None

    # ---------- HTTP verbs ----------
    def do_GET(self):  # noqa: N802
        self.route("GET")

    def do_POST(self):  # noqa: N802
        self.route("POST")

    def do_PUT(self):  # noqa: N802
        self.route("PUT")

    def do_PATCH(self):  # noqa: N802
        self.route("PATCH")

    def do_DELETE(self):  # noqa: N802
        self.route("DELETE")

    def do_HEAD(self):  # noqa: N802
        self.route("HEAD")

    # ---------- routing ----------
    def route(self, method: str) -> None:
        path = urlparse(self.path).path.rstrip("/") or "/"

        if method == "GET" and path == "/health":
            return self.send_json(200, {"status": "ok"})

        if method == "GET" and path == "/counter":
            return self.send_json(200, {"value": get_value()})

        if method == "POST" and path == "/counter/increment":
            # The body is irrelevant: every request is exactly one increment.
            self.read_body()
            return self.send_json(200, {"value": increment()})

        if method == "POST" and path == "/_test/reset":
            return self.reset()

        # Known path but wrong method, or an unknown path: always an error,
        # never a successful-looking response for a required endpoint.
        if path in _KNOWN_PATHS:
            return self.fail(405, "method_not_allowed")
        return self.fail(404, "not_found")

    def reset(self) -> None:
        data = self.json_object()
        if data is None:
            return self.fail(400, "malformed_request")
        if "value" not in data:
            return self.fail(422, "validation_failed")
        value = data["value"]
        # ``bool`` subclasses ``int``; reject it explicitly so no value is
        # ever silently coerced into the counter.
        if type(value) is not int or not (MIN_VALUE <= value <= MAX_VALUE):
            return self.fail(422, "validation_failed")
        reset_value(value)
        return self.send_json(204, None)


class Server(ThreadingHTTPServer):
    """Threaded server with a listen backlog deep enough for concurrent checks."""

    request_queue_size = 256
    daemon_threads = True
    allow_reuse_address = True


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    print(f"toy stage-1 listening on 0.0.0.0:{port}", flush=True)
    Server(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
