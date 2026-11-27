"""Render, master and check one job: public/jobs/<slug>/job.json -> out/<slug>.mp4 (full quality, -14 LUFS, music if
public/jobs/<slug>/music.mp3 exists), out/<slug>-review.mp4 (~5 MB for Drive) and check frames in out/<slug>-frames/.

  .venv/bin/python tools/render.py <slug>        (Windows: .venv/Scripts/python tools/render.py <slug>)
"""
import os, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT, exe, slug
from cleanup import clean

s = slug(sys.argv[1]); job = ROOT / 'public/jobs' / s
if not (job / 'job.json').is_file():
    sys.exit(f'no job.json in {job.relative_to(ROOT)}')
run = lambda *a: subprocess.run(list(a), cwd=ROOT, check=True)
run(exe('npx'), 'remotion', 'render', 'src/index.ts', 'ReviewVideo', f'out/{s}-raw.mp4', f'--props=public/jobs/{s}/job.json', '--log=error')
music = ['--music', f'public/jobs/{s}/music.mp3'] if (job / 'music.mp3').is_file() else []
run(sys.executable, 'tools/master_review.py', f'out/{s}-raw.mp4', f'out/{s}.mp4', *music, '--review-copy', f'out/{s}-review.mp4')
(ROOT / 'out' / f'{s}-raw.mp4').unlink(missing_ok=True)
run(sys.executable, 'tools/check_frames.py', s)
clean(min_age=0)
print('cleaned')
