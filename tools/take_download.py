"""Move the newest file in ~/Downloads whose name contains <text> into public/jobs/<slug>/<name>.

  .venv/bin/python tools/take_download.py <slug> "<text in the file name>" <name, e.g. clip1.mp4, or assets/photo1.jpg>
  .venv/bin/python tools/take_download.py <slug> --newest clip1.mp4 clip2.mp4 clip3.mp4 clip4.mp4   (newest downloads, in order)
"""
import shutil, sys
from pathlib import Path
from _paths import ROOT, slug

if len(sys.argv) > 3 and sys.argv[2] == '--newest':  # several downloads in one call, in the order they finished
    s, names = slug(sys.argv[1]), sys.argv[3:]
    exts = {Path(n).suffix.lower() for n in names}
    files = sorted((p for p in (Path.home() / 'Downloads').iterdir() if p.is_file() and p.suffix.lower() in exts),
                   key=lambda p: p.stat().st_mtime)[-len(names):]
    if len(files) < len(names):
        sys.exit(f'only {len(files)} matching files in Downloads')
    for f, arg in zip(files, names):
        sub = 'assets' if arg.startswith('assets/') else ''
        dest = ROOT / 'public/jobs' / s / sub / Path(arg).name
        if not dest.name.lower().endswith(('.mp4', '.mp3', '.jpg', '.jpeg', '.png', '.webp')):
            sys.exit('only video, audio and picture files')
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), dest)
        print(f'{f.name} -> {dest.relative_to(ROOT)}')
    sys.exit()
s, text, arg = slug(sys.argv[1]), sys.argv[2], sys.argv[3]
sub = 'assets' if arg.startswith('assets/') else ''
name = Path(arg).name
if not name.lower().endswith(('.mp4', '.mp3', '.jpg', '.jpeg', '.png', '.webp')):
    sys.exit('only video, audio and picture files')
hits = sorted((p for p in (Path.home() / 'Downloads').iterdir() if p.is_file() and text in p.name and not p.name.endswith('.crdownload')),
              key=lambda p: p.stat().st_mtime)
if not hits:
    sys.exit(f'no file in Downloads contains {text!r}')
dest = ROOT / 'public/jobs' / s / sub / name
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.move(str(hits[-1]), dest)
print(f'{hits[-1].name} -> {dest.relative_to(ROOT)}')
