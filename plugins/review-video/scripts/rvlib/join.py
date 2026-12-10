"""Join the clean stretches of a job's clips (cut.json) into the finished video and a small copy for Drive.

cut.json: [{"clip": 1, "from": 0.6, "to": 5.2}, ...] in play order. plan.json's "style" decides the sound:
review keeps the voices (loudness -14 LUFS; a clip with no sound gets silence), pov and unboxing are silent, and a
template (a TikTok video to follow) keeps them only when plan.json says "voice": true.
"""
import hashlib
import json
import sys
from pathlib import Path

from .media import _ffmpeg, probe
from .paths import inside, job_dir

DRIVE_CAP = 7_000_000
RANGES = {'review': (22, 30), 'pov': (20, 30), 'unboxing': (14, 20)}
TEMPLATE_RANGE = (8, 30)
W, H, FPS = 720, 1280, 30


def load_cut(slug: str) -> list:
    job = job_dir(slug)
    f = job / 'cut.json'
    if not f.is_file():
        sys.exit(f'no cut.json in {job}')
    cut = json.loads(f.read_text(encoding='utf-8'))
    if not isinstance(cut, list) or not cut:
        sys.exit('cut.json must be a list of {"clip", "from", "to"} entries')
    durations = {}
    for i, e in enumerate(cut, 1):
        try:
            n, a, b = int(e['clip']), float(e['from']), float(e['to'])
        except (KeyError, TypeError, ValueError):
            sys.exit(f'cut.json entry {i}: needs "clip", "from" and "to" numbers')
        clip = job / f'clip{n}.mp4'
        if n < 1 or not clip.is_file():
            sys.exit(f'cut.json entry {i}: clip{n}.mp4 is not in the job folder')
        durations.setdefault(n, probe(clip)['duration'])
        if not 0 <= a < b <= durations[n] + 0.05:
            sys.exit(f'cut.json entry {i}: from {a} / to {b} must satisfy 0 <= from < to <= {durations[n]:.2f} '
                     f'(the length of clip{n})')
        e.update(clip=n, **{'from': a, 'to': b})
    return cut


def _plan(job: Path) -> dict:
    plan = job / 'plan.json'
    return json.loads(plan.read_text(encoding='utf-8')) if plan.is_file() else {}


def _style(job: Path) -> str:
    style = _plan(job).get('style')
    return style if style in RANGES or style == 'template' else 'review'


def _voice(job: Path) -> bool:
    """review keeps the voices; a template keeps them when someone talks in the template video (plan "voice")."""
    style = _style(job)
    return style == 'review' or (style == 'template' and _plan(job).get('voice') is True)


def _range(job: Path) -> tuple:
    """plan.json "length": [lo, hi] wins when set (a template's video length; a 4 s shot job's shorter video);
    otherwise the style's usual range."""
    default = TEMPLATE_RANGE if _style(job) == 'template' else RANGES[_style(job)]
    lo, hi = _plan(job).get('length') or default
    return float(lo), float(hi)


def _join(job: Path, cut: list, out: Path, voice: bool):
    ins, parts, labels = [], [], ''
    for i, e in enumerate(cut):
        clip = job / f'clip{e["clip"]}.mp4'
        ins += ['-i', clip]
        a, b = e['from'], e['to']
        parts.append(f'[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio='
                     f'decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1[v{i}]')
        if voice:
            if probe(clip)['has_audio']:
                parts.append(f'[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,'
                             f'aformat=channel_layouts=stereo[a{i}]')
            else:
                parts.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{b - a},asetpts=PTS-STARTPTS[a{i}]')
            labels += f'[v{i}][a{i}]'
        else:
            labels += f'[v{i}]'
    n = len(cut)
    if voice:
        parts.append(f'{labels}concat=n={n}:v=1:a=1[v][c]')
        parts.append('[c]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
        maps = ['-map', '[v]', '-map', '[a]', '-c:a', 'aac', '-b:a', '192k']
    else:
        parts.append(f'{labels}concat=n={n}:v=1:a=0[v]')
        maps = ['-map', '[v]', '-an']
    _ffmpeg(*ins, '-filter_complex', ';'.join(parts), *maps, '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out)


def _drive_copy(src: Path, out: Path, voice: bool):
    dur = probe(src)['duration']
    audio_bps = 96_000 if voice else 0
    budget = DRIVE_CAP * 8 * 0.9 / dur - audio_bps
    for scale in (1.0, 0.8, 0.6):
        v = int(min(budget * scale, 4_000_000))
        sound = ['-c:a', 'aac', '-b:a', '96k'] if voice else ['-an']
        _ffmpeg('-i', src, '-c:v', 'libx264', '-b:v', str(v), '-maxrate', str(v), '-bufsize', str(v),
                '-preset', 'medium', '-pix_fmt', 'yuv420p', *sound, '-movflags', '+faststart', out)
        if out.stat().st_size <= DRIVE_CAP:
            return
    sys.exit(f'the Drive copy is still over {DRIVE_CAP} bytes')


def join(slug: str) -> tuple:
    job = job_dir(slug, create=True)
    cut = load_cut(slug)
    voice = _voice(job)
    review, drive = job / 'out' / f'{slug}-review.mp4', job / 'out' / f'{slug}-drive.mp4'
    tmp = review.with_name(review.stem + '.part.mp4')
    _join(job, cut, tmp, voice)
    tmp.replace(review)
    _drive_copy(review, drive, voice)
    return review, drive


def length_note(slug: str, review: Path) -> str:
    job = job_dir(slug)
    style, (lo, hi) = _style(job), _range(job)
    d = probe(review)['duration']
    return f'{d:.1f} s ({style}: {lo:g}-{hi:g} s)' + ('' if lo <= d <= hi else f'  WARNING: outside {lo:g}-{hi:g} s')


def file_ref(slug: str, name: str) -> str:
    job = job_dir(slug)
    p = inside(job / name, job)
    if not p.is_file():
        sys.exit(f'no such file: {p}')
    return f'sha256:{hashlib.sha256(p.read_bytes()).hexdigest()}:{p}'
