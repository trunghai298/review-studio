"""Write check frames of out/<slug>.mp4 (3, 9, 15, 21 s and the end card) to out/<slug>-frames/, plus one side-by-side
sheet (out/<slug>-frames/sheet.jpg): look at the sheet only, it costs one picture instead of five.

  .venv/bin/python tools/check_frames.py <slug>
"""
import json, subprocess, sys
from _paths import ROOT, slug

s = slug(sys.argv[1]); v = ROOT / 'out' / f'{s}.mp4'; d = ROOT / 'out' / f'{s}-frames'; d.mkdir(exist_ok=True)
for old in d.glob('*.jpg'):
    old.unlink()  # frames from an earlier render must not end up in this sheet
dur = float(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', str(v)],
                                      capture_output=True, text=True, check=True).stdout)['format']['duration'])
for t in [dur * 0.12, dur * 0.34, dur * 0.56, dur * 0.78, dur - 1]:  # spread over any length (14 s unboxing or 28 s review)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(v), '-frames:v', '1', '-vf', 'scale=540:-1', str(d / f'{t:05.1f}s.jpg')], check=True)
shots = sorted(d.glob('*s.jpg'))
from PIL import Image
ims = [Image.open(p) for p in shots]; w, h = ims[0].size
sheet = Image.new('RGB', (w * len(ims) // 2, h // 2))
for i, im in enumerate(ims):
    sheet.paste(im.resize((w // 2, h // 2)), (i * w // 2, 0))
sheet.save(d / 'sheet.jpg', quality=80)
print(d.relative_to(ROOT) / 'sheet.jpg', '(five frames spread over the video, the last one 1 s before the end; left to right)')
