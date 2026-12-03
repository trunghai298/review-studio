"""Write an interactive job run (3-Lam-video, or "make job #N" / "finish job #N" typed to Claude) into today's runner
log, in the same lines run_queue.py writes, so the progress page (tools/progress_server.py) shows it live.

Claude Code runs this from the project's hooks (.claude/settings.json) with the event as JSON on stdin. Only sessions
whose prompt starts with "make job #N" or "finish job #N" are logged; other sessions are left alone. The unattended
runner logs its own runs and sets REVIEW_STUDIO_RUNNER for its Claude, so those are skipped here.

Each turn of the session is one run on the page: it starts when a prompt is sent and ends when Claude stops (finished,
Blocked, or waiting for an answer). Answering Claude starts the next run of the same job.
"""
import json, os, re, sys, time

sys.path.insert(0, os.path.dirname(__file__))
from _paths import ROOT
import log_stream

JOB = re.compile(r'^\s*(?:make|finish) job #?(\d+)', re.I)


def state_path(session):
    return ROOT / 'logs' / f'session-{re.sub(r"[^A-Za-z0-9-]", "", session)}.json'


def final_text(d):
    """What Claude said after its last tool call: from the event when it carries it, else from the transcript."""
    if d.get('last_assistant_message'):
        return d['last_assistant_message']
    texts = []
    try:
        with open(d.get('transcript_path', ''), encoding='utf-8') as f:
            for line in f:
                e = json.loads(line)
                if e.get('type') == 'user':
                    texts = []  # a prompt or a tool result: only the reply after the last one counts
                elif e.get('type') == 'assistant':
                    for c in e.get('message', {}).get('content', []):
                        if isinstance(c, dict) and c.get('type') == 'text' and c['text'].strip():
                            texts.append(c['text'].strip())
    except (OSError, ValueError):
        pass
    return '\n\n'.join(texts)


def open_log():
    """Send say/print to today's runner log, never to stdout: a UserPromptSubmit hook's stdout would reach Claude."""
    if sys.stdout is sys.__stdout__:
        (ROOT / 'logs').mkdir(exist_ok=True)
        sys.stdout = open(ROOT / 'logs' / f'runner-{time.strftime("%Y-%m-%d")}.log', 'a', encoding='utf-8')


def end_open_run(state):
    """Close a run that never got its Stop (Esc, window closed, Ctrl+C), so the page stops showing it as running."""
    open_log()
    log_stream.say('  stopped before Claude finished (interrupted or window closed)')
    log_stream.say(f'== job #{state["job"]} ended')


def main():
    if os.environ.get('REVIEW_STUDIO_RUNNER'):
        return
    # Claude Code sends UTF-8; on Windows sys.stdin would decode a pipe with the ANSI code page and fail on Vietnamese
    d = json.loads(sys.stdin.buffer.read().decode('utf-8'))
    event, state_file = d.get('hook_event_name'), state_path(d.get('session_id', ''))
    state = json.loads(state_file.read_text(encoding='utf-8')) if state_file.exists() else None

    if event == 'SessionEnd':
        if state and state['running']:
            end_open_run(state)  # window closed or Ctrl+C mid-run: no Stop came
        state_file.unlink(missing_ok=True)
        return
    if event == 'UserPromptSubmit':
        m = JOB.match(d.get('prompt', ''))
        if m:
            if state and state['running']:
                end_open_run(state)  # Esc, then a new job typed in the same window
            state = {'job': m.group(1), 'running': False}
        if not state:
            return  # not a job session
    elif not (state and state['running']):
        return

    open_log()
    if event == 'UserPromptSubmit':
        if state['running']:
            return  # a prompt sent while Claude is still working continues the same run
        try:
            me = json.load(open(ROOT / 'config/me.json', encoding='utf-8'))['name']
        except (OSError, ValueError, KeyError):
            me = ''
        model = d.get('model') or ''
        model = model.get('id', '') if isinstance(model, dict) else model
        log_stream.say(f'== job #{state["job"]} starts ({me}{", model " + model if model else ""})')
        state['running'] = True
    elif event == 'PostToolUse':
        log_stream.say('→ ' + log_stream.short(d.get('tool_name', ''), d.get('tool_input') or {}))
    elif event == 'PostToolUseFailure':
        log_stream.say('→ ' + log_stream.short(d.get('tool_name', ''), d.get('tool_input') or {}))
        log_stream.say('  ✗ ' + str(d.get('error', '')).replace('\n', ' ')[:200])
    elif event == 'Stop':
        text = final_text(d)
        if text:
            log_stream.say('  ' + text.replace('\n', ' ')[:300])
            print(text, flush=True)
        log_stream.say(f'== job #{state["job"]} ended')
        state['running'] = False
    sys.stdout.flush()
    if event in ('UserPromptSubmit', 'Stop'):  # only these change it; tool events that run side by side just read it
        state_file.write_text(json.dumps(state), encoding='utf-8')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # never get in the way of the job itself
        print(f'job_log_hook: {e}', file=sys.stderr)
