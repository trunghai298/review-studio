"""Serve one folder on 127.0.0.1:8765 so the Google Flow tab can fetch reference pictures to upload (CORS for Flow).

  python3 tools/serve_refs.py <folder> &        (stop it when done: kill %1, or close the terminal)
"""
import functools, http.server, sys

folder = sys.argv[1] if len(sys.argv) > 1 else '.'


class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', 'https://flow.google.com')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204); self.end_headers()

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(H, directory=folder)).serve_forever()
