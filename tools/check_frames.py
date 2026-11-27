"""Write check frames of out/<slug>.mp4 (3, 9, 15, 21 s and the end card) to out/<slug>-frames/ to look at.

  .venv/bin/python tools/check_frames.py <slug>
"""
import json, subprocess, sys
from _paths import ROOT, slug

s = slug(sys.argv[1]); v = ROOT / 'out' / f'{s}.mp4'; d = ROOT / 'out' / f'{s}-frames'; d.mkdir(exist_ok=True)
dur = float(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', str(v)],
                                      capture_output=True, text=True, check=True).stdout)['format']['duration'])
for t in [3, 9, 15, 21, dur - 1]:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(v), '-frames:v', '1', '-vf', 'scale=540:-1', str(d / f'{t:05.1f}s.jpg')], check=True)
    print(d.relative_to(ROOT) / f'{t:05.1f}s.jpg')
