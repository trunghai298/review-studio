"""Test utilities: sample clips made with ffmpeg, and a temporary work/data folder."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / 'scripts'
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def make_clip(path: Path, seconds: float, audio: bool = True, size: str = '720x1280', noisy: bool = False) -> Path:
    """An mp4 of `seconds` with a test picture (and a tone when audio). noisy = hard-to-compress picture."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    src = f'testsrc2=size={size}:rate=30:duration={seconds}'
    vf = ['-vf', 'noise=alls=60:allf=t'] if noisy else []
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src]
    if audio:
        cmd += ['-f', 'lavfi', '-i', f'sine=frequency=440:duration={seconds}']
    cmd += vf + ['-c:v', 'libx264', '-pix_fmt', 'yuv420p']
    cmd += ['-c:a', 'aac', '-shortest'] if audio else ['-an']
    subprocess.run(cmd + [str(path)], check=True)
    return path


class TempWork:
    """Points RV_WORK_DIR and CLAUDE_PLUGIN_DATA at fresh temp folders for the test's duration."""

    def __enter__(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name).resolve()
        self.work, self.data, self.downloads = root / 'work', root / 'data', root / 'downloads'
        for p in (self.work, self.data, self.downloads):
            p.mkdir()
        self._old = {k: os.environ.get(k) for k in ('RV_WORK_DIR', 'CLAUDE_PLUGIN_DATA')}
        os.environ['RV_WORK_DIR'], os.environ['CLAUDE_PLUGIN_DATA'] = str(self.work), str(self.data)
        return self

    def __exit__(self, *exc):
        for k, v in self._old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmp.cleanup()
