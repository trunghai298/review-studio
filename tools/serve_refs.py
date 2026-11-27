"""Serve one job's assets folder on 127.0.0.1:8765 so the Google Flow tab can fetch reference pictures to upload.

  python3 tools/serve_refs.py <slug> &        (stop it when done: pkill -f serve_refs.py)
"""
import functools, http.server, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT, slug

folder = ROOT / 'public/jobs' / slug(sys.argv[1]) / 'assets'


class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', 'https://flow.google.com')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204); self.end_headers()

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(H, directory=str(folder))).serve_forever()
