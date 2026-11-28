"""Render, master and check one job: public/jobs/<slug>/job.json -> out/<slug>.mp4 (full quality, -14 LUFS, music if
public/jobs/<slug>/music.mp3 exists), out/<slug>-review.mp4 (~5 MB for Drive) and check frames in out/<slug>-frames/.

  .venv/bin/python tools/render.py <slug> [job-<name>.json]     (Windows: .venv/Scripts/python tools/render.py ...)
The template comes from job.json: "style": "unboxing" -> UnboxingVideo (fast cuts, music only), otherwise ReviewVideo.
A second job file in the same folder (e.g. job-unboxing.json) renders to out/<slug>-unboxing.mp4.
"""
import os, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT, exe, slug
from cleanup import clean

import json, re
s = slug(sys.argv[1]); job = ROOT / 'public/jobs' / s
jf = sys.argv[2] if len(sys.argv) > 2 else 'job.json'
if not re.fullmatch(r'job(-[a-z0-9-]{1,30})?\.json', jf) or not (job / jf).is_file():
    sys.exit(f'no {jf} in {job.relative_to(ROOT)}')
name = s + jf[3:-5]  # job.json -> <slug>, job-unboxing.json -> <slug>-unboxing
style = json.load(open(job / jf, encoding='utf-8')).get('style', 'review')
comp = 'UnboxingVideo' if style == 'unboxing' else 'ReviewVideo'
run = lambda *a: subprocess.run(list(a), cwd=ROOT, check=True)
run(exe('npx'), 'remotion', 'render', 'src/index.ts', comp, f'out/{name}-raw.mp4', f'--props=public/jobs/{s}/{jf}', '--log=error')
music = ['--music', f'public/jobs/{s}/music.mp3'] if (job / 'music.mp3').is_file() else []
if style == 'unboxing':
    music += ['--start', '0']  # no voice: the music is the whole soundtrack, from its start
run(sys.executable, 'tools/master_review.py', f'out/{name}-raw.mp4', f'out/{name}.mp4', *music, '--review-copy', f'out/{name}-review.mp4')
(ROOT / 'out' / f'{name}-raw.mp4').unlink(missing_ok=True)
run(sys.executable, 'tools/check_frames.py', name)
clean(min_age=0)
print('cleaned')
