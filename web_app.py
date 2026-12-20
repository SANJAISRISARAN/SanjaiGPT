import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from assistant import DATASET_PATH, memory, model


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
REQUEST_LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/status":
            categories = {}
            for value in model.dataset.get("category", []):
                categories[str(value)] = categories.get(str(value), 0) + 1
            with REQUEST_LOCK:
                history_len = len(memory.get_history())
            self.send_json({
                "name": "SanjaiGPT",
                "version": "V3",
                "records": len(model.questions),
                "categories": categories,
                "history": history_len,
                "dataset": os.path.basename(DATASET_PATH),
            })
            return
        if path == "/api/history":
            with REQUEST_LOCK:
                history = list(memory.get_history())
            self.send_json({"history": history})
            return
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if path == "/" or path == "/index.html":
            self.serve_file("index.html", "text/html; charset=utf-8")
            return
        self.serve_file(path.lstrip("/"), None)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length < 0:
                raise ValueError("Negative content length")
            data = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(data, dict):
                raise ValueError("Expected JSON object")
        except (ValueError, json.JSONDecodeError):
            self.send_json({"error": "Invalid request."}, 400)
            return

        if path == "/api/chat":
            prompt = str(data.get("message", "")).strip()
            if not prompt:
                self.send_json({"error": "Message cannot be empty."}, 400)
                return
            with REQUEST_LOCK:
                memory.add_message("User", prompt)
                result = model.get_response(prompt)
                memory.add_message("SanjaiGPT", result["answer"])
            self.send_json({"message": result["answer"], "confidence": result["confidence"], "found": result["found"]})
            return
        if path == "/api/clear":
            with REQUEST_LOCK:
                memory.clear_memory()
            self.send_json({"ok": True})
            return
        self.send_json({"error": "Not found."}, 404)

    def serve_file(self, relative, content_type):
        web_root = os.path.abspath(WEB_DIR)
        target = os.path.abspath(os.path.join(web_root, relative))
        try:
            in_web_dir = os.path.commonpath([web_root, target]) == web_root
        except ValueError:
            in_web_dir = False
        if not in_web_dir or not os.path.isfile(target):
            self.send_json({"error": "Not found."}, 404)
            return
        with open(target, "rb") as file:
            body = file.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("SanjaiGPT console running at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
