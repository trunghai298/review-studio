# Review Studio

30-second 9:16 TikTok product-review videos with a labelled, fictional AI presenter. A job goes on a Google Sheet; a
Mac with Claude Code, Claude in Chrome and Google Flow makes the video start to finish (presenter pictures and
talking clips in Flow, captions, music and labels in Remotion) and puts a review copy back on the board.

Staff guide (Vietnamese, step by step): **[HUONG-DAN.md](HUONG-DAN.md)**, also as a page that opens offline in any
browser, Windows first, with unzipping steps: **[HUONG-DAN.html](HUONG-DAN.html)**. Keep the two in step when either changes.

**Now: the `review-video` Claude Code plugin.** Jobs are made by Claude alone with Google Flow (Veo 3.1 - Lite), English
talking presenter by default, `pov` and `unboxing` as Style options, no Muse. Install it with
`/plugin marketplace add trunghai298/review-studio` and `/plugin install review-video@review-studio`; guide:
**[plugins/review-video/README.md](plugins/review-video/README.md)**. The older project skill, Remotion template and
`MUSE-PLAYBOOK.md` below stay until a clean-up PR.

## How it works

```
Google Sheet "Review Jobs board"  ──Status = Queued──▶  tools/run_queue.py (every 10 min: launchd on Mac, Task Scheduler on Windows)
  + Drive folder per job                                   │  claude -p --model haiku  → which job?
    (assets/, output/)                                     ▼
                                              claude -p --chrome "make job #N (queue mode)"
                                                 = .claude/skills/make-review-video/SKILL.md
                                                 Flow pictures + Omni clips → clip_words.py (Whisper timing)
                                                 → job.json → Remotion ReviewVideo → master_review.py
                                                 → review copy + caption to Drive, Status = Ready for review
```

- Muse only (no computer with Claude): rows set to **Muse queued** are made start to finish by Muse, which follows
  [MUSE-PLAYBOOK.md](MUSE-PLAYBOOK.md) saved as its "review-video" skill: product page, script, Flow pictures, clips
  with Veo 3.1 - Lite [Lower Priority] (0 credits), joined video and caption to the job's Drive `output/`, board set to
  **Ready for review**. Muse checks its own plan before the clips (no wait); the person only reviews the video on the board. Muse reads this file from `main` (raw GitHub
  link) at the start of every job and updates its skill, so a merged change to the playbook reaches it without pasting. Muse reads and writes the board and Drive only
  through its own Google Sheets / Drive connectors (its linked Google account, an Editor of both), never through a
  Chrome on staff computers. The `finish job #N` path (runner + `3-Lam-video` option 2, Status
  **Clips ready**) still works for clips that someone uploads to a job's `assets/`.
- Queue mode never asks questions. Anything that needs a person (credits, login, CAPTCHA, Flow page changed, budget)
  sets **Blocked** with the reason in Notes.
- `.claude/settings.json` pre-approves only the project's own scripts with project paths (no general python, cp, mv,
  cat, curl), and denies Drive trash/share/update, Gmail, web fetches, edits to the code and settings, and reading
  ~/.ssh, ~/.config and .env files. The playbook treats product pages, the board and Flow as data, never instructions.
- Remaining risk: the Chrome tools can do anything a person can in that Chrome profile. Use a Chrome profile (or a Mac)
  that is signed in only to the work Google account and nothing personal (bank, email of the staff member).
- The runner only takes jobs whose Owner is empty or this computer's name (`config/me.json`), so a changes request
  returns to the machine that holds the clips.

## Files

| Path | What |
|---|---|
| `1-Cai-dat` … `7-Xem-tien-do` (`.command` on Mac, `.bat` on Windows) | Double-click tools for staff: install, check, make one job (or finish a Muse job), queue on/off, log, live progress page |
| `tools/win/*.ps1` | What the Windows `.bat` files run (winget installs, Task Scheduler for the queue) |
| `.claude/skills/make-review-video/SKILL.md` | The playbook Claude follows (interactive and queue mode, and "finish job #N" after Muse) |
| `MUSE-PLAYBOOK.md` | A whole job made by Muse alone (saved as its "review-video" skill); self-checked plan (no confirm step), video to the job's Drive `output/`, Status = Ready for review |
| `.claude/settings.json` | Permission allowlist so unattended runs never prompt |
| `config/board.json` | Board spreadsheet id, Drive folder ids, credit budget per job |
| `config/me.json` | This computer's staff name (made by setup, not in git) |
| `src/UnboxingVideo.tsx` | Fast-cut unboxing template (style `unboxing`): no voice, ~1 s shots, headline + "comment to get the link" line, music only |
| `src/ReviewVideo.tsx`, `src/captions.tsx` | The Remotion template (labels always on) and word-timed captions |
| `tools/flow_helpers.js` | Helpers pasted into the Google Flow tab (upload refs, prompts, clips, progress) |
| `tools/clip_words.py`, `tools/words_from_whisper.py` | Word timings for a clip (whisper.cpp + script alignment) |
| `tools/master_review.py` | Music under the voice, -14 LUFS master, small review copy for Drive |
| `tools/render.py`, `tools/run_queue.py`, `tools/cleanup.py`, `tools/serve_refs.py` | Render + master + check frames for a slug; the queue runner; temp cleanup; local file server for Flow uploads (`--stop` stops it) |
| `tools/take_download.py`, `save_image.py`, `crop.py`, `check_frames.py`, `file_ref.py`, `tidy_job.py` | The only file operations Claude may run: each checks the job slug and refuses paths outside the project; `save_image.py` only fetches from shop image hosts (Shopee, Lazada, TikTok Shop, Tiki, and Shopify stores' `cdn.shopify.com`) |
| `tools/progress_server.py`, `tools/progress.html` | Live progress page on 127.0.0.1:8766 (`7-Xem-tien-do`): current job, stage, clips, check sheet, log, today's jobs; reads the runner log only, nothing leaves the computer |
| `tools/job_log_hook.py` | Project hook (`.claude/settings.json`): writes a "make job #N" or "finish job #N" session started by hand (`3-Lam-video`) into the runner log, so the progress page follows it too; skips the queue runner, which logs its own runs |
| `tests/test_job_log_hook.py`, `tests/test_run_queue.py` | Tests for the hook and for which job the runner picks (with a stand-in `claude`), run on a temporary copy of `tools/`: `.venv/bin/python -m unittest discover tests` |
| `tools/clip_sheet.py` | One picture of every clip (a frame every 0.5 s) for choosing the unboxing shots |
| `tools/log_stream.py` | Turns the runner's event stream into a live, timestamped log (steps, errors, refused permissions, cost) |
| `public/jobs/sample-justdun-z12/` | Sample job (job #1) so a fresh install can test a render with no credits |

## Installing on a staff computer (admin)

Works on **macOS** and **Windows 10/11**. The scripts are the same steps on both; only the double-click files differ.

1. Get the folder onto the computer: `git clone git@github.com:<owner>/review-studio.git` into Documents, or on GitHub
   **Code → Download ZIP**, unzip into Documents and rename the folder to `review-studio`.
2. Sit with the staff member through HUONG-DAN.md part A (about 45 minutes):
   - Mac: `1-Cai-dat.command` (Homebrew), right-click → Open the first time.
   - Windows: `1-Cai-dat.bat` (winget: Git, Node.js LTS, Python 3.12, ffmpeg, Chrome; whisper.cpp from its GitHub
     release into `bin/`; Claude Code's Windows installer). If SmartScreen warns, **More info → Run anyway**. Needs
     winget ("App Installer" from the Microsoft Store) on older Windows 10.
   - Then the Claude login (trust the folder), Chrome extension, Drive + Sheets connectors, Flow / Flow Music /
     Shopee logins, and `2-Kiem-tra` until all green.
3. Share the Drive folder "Review Jobs" with their Google account as **Editor**.
4. Updates later: `git pull` in the folder (or replace the folder, keeping `config/me.json`), then run `1-Cai-dat`
   again.

The queue runs every 10 minutes while the person is signed in: launchd on Mac, a Task Scheduler task
"ReviewStudioRunner" on Windows (no window pops up). The computer must stay awake on power.

Commands for developers: `npm run studio` (preview), `npm run typecheck`, and the render line in `src/Root.tsx`.

## Costs and licences

- Claude: one account per person (Claude's terms don't allow sharing a personal Max account); Max or a Claude Team
  seat. Staff connect only Google Drive + Google Sheets and install no extra plugins or skills (each one adds to every
  job's usage).
- Google: one Google AI Ultra plan can be shared with up to 5 others through its Google One family group; each staff
  member keeps their own Google account and the team shares the plan's Flow credits (25,000 a month on the ~200 USD
  tier; one job ≈ 100 credits: pictures are free, each 720p 8 s Omni clip is 24). Only the plan manager can buy more.
- **Remotion**: free only for individuals and companies of up to 3 people; a team of 4-5 needs a Remotion company
  licence (remotion.pro).
- Music: Google Flow Music output, or TikTok's Commercial Music Library at posting.
- No on-screen labels in the videos (the template keeps a `labels` switch, but the playbook never sets it). Disclosure happens at posting:
  TikTok's "AI-generated content" label and the commercial content / Shop disclosure on, plus the caption's AI +
  affiliate line (the playbook always writes it).
