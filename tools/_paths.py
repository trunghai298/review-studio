"""Shared path checks: job slugs are short ids, and tools only touch files inside this project."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def slug(s: str) -> str:
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,40}', s):
        sys.exit(f'bad slug: {s!r} (lowercase letters, digits, dashes)')
    return s


def inside(p: str, *dirs: str) -> Path:
    """Resolve p and refuse anything outside the given project folders (e.g. 'out', 'public/jobs')."""
    q = (ROOT / p).resolve() if not Path(p).is_absolute() else Path(p).resolve()
    if not any(q.is_relative_to(ROOT / d) for d in dirs):
        sys.exit(f'refused: {p} is outside {", ".join(dirs)}')
    return q
