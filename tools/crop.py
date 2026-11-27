"""Crop a picture inside a job's assets to the product only (no people): x y w h in pixels of the source.

  .venv/bin/python tools/crop.py <slug> <file in assets/> <x> <y> <w> <h> <out name>
"""
import sys
from PIL import Image
from _paths import ROOT, slug

s = slug(sys.argv[1]); a = ROOT / 'public/jobs' / s / 'assets'
src = (a / sys.argv[2]).resolve(); out = (a / sys.argv[7]).resolve()
if src.parent != a.resolve() or out.parent != a.resolve():
    sys.exit('files must be in the job assets folder')
x, y, w, h = map(int, sys.argv[3:7])
Image.open(src).convert('RGB').crop((x, y, x + w, y + h)).save(out, quality=92)
print(out.relative_to(ROOT))
