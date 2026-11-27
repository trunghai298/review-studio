"""Remove what renders leave behind: Remotion's temporary bundles (~3 GB each, in the system temp folder) and raw
renders in out/. Works on Mac and Windows.

  .venv/bin/python tools/cleanup.py        (Windows: .venv/Scripts/python tools/cleanup.py)
"""
import os, shutil, sys, tempfile, time

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT


def clean(min_age=120):
    now, gone = time.time(), 0
    tmp = tempfile.gettempdir()
    for n in os.listdir(tmp):
        p = os.path.join(tmp, n)
        if n.startswith('remotion-webpack-bundle-') and now - os.path.getmtime(p) > min_age:
            shutil.rmtree(p, ignore_errors=True); gone += 1
    for p in (ROOT / 'out').glob('*-raw.mp4'):
        if now - p.stat().st_mtime > min_age:
            p.unlink(); gone += 1
    return gone


if __name__ == '__main__':
    print(f'cleaned ({clean()} items)')
