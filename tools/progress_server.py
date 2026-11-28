"""Live progress page for the queue runner, on this computer only (http://127.0.0.1:8766).

Reads today's runner log as it grows and turns it into the page's state: the current job, its stage, elapsed time,
the clips and check sheet as they appear, the log lines, and today's finished jobs. Nothing leaves the computer.

  .venv/bin/python tools/progress_server.py            (Windows: .venv\\Scripts\\python tools\\progress_server.py)
  .venv/bin/python tools/progress_server.py --log <file>   (show another log file, e.g. for a demo)
"""
import http.server, json, os, re, sys, time, webbrowser
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT, slug as check_slug

PORT = 8766
LOG_ARG = sys.argv[sys.argv.index('--log') + 1] if '--log' in sys.argv else None
STAGES = ['read', 'script', 'pictures', 'clips', 'render', 'deliver']
# Which stage a log line belongs to (first match wins; the stage only moves forward).
RULES = [
    ('deliver', r'create_file|file_ref\.py|tidy_job\.py|Ready for review'),
    ('render', r'render\.py|job\.json|flowmusic\.app|check_frames'),
    ('clips', r'__clip|__downloadClips|take_download\.py|clip_words\.py'),
    ('pictures', r'flow\.google\.com|__upload|__ready|serve_refs\.py'),
    ('script', r'plan\.json'),
]
TIME = re.compile(r'(\d{2}:\d{2}:\d{2})')
START = re.compile(r'job #(\d+) starts(?: \(([^,)]*)(?:, model ([^)]*))?\))?')
END = re.compile(r'job #(\d+) ended')
SLUG = re.compile(r'(?:public/jobs/|tools/\w+\.py )([a-z0-9][a-z0-9-]{1,40})(?=[/\s]|$)')
COST = re.compile(r'done in ([\d.]+) min, \$([\d.]+)')


def log_path():
    return Path(LOG_ARG) if LOG_ARG else ROOT / 'logs' / f'runner-{time.strftime("%Y-%m-%d")}.log'


def parse():
    p = log_path()
    lines = p.read_text(encoding='utf-8', errors='replace').splitlines() if p.exists() else []
    jobs, cur = [], None
    for line in lines:
        m = START.search(line)
        if m:
            t = TIME.search(line)
            cur = {'job': int(m.group(1)), 'owner': m.group(2) or '', 'model': m.group(3) or '', 'start': t.group(1) if t else None,
                   'end': None, 'stage': 0, 'slug': None, 'lines': [], 'result': 'running', 'minutes': None, 'cost': None}
            jobs.append(cur)
            continue
        if cur is None:
            continue
        if END.search(line):
            t = TIME.search(line); cur['end'] = t.group(1) if t else None
            text = '\n'.join(cur['lines'][-40:])
            cur['result'] = 'blocked' if re.search(r'\bBlocked\b', text) else ('ready' if re.search(r'Ready for review', text) else 'ended')
            continue
        cur['lines'].append(line)
        for name, rx in RULES:
            if '→' in line and re.search(rx, line):  # only real steps move the stage, not words in Claude's report
                cur['stage'] = max(cur['stage'], STAGES.index(name)); break
        s = SLUG.search(line)
        if s and not cur['slug']:
            try:
                check_slug(s.group(1)); cur['slug'] = s.group(1)
            except SystemExit:
                pass
        c = COST.search(line)
        if c:
            cur['minutes'], cur['cost'] = float(c.group(1)), float(c.group(2))
    day = time.strftime('%Y-%m-%d', time.localtime(p.stat().st_mtime)) if p.exists() else time.strftime('%Y-%m-%d')
    for j in jobs:
        media = {'clips': [], 'sheet': None}
        # only files made by this run (a re-run of the same product must not show the old clips)
        since = time.mktime(time.strptime(f'{day} {j["start"]}', '%Y-%m-%d %H:%M:%S')) if j['start'] else 0
        fresh = lambda f: f.exists() and f.stat().st_mtime >= since
        if j['slug']:
            d = ROOT / 'public/jobs' / j['slug']
            media['clips'] = [f'/media/{j["slug"]}/clip{n}.mp4' for n in range(1, 5) if fresh(d / f'clip{n}.mp4')]
            if fresh(ROOT / 'out' / f'{j["slug"]}-frames' / 'sheet.jpg'):
                media['sheet'] = f'/sheet/{j["slug"]}'
        j['media'] = media
        j['log'] = j.pop('lines')[-200:]
    return {'log_file': p.name, 'now': time.strftime('%H:%M:%S'), 'stages': STAGES, 'jobs': jobs}


class Handler(http.server.BaseHTTPRequestHandler):
    def send(self, code, body, ctype):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def file(self, path, ctype):
        if not path.is_file():
            return self.send(404, b'not found', 'text/plain')
        self.send(200, path.read_bytes(), ctype)

    def do_GET(self):
        # Only answer requests addressed to this computer by name; blocks other websites reaching the page through
        # DNS rebinding (their requests carry their own host name).
        if self.headers.get('Host', '') not in (f'127.0.0.1:{PORT}', f'localhost:{PORT}'):
            return self.send(403, b'forbidden', 'text/plain')
        u = self.path.split('?')[0]
        if u == '/':
            return self.file(ROOT / 'tools' / 'progress.html', 'text/html; charset=utf-8')
        if u == '/api/state':
            return self.send(200, json.dumps(parse(), ensure_ascii=False).encode(), 'application/json; charset=utf-8')
        m = re.fullmatch(r'/media/([a-z0-9][a-z0-9-]{1,40})/(clip[1-4]\.mp4)', u)
        if m:
            return self.file(ROOT / 'public/jobs' / m.group(1) / m.group(2), 'video/mp4')
        m = re.fullmatch(r'/sheet/([a-z0-9][a-z0-9-]{1,40})', u)
        if m:
            return self.file(ROOT / 'out' / f'{m.group(1)}-frames' / 'sheet.jpg', 'image/jpeg')
        self.send(404, b'not found', 'text/plain')

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    url = f'http://127.0.0.1:{PORT}/'
    try:
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    except OSError:  # already running: just open the page
        webbrowser.open(url); sys.exit()
    print(f'Trang tiến độ: {url}  (đóng cửa sổ này để tắt)')
    if '--no-open' not in sys.argv:
        webbrowser.open(url)
    srv.serve_forever()
