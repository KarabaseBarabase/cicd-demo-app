import json
import math
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

from src.calculator import add


def response_for(target):
    url = urlsplit(target)
    if url.path == "/health":
        return 200, {"status": "ok"}
    if url.path != "/add":
        return 404, {"error": "unknown path"}

    query = parse_qs(url.query, keep_blank_values=True)
    try:
        a_text, = query.get("a", [])
        b_text, = query.get("b", [])
        a, b = float(a_text), float(b_text)
        result = add(a, b)
        if not math.isfinite(result):
            raise ValueError
    except ValueError:
        return 400, {"error": "expected two finite numbers"}
    return 200, {"result": result}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload = response_for(self.path)
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
