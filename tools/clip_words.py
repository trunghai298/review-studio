"""Word timings for one presenter clip, spelled like the script (for the review template's captions).

  .venv/bin/python tools/clip_words.py <slug> <N> "<the line she says>"   (reads public/jobs/<slug>/clipN.mp4, writes clipN-words.json)
  .venv/bin/python tools/clip_words.py <slug> all                       (every clip, lines from plan.json; one line each)
Prints the clip's words as JSON (paste into job.json clips[n].words) and how they compare with the script.
Whisper times the words (DTW); the text then comes from the script wherever the two line up word for word, so names
and numbers read as written ("JUSTDUN", "Năm") even when Whisper hears "Just Done" or "5". Needs whisper-cli, ffmpeg,
the Whisper model in models/ (setup downloads it) and the project venv (.venv/bin/python, has numpy).
"""
import difflib, json, re, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _paths import ROOT, exe, slug
if len(sys.argv) == 3 and sys.argv[2] == 'all':  # every clip of the job in one call, lines from plan.json
    import json as _j
    _job = ROOT / 'public/jobs' / slug(sys.argv[1])
    bad = 0
    for sc in _j.load(open(_job / 'plan.json', encoding='utf-8'))['scenes']:
        r = subprocess.run([sys.executable, __file__, sys.argv[1], str(sc['n']), sc['line']], capture_output=True, text=True, encoding='utf-8')
        msg = [l for l in r.stderr.splitlines() if l.strip()]  # the summary + check lines (stdout is the word list)
        head = (msg or ['?'])[0] if r.returncode == 0 else 'FAILED: ' + (msg or ['?'])[-1]
        notes = [l for l in msg[1:] if l.startswith('  ')] if r.returncode == 0 else []
        bad += r.returncode != 0
        print(f'clip{sc["n"]}: {head}' + ''.join('\n' + l for l in notes))
    sys.exit(1 if bad else 0)
if len(sys.argv) != 4 or not sys.argv[2].isdigit():
    sys.exit('usage: clip_words.py <slug> <clip number> "<the line she says>"')
job, n, line = ROOT / 'public/jobs' / slug(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
clip = str(job / f'clip{n}.mp4')
model = str(ROOT / 'models' / 'ggml-large-v3-q5_0.bin')
norm = lambda w: re.sub(r'[^\w]', '', w.lower())
with tempfile.TemporaryDirectory() as td:
    wav, base = f'{td}/a.wav', f'{td}/a'
    subprocess.run([exe('ffmpeg'), '-v', 'error', '-y', '-i', clip, '-ar', '16000', '-ac', '1', wav], check=True)
    subprocess.run([exe('whisper-cli'), '-m', model, '-f', wav, '-l', 'vi', '--dtw', 'large.v3', '-nfa', '-ojf', '-of', base],
                   check=True, capture_output=True)
    out = f'{td}/words.json'
    subprocess.run([sys.executable, '-I', str(Path(__file__).resolve().parent / 'words_from_whisper.py'), f'{base}.json', clip, out], check=True, capture_output=True)
    words = json.loads(Path(out).read_text())
script = [(m.group(1), m.group(2)) for m in re.finditer(r'(\S+?)([.,?!:;…]*)(?:\s+|$)', line.strip())]
a, b = [norm(w['w']) for w in words], [norm(w) for w, _ in script]
fixed, notes, out = 0, [], []
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    heard, said = words[i1:i2], script[j1:j2]
    if op == 'replace' and heard and said:  # e.g. "Just Done" -> "JUSTDUN": spread the heard span over the script words
        t0, t1 = heard[0]['s'], heard[-1]['e']
        for k, (sw, sp) in enumerate(said):
            out.append({'w': sw, 's': round(t0 + (t1 - t0) * k / len(said), 3), 'e': round(t0 + (t1 - t0) * (k + 1) / len(said), 3), 'p': sp})
        fixed += 1
        if len(heard) != len(said):
            notes.append(f"heard '{' '.join(x['w'] for x in heard)}' timed as '{' '.join(w for w, _ in said)}'")
    elif op == 'equal':
        for w, (sw, sp) in zip(heard, said):
            fixed += w['p'] != sp
            out.append({**w, 'w': sw, 'p': sp})
    else:  # Whisper heard extra words, or missed some: keep what she actually said, and say so
        out += heard
        notes.append(f"{op}: heard '{' '.join(x['w'] for x in heard) or '-'}', script '{' '.join(w for w, _ in said) or '-'}'")
words = out
(job / f'clip{n}-words.json').write_text(json.dumps(words, ensure_ascii=False))
print(json.dumps(words, ensure_ascii=False))
print(f'{len(words)} words, {words[0]["s"]:.2f}-{words[-1]["e"]:.2f} s; {fixed} spelled from the script' + ''.join(f'\n  check {n}' for n in notes), file=sys.stderr)
