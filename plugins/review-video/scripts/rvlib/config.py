"""Per-person board settings kept in the plugin's data folder (fallback when the plugin's own settings are empty)."""
import json
import sys

from .paths import data_dir

KEYS = ('spreadsheet_id', 'drive_folder_id', 'owner_name', 'max_credits_per_job')
NUMBERS = ('max_credits_per_job',)


def _file():
    return data_dir() / 'config.json'


def load() -> dict:
    f = _file()
    return json.loads(f.read_text(encoding='utf-8')) if f.is_file() else {}


def save(updates: dict) -> dict:
    bad = [k for k in updates if k not in KEYS]
    if bad:
        sys.exit(f'unknown setting(s): {", ".join(bad)} (known: {", ".join(KEYS)})')
    for k in NUMBERS:
        if k in updates:
            try:
                updates[k] = int(updates[k])
            except (TypeError, ValueError):
                sys.exit(f'{k} must be a whole number of credits')
    cfg = {**load(), **updates}
    _file().write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding='utf-8')
    return cfg
