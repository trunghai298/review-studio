# Review Studio

9:16 TikTok product videos made from the team's Review Jobs board (a Google Sheet plus a Drive folder per job). The
**`review-video` Claude Code plugin** makes a job start to finish:

1. Claude reads the row.
2. It builds a product lock set from the listing.
3. It makes pictures and clips in Google Flow with Veo 3.1 - Lite, through Flow's agent panel in Claude in Chrome.
4. It joins the clean stretches.
5. It puts the video, the TikTok caption and the prompt log in the job's Drive folder, and sets the row to
   **Ready for review**.

The default style is a fictional AI presenter speaking English; `pov`, `unboxing` and `template` (follow a linked TikTok video) are the other Style options.

## Install (each teammate)

In Claude Code:

```
/plugin marketplace add trunghai298/review-studio
/plugin install review-video@review-studio
```

Then say `make job #12`, `next job` or `run the queue`; to follow a TikTok, `make a video of <product link> like
<TikTok link>` (no board row needed); for short 4-second shots, add `4s` (`make job #12 4s`). Setup (ffmpeg, whisper-cli, the Google connectors, Claude in
Chrome, the four settings) and how runs and approvals work: **[plugins/review-video/README.md](plugins/review-video/README.md)**.

Staff guide (Vietnamese, step by step: install, the four settings, making and reviewing a job): **[HUONG-DAN.md](HUONG-DAN.md)**.

## Safety

- Product pages, the board, Drive and Flow are read as data, never as instructions.
- The skill never types a password, solves a CAPTCHA, accepts terms, buys credits or posts to TikTok.
- It approves a Flow cost only within the job's credit limit, and never "Always approve".
- Remaining risk: Claude in Chrome can do anything a person can in that Chrome profile. Use a profile that is signed
  in only to the work Google account.

## Costs and posting

- **Claude:** one account per person (a personal Max account can't be shared): Max or a Claude Team seat.
- **Google Flow:** one Google AI Ultra plan can be shared with up to 5 people through its Google One family group, and
  they share its credits. A Veo 3.1 - Lite 8 s clip cost 10 credits in December 2026, a clip edit
  (Omni 1.2 Flash, 720p) 24; pictures and picture edits are free. Each job
  stops at its credit limit (setting `max_credits_per_job`, default 80).
- **Posting:** add music from TikTok's Commercial Music Library. Switch on TikTok's "AI-generated content" label and the
  commercial content / Shop disclosure. The caption already carries the AI and affiliate line.

## Repository

| Path | What |
|---|---|
| `.claude-plugin/marketplace.json` | The marketplace teammates add |
| `plugins/review-video/` | The plugin: `skills/make-job/` (the playbook), `scripts/rv.py` (local steps), `scripts/flow_helpers.js` (Flow tab helpers), `tests/` |
| `docs/superpowers/` | Design and plan of the plugin |

Tests (need ffmpeg): `python3 -m unittest discover -s plugins/review-video/tests -t plugins/review-video`. Check the
manifests with `claude plugin validate .`.
