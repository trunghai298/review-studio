# review-video (Claude Code plugin)

Claude makes a Review Jobs board job's 9:16 TikTok video start to finish: it reads the row on the Google Sheet, builds
a product lock set from the listing, makes pictures and clips in **Google Flow** with **Veo 3.1 - Lite**, joins the
clean stretches, and puts the video, the TikTok caption and the prompt log in the job's Drive folder, then sets the
row to **Ready for review**.

| Style (board column) | What it makes |
|---|---|
| empty or `review` | A fictional AI presenter says 4 English lines (22-30 s), ending "Tap the cart below to check it out!" |
| `pov` | Silent hands-only product showcase, dark premium look (20-30 s) |
| `unboxing` | Silent fast cuts, hands only (14-20 s) |
| `template` | Follows a TikTok video linked in Idea / angle (or pasted in chat): same shots, setting, styling and length, with the job's product |

No captions or text are added to the video. Add music and switch on TikTok's AI-generated and commercial content
labels when posting (the board's Notes remind you).

## Install (once per computer)
1. **Tools.** macOS: `brew install ffmpeg whisper-cpp` (Python 3.10+ is needed too). Windows: `winget install
   Gyan.FFmpeg`, Python 3.12 from python.org, and `whisper-bin-x64.zip` from
   https://github.com/ggml-org/whisper.cpp/releases unzipped into a folder on your PATH.
2. **Claude Code**: connect the **Google Sheets** and **Google Drive** connectors with the Google account that can edit
   the board and the Review Jobs folder, and install the **Claude in Chrome** extension. In that Chrome, sign in to
   Flow (https://labs.google/fx/tools/flow).
3. **The plugin**, in Claude Code:
   ```
   /plugin marketplace add trunghai298/review-studio
   /plugin install review-video@review-studio
   ```
   (Claude Code 2.1.275 or later can do it in one step: `/plugin install review-video --marketplace
   trunghai298/review-studio`.) It asks for:
   - **Review Jobs sheet id**: the part of the board's link after `/spreadsheets/d/` and before `/edit`;
   - **Review Jobs Drive folder id**: the part of the folder's link after `/folders/`;
   - **Your name on the board**: written in the Owner column;
   - **Flow credit limit per job**: default 80 (a Veo 3.1 - Lite 8 s clip cost 10 credits in December 2026, a clip
     edit with Omni 1.2 Flash at 720p 24). A job stops before it would go over.
   Change them later with `/plugin configure review-video@review-studio`.
4. Restart Claude Code. The first job starts with `rv.py doctor`, which checks ffmpeg, whisper-cli and the speech
   model and prints the install line for anything missing; it fetches the speech model (~140 MB, once) when you ask
   Claude to run `rv.py doctor --fetch-model`.

## Run
- `make job #12` makes that row, then goes on to the next **Queued** row by itself; `next job` or `run the queue`
  starts with the oldest Queued row. Keep Chrome open and don't click in it while Claude works.
- Follow a TikTok: `make job #12 like <TikTok link>` (the row needs a Product link), or with no row at all
  `make a video of <product link> like <TikTok link>`: Claude adds the row to the board and makes only that job.
- Short shots: add `4s` (`make job #12 4s`, or `4s` in Idea / angle). Each clip is still made at 8 s, but only its
  first clean ~4 s is kept: 5 shots, an 18-30 s video. Not for `unboxing` or `template`.
- Clips are made one at a time. Each is checked as soon as it's downloaded and fixed before the next. A fault inside
  what the scene needs (its action, its line, a template's moment) is fixed with Flow's clip edit (Omni 1.2 Flash, 24
  credits), else a new clip; it is never cut around. Only drift after the scene is finished is cut off. What fixed it
  goes into the next clips' prompts.
- Rows it takes: Status **Queued** (or the old **Muse queued**) or **Changes requested**, Owner empty, `Muse` or your
  name. Anything that needs a person ends **Blocked** with the reason in Notes.
- Files on this computer: `~/ReviewVideo/jobs/<slug>/` (clips, plan, cut, the full-quality video in `out/`).

## Approvals
The skill pre-approves its own script (`rv.py`), Claude in Chrome, the connector tools it uses and writing in
`~/ReviewVideo`. If Claude Code still asks for one of them, choose "Yes, and don't ask again", or run in auto mode.
It never needs you to approve anything else; if it asks, say no and check what it was doing.

## Updates
Third-party marketplaces don't update by themselves: in `/plugin` → **Marketplaces** → `review-studio`, turn on
auto-update, or run `claude plugin update review-video@review-studio`. Each change raises the plugin's version.

## For developers
- `scripts/rv.py` (standard-library Python + ffmpeg/whisper-cli) does every local step; `scripts/flow_helpers.js` is
  pasted into the Flow tab; the playbook is `skills/make-job/` (SKILL.md, flow.md, checks.md).
- Tests (need ffmpeg; ~3 min): `python3 -m unittest discover -s plugins/review-video/tests -t plugins/review-video`
  from the repo root.
- Check the manifests: `claude plugin validate .` and `claude plugin validate plugins/review-video`.
