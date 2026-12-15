---
name: cse-ops-room-troubleshooting
description: Use when the CSE Operations Room daily video run fails or behaves oddly - exit codes 3/4/5/1, TTS (edge-tts) failures, cse.lk data problems, unmapped stocks, NONE TODAY boxes, QA failures, render crashes, missing fonts, lock mismatch, upload/quota problems.
---
# CSE Operations Room - troubleshooting (quick guide)
Full version: `docs/TROUBLESHOOTING.md` · runbook: `docs/PIPELINE_RUNBOOK.md` · data: `docs/DATA_SOURCES.md`. Project: `/workspace/cse-ops-room`.

## First: read the exit code of ./run_daily.sh
| Code | Meaning | Do |
|---|---|---|
| 0 | success | check `daily_output/*.qa.txt` says QA PASS |
| 3 | latest data is not from today → weekend/public holiday/closure | Nothing. "No trading day = no video". Tell the owner briefly |
| 4 | market not closed yet | re-run after 15:15 SLT |
| 5 | invalid/missing data (message says which) | re-run in 10 min; then inspect `data_live/*.json` |
| 1 | lock mismatch, TTS failure, render error or QA fail | see below |

## Common problems
- **"TTS FAILED for line N"** - edge-tts (unofficial Microsoft endpoint) hiccup. Re-run; update edge-tts (`./venv/bin/pip install -U edge-tts`, then log in CHANGELOG); try from another network. A Piper offline fallback is only planned (not built); using it changes the voice = design change.
- **Lock mismatch** (`lock_check.py`) - someone edited `config/locked_config.json`. Revert (`git diff config/`) or, if the owner approved the change, `python3 lock_check.py --update` + CHANGELOG.
- **QA FAIL** - open `daily_output/<date>_<name>.qa.txt`. Duration ≥ 59.5 s: unusually long names/lines (design change needed to shorten pauses; do not drop shots). Loudness off: check numpy/scipy/ffmpeg versions match `requirements.txt`. Colour probe fail: inspect a still of the shot. Never publish a FAILED_QA file.
- **cse.lk errors (403/429/timeouts)** - reduce threads, retry later, run from another network; endpoints are unofficial. `topLooser` is known broken (not used).
- **sector map misses N** (exit 5) - run `python3 fetch_data.py data_live` again; new listings are added automatically; unmatched sector names need an alias in config `data_rules.sector_alias` (design change, log it).
- **NONE TODAY in company boxes** - normal when a sector has no gainers/decliners or very few listed companies (Software & Services). Not a bug.
- **Unmapped stocks** (`audio_d/<name>.unmapped.json`, 8 on 15 Dec: CALI.U, CALU.U, CWL.N, HNBF.N/X, MSL.N, TESS.N/X) - omitted from boxes by design.
- **Render crash / out of memory** - lower `render.concurrency` in config (speed only), re-run. **Layout looks off** - fonts missing: `fc-list | grep -i -E "michroma|orbitron|chakra|jetbrains"`; re-run `setup_fresh.sh`.
- **Music/voice sound different from the approved videos** - dependency versions drifted; reinstall from `requirements.txt` / `app/package-lock.json`.
- **Fresh machine** - `./setup_fresh.sh` then `DRY_RUN=1 ./run_daily.sh`.
- **Uploads (future)** - YouTube: refresh token expires in 7 days if the OAuth app is in "Testing"; set explicit `privacyStatus`; quota for videos.insert 100/day. Instagram: long-lived token lasts 60 days → refresh; media needs a public URL (or resumable upload). TikTok: unaudited apps post private only. Details in `docs/NEXT_PHASE_PUBLISHING.md`.

## Known accepted quirks (do not "fix" without approval)
Hook ≈ 11 s long; Commander captions keep full stops; siren starts ≈0.1 s in red mode; globe marker stays red in green mode; green mode verified by stills only; 12,993 vs 13,217 trade counters differ (never shown).

## When reporting a problem to the owner
Plain language, 3 lines: what happened, whether a video was made/safe to post, what you will do next. Never say a video is fine without the QA PASS line.
