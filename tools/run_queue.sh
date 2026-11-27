#!/bin/zsh
# The unattended runner: if the board has a Queued job for this computer, make it from start to finish (no questions),
# then exit. Started every 10 minutes by macOS once "4-Bat-chay-tu-dong.command" has been run. Log: logs/runner-<date>.log
cd "${0:A:h}/.."
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$HOME/.claude/local:$PATH"
LOCK=/tmp/review-studio-runner.lock
if [ -f $LOCK ] && kill -0 "$(cat $LOCK)" 2>/dev/null; then exit 0; fi   # a job is already running
echo $$ > $LOCK; trap 'rm -f $LOCK' EXIT
mkdir -p logs; LOG="logs/runner-$(date +%F).log"
ME=$(python3 -c "import json;print(json.load(open('config/me.json'))['name'])" 2>/dev/null)
SHEET=$(python3 -c "import json;print(json.load(open('config/board.json'))['spreadsheet_id'])")
# 1) a cheap look at the board (small model): which job, if any?
NEXT=$(claude -p --model haiku "Using the Google Sheets tools, read the Jobs tab of spreadsheet $SHEET. Reply with ONLY the Job # (a number) of the oldest row whose Status is exactly Queued and whose Owner is empty or '$ME'. If there is none, reply NONE." < /dev/null 2>>"$LOG" | tail -1 | tr -dc '0-9')
[ -z "$NEXT" ] && exit 0
echo "== $(date '+%F %T') job #$NEXT starts ($ME)" >> "$LOG"
# 2) make it, unattended
claude -p --chrome --output-format stream-json --verbose --disallowedTools "Bash(curl:*)" "WebFetch" -- "make job #$NEXT (queue mode: unattended; follow the make-review-video skill; never ask, decide by its rules, use Blocked for hard stops)" < /dev/null 2>> "$LOG" | python3 tools/log_stream.py >> "$LOG"
echo "== $(date '+%F %T') job #$NEXT ended" >> "$LOG"
