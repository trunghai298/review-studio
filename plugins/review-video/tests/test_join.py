import json
import re
import unittest

from tests.helpers import TempWork, make_clip
from rvlib import join, media, paths


def _job(style, clips, cut, audio=None, **plan):
    job = paths.job_dir('job-a', create=True)
    (job / 'plan.json').write_text(json.dumps({'style': style, 'scenes': [], **plan}))
    for i, seconds in enumerate(clips, 1):
        make_clip(job / f'clip{i}.mp4', seconds, audio=(audio or {}).get(i, True), noisy=seconds >= 8)
    (job / 'cut.json').write_text(json.dumps(cut))
    return job


class JoinTest(unittest.TestCase):
    def test_join_length(self):
        with TempWork():
            _job('review', [8, 8, 8], [{'clip': 1, 'from': 1.0, 'to': 4.0}, {'clip': 2, 'from': 0.5, 'to': 3.5},
                                       {'clip': 3, 'from': 2.0, 'to': 6.0}])
            review, drive = join.join('job-a')
            self.assertAlmostEqual(media.probe(review)['duration'], 10.0, delta=0.15)
            self.assertTrue(media.probe(review)['has_audio'])
            self.assertEqual(review.name, 'job-a-review.mp4')
            self.assertEqual(drive.name, 'job-a-drive.mp4')

    def test_join_pov_is_silent(self):
        with TempWork():
            _job('pov', [3, 3], [{'clip': 1, 'from': 0, 'to': 2}, {'clip': 2, 'from': 0.5, 'to': 2.5}])
            review, drive = join.join('job-a')
            self.assertFalse(media.probe(review)['has_audio'])
            self.assertFalse(media.probe(drive)['has_audio'])

    def test_template_with_voice_keeps_sound_and_uses_its_length(self):
        # a TikTok template video sets the length and whether someone talks
        with TempWork():
            _job('template', [3, 3], [{'clip': 1, 'from': 0, 'to': 2}, {'clip': 2, 'from': 0, 'to': 2}],
                 voice=True, length=[3, 5])
            review, drive = join.join('job-a')
            self.assertTrue(media.probe(review)['has_audio'])
            self.assertTrue(join.length_note('job-a', review).startswith('4.0 s (template: 3-5 s)'))

    def test_short_shot_review_uses_the_plan_length(self):
        # 4 s shots ("shot": 4) make a shorter review, so the plan sets its own length range
        with TempWork():
            _job('review', [3, 3], [{'clip': 1, 'from': 0, 'to': 2}, {'clip': 2, 'from': 0, 'to': 2}],
                 shot=4, length=[3, 5])
            review, drive = join.join('job-a')
            self.assertTrue(media.probe(review)['has_audio'])
            self.assertEqual(join.length_note('job-a', review), '4.0 s (review: 3-5 s)')

    def test_template_without_voice_is_silent(self):
        with TempWork():
            _job('template', [3], [{'clip': 1, 'from': 0, 'to': 2}], length=[8, 10])
            review, drive = join.join('job-a')
            self.assertFalse(media.probe(review)['has_audio'])
            self.assertIn('WARNING: outside 8-10 s', join.length_note('job-a', review))

    def test_join_review_clip_without_audio(self):
        with TempWork():
            _job('review', [3, 3], [{'clip': 1, 'from': 0, 'to': 2}, {'clip': 2, 'from': 0, 'to': 2}],
                 audio={2: False})
            review, _ = join.join('job-a')
            info = media.probe(review)
            self.assertTrue(info['has_audio'])
            self.assertAlmostEqual(info['duration'], 4.0, delta=0.15)

    def test_join_rejects_bad_cut(self):
        bad_second = [{'clip': 9, 'from': 0, 'to': 1}, {'clip': 1, 'from': 2, 'to': 2}, {'clip': 1, 'from': 0, 'to': 9}]
        for entry in bad_second:
            with TempWork():
                job = _job('review', [3], [{'clip': 1, 'from': 0, 'to': 1}, entry])
                with self.assertRaises(SystemExit) as e:
                    join.join('job-a')
                self.assertIn('entry 2', str(e.exception))
                self.assertFalse(list((job / 'out').glob('*-review.mp4')))

    def test_drive_copy_under_cap(self):
        with TempWork():
            _job('review', [8, 8, 8, 8], [{'clip': n, 'from': 0, 'to': 7.5} for n in (1, 2, 3, 4)])
            review, drive = join.join('job-a')
            self.assertAlmostEqual(media.probe(review)['duration'], 30.0, delta=0.2)
            self.assertLessEqual(drive.stat().st_size, join.DRIVE_CAP)
            self.assertEqual(join.DRIVE_CAP, 7_000_000)


class FileRefTest(unittest.TestCase):
    def test_file_ref_format(self):
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            (job / 'out' / 'job-a-drive.mp4').write_bytes(b'abc')
            ref = join.file_ref('job-a', 'out/job-a-drive.mp4')
            self.assertRegex(ref, r'^sha256:[0-9a-f]{64}:(/|[A-Za-z]:\\).*job-a-drive\.mp4$')

    def test_file_ref_refuses_outside(self):
        with TempWork():
            paths.job_dir('job-a', create=True)
            with self.assertRaises(SystemExit):
                join.file_ref('job-a', '../x')


if __name__ == '__main__':
    unittest.main()
