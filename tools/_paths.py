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


def exe(name: str) -> str:
    """Find a program on Mac or Windows: PATH first (npx -> npx.cmd on Windows), then the project's bin/ folder,
    where the Windows setup unpacks whisper.cpp."""
    import shutil
    hit = shutil.which(name)
    if hit:
        return hit
    for p in sorted((ROOT / 'bin').rglob(name + '*')) if (ROOT / 'bin').is_dir() else []:
        if p.is_file() and p.stem == name:
            return str(p)
    sys.exit(f'{name} not found: run the setup (1-Cai-dat) again')
