#!/usr/bin/env python3
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.request

CONFIG_PATH = "/home/sulis/.openclaw/openclaw.json"  # update for your OpenClaw path
OPENAI_URL = "https://api.openai.com/v1/embeddings"
MODEL_DEFAULT = "text-embedding-3-small"
HOST = "127.0.0.1"
PORT = 8111


def load_key():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    return cfg["models"]["providers"]["openai"]["apiKey"]


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/embeddings":
            return self._json(404, {"error": "not found"})
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            req = json.loads(raw.decode("utf-8"))
        except Exception:
            return self._json(400, {"error": "invalid json"})

        text = req.get("prompt") or req.get("input") or ""
        model = req.get("model") or MODEL_DEFAULT
        if not text:
            return self._json(400, {"error": "missing prompt"})

        key = load_key()
        payload = json.dumps({"model": model, "input": text}).encode("utf-8")
        oreq = urllib.request.Request(
            OPENAI_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
            },
        )
        try:
            with urllib.request.urlopen(oreq, timeout=60) as r:
                data = json.loads(r.read().decode("utf-8"))
        except Exception as e:
            return self._json(502, {"error": f"openai error: {e}"})

        emb = data.get("data", [{}])[0].get("embedding", [])
        return self._json(200, {"embedding": emb})

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    httpd = HTTPServer((HOST, PORT), Handler)
    httpd.serve_forever()
