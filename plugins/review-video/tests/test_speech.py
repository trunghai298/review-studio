import io
import json
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests.helpers import TempWork, make_clip
import rv  # noqa: E402  (scripts/ is on sys.path via tests.helpers)
from rvlib import paths, speech

LINE1 = 'This bottle keeps your water cold for twenty four hours, all day long.'
LINE2 = 'The lid flips up with one thumb and locks shut so nothing spills.'


def _plan(job, lines):
    (job / 'plan.json').write_text(json.dumps({'style': 'review', 'scenes': [
        {'n': i + 1, 'line': line} for i, line in enumerate(lines)]}))


class ScoreTest(unittest.TestCase):
    def test_score_exact(self):
        self.assertEqual(speech.score(LINE1, LINE1), 1.0)

    def test_score_digits_split(self):
        self.assertEqual(speech.score('Holds 24oz of water', 'holds 24 oz of water.'), 1.0)

    def test_score_missing_words(self):
        expected = 'one two three four five six seven eight nine ten'
        self.assertAlmostEqual(speech.score(expected, 'one two three five six eight nine'), 0.7)

    def test_bounds(self):
        segs = [{'start': 0.62, 'end': 2.0, 'text': 'a'}, {'start': 2.1, 'end': 5.31, 'text': 'b'}]
        self.assertEqual(speech.bounds(segs), (0.62, 5.31))


class CheckAllTest(unittest.TestCase):
    def test_check_all_clip_without_sound_fails_cleanly(self):
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            _plan(job, [LINE1])
            make_clip(job / 'clip1.mp4', 1, audio=False)
            [r] = speech.check_all('job-a')
            self.assertFalse(r['ok'])
            self.assertEqual(r['heard'], 'no sound')

    def test_check_all_reports_missing_clip(self):
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            _plan(job, [LINE1])
            [r] = speech.check_all('job-a')
            self.assertFalse(r['ok'])
            self.assertEqual(r['heard'], 'missing')

    def test_check_all_skips_scenes_without_a_line(self):
        # a talking template can have a hands-only shot with no line: nothing to hear, so it is not checked
        heard = {'clip1.mp4': [{'start': 0.5, 'end': 5.0, 'text': LINE1}]}
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            (job / 'plan.json').write_text(json.dumps({'style': 'template', 'voice': True, 'scenes': [
                {'n': 1, 'line': LINE1}, {'n': 2, 'line': ''}, {'n': 3}]}))
            for n in (1, 2, 3):
                make_clip(job / f'clip{n}.mp4', 1)
            with mock.patch.object(speech, 'transcribe', side_effect=lambda c: heard[c.name]):
                results = speech.check_all('job-a')
            self.assertEqual([r['clip'] for r in results], [1])
            self.assertTrue(results[0]['ok'])

    def test_check_all_uses_transcribe(self):
        heard = {'clip1.mp4': [{'start': 0.5, 'end': 5.0, 'text': LINE1}],
                 'clip2.mp4': [{'start': 0.4, 'end': 3.0, 'text': 'The lid flips and stuff.'}]}
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            _plan(job, [LINE1, LINE2])
            make_clip(job / 'clip1.mp4', 1)
            make_clip(job / 'clip2.mp4', 1)
            with mock.patch.object(speech, 'transcribe', side_effect=lambda c: heard[c.name]):
                r1, r2 = speech.check_all('job-a')
                self.assertTrue(r1['ok'])
                self.assertEqual((r1['start'], r1['end']), (0.5, 5.0))
                self.assertFalse(r2['ok'])
                out = io.StringIO()
                with redirect_stdout(out):
                    code = rv.main(['speech', 'job-a', 'all'])
            self.assertEqual(code, 1)
            self.assertIn('clip1 OK', out.getvalue())
            self.assertIn('clip2 FAIL', out.getvalue())

    def test_speech_checks_one_clip_while_later_clips_are_not_made_yet(self):
        # clips are made and checked one at a time: clip 1 is checked before clip 2 exists
        heard = {'clip1.mp4': [{'start': 0.5, 'end': 5.0, 'text': LINE1}]}
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            _plan(job, [LINE1, LINE2])
            make_clip(job / 'clip1.mp4', 1)
            with mock.patch.object(speech, 'transcribe', side_effect=lambda c: heard[c.name]):
                out = io.StringIO()
                with redirect_stdout(out):
                    code = rv.main(['speech', 'job-a', '1'])
            self.assertEqual(code, 0)
            self.assertIn('clip1 OK', out.getvalue())
            self.assertNotIn('clip2', out.getvalue())


if __name__ == '__main__':
    unittest.main()
