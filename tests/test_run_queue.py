"""Tests for tools/run_queue.py: which job it picks and which run it starts, with a stand-in for the claude command.

  .venv/bin/python -m unittest discover tests        (Windows: .venv\\Scripts\\python -m unittest discover tests)

Each test runs the runner from a copy of tools/ in a temporary folder, with HOME pointed there too, so the stand-in
claude in <tmp>/.local/bin is found first and the real board, logs and Claude are never touched. Mac/Linux only (the
stand-in is a script with a #! line).
"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / 'tools'

FAKE_CLAUDE = f'''#!{sys.executable}
import json, os, sys
with open(os.environ['FAKE_CLAUDE_CALLS'], 'a', encoding='utf-8') as f:
    f.write(json.dumps(sys.argv[1:]) + '\\n')
if 'haiku' in sys.argv:
    print(os.environ['FAKE_CLAUDE_REPLY'])
'''


@unittest.skipIf(os.name == 'nt', 'the stand-in claude is a #! script')
class RunQueueTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copytree(TOOLS, self.root / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        (self.root / 'config').mkdir()
        (self.root / 'config' / 'me.json').write_text('{"name": "Hai"}', encoding='utf-8')
        (self.root / 'config' / 'board.json').write_text('{"spreadsheet_id": "SHEET", "model": "sonnet"}', encoding='utf-8')
        fake = self.root / '.local' / 'bin' / 'claude'
        fake.parent.mkdir(parents=True)
        fake.write_text(FAKE_CLAUDE, encoding='utf-8')
        fake.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_queue(self, reply):
        calls = self.root / 'calls.jsonl'
        env = {**os.environ, 'HOME': str(self.root), 'FAKE_CLAUDE_CALLS': str(calls), 'FAKE_CLAUDE_REPLY': reply}
        r = subprocess.run([sys.executable, str(self.root / 'tools' / 'run_queue.py')], capture_output=True, text=True,
                           encoding='utf-8', env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.root / 'logs' / 'runner.lock').exists())
        return [json.loads(l) for l in calls.read_text(encoding='utf-8').splitlines()]

    def test_picker_asks_for_queued_and_clips_ready(self):
        ask = self.run_queue('NONE')[0][-1]
        self.assertIn('Queued', ask)
        self.assertIn('Clips ready', ask)

    def test_nothing_to_do(self):
        self.assertEqual(len(self.run_queue('NONE')), 1)

    def test_queued_job_is_made(self):
        run = self.run_queue('12 Queued')[1]
        self.assertIn('--chrome', run)
        self.assertTrue(run[-1].startswith('make job #12 (queue mode'), run[-1])

    def test_clips_ready_job_is_finished(self):
        run = self.run_queue('14 Clips ready')[1]
        self.assertIn('--chrome', run)  # the clips come from Drive through Chrome
        self.assertTrue(run[-1].startswith('finish job #14 (queue mode'), run[-1])
        self.assertIn('== job #14 starts', (self.root / 'logs').joinpath(next(
            p.name for p in (self.root / 'logs').glob('runner-*.log'))).read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
