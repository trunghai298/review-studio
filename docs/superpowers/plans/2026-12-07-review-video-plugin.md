# Review-video plugin Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Claude Code plugin `review-video` in this repo whose skill `make-job` lets Claude alone make a board job
in Google Flow (Veo 3.1 - Lite, 0 credits) and deliver it to Drive, installable by teammates from the repo's
marketplace.

**Architecture:** A marketplace file at the repo root points to `plugins/review-video/`. The plugin holds one skill
(the playbook, split into SKILL.md + flow.md + checks.md), `scripts/flow_helpers.js` pasted into the Flow tab, and a
standard-library Python CLI `scripts/rv.py` (backed by small modules in `scripts/rvlib/`) that does every local file
and media step through ffmpeg and whisper-cli. Board and Drive go through Claude's Google Sheets / Drive connectors;
Flow and the listing through Claude in Chrome.

**Tech Stack:** Python ≥ 3.10 standard library, ffmpeg/ffprobe, whisper.cpp `whisper-cli` + `ggml-base.en.bin`,
JavaScript (browser), Claude Code plugin manifests, `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-07-review-video-plugin-design.md`

## Global Constraints
- Python standard library only (no Pillow, numpy, requests); Python ≥ 3.10; runs on macOS and Windows.
- Every file `rv.py` writes is inside `<work_dir>/jobs/<slug>/`; `work_dir` = env `RV_WORK_DIR` or `~/ReviewVideo`.
- Slug: `[a-z0-9][a-z0-9-]{1,40}`.
- Persistent plugin data (config fallback, Whisper model): env `CLAUDE_PLUGIN_DATA`, else `~/.review-video`.
- No board ids, folder ids or emails anywhere in `plugins/` or `.claude-plugin/` (the repo is public).
- Flow: only **Veo 3.1 - Lite [Lower Priority]**, and only when Flow says the Generate uses **0 credits**; never
  click "Nâng cấp" / Upgrade or buy credits.
- English only in the video and the caption; Notes to the board may be Vietnamese.
- Speech check passes at ≥ 0.85 of the line's words heard in order.
- Drive copy of the video ≤ 7,000,000 bytes.
- Lengths: review 22–30 s, pov 20–30 s, unboxing 14–20 s.
- Caption disclosure lines, verbatim: review → "This video uses an AI-generated presenter. Contains affiliate
  links."; pov / unboxing → "This video was made with AI. Contains affiliate links."; CTA "Tap the cart below to
  check it out!".
- Plugin version starts at `0.1.0`; every later change bumps it.
- Commits: `type(scope): description`, no co-author line, no mention of AI tools.

## Review Focus
1. Downloads folder holds a half-finished `.crdownload` or fewer finished clips than asked → `take` refuses and moves
   nothing (test in Task 2).
2. `cut.json` names a missing clip, has `from >= to`, or `to` past the clip's length → `join` stops with a message
   naming the entry and writes no output (test in Task 4).
3. A Veo clip with no audio stream in a review job → `join` still works, filling that stretch with silence (test in
   Task 4).
4. A product photo URL that redirects off a shop image host → `photo` refuses and writes nothing (test in Task 2).
5. A 30 s video at 720p → the Drive copy still comes in under 7,000,000 bytes (test in Task 4).

---

## File map
```
.claude-plugin/marketplace.json
plugins/review-video/
  .claude-plugin/plugin.json
  README.md
  skills/make-job/SKILL.md  flow.md  checks.md
  scripts/rv.py                 CLI: argparse subcommands → rvlib
  scripts/flow_helpers.js
  scripts/rvlib/__init__.py
  scripts/rvlib/paths.py        slug, work/job/data dirs, inside()
  scripts/rvlib/config.py       config.json load/save
  scripts/rvlib/doctor.py       tool + model checks, install hints, model fetch
  scripts/rvlib/media.py        photo, crop, take, sheet, frames, probe
  scripts/rvlib/speech.py       whisper-cli, score, bounds, check_all
  scripts/rvlib/join.py         cut.json → review + Drive copies, file_ref
  tests/helpers.py              make_clip(): ffmpeg lavfi sample clips; temp work dir
  tests/test_paths_config.py  test_media.py  test_speech.py  test_join.py
README.md                       (repo) short "Plugin" section pointing to plugins/review-video/README.md
```
Run tests from the repo root: `python3 -m unittest discover -s plugins/review-video/tests -t plugins/review-video`
(tests add `scripts/` to `sys.path`; they need ffmpeg on PATH and set `RV_WORK_DIR` / `CLAUDE_PLUGIN_DATA` to temp
folders).

---

### Task 1: Plugin scaffold, paths, config, doctor

**Files:**
- Create: `.claude-plugin/marketplace.json`, `plugins/review-video/.claude-plugin/plugin.json`,
  `plugins/review-video/scripts/rv.py`, `scripts/rvlib/{__init__,paths,config,doctor}.py`,
  `plugins/review-video/tests/{helpers.py,test_paths_config.py}`

**Interfaces:**
- Produces (`rvlib.paths`): `slug(s: str) -> str` (raises `SystemExit` with "bad slug"), `work_dir() -> Path`,
  `job_dir(slug: str, create: bool = False) -> Path` (creates `assets/lock/` and `out/` when `create`),
  `data_dir() -> Path`, `inside(p: Path, base: Path) -> Path` (resolved; `SystemExit` "refused" if outside).
- Produces (`rvlib.config`): `KEYS = ('spreadsheet_id', 'drive_folder_id', 'owner_name')`, `load() -> dict`,
  `save(updates: dict) -> dict` (unknown key → `SystemExit`).
- Produces (`rvlib.doctor`): `check() -> list[tuple[str, bool, str]]` (name, ok, hint for this OS),
  `MODEL = 'ggml-base.en.bin'`, `model_path() -> Path`, `fetch_model() -> Path` (from
  `https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin`, written to `.part` then renamed).
- Produces (`rv.py`): `rv.py doctor [--fetch-model]` (exit 1 if anything missing), `rv.py config show`,
  `rv.py config set key=value …`, `rv.py job <slug>` (prints the job path).
- Produces (`tests/helpers.py`): `make_clip(path: Path, seconds: float, audio: bool = True, size='720x1280') -> Path`,
  `TempWork` context manager setting `RV_WORK_DIR` and `CLAUDE_PLUGIN_DATA` to temp dirs.

- [ ] **Step 1: Write the failing tests** in `test_paths_config.py`:
  `test_slug_accepts_ascii` (`slug('owala-24oz') == 'owala-24oz'`), `test_slug_rejects_non_ascii_and_upper`
  (`'bình-nước'`, `'Owala'`, `'a'`, `'../x'` each raise `SystemExit`), `test_job_dir_creates_layout`
  (`assets/lock` and `out` exist under `RV_WORK_DIR/jobs/<slug>`), `test_inside_refuses_escape`
  (`inside(job/'..'/'..'/'x', job)` raises), `test_config_round_trip` (`save({'owner_name': 'Hai'})` then
  `load()['owner_name'] == 'Hai'`, file is `CLAUDE_PLUGIN_DATA/config.json`), `test_config_rejects_unknown_key`,
  `test_doctor_reports_missing_tool` (with `PATH` set to an empty temp dir, the `ffmpeg` row has `ok == False` and a
  non-empty hint).
- [ ] **Step 2: Run** `python3 -m unittest discover -s plugins/review-video/tests -t plugins/review-video` → FAIL
  (import errors).
- [ ] **Step 3: Implement** `rvlib/paths.py`, `rvlib/config.py`, `rvlib/doctor.py`, `rv.py` (argparse subparsers;
  each command a small function calling rvlib) and `tests/helpers.py`. Install hints: macOS
  `brew install ffmpeg whisper-cpp`, Windows `winget install Gyan.FFmpeg` and the whisper.cpp release zip
  (link to its GitHub releases), plus `rv.py doctor --fetch-model` for the model.
- [ ] **Step 4: Write manifests.** `marketplace.json`:
  `{"name": "review-studio", "owner": {"name": "Hai"}, "plugins": [{"name": "review-video", "source":
  "./plugins/review-video", "description": "Make a board job's TikTok review video with Google Flow"}]}`.
  `plugin.json`: `name` review-video, `version` 0.1.0, `description`, and `userConfig` with `spreadsheet_id`,
  `drive_folder_id`, `owner_name` (each a non-sensitive string with a one-line description telling the person
  where to copy it from). Check the exact `userConfig` field shape against
  https://code.claude.com/docs/en/plugins-reference before writing it.
- [ ] **Step 5: Run** the tests → PASS; then `claude plugin validate .` if this Claude Code has the command
  (expected: no errors). If it doesn't, note that in the commit body.
- [ ] **Step 6: Commit** `feat(plugin): review-video plugin scaffold with paths, config and doctor`.

### Task 2: Media commands (photo, crop, take, sheet, frames)

**Files:**
- Create: `scripts/rvlib/media.py`, `tests/test_media.py`; Modify: `scripts/rv.py` (add subcommands)

**Interfaces:**
- Consumes: `rvlib.paths.*`, `tests.helpers.make_clip`.
- Produces: `HOSTS` (`susercontent.com`, `shopee.vn`, `slatic.net`, `lazcdn.com`, `tiktokcdn.com`, `ibyteimg.com`,
  `tiki.vn`, `cdn.shopify.com`), `save_photo(slug, url, name, page_host: str | None = None) -> Path` (allowed =
  HOSTS + `page_host`, https only, checked again after redirects, `Content-Type` image/*, ≤ 15,000,000 bytes, name
  ends .jpg/.jpeg/.png/.webp, saved to `assets/`), `crop(slug, src, x, y, w, h, out) -> Path` (ffmpeg `crop=`;
  both files in `assets/` or `assets/lock/`), `take_newest(slug, names: list[str], downloads: Path) -> list[Path]`,
  `take_match(slug, text, name, downloads: Path) -> Path`, `probe(path) -> dict` (`duration: float`,
  `has_audio: bool`, `width`, `height`), `contact_sheet(slug) -> Path` (`out/clips.jpg`: one row per `clipN.mp4`,
  a whole frame every 0.5 s, ffmpeg `tile` + `drawtext` "clipN t s" if drawtext is available, else unlabeled with
  the order printed), `frames(slug, clip: str, times: list[float]) -> list[Path]` (`out/<clip>-<t>.jpg`, whole
  frame, full size).
- `rv.py` adds: `photo <slug> <url> <name> [--page-host H]`, `crop <slug> <src> x y w h <out>`,
  `take <slug> --newest N1 N2…` / `take <slug> "<text>" <name>`, `sheet <slug>`, `frames <slug> <clipN.mp4> t…`.
  `--downloads` defaults to `~/Downloads` (tests pass a temp dir).

- [ ] **Step 1: Write the failing tests:** `test_take_newest_orders_by_mtime` (three mp4s with increasing mtimes →
  `clip1.mp4..clip3.mp4` in that order), `test_take_refuses_partial_or_too_few` (one finished mp4 + one
  `x.mp4.crdownload`, ask for two → `SystemExit`, nothing moved), `test_take_rejects_other_types` (`a.exe`),
  `test_photo_refuses_non_shop_host` (`https://evil.example/x.jpg` → `SystemExit`, no file),
  `test_photo_refuses_redirect_off_host` (patch `urllib.request.urlopen` to return a response whose `geturl()` is
  off-host → `SystemExit`, no file), `test_crop_size` (crop a 720×1280 frame grab to 100×200 → probe says 100×200),
  `test_sheet_rows` (two clips of 2 s → `out/clips.jpg` exists, height = 2 rows), `test_frames_full_size`
  (frame at 1.0 s is 720×1280), `test_probe_audio_flag` (`audio=False` clip → `has_audio is False`).
- [ ] **Step 2: Run** the tests → FAIL.
- [ ] **Step 3: Implement** `media.py` and the `rv.py` subcommands.
- [ ] **Step 4: Run** the whole suite → PASS.
- [ ] **Step 5: Commit** `feat(plugin): photo, crop, download pick-up and clip sheets`.

### Task 3: Speech check

**Files:**
- Create: `scripts/rvlib/speech.py`, `tests/test_speech.py`; Modify: `scripts/rv.py`

**Interfaces:**
- Consumes: `rvlib.paths`, `rvlib.doctor.model_path`, `rvlib.media.probe`.
- Produces: `normalize(text) -> list[str]` (lowercase, strip punctuation, split digits from letters: "24oz" →
  ["24", "oz"]), `score(expected: str, heard: str) -> float` (matched words in order / expected words, via
  `difflib.SequenceMatcher` on the word lists), `transcribe(clip: Path) -> list[dict]` (`whisper-cli -m <model> -l en
  -oj` on a 16 kHz mono wav made by ffmpeg in a temp dir; returns `[{'start': s, 'end': s, 'text': str}]`),
  `bounds(segments) -> tuple[float, float]` (first start, last end), `check_all(slug) -> list[dict]` (reads
  `plan.json` `scenes[].n` / `scenes[].line`; per clip `{'clip': n, 'score', 'ok': score >= 0.85, 'start', 'end',
  'heard'}`; a missing clip → `ok False`, `heard 'missing'`).
- `rv.py speech <slug> all` prints one line per clip (`clip2 OK 0.94 speech 0.62–5.31 s` or `clip3 FAIL 0.61
  heard: "…"`) and exits 1 if any fail.

- [ ] **Step 1: Write the failing tests:** `test_score_exact` (1.0), `test_score_digits_split`
  ("Holds 24oz of water" vs "holds 24 oz of water" → 1.0), `test_score_missing_words` (expected 10 words, heard 7 of
  them in order → 0.7), `test_bounds`, `test_check_all_reports_missing_clip`, `test_check_all_uses_transcribe`
  (patch `speech.transcribe` to return fixed segments; clip1 passes, clip2 fails; `rv.py speech` exit code 1).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Manual check** (needs whisper-cli + model): `rv.py doctor --fetch-model`, then `transcribe` on any
  short English speech mp4 you have → text and times print. Note the whisper-cli flags used in `speech.py`'s
  docstring.
- [ ] **Step 6: Commit** `feat(plugin): check each clip's spoken line with whisper`.

### Task 4: Join and Drive file reference

**Files:**
- Create: `scripts/rvlib/join.py`, `tests/test_join.py`; Modify: `scripts/rv.py`

**Interfaces:**
- Consumes: `rvlib.paths`, `rvlib.media.probe`.
- Produces: `load_cut(slug) -> list[dict]` (validates `cut.json` = `[{"clip": int ≥ 1, "from": float ≥ 0, "to":
  float}]`: file `clipN.mp4` exists, `from < to <= duration + 0.05`; any failure → `SystemExit` naming the entry
  index), `join(slug) -> tuple[Path, Path]` (style from `plan.json` `style`, default `review`): trims each entry
  (re-encode, 30 fps, 720×1280 scale/pad, H.264 CRF 18, AAC), concatenates in order; review keeps audio (a clip
  without audio gets `anullsrc` silence for its stretch) and runs `loudnorm=I=-14:TP=-1.5:LRA=11`; pov/unboxing
  output has **no audio stream** (`-an`). Writes `out/<slug>-review.mp4` and `out/<slug>-drive.mp4` (bitrate from
  duration so the file is ≤ 7,000,000 bytes; one retry at 80 % bitrate if over). Prints both paths, the total
  length and whether it is inside the Style's range (review 22–30, pov 20–30, unboxing 14–20 s; outside → a
  warning line, not an error). `file_ref(slug, name) -> str` → `sha256:<hex>:<absolute path>` for a file in the job
  folder (`out/` or the job root, e.g. `plan.json`), printed with its size in MB.
- `rv.py join <slug>`, `rv.py ref <slug> <file>`.

- [ ] **Step 1: Write the failing tests:** `test_join_length` (clips 8 s each, cut 1.0–4.0, 0.5–3.5, 2.0–6.0 →
  total 10.0 ± 0.15 s), `test_join_pov_is_silent` (style pov → probe `has_audio is False`),
  `test_join_review_clip_without_audio` (one of two clips made with `audio=False`, style review → succeeds,
  `has_audio is True`, length right), `test_join_rejects_bad_cut` (missing clip, `from >= to`, `to` past the end:
  each `SystemExit` with "entry 2" in the message and no `out/*-review.mp4`), `test_drive_copy_under_cap`
  (four 8 s noisy clips `testsrc2` + noise, cut 30 s in all → `drive.mp4` ≤ 7,000,000 bytes),
  `test_file_ref_format` (matches `^sha256:[0-9a-f]{64}:/.*-drive\.mp4$` on macOS; on Windows a drive-letter path),
  `test_file_ref_refuses_outside` (`../x`).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** the whole suite → PASS.
- [ ] **Step 5: Commit** `feat(plugin): join clean stretches into the review and Drive copies`.

### Task 5: Flow helpers for Veo 3.1 - Lite (built against the live page)

**Files:**
- Create: `plugins/review-video/scripts/flow_helpers.js` (start from `tools/flow_helpers.js`; keep `__sleep`,
  `__box`, `__chips`, `__btn`, `__byText`, `__setText`, `__clear`, `__addRef`, `__ready`, `__progress`)

**Interfaces:**
- Produces (on `window`, each returns a short string or array, never throws):
  `__openUpload()` → exposes Flow's file input and returns `'input ready'` (the skill then calls Claude in Chrome's
  `file_upload` on that input with absolute paths from `assets/lock/`; replaces the old local file server),
  `__settings()` → the current settings text (type, ratio, model, mode, length, count, quality),
  `__cost()` → the number of credits Flow says the Generate will use, or `'unknown'`,
  `__frames(startTitle, endTitle | null)` → puts the start (and end) frame pictures into Frames mode slots, `'ok'` or
  what failed, `__clipPrompt(text)` → sets the prompt and focuses the box (`'READY - press End, Return'`),
  `__downloadClips(markers: string[])` → downloads the newest take of each row whose text contains the marker, in
  order, `clipN: downloading | NOT FOUND`.
- Consumed by: Task 6's `flow.md`.

- [ ] **Step 1: Open** a new tab in this Mac's Chrome (Claude in Chrome), go to Flow, create a project named
  `RV helper test`. Load the helpers with the javascript tool. Record in the file's header comment the exact
  labels seen for: Video/Images switch, 9:16, the model list entry "Veo 3.1 - Lite [Lower Priority]", Frames mode,
  the start and end frame slots, 8 s, x1, 720p, the cost line, the download button. If the account's UI language
  isn't Vietnamese, match both languages.
- [ ] **Step 2: Pictures.** Upload one product photo via `__openUpload` + `file_upload`; make one Nano Banana
  picture at 9:16 x2 with `__ready([...], prompt)` + real End, Return. Expected: two takes appear; `__cost()`
  returns 0 before generating.
- [ ] **Step 3: One clip.** Video, Veo 3.1 - Lite [Lower Priority], Frames with a start and an end frame, 9:16, 8 s,
  x1, 720p; `__cost()` must return 0, otherwise stop and tell Hai. Generate a short English test line; poll
  `__progress()` every 60 s. Expected: one finished clip.
- [ ] **Step 4: Download** with `__downloadClips(['<marker>'])`, then `rv.py take rv-test --newest clip1.mp4`, then
  `rv.py speech rv-test all` with a one-scene `plan.json`. Expected: the clip lands in the job folder and the speech
  line prints.
- [ ] **Step 5: Reload test.** Reload the Flow tab, load the helpers again, and run `__settings()` and `__cost()`:
  same answers as before. Close the test tab; delete the local `rv-test` job folder (scratch made by this task).
- [ ] **Step 6: Commit** `feat(plugin): Flow helpers for Veo 3.1 Lite with start and end frames`.

### Task 6: The skill (SKILL.md, flow.md, checks.md)

**Files:**
- Create: `plugins/review-video/skills/make-job/SKILL.md`, `flow.md`, `checks.md`

**Interfaces:**
- Consumes: every `rv.py` command (Tasks 1–4), the helper names (Task 5), `${user_config.spreadsheet_id}`,
  `${user_config.drive_folder_id}`, `${user_config.owner_name}`, `${CLAUDE_PLUGIN_ROOT}`.

- [ ] **Step 1: SKILL.md frontmatter:** `name: make-job`; `description` (under 1,536 characters, the use case
  first): makes a board job's 9:16 TikTok review video with Google Flow (Veo 3.1 - Lite), English talking presenter
  by default, pov / unboxing Styles; triggers "make job #N", "làm job số N", "run the queue", "next job".
  `allowed-tools`: `Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/rv.py *)`,
  `Bash(python ${CLAUDE_PLUGIN_ROOT}/scripts/rv.py *)`, the Google Sheets and Google Drive connector tools the
  steps use, and `mcp__claude-in-chrome__*`.
- [ ] **Step 2: SKILL.md body:** the spec's "Steps in the skill" 1–10, "Changes requested", "Rules and stops" and
  settings (board = `${user_config.spreadsheet_id}`, Jobs tab "Jobs", Drive = `${user_config.drive_folder_id}`, Owner
  = `${user_config.owner_name}`; if any is empty or still shows the literal `${user_config…`, use `rv.py config
  show`, and if that's empty too ask once and `rv.py config set`). Status names, column list and the "Muse queued" /
  Owner "Muse" rule from the spec. Every command written as `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rv.py" …` with
  "on Windows use `python`". Links to flow.md for every Flow step and checks.md for every check. Under ~200 lines.
- [ ] **Step 3: flow.md:** project naming `Job #N – <product>`; settings for pictures and clips; how to upload
  lock photos (`__openUpload` + `file_upload`); the three prompt templates from `MUSE-PLAYBOOK.md` step 5 (review,
  pov, unboxing) carried over word for word except the Muse wording; the B-roll prompt for a short review video
  (product standing still in the same room, slow push-in, room tone only, no speech); the prompt-log format for
  `prompts.txt` (prompt as typed, mode, start/end frame titles, result; later versions under "vN"); queue all four
  clips in one `browser_batch`; `__progress()` every 60 s, no screenshots while waiting; `__downloadClips` → `rv.py
  take --newest`.
- [ ] **Step 4: checks.md:** the picture checks (Muse playbook step 3), the clip checks (step 5: whole frame,
  product, nothing added, interaction, natural hands, hands off mechanisms for pov, no text), the clean-cut rules
  (step 6) with how to use `rv.py sheet` and `rv.py frames`, and the speech rule (`rv.py speech` must pass; never cut
  inside a line; use its start/end for `cut.json`).
- [ ] **Step 5: Local install test.** In a scratch folder outside the repo: `claude plugin marketplace add
  /Users/trunghai/personal/review-studio`, `claude plugin install review-video@review-studio` (answer the three
  settings with test values), start `claude` there and check: `/review-video:make-job` is listed; the skill text
  shows the settings filled in (ask Claude to print the board id it was given); `python3 …/rv.py doctor` runs
  without an approval prompt. Write down which connector tools still prompted. Then uninstall the test install and
  remove the scratch folder.
- [ ] **Step 6: Commit** `feat(plugin): make-job skill for Claude and Flow`.

### Task 7: README, repo pointer, first real job

**Files:**
- Create: `plugins/review-video/README.md`; Modify: `README.md` (repo; add a short "Plugin" section at the top of
  "How it works")

- [ ] **Step 1: Plugin README:** what it makes (three Styles); install (the two `/plugin` commands, the three
  settings and where to copy each from: the sheet link's id, the Review Jobs folder link's id, your name); tools to
  install per OS and `rv.py doctor --fetch-model`; Chrome needs the Claude in Chrome extension and Flow signed in;
  turning on auto-update for `review-studio` in `/plugin` → Marketplaces, or `claude plugin update
  review-video@review-studio`; the approval prompts found in Task 6 step 5 and "don't ask again" / auto mode;
  running: `make job #12`.
- [ ] **Step 2: Repo README:** three lines saying the plugin is the way jobs are made now, pointing to the plugin
  README; the old project skill and Muse playbook are kept until the clean-up PR.
- [ ] **Step 3: Run** the full test suite → PASS.
- [ ] **Step 4: Commit** `docs(plugin): install and run guide`.
- [ ] **Step 5: First real job (Hai):** Hai sets one test row to Queued with Style empty (review); run `make job
  #<n>` with the installed plugin. Expected: row ends Ready for review with Final video, caption and prompts links;
  the video is 22–30 s, English, no text on screen, 0 credits used. Record any fixes as follow-up tasks.
