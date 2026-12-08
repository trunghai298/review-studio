"""Files in and out of a job folder: listing photos, crops, Flow downloads, clip sheets and full frames."""
import ipaddress
import json
import math
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from .paths import inside, job_dir

HOSTS = ('susercontent.com', 'shopee.vn', 'slatic.net', 'lazcdn.com', 'tiktokcdn.com', 'ibyteimg.com', 'tiki.vn',
         'cdn.shopify.com')
PICTURES = ('.jpg', '.jpeg', '.png', '.webp')
MEDIA = PICTURES + ('.mp4', '.mp3')
MAX_PHOTO = 15_000_000
SHEET_W, SHEET_H, SHEET_STEP = 180, 320, 0.5


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        sys.exit(f'{Path(cmd[0]).name} failed: {r.stderr.strip()[-500:]}')
    return r.stdout


LOCAL_ONLY = ['-protocol_whitelist', 'file']  # never let a downloaded file make ffmpeg open URLs or other protocols


def _ffmpeg(*args):
    # ffmpeg applies -protocol_whitelist to the next -i only, so put it before every input
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for a in map(str, args):
        cmd += [*LOCAL_ONLY, a] if a == '-i' else [a]
    return _run(cmd)


def _dest(slug: str, name: str) -> Path:
    """`name` relative to the job folder (e.g. clip1.mp4, assets/lock/01-front.jpg), kept inside it."""
    job = job_dir(slug, create=True)
    out = inside(job / name, job)
    if not out.name.lower().endswith(MEDIA):
        sys.exit(f'refused: {out.name} is not a picture, video or mp3')
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


def probe(path) -> dict:
    s = json.loads(_run(['ffprobe', '-v', 'error', *LOCAL_ONLY, '-show_streams', '-show_format', '-of', 'json', str(path)]))
    video = next((x for x in s['streams'] if x.get('codec_type') == 'video'), {})
    dur = s.get('format', {}).get('duration')
    return {'duration': float(dur) if dur not in (None, 'N/A') else 0.0,
            'has_audio': any(x.get('codec_type') == 'audio' for x in s['streams']),
            'width': video.get('width'), 'height': video.get('height')}


def _host_ok(url: str, allowed) -> bool:
    u = urlparse(url)
    return u.scheme == 'https' and bool(u.hostname) and any(u.hostname == h or u.hostname.endswith('.' + h) for h in allowed)


def _public_name(host: str) -> bool:
    """A real public host name: at least two labels, not an IP literal, not localhost."""
    h = (host or '').strip('[]').lower()
    try:
        ipaddress.ip_address(h)
        return False
    except ValueError:
        pass
    return bool(re.fullmatch(r'([a-z0-9-]+\.)+[a-z]{2,}', h)) and not h.endswith(('.local', '.localhost', '.internal'))


def _resolves_public(host: str) -> bool:
    """Every address the name resolves to is a public one (not private, loopback, link-local or reserved)."""
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except OSError:
        return False
    return bool(infos) and all(ipaddress.ip_address(i[4][0].split('%')[0]).is_global for i in infos)


def _fixed_host(host: str) -> bool:
    return any(host == h or host.endswith('.' + h) for h in HOSTS)


class _HostCheckedRedirect(urllib.request.HTTPRedirectHandler):
    """Checks every redirect target against the allowed hosts before following it."""

    def __init__(self, allowed):
        super().__init__()
        self.allowed = allowed

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        host = urlparse(newurl).hostname or ''
        if not _host_ok(newurl, self.allowed) or not (_fixed_host(host) or _resolves_public(host)):
            sys.exit(f'refused: the photo link redirects to {newurl}, not an allowed host')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def save_photo(slug: str, url: str, name: str, page_host: str | None = None) -> Path:
    if page_host and not (_public_name(page_host) and _resolves_public(page_host)):
        sys.exit(f'refused: page host {page_host!r} is not a public host name with public addresses')
    allowed = HOSTS + ((page_host,) if page_host else ())
    host = urlparse(url).hostname or ''
    if not _host_ok(url, allowed) or not (_fixed_host(host) or _resolves_public(host)):
        sys.exit(f'refused: {url} is not https on a shop image host or the product page host')
    if not name.lower().endswith(PICTURES):
        sys.exit('name must end in .jpg, .jpeg, .png or .webp')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    opener = urllib.request.build_opener(_HostCheckedRedirect(allowed))
    with opener.open(req, timeout=30) as r:
        if not _host_ok(r.geturl(), allowed) or not r.headers.get('Content-Type', '').startswith('image/'):
            sys.exit('refused: the link did not give a picture from an allowed host')
        data = r.read(MAX_PHOTO + 1)
    if len(data) > MAX_PHOTO:
        sys.exit('refused: over 15 MB')
    dest = _dest(slug, f'assets/{Path(name).name}')
    dest.write_bytes(data)
    return dest


def crop(slug: str, src: str, x: int, y: int, w: int, h: int, out: str) -> Path:
    assets = job_dir(slug, create=True) / 'assets'
    s, o = inside(assets / src, assets), _dest(slug, f'assets/{out}')
    if not s.is_file():
        sys.exit(f'no such file: {s}')
    _ffmpeg('-i', s, '-vf', f'crop={w}:{h}:{x}:{y}', '-q:v', '2', o)
    return o


def _finished(downloads: Path, exts) -> list:
    files = [p for p in Path(downloads).iterdir() if p.is_file() and p.suffix.lower() in exts]
    return sorted(files, key=lambda p: p.stat().st_mtime)


def take_newest(slug: str, names: list, downloads: Path) -> list:
    """Move the newest finished downloads into the job, oldest of them first: names[0] gets the oldest."""
    dests = [_dest(slug, n) for n in names]
    if any(p.name.endswith(('.crdownload', '.part', '.download')) for p in Path(downloads).iterdir()):
        sys.exit('a download is still running in Downloads: wait for it to finish, then try again')
    started = (job_dir(slug) / '.started').stat().st_mtime
    files = [p for p in _finished(downloads, {d.suffix.lower() for d in dests}) if p.stat().st_mtime >= started]
    if len(files) < len(names):
        sys.exit(f'only {len(files)} matching files downloaded since this job began, need {len(names)}: '
                 'nothing moved (older files in Downloads are never taken)')
    files = files[-len(names):]
    for f, d in zip(files, dests):
        shutil.move(str(f), d)
    return dests


def take_match(slug: str, text: str, name: str, downloads: Path) -> Path:
    dest = _dest(slug, name)
    key = text.replace(' ', '_')  # Flow names downloads after the title, spaces as underscores
    hits = [p for p in _finished(downloads, set(MEDIA)) if text in p.name or key in p.name]
    if not hits:
        sys.exit(f'no finished picture, video or mp3 in Downloads has {text!r} in its name')
    shutil.move(str(hits[-1]), dest)
    return dest


def frames(slug: str, clip: str, times: list) -> list:
    job = job_dir(slug, create=True)
    src = inside(job / clip, job)
    dur = probe(src)['duration']
    outs = []
    for t in times:
        t = float(t)
        if not 0 <= t <= dur + 0.05:
            sys.exit(f'{t} s is outside {src.name} (0-{dur:.2f} s)')
        o = job / 'out' / f'{src.stem}-{t:.1f}.jpg'
        seek = min(t, max(dur - 0.1, 0))  # the last frame starts a little before the end
        _ffmpeg('-ss', f'{seek:.3f}', '-i', src, '-frames:v', '1', '-q:v', '2', o)
        outs.append(o)
    return outs


def contact_sheet(slug: str) -> Path:
    """out/clips.jpg: row N = clipN.mp4, one whole frame every 0.5 s from 0 s, left to right."""
    job = job_dir(slug, create=True)
    clips = sorted(job.glob('clip[0-9]*.mp4'), key=lambda p: int(p.stem[4:]) if p.stem[4:].isdigit() else 0)
    if not clips:
        sys.exit(f'no clipN.mp4 in {job}')
    cols = max(math.ceil(probe(c)['duration'] / SHEET_STEP) for c in clips)
    out = job / 'out' / 'clips.jpg'
    with tempfile.TemporaryDirectory() as td:
        rows = []
        for c in clips:
            row = Path(td) / f'{c.stem}.png'
            _ffmpeg('-i', c, '-vf', f'fps={1 / SHEET_STEP},scale={SHEET_W}:{SHEET_H},tile={cols}x1:color=white',
                    '-frames:v', '1', row)
            rows.append(row)
        if len(rows) == 1:
            _ffmpeg('-i', rows[0], '-q:v', '3', out)
        else:
            ins = [a for r in rows for a in ('-i', r)]
            _ffmpeg(*ins, '-filter_complex', f'vstack=inputs={len(rows)}', '-q:v', '3', out)
    return out
