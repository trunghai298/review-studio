"""Where a job's files live, and checks that keep every file the plugin writes inside its job folder."""
import os
import re
import sys
from pathlib import Path

SLUG = re.compile(r'[a-z0-9][a-z0-9-]{1,40}')


def slug(s: str) -> str:
    if not SLUG.fullmatch(s or ''):
        sys.exit(f'bad slug: {s!r} (lowercase letters, digits and dashes, 2-41 characters)')
    return s


def work_dir() -> Path:
    return Path(os.environ.get('RV_WORK_DIR') or Path.home() / 'ReviewVideo').resolve()


def data_dir() -> Path:
    """The plugin's persistent folder (survives plugin updates): config fallback and the Whisper model."""
    d = Path(os.environ.get('CLAUDE_PLUGIN_DATA') or Path.home() / '.review-video')
    d.mkdir(parents=True, exist_ok=True)
    return d


def job_dir(s: str, create: bool = False) -> Path:
    job = work_dir() / 'jobs' / slug(s)
    if create:
        for sub in ('assets/lock', 'out'):
            (job / sub).mkdir(parents=True, exist_ok=True)
        started = job / '.started'  # its time is when the job began: `take --newest` ignores older downloads
        if not started.exists():
            started.touch()
    return job


def inside(p: Path, base: Path) -> Path:
    q = Path(p).resolve()
    if not q.is_relative_to(Path(base).resolve()):
        sys.exit(f'refused: {p} is outside {base}')
    return q
