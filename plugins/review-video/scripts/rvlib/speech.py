"""Did the presenter say the planned line? Whisper (whisper.cpp's whisper-cli, English base model) hears each clip;
the words heard are compared in order with plan.json's line, and the speech start/end times are used for the cut.

whisper-cli flags used: -m <model> -l en -oj -of <prefix> -np  (JSON with per-segment offsets in ms).
"""
import difflib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from .doctor import model_path
from .media import probe
from .paths import job_dir

PASS = 0.85


def normalize(text: str) -> list:
    text = re.sub(r'(\d)([a-z])', r'\1 \2', re.sub(r'([a-z])(\d)', r'\1 \2', text.lower()))
    return re.findall(r"[a-z0-9']+", text.replace('’', "'"))


def score(expected: str, heard: str) -> float:
    exp, got = normalize(expected), normalize(heard)
    if not exp:
        return 0.0
    m = difflib.SequenceMatcher(a=exp, b=got, autojunk=False)
    return round(sum(b.size for b in m.get_matching_blocks()) / len(exp), 3)


def bounds(segments: list) -> tuple:
    return (segments[0]['start'], segments[-1]['end']) if segments else (0.0, 0.0)


def transcribe(clip: Path) -> list:
    model = model_path()
    if not model.is_file():
        sys.exit('no Whisper model: run rv.py doctor --fetch-model')
    with tempfile.TemporaryDirectory() as td:
        wav, prefix = Path(td) / 'a.wav', Path(td) / 'a'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-protocol_whitelist', 'file', '-i', str(clip), '-ar', '16000', '-ac', '1', str(wav)], check=True)
        r = subprocess.run(['whisper-cli', '-m', str(model), '-l', 'en', '-oj', '-of', str(prefix), '-np', str(wav)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode:
            sys.exit(f'whisper-cli failed: {r.stderr.strip()[-400:]}')
        data = json.loads(Path(f'{prefix}.json').read_text(encoding='utf-8', errors='replace'))
    segs = [{'start': s['offsets']['from'] / 1000, 'end': s['offsets']['to'] / 1000, 'text': s['text'].strip()}
            for s in data.get('transcription', [])]
    return [s for s in segs if s['text'] and not s['text'].startswith(('[', '('))]  # drop [Music], (silence)


def check_all(slug: str, only: int | None = None) -> list:
    """Check every scene's clip, or only scene `only` (clips are made and checked one at a time)."""
    job = job_dir(slug)
    plan = json.loads((job / 'plan.json').read_text(encoding='utf-8'))
    out = []
    for sc in plan['scenes']:
        if only is not None and sc['n'] != only:
            continue
        if not sc.get('line'):  # a shot with nothing to say (a template's hands-only shot) has nothing to check
            continue
        clip = job / f'clip{sc["n"]}.mp4'
        if not clip.is_file():
            out.append({'clip': sc['n'], 'score': 0.0, 'ok': False, 'start': 0.0, 'end': 0.0, 'heard': 'missing'})
            continue
        if not probe(clip)['has_audio']:
            out.append({'clip': sc['n'], 'score': 0.0, 'ok': False, 'start': 0.0, 'end': 0.0, 'heard': 'no sound'})
            continue
        segs = transcribe(clip)
        heard = ' '.join(s['text'] for s in segs)
        sc_ = score(sc['line'], heard)
        start, end = bounds(segs)
        out.append({'clip': sc['n'], 'score': sc_, 'ok': sc_ >= PASS, 'start': start, 'end': end, 'heard': heard})
    return out
