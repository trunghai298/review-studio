import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.helpers import TempWork
from rvlib import config, doctor, paths


class PathsTest(unittest.TestCase):
    def test_slug_accepts_ascii(self):
        self.assertEqual(paths.slug('owala-24oz'), 'owala-24oz')

    def test_slug_rejects_non_ascii_and_upper(self):
        for bad in ('bình-nước', 'Owala', 'a', '../x', '-x'):
            with self.assertRaises(SystemExit, msg=bad):
                paths.slug(bad)

    def test_job_dir_creates_layout(self):
        with TempWork() as t:
            job = paths.job_dir('owala-24oz', create=True)
            self.assertEqual(job, t.work / 'jobs' / 'owala-24oz')
            self.assertTrue((job / 'assets' / 'lock').is_dir())
            self.assertTrue((job / 'out').is_dir())

    def test_inside_refuses_escape(self):
        with TempWork():
            job = paths.job_dir('owala-24oz', create=True)
            with self.assertRaises(SystemExit):
                paths.inside(job / '..' / '..' / 'x', job)
            self.assertEqual(paths.inside(job / 'out' / 'a.mp4', job), (job / 'out' / 'a.mp4').resolve())


class ConfigTest(unittest.TestCase):
    def test_config_round_trip(self):
        with TempWork() as t:
            config.save({'owner_name': 'Hai'})
            self.assertEqual(config.load()['owner_name'], 'Hai')
            self.assertEqual(json.loads((t.data / 'config.json').read_text())['owner_name'], 'Hai')

    def test_config_keeps_credit_limit_as_number(self):
        with TempWork():
            config.save({'max_credits_per_job': '80'})
            self.assertEqual(config.load()['max_credits_per_job'], 80)
            with self.assertRaises(SystemExit):
                config.save({'max_credits_per_job': 'lots'})

    def test_config_rejects_unknown_key(self):
        with TempWork():
            with self.assertRaises(SystemExit):
                config.save({'password': 'x'})


class OutputEncodingTest(unittest.TestCase):
    def test_vietnamese_name_prints_on_a_non_utf8_pipe(self):
        import subprocess, sys
        with TempWork():
            env = {**os.environ, 'PYTHONIOENCODING': 'cp1252'}
            r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent.parent / 'scripts' / 'rv.py'),
                                'config', 'set', 'owner_name=Hải'], capture_output=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr.decode('utf-8', 'replace')[-300:])


class DoctorTest(unittest.TestCase):
    def test_doctor_reports_missing_tool(self):
        with TempWork(), tempfile.TemporaryDirectory() as empty, mock.patch.dict(os.environ, {'PATH': empty}):
            rows = {name: (ok, hint) for name, ok, hint in doctor.check()}
            ok, hint = rows['ffmpeg']
            self.assertFalse(ok)
            self.assertTrue(hint)
            self.assertFalse(rows['whisper model'][0])

    def test_model_path_in_data_dir(self):
        with TempWork() as t:
            self.assertEqual(doctor.model_path(), t.data / 'ggml-base.en.bin')


if __name__ == '__main__':
    unittest.main()
