"""Remove loose files the job doesn't use from public/jobs/<slug>/ (keeps job.json, plan.json, music.mp3, the clips used
in job.json and their -words.json, and everything in assets/). Lists what it removes.

  .venv/bin/python tools/tidy_job.py <slug>
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT, slug

job = ROOT / 'public/jobs' / slug(sys.argv[1])
keep = {'job.json', 'plan.json', 'music.mp3'}
for c in json.load(open(job / 'job.json'))['clips']:
    keep |= {c['file'], c['file'].rsplit('.', 1)[0] + '-words.json'}
gone = [p for p in job.iterdir() if p.is_file() and p.name not in keep]
for p in gone:
    p.unlink()
print('removed: ' + (', '.join(p.name for p in gone) or 'nothing'))
