"""Save a product photo from the shop's own image server into public/jobs/<slug>/assets/ (no Chrome download needed).
Only shop image hosts are allowed; the file must be a picture under 15 MB.

  .venv/bin/python tools/save_image.py <slug> <image url> <name, e.g. photo1.jpg>
"""
import os, sys, urllib.request
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT, slug

HOSTS = ('susercontent.com', 'shopee.vn', 'slatic.net', 'lazcdn.com', 'tiktokcdn.com', 'ibyteimg.com', 'tiki.vn', 'cdn.shopify.com')
s, url, name = slug(sys.argv[1]), sys.argv[2], Path(sys.argv[3]).name
ok = lambda u: urlparse(u).scheme == 'https' and any(urlparse(u).hostname == h or urlparse(u).hostname.endswith('.' + h) for h in HOSTS)
if not ok(url):
    sys.exit(f'refused: not a shop image host ({", ".join(HOSTS)})')
if not name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
    sys.exit('name must end in .jpg, .jpeg, .png or .webp')
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=30) as r:
    if not ok(r.geturl()) or not r.headers.get('Content-Type', '').startswith('image/'):
        sys.exit('refused: the link did not give a picture from a shop image host')
    data = r.read(15_000_001)
if len(data) > 15_000_000:
    sys.exit('refused: over 15 MB')
dest = ROOT / 'public/jobs' / s / 'assets' / name
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_bytes(data)
print(f'{dest.relative_to(ROOT)} ({len(data) // 1024} KB)')
