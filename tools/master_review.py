"""Finish a review: background music about 20 dB under the voice, then -14 LUFS / -1.5 dBTP (TikTok's usual level).

  python3 tools/master_review.py <raw.mp4> <out.mp4> [--music <file>] [--start 8] [--under 20] [--review-copy <file>]
(from the review-studio folder). The music is cut to the video's length from --start (skip a slow intro), with a 0.8 s fade in
and a 1.5 s fade out, levelled to (voice -14 LUFS) - --under, mixed, then the mix is mastered with two-pass loudnorm.
Without --music it only masters. Use music the team may use commercially (e.g. made in Google Flow Music).
--review-copy also writes a ~5-6 MB copy for the job board (Claude's Google Drive connector only uploads ~7 MB).
"""
import json, subprocess, sys, tempfile

args = sys.argv[1:]
raw, out = args[0], args[1]
sys.path.insert(0, __import__('os').path.dirname(__file__))
from _paths import inside
raw, out = str(inside(raw, 'out')), str(inside(out, 'out'))
opt = lambda k, d: args[args.index(k) + 1] if k in args else d
music, start, under, review = opt('--music', None), float(opt('--start', 8)), float(opt('--under', 20)), opt('--review-copy', None)
music = str(inside(music, 'public/jobs')) if music else None
review = str(inside(review, 'out')) if review else None
run = lambda *c: subprocess.run(list(c), check=True, capture_output=True, text=True)
dur = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', raw).stdout)


def lufs(path):
    err = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l for l in err.splitlines() if l.strip().startswith('I:')][-1].split()[1])


with tempfile.TemporaryDirectory() as td:
    audio = f'{td}/mix.wav'
    has_voice = bool(run('ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', raw).stdout.strip())
    if has_voice:  # Remotion writes a silent track when every clip is muted: that is not a voice
        vd = subprocess.run(['ffmpeg', '-nostats', '-i', raw, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
        peak = [l for l in vd.splitlines() if 'max_volume' in l]
        has_voice = bool(peak) and float(peak[-1].split('max_volume:')[1].split()[0]) > -60
    if music and not has_voice:  # unboxing style: no voice track, the music is the soundtrack
        run('ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(dur), '-i', music, '-af',
            f'afade=t=in:st=0:d=0.3,afade=t=out:st={dur - 1.2:.2f}:d=1.2', '-ar', '48000', '-ac', '2', audio)
    elif music:
        run('ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(dur), '-i', music, '-af',
            f'afade=t=in:st=0:d=0.8,afade=t=out:st={dur - 1.5:.2f}:d=1.5', '-ar', '48000', '-ac', '2', f'{td}/m.wav')
        gain = -14 - under - lufs(f'{td}/m.wav')
        run('ffmpeg', '-v', 'error', '-y', '-i', raw, '-i', f'{td}/m.wav', '-filter_complex',
            f'[1:a]volume={gain:.2f}dB[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[x]', '-map', '[x]', '-ar', '48000', audio)
    elif has_voice:
        run('ffmpeg', '-v', 'error', '-y', '-i', raw, '-vn', '-ar', '48000', audio)
    else:
        sys.exit('this video has no sound and no music.mp3: add music for the unboxing style')
    err = subprocess.run(['ffmpeg', '-nostats', '-i', audio, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    d = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}"
          f":measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")
    run('ffmpeg', '-v', 'error', '-y', '-i', raw, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln,
        '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', out)
if review:
    run('ffmpeg', '-v', 'error', '-y', '-i', out, '-c:v', 'libx264', '-preset', 'slow', '-b:v', '1650k', '-maxrate', '2000k', '-bufsize', '4000k',
        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart', review)
print(f'{out}: {dur:.1f} s, {lufs(out):.1f} LUFS' + ((f', music {under:.0f} dB under the voice from {start:.0f} s' if has_voice else ', music only (no voice)') if music else '')
      + (f'; review copy {review}' if review else ''))
