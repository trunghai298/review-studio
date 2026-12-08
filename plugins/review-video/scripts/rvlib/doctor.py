"""Checks that this computer has what a job needs, with the install line for this OS for anything missing."""
import shutil
import sys
import urllib.request
from pathlib import Path

from .paths import data_dir

MODEL = 'ggml-base.en.bin'
MODEL_URL = f'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/{MODEL}'
WINDOWS = sys.platform.startswith('win')
HINTS = {
    'ffmpeg': 'winget install Gyan.FFmpeg' if WINDOWS else 'brew install ffmpeg',
    'whisper-cli': ('download whisper-bin-x64.zip from https://github.com/ggml-org/whisper.cpp/releases, unzip it and '
                    'add its folder to PATH') if WINDOWS else 'brew install whisper-cpp',
}


def model_path() -> Path:
    return data_dir() / MODEL


def check() -> list:
    rows = [('python >= 3.10', sys.version_info >= (3, 10), 'install Python 3.12 from python.org')]
    for tool in ('ffmpeg', 'ffprobe', 'whisper-cli'):
        rows.append((tool, shutil.which(tool) is not None, HINTS['whisper-cli' if tool == 'whisper-cli' else 'ffmpeg']))
    rows.append(('whisper model', model_path().is_file(), 'run: rv.py doctor --fetch-model'))
    return rows


def fetch_model() -> Path:
    dest = model_path()
    if dest.is_file():
        return dest
    part = dest.with_suffix('.part')
    with urllib.request.urlopen(MODEL_URL, timeout=60) as r, open(part, 'wb') as f:
        shutil.copyfileobj(r, f)
    part.replace(dest)
    return dest
