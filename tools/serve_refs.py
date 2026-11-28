"""Serve one job's assets folder on 127.0.0.1:8765 so the Google Flow tab can fetch reference pictures to upload.

  .venv/bin/python tools/serve_refs.py <slug> &       start (Windows: .venv/Scripts/python ...)
  .venv/bin/python tools/serve_refs.py --stop         stop it (works on Mac and Windows)
"""
import functools, http.server, os, signal, sys

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT, slug

PID = ROOT / 'logs' / 'serve_refs.pid'
if sys.argv[1:] == ['--stop']:
    try:
        os.kill(int(PID.read_text()), signal.SIGTERM); print('stopped')
    except (OSError, ValueError):
        print('not running')
    PID.unlink(missing_ok=True); sys.exit()

folder = ROOT / 'public/jobs' / slug(sys.argv[1]) / 'assets'
PID.parent.mkdir(exist_ok=True); PID.write_text(str(os.getpid()))


class H(http.server.SimpleHTTPRequestHandler):
    def parse_request(self):
        # Only requests addressed to 127.0.0.1:8765 / localhost:8765 (blocks DNS rebinding by other websites).
        ok = super().parse_request()
        if ok and self.headers.get('Host', '') not in ('127.0.0.1:8765', 'localhost:8765'):
            self.send_error(403); return False
        return ok

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', 'https://flow.google.com')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204); self.end_headers()

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(H, directory=str(folder))).serve_forever()
