"""Move the newest file in ~/Downloads whose name contains <text> into public/jobs/<slug>/<name>.

  .venv/bin/python tools/take_download.py <slug> "<text in the file name>" <name, e.g. clip1.mp4>
"""
import shutil, sys
from pathlib import Path
from _paths import ROOT, slug

s, text, name = slug(sys.argv[1]), sys.argv[2], Path(sys.argv[3]).name
if not name.lower().endswith(('.mp4', '.mp3', '.jpg', '.jpeg', '.png', '.webp')):
    sys.exit('only video, audio and picture files')
hits = sorted((p for p in (Path.home() / 'Downloads').iterdir() if p.is_file() and text in p.name and not p.name.endswith('.crdownload')),
              key=lambda p: p.stat().st_mtime)
if not hits:
    sys.exit(f'no file in Downloads contains {text!r}')
dest = ROOT / 'public/jobs' / s / name
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.move(str(hits[-1]), dest)
print(f'{hits[-1].name} -> {dest.relative_to(ROOT)}')
