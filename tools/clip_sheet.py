"""One picture of every clip in a job, for picking the fast-cut shots: each row is one clip, a frame every 0.5 s,
each labelled "clipN 2.5s". Look at this one sheet (not the videos) and write the shots' from/to into job.json.

  .venv/bin/python tools/clip_sheet.py <slug>        -> out/<slug>-clips.jpg
"""
import os, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT, exe, slug
from PIL import Image, ImageDraw

s = slug(sys.argv[1]); job = ROOT / 'public/jobs' / s
clips = sorted(job.glob('clip[0-9].mp4'))
if not clips:
    sys.exit(f'no clipN.mp4 in {job.relative_to(ROOT)}')
W, H, STEP = 90, 160, 0.5
rows = []
with tempfile.TemporaryDirectory() as td:
    for c in clips:
        subprocess.run([exe('ffmpeg'), '-v', 'error', '-y', '-i', str(c), '-vf', f'fps={1 / STEP},scale={W}:{H}', f'{td}/{c.stem}_%03d.jpg'], check=True)
        rows.append((c.stem, sorted(Path(td).glob(f'{c.stem}_*.jpg'))))
    cols = max(len(fs) for _, fs in rows)
    sheet = Image.new('RGB', (cols * (W + 2), len(rows) * (H + 16)), 'white')
    draw = ImageDraw.Draw(sheet)
    for r, (name, fs) in enumerate(rows):
        for i, f in enumerate(fs):
            x, y = i * (W + 2), r * (H + 16)
            sheet.paste(Image.open(f).convert('RGB'), (x, y + 14))
            draw.text((x + 2, y + 1), f'{name} {i * STEP:.1f}s', fill='black')
out = ROOT / 'out' / f'{s}-clips.jpg'
out.parent.mkdir(exist_ok=True)
sheet.save(out, quality=80)
print(out.relative_to(ROOT), f'({len(rows)} clips, a frame every {STEP} s)')
