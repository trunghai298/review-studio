"""The unattended runner (Mac and Windows): if the board has a Queued job for this computer, make it start to finish
with no questions, then exit; a Clips ready job (clips made by Muse, uploaded to its Drive folder) is finished instead. Started every 10 minutes by launchd (Mac) or Task Scheduler (Windows) once
4-Bat-chay-tu-dong has been run. Log, written live: logs/runner-<date>.log

  .venv/bin/python tools/run_queue.py        (Windows: .venv/Scripts/python tools/run_queue.py)
"""
import json, os, re, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT

HOME = Path.home()
EXTRA = [HOME / '.local/bin', HOME / '.claude/local', Path('/opt/homebrew/bin'), Path('/usr/local/bin')]
os.environ['PATH'] = os.pathsep.join([str(p) for p in EXTRA if p.is_dir()] + [os.environ.get('PATH', '')])
os.chdir(ROOT)
NO_WINDOW = {'creationflags': 0x08000000} if os.name == 'nt' else {}  # no console window popping up on Windows

LOCK = ROOT / 'logs' / 'runner.lock'
LOCK.parent.mkdir(exist_ok=True)
if LOCK.exists() and time.time() - LOCK.stat().st_mtime < 90 * 60:
    sys.exit(0)  # a job is already running (a lock older than 90 min is from a run that died)
LOCK.write_text(str(os.getpid()))
try:
    import shutil
    claude = shutil.which('claude')
    if not claude:
        sys.exit('claude not found')
    me = json.load(open(ROOT / 'config/me.json', encoding='utf-8'))['name']
    board = json.load(open(ROOT / 'config/board.json', encoding='utf-8'))
    sheet, model = board['spreadsheet_id'], board.get('model', 'sonnet')
    log = open(ROOT / 'logs' / f'runner-{time.strftime("%Y-%m-%d")}.log', 'a', encoding='utf-8', buffering=1)

    # 1) a cheap look at the board (small model): which job, if any?
    #    Queued = make it from scratch; Clips ready = Muse made the clips (MUSE-PLAYBOOK.md), finish it here
    ask = (f'Using the Google Sheets tools, read the Jobs tab of spreadsheet {sheet}. Find the oldest row that is either '
           f"Status exactly Queued with Owner empty or '{me}', or Status exactly Clips ready with Owner empty, 'Muse' or "
           f"'{me}'. Reply with ONLY its Job # and Status, like: 12 Queued. If there is none, reply NONE.")
    r = subprocess.run([claude, '-p', '--model', 'haiku', ask], stdin=subprocess.DEVNULL, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', **NO_WINDOW)
    if r.stderr.strip():
        log.write(r.stderr)
    last = (r.stdout.strip().splitlines() or [''])[-1]
    m = re.search(r'(\d+)\W*(Queued|Clips ready)', last, re.I)
    if not m:
        sys.exit(0)
    job, verb = m.group(1), 'finish' if m.group(2).lower() == 'clips ready' else 'make'

    # 2) make it, unattended, writing the log as it goes
    import log_stream
    sys.stdout = log
    log_stream.say(f'== job #{job} starts ({me}, model {model})')
    p = subprocess.Popen([claude, '-p', '--chrome', '--model', model, '--output-format', 'stream-json', '--verbose',
                          '--disallowedTools', 'Bash(curl:*)', 'WebFetch', '--',
                          f'{verb} job #{job} (queue mode: unattended; follow the make-review-video skill; never ask, '
                          'decide by its rules, use Blocked for hard stops)'],
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=log, text=True, encoding='utf-8',
                         errors='replace', env={**os.environ, 'REVIEW_STUDIO_RUNNER': '1'},  # job_log_hook.py skips it
                         **NO_WINDOW)
    for line in p.stdout:
        log_stream.handle(line)
    p.wait()
    log_stream.say(f'== job #{job} ended')
finally:
    LOCK.unlink(missing_ok=True)
