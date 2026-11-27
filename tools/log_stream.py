"""Turn `claude -p --output-format stream-json --verbose` into a readable, timestamped log, line by line as it happens:
what Claude says, each tool it uses (short), tool errors, refused permissions, and the final report with time and cost.

  claude -p --output-format stream-json --verbose "..." | python3 tools/log_stream.py >> logs/runner-<date>.log
"""
import json, sys, time


def say(msg):
    print(f'{time.strftime("%H:%M:%S")} {msg}', flush=True)


def short(name, inp):
    if name == 'Bash':
        return 'run: ' + inp.get('command', '').replace('\n', ' ')[:140]
    if name in ('Read', 'Edit', 'Write'):
        return f'{name.lower()}: {inp.get("file_path", "")}'
    if name.startswith('mcp__claude-in-chrome__'):
        act = inp.get('action') or inp.get('url') or ''
        return f'chrome {name.split("__")[-1]} {str(act)[:80]}'
    if name.startswith('mcp__'):
        return name.split('__', 2)[-1] + ' ' + (inp.get('range') or inp.get('title') or inp.get('query') or '')[:80]
    return name


def handle(line):
    """One line of stream-json in, readable lines out (through say/print)."""
    try:
        d = json.loads(line)
    except ValueError:
        say(line.rstrip()[:200]); return
    t = d.get('type')
    if t == 'assistant':
        for c in d['message'].get('content', []):
            if c.get('type') == 'text' and c['text'].strip():
                say('  ' + c['text'].strip().replace('\n', ' ')[:300])
            elif c.get('type') == 'tool_use':
                say('→ ' + short(c['name'], c.get('input', {})))
    elif t == 'user':
        for c in d['message'].get('content', []) if isinstance(d['message'].get('content'), list) else []:
            if c.get('type') == 'tool_result' and c.get('is_error'):
                txt = c['content'] if isinstance(c['content'], str) else ' '.join(x.get('text', '') for x in c['content'])
                say('  ✗ ' + txt.replace('\n', ' ')[:200])
    elif t == 'result':
        for p in d.get('permission_denials') or []:
            say(f'  REFUSED (not allowed): {p.get("tool_name")} {json.dumps(p.get("tool_input", {}), ensure_ascii=False)[:160]}')
        say(f'done in {d.get("duration_ms", 0) / 60000:.1f} min, ${d.get("total_cost_usd", 0):.2f} API-rate equivalent')
        print(d.get('result', ''), flush=True)


if __name__ == '__main__':
    for line in sys.stdin:
        handle(line)
