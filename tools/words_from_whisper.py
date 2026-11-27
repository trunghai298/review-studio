"""whisper.cpp transcript -> words.json for the reel/story kit: [{w, s, e, p}], one entry per spoken word (in
Vietnamese, per syllable), with the punctuation after a word in p (the same split rule as the skill's voice.py).

Word starts come from the DTW token timings (`whisper-cli --dtw large.v3 -nfa -ojf`), which sit on the voice; the
plain token offsets run up to ~0.3 s early after a pause. Word ends are the next word's start, pulled back to where the
voice really stops when a pause follows (measured on the audio), and capped at MAX_WORD seconds.

  .venv/bin/python tools/words_from_whisper.py <whisper.json> <audio> <words.json>      (used by clip_words.py)

Then it prints a check against the audio: how far word starts sit from the ends of real pauses, words that start
inside a pause, stretches of voice with no words (skipped speech), repeated lines (Whisper loops), and low-confidence
words (the ones to proofread first).
"""
import json, re, subprocess, sys
from collections import Counter

import numpy as np

src, audio, out = sys.argv[1:4]
FIRST_SPECIAL = 50257  # token ids from here up are Whisper's special tokens (timestamps, language, task)
MAX_WORD = 1.2         # no spoken syllable lasts longer than this
d = json.loads(open(src, encoding='utf-8').read())

# 1. words and their starts, from the tokens
words, cur = [], None
for seg in d['transcription']:
    for t in seg['tokens']:
        if t['id'] >= FIRST_SPECIAL:
            continue
        ts = t['t_dtw'] / 100 if t.get('t_dtw', -1) >= 0 else t['offsets']['from'] / 1000
        for ch in t['text']:
            if re.match(r"[\w'’]", ch):
                if cur is None:
                    cur = {'w': '', 's': ts, 'e': None, 'p': '', 'conf': 1.0}
                cur['w'] += ch
                cur['conf'] = min(cur['conf'], t['p'])
            else:
                if cur is not None:
                    words.append(cur)
                    cur = None
                if words and ch.strip():
                    words[-1]['p'] += ch
        if cur is not None:  # a token that ends mid-word still lowers that word's confidence
            cur['conf'] = min(cur['conf'], t['p'])
if cur is not None:
    words.append(cur)
for a, b in zip(words, words[1:]):  # DTW can step back a frame: keep starts in order
    if b['s'] < a['s'] + 0.01:
        b['s'] = a['s'] + 0.01

# 2. the voice's real pauses, from the audio (10 ms frames at least 15 dB under the local speech level, >= 150 ms)
SR, HOP = 16000, 160
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', audio, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32)
n = len(x) // HOP
db = 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-9)
local = np.array([np.percentile(db[max(0, i - 500): i + 500], 70) for i in range(0, n, 50)]).repeat(50)[:n]
quiet = db < local - 15
pauses, i = [], 0
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]:
            j += 1
        if j - i >= 15:
            pauses.append((i / 100, j / 100))
        i = j
    else:
        i += 1
starts = np.array([p[0] for p in pauses])

# 3. word ends: the next word's start, or the start of a pause that comes first, capped
end_of_audio = n / 100
for k, w in enumerate(words):
    nxt = words[k + 1]['s'] if k + 1 < len(words) else end_of_audio
    j = np.searchsorted(starts, w['s'] + 0.05)
    e = pauses[j][0] if j < len(pauses) and pauses[j][0] < nxt else nxt
    w['e'] = max(w['s'] + 0.03, min(e, w['s'] + MAX_WORD))

json.dump([{'w': w['w'], 's': round(w['s'], 3), 'e': round(w['e'], 3), 'p': w['p']} for w in words],
          open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

# 4. the check
S = np.array([w['s'] for w in words])
if not words:
    sys.exit('no words heard in this audio')
span = max(S[-1] - S[0], 0.1)
print(f'{len(words)} words, {S[0]:.2f}-{words[-1]["e"]:.2f} s, {len(words) / span * 60:.0f} words/min -> {out}')
real = [(a, b) for a, b in pauses if b - a >= 0.25]
off = []
for a, b in real:
    j = np.searchsorted(S, a + 0.05)  # the first word after the pause begins
    if j < len(S) and S[j] < b + 1.0:
        off.append(S[j] - b)
inside = sum(1 for a, b in real for s in S[(S > a + 0.05) & (S < b - 0.05)][:1])
off = np.array(off)
if len(off):  # a short clip said in one breath has no real pause to measure against (crashed here before)
    print(f'{len(real)} real pauses >= 0.25 s. Word start after each, minus the pause end: median {np.median(off):+.3f} s, '
          f'10-90% {np.percentile(off, 10):+.3f}..{np.percentile(off, 90):+.3f} s, within 0.1 s: {np.mean(np.abs(off) <= 0.1):.0%}')
else:
    print(f'{len(real)} real pauses >= 0.25 s, none followed by a word: nothing to measure (said in one breath)')
print(f'{inside} pauses have a word starting inside them')
loud = ~quiet
gaps = [(a, b) for a, b in zip(S, S[1:]) if b - a > 2.5 and loud[int(a * 100) + 50: int(b * 100)].mean() > 0.6] if len(S) > 1 else []
print(f'{len(gaps)} stretches of voice over 2.5 s with no word start' + (f': {[(round(a, 1), round(b, 1)) for a, b in gaps[:8]]}' if gaps else ''))
segs = [s['text'].strip() for s in d['transcription']]
rep = [(t, c) for t, c in Counter(segs).items() if c >= 3 and len(t) > 8]
print(f'{sum(1 for a, b in zip(segs, segs[1:]) if a == b)} back-to-back repeated lines; lines said 3+ times: {rep[:5]}')
lc = [w for w in words if w['conf'] < 0.5]
print(f'{len(lc)} low-confidence words (token p < 0.5), e.g.: ' + ', '.join(f'{w["w"]}@{w["s"]:.1f}' for w in lc[:15]))
