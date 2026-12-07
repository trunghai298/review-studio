"""Local steps of a review-video job (the make-job skill calls these).

  python3 rv.py doctor [--fetch-model]       what this computer is missing (and fetch the Whisper model)
  python3 rv.py config show | set key=value  board settings fallback
  python3 rv.py job <slug>                   make the job folder, print its path
On Windows use `python` instead of `python3`.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rvlib import config, doctor, paths  # noqa: E402


def cmd_doctor(a):
    if a.fetch_model:
        print('model:', doctor.fetch_model())
    rows = doctor.check()
    for name, ok, hint in rows:
        print(f'{"OK  " if ok else "MISSING"} {name}' + ('' if ok else f'  -> {hint}'))
    return 0 if all(ok for _, ok, _ in rows) else 1


def cmd_config(a):
    if a.action == 'show':
        print(json.dumps(config.load(), indent=2, ensure_ascii=False))
        return 0
    pairs = [p.split('=', 1) for p in a.pairs]
    if not pairs or any(len(p) != 2 for p in pairs):
        sys.exit('usage: rv.py config set key=value ...')
    print(json.dumps(config.save(dict(pairs)), indent=2, ensure_ascii=False))
    return 0


def cmd_job(a):
    print(paths.job_dir(a.slug, create=True))
    return 0


def parser():
    p = argparse.ArgumentParser(prog='rv.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('doctor')
    d.add_argument('--fetch-model', action='store_true')
    d.set_defaults(fn=cmd_doctor)
    c = sub.add_parser('config')
    c.add_argument('action', choices=['show', 'set'])
    c.add_argument('pairs', nargs='*')
    c.set_defaults(fn=cmd_config)
    j = sub.add_parser('job')
    j.add_argument('slug')
    j.set_defaults(fn=cmd_job)
    return p


def main(argv=None):
    a = parser().parse_args(argv)
    return a.fn(a)


if __name__ == '__main__':
    sys.exit(main())
