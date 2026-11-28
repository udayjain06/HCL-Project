"""
Local Web Preview Server for the Student Performance & Attendance Dashboard
---------------------------------------------------------------------------
Serves /demo/dashboard.html at http://127.0.0.1:8000/ and exposes the
cleaned Power BI CSVs from /powerbi/data/.
"""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
HOST = "127.0.0.1"
PORT = 8000


class DashboardHandler(SimpleHTTPRequestHandler):
    """Serve /demo/dashboard.html on root '/' and static files from repo root."""

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self.path = "/demo/dashboard.html"
        super().do_GET()


def main() -> None:
    handler = partial(DashboardHandler, directory=str(PROJECT_ROOT))
    server = ThreadingHTTPServer((HOST, PORT), handler)
    print(f"Dashboard server running at http://localhost:{PORT} (root: {PROJECT_ROOT})")
    server.serve_forever()


if __name__ == "__main__":
    main()
