"""Local steps of a review-video job (the make-job skill calls these).

  python3 rv.py doctor [--fetch-model]       what this computer is missing (and fetch the Whisper model)
  python3 rv.py config show | set key=value  board settings fallback
  python3 rv.py job <slug>                   make the job folder, print its path
  python3 rv.py photo <slug> <https url> <name> [--page-host H]    save a listing photo into assets/
  python3 rv.py crop <slug> <src> x y w h <out>                   crop a photo in assets/ (out may be lock/NN-x.jpg)
  python3 rv.py take <slug> --newest clip1.mp4 clip2.mp4 ...       move the newest downloads in, oldest first
  python3 rv.py take <slug> "<text in file name>" <name>           move the newest download with that text in
  python3 rv.py sheet <slug>                 out/clips.jpg: row N = clipN, a whole frame every 0.5 s
  python3 rv.py frames <slug> <clipN.mp4> <seconds>...             full-size frames into out/
  python3 rv.py speech <slug> all|N          each clip's (or clip N's) spoken line vs plan.json (exit 1 if any fail)
  python3 rv.py join <slug>                  cut.json -> out/<slug>-review.mp4 and out/<slug>-drive.mp4 (<= 7 MB)
  python3 rv.py ref <slug> <file>            Google Drive connector file reference for a job file (e.g. out/x.mp4)
On Windows use `python` instead of `python3`.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rvlib import config, doctor, join, media, paths, speech  # noqa: E402

DOWNLOADS = Path.home() / 'Downloads'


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


def cmd_photo(a):
    print(media.save_photo(a.slug, a.url, a.name, a.page_host))
    return 0


def cmd_crop(a):
    print(media.crop(a.slug, a.src, a.x, a.y, a.w, a.h, a.out))
    return 0


def cmd_take(a):
    dl = Path(a.downloads)
    if a.newest:
        for p in media.take_newest(a.slug, a.newest, dl):
            print(p)
    elif len(a.args) == 2:
        print(media.take_match(a.slug, a.args[0], a.args[1], dl))
    else:
        sys.exit('usage: rv.py take <slug> --newest N1 N2 ... | rv.py take <slug> "<text>" <name>')
    return 0


def cmd_sheet(a):
    print(media.contact_sheet(a.slug), f'(row N = clipN; frame k = k x {media.SHEET_STEP} s)')
    return 0


def cmd_frames(a):
    for p in media.frames(a.slug, a.clip, a.times):
        print(p)
    return 0


def cmd_speech(a):
    bad = 0
    for r in speech.check_all(a.slug, None if a.which == 'all' else int(a.which)):
        if r['ok']:
            print(f"clip{r['clip']} OK {r['score']:.2f} speech {r['start']:.2f}-{r['end']:.2f} s")
        else:
            bad += 1
            print(f"clip{r['clip']} FAIL {r['score']:.2f} heard: \"{r['heard']}\"")
    return 1 if bad else 0


def cmd_join(a):
    review, drive = join.join(a.slug)
    print(review)
    print(drive, f'({drive.stat().st_size / 1e6:.1f} MB)')
    print('length:', join.length_note(a.slug, review))
    return 0


def cmd_ref(a):
    ref = join.file_ref(a.slug, a.file)
    print(ref, f'({Path(ref.split(":", 2)[2]).stat().st_size / 1e6:.1f} MB)')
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
    ph = sub.add_parser('photo')
    ph.add_argument('slug'); ph.add_argument('url'); ph.add_argument('name'); ph.add_argument('--page-host')
    ph.set_defaults(fn=cmd_photo)
    cr = sub.add_parser('crop')
    cr.add_argument('slug'); cr.add_argument('src')
    for k in 'xywh':
        cr.add_argument(k, type=int)
    cr.add_argument('out'); cr.set_defaults(fn=cmd_crop)
    tk = sub.add_parser('take')
    tk.add_argument('slug'); tk.add_argument('args', nargs='*'); tk.add_argument('--newest', nargs='+')
    tk.add_argument('--downloads', default=str(DOWNLOADS)); tk.set_defaults(fn=cmd_take)
    sh = sub.add_parser('sheet')
    sh.add_argument('slug'); sh.set_defaults(fn=cmd_sheet)
    fr = sub.add_parser('frames')
    fr.add_argument('slug'); fr.add_argument('clip'); fr.add_argument('times', nargs='+', type=float)
    fr.set_defaults(fn=cmd_frames)
    sp = sub.add_parser('speech')
    sp.add_argument('slug'); sp.add_argument('which', help="'all' or a clip number")
    sp.set_defaults(fn=cmd_speech)
    jn = sub.add_parser('join')
    jn.add_argument('slug'); jn.set_defaults(fn=cmd_join)
    rf = sub.add_parser('ref')
    rf.add_argument('slug'); rf.add_argument('file'); rf.set_defaults(fn=cmd_ref)
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to cp1252; names and notes may be Vietnamese
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    a = parser().parse_args(argv)
    return a.fn(a)


if __name__ == '__main__':
    sys.exit(main())
