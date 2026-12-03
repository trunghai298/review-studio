"""Tests for tools/job_log_hook.py: feed it Claude Code hook events and check what the progress page would show.

  .venv/bin/python -m unittest discover tests        (Windows: .venv\\Scripts\\python -m unittest discover tests)

Each test runs the hook from a copy of tools/ in a temporary folder, so the real logs/ is never touched.
"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / 'tools'


class JobLogHookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copytree(TOOLS, self.root / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        (self.root / 'config').mkdir()
        (self.root / 'config' / 'me.json').write_text('{"name": "Hai"}', encoding='utf-8')

    def tearDown(self):
        for name in ('progress_server', '_paths'):  # both hold this test's temporary ROOT
            sys.modules.pop(name, None)
        if str(self.root / 'tools') in sys.path:
            sys.path.remove(str(self.root / 'tools'))
        self.tmp.cleanup()

    def ev(self, event, session='s1', env=None, **fields):
        r = subprocess.run([sys.executable, str(self.root / 'tools' / 'job_log_hook.py')],
                           # raw UTF-8, not \u escapes, like Claude Code sends it
                           input=json.dumps({'hook_event_name': event, 'session_id': session, **fields}, ensure_ascii=False),
                           capture_output=True, text=True, encoding='utf-8', env={**os.environ, **(env or {})})
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, '', ''), f'{event} must exit 0 and print nothing')

    def log(self):
        logs = list((self.root / 'logs').glob('runner-*.log')) if (self.root / 'logs').exists() else []
        return logs[0].read_text(encoding='utf-8') if logs else ''

    def jobs(self):
        for name in ('progress_server', '_paths'):
            sys.modules.pop(name, None)
        sys.path.insert(0, str(self.root / 'tools'))
        import progress_server
        return progress_server.parse()['jobs']

    def tool(self, session='s1', name='Bash', env=None, **inp):
        self.ev('PostToolUse', session, env=env, tool_name=name, tool_input=inp or {'command': 'ls'})

    def test_question_then_blocked(self):
        transcript = self.root / 'transcript.jsonl'
        transcript.write_text('\n'.join(json.dumps(x) for x in [
            {'type': 'user', 'message': {'content': 'make job #7'}},
            {'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': 'Reading the board.'}]}},
            {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': 'ok'}]}},
            {'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': 'Job #7: (a) or (b)?'}]}},
        ]), encoding='utf-8')
        self.ev('UserPromptSubmit', prompt='make job #7')
        self.tool(command='cat public/jobs/aokhoac-2026ak06/plan.json')
        self.ev('PostToolUseFailure', tool_name='Read', tool_input={'file_path': 'x'}, error='File not found')
        self.ev('Stop', transcript_path=str(transcript))
        self.ev('UserPromptSubmit', prompt='b')
        self.tool(name='mcp__claude-in-chrome__navigate', url='https://flow.google.com/x')
        self.ev('Stop', last_assistant_message='Hai, I set job #7 to **Blocked**.')
        jobs = self.jobs()
        self.assertEqual([(j['job'], j['result'], j['owner']) for j in jobs], [(7, 'ended', 'Hai'), (7, 'blocked', 'Hai')])
        self.assertEqual(jobs[1]['stage'], 2)  # pictures
        self.assertTrue(any('(a) or (b)' in l for l in jobs[0]['log']))
        self.assertTrue(any('✗ File not found' in l for l in jobs[0]['log']))

    def test_other_sessions_and_runner_not_logged(self):
        self.ev('UserPromptSubmit', 's2', prompt='fix the page')
        self.tool('s2')
        self.ev('Stop', 's2', last_assistant_message='Done.')
        self.ev('UserPromptSubmit', 's3', env={'REVIEW_STUDIO_RUNNER': '1'}, prompt='make job #9 (queue mode)')
        self.assertEqual(self.log(), '')

    def test_finish_job_is_logged(self):
        # 3-Lam-video option 2: Claude finishes a job whose clips Muse made
        self.ev('UserPromptSubmit', prompt='finish job #14')
        self.tool(command='.venv/bin/python tools/clip_words.py hydrojug-woodland all')
        self.ev('Stop', last_assistant_message='Hai, job #14 is done and shows **Ready for review**.')
        self.assertEqual([(j['job'], j['result']) for j in self.jobs()], [(14, 'ready')])

    def test_session_closed_mid_run_ends_the_run(self):
        # Esc or a closed window: no Stop comes, only SessionEnd
        self.ev('UserPromptSubmit', prompt='make job #12')
        self.tool()
        self.ev('SessionEnd', reason='other')
        self.assertEqual([(j['job'], j['result']) for j in self.jobs()], [(12, 'ended')])
        self.assertFalse((self.root / 'logs' / 'session-s1.json').exists())

    def test_new_job_after_interrupt_ends_the_old_run(self):
        self.ev('UserPromptSubmit', prompt='make job #12')
        self.tool()  # Esc here: no Stop
        self.ev('UserPromptSubmit', prompt='make job #13')
        self.ev('Stop', last_assistant_message='Hai, job #13 is done and shows **Ready for review**.')
        self.assertEqual([(j['job'], j['result']) for j in self.jobs()], [(12, 'ended'), (13, 'ready')])

    def test_answer_after_interrupt_continues_the_run(self):
        self.ev('UserPromptSubmit', prompt='make job #12')
        self.tool()  # Esc here: no Stop
        self.ev('UserPromptSubmit', prompt='keep going')
        self.ev('Stop', last_assistant_message='Hai, job #12 is set to **Blocked**.')
        self.assertEqual([(j['job'], j['result']) for j in self.jobs()], [(12, 'blocked')])

    def test_vietnamese_events_on_windows_code_page(self):
        # Windows Python reads a piped stdin with the ANSI code page (cp1252/cp1258), but Claude Code sends UTF-8
        windows = {'PYTHONIOENCODING': 'cp1252'}
        self.ev('UserPromptSubmit', env=windows, prompt='make job #12')
        self.tool(command='echo "Áo khoác Đông ấm"', env=windows)
        self.ev('Stop', env=windows, last_assistant_message='Hai ơi, job #12 đã đặt **Blocked**: thiếu ảnh sản phẩm.')
        self.assertEqual([(j['job'], j['result']) for j in self.jobs()], [(12, 'blocked')])
        self.assertIn('Áo khoác Đông ấm', self.log())
        self.assertIn('thiếu ảnh sản phẩm', self.log())

    def test_session_end_after_finished_run_adds_nothing(self):
        self.ev('UserPromptSubmit', prompt='make job #12')
        self.ev('Stop', last_assistant_message='Hai, job #12 is set to **Blocked**.')
        self.ev('SessionEnd', reason='prompt_input_exit')
        self.assertEqual(self.log().count('== job #12 ended'), 1)
        self.assertFalse((self.root / 'logs' / 'session-s1.json').exists())


if __name__ == '__main__':
    unittest.main()
