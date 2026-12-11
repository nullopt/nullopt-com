"""Local fake of the GitHub REST API, serving canned files from tests/fixtures/api."""
import mimetypes
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

API_ROOT = Path(__file__).parent / "fixtures" / "api"

# URL suffix -> (file name, content type)
ENDPOINTS = {
    "": ("repo.json", "application/json; charset=utf-8"),
    "readme": ("readme.html", "application/vnd.github.html+json; charset=utf-8"),
    "releases": ("releases.json", "application/json; charset=utf-8"),
    "contents/listing": ("listing.json", "application/json; charset=utf-8"),
}
SERVER_URL = ""  # set by start(); substituted for {{SERVER}} in JSON bodies
mimetypes.add_type("image/webp", ".webp")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = urlsplit(self.path).path.strip("/").split("/")
        # <scenario>/raw/<repo>/<file>
        if len(parts) == 4 and parts[1] == "raw":
            scenario, repo, fname = parts[0], parts[2], parts[3]
            if ".." in (scenario, repo, fname):
                return self._send(404)
            base = API_ROOT / scenario / repo / "raw"
            status_file = base / (fname + ".status")
            if status_file.is_file():
                return self._send(int(status_file.read_text().strip()))
            body_file = base / fname
            if not body_file.is_file():
                return self._send(404)
            ctype = mimetypes.guess_type(fname)[0] or "application/octet-stream"
            return self._send(200, body_file.read_bytes(), ctype)
        # contents/listing is two segments, so fold them
        if len(parts) == 6 and parts[4] == "contents":
            parts = parts[:4] + ["contents/" + parts[5]]
        # <scenario>/repos/nullopt/<repo>[/<endpoint>]
        if len(parts) not in (4, 5) or parts[1] != "repos" or parts[2] != "nullopt":
            return self._send(404)
        scenario, repo = parts[0], parts[3]
        endpoint = parts[4] if len(parts) == 5 else ""
        if endpoint not in ENDPOINTS or ".." in (scenario, repo):
            return self._send(404)
        name, ctype = ENDPOINTS[endpoint]
        base = API_ROOT / scenario / repo
        status_file = base / (Path(name).stem + ".status")
        if status_file.is_file():
            return self._send(int(status_file.read_text().strip()))
        body_file = base / name
        if not body_file.is_file():
            return self._send(404)
        body = body_file.read_bytes()
        if name.endswith(".json"):
            body = body.replace(b"{{SERVER}}", f"{SERVER_URL}/{scenario}".encode())
        self._send(200, body, ctype)

    def _send(self, status, body=b"", ctype="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def start():
    """Start the server on a free port; return (base_url, stop)."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    global SERVER_URL
    SERVER_URL = f"http://127.0.0.1:{server.server_address[1]}"
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def stop():
        server.shutdown()
        server.server_close()

    return f"http://127.0.0.1:{server.server_address[1]}", stop
