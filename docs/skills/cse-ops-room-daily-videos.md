---
name: cse-ops-room-daily-videos
description: Use when asked to make, run, test, schedule or publish the daily Colombo Stock Exchange (CSE) "Operations Room" videos (Video 1 Daily Briefing and Video 2 Sector Report), or to explain how the daily pipeline works. Project folder /workspace/cse-ops-room.
---
# CSE Operations Room - daily videos (how to run them)

## What this is
Two vertical English videos (< 60 s each) generated every trading day from public cse.lk data, in a LOCKED style (approved by the owner on 15 Dec 2026). Same layout, voices, wording and music every day; only the data changes. The owner (Nethmi, "Batman") is not technical: explain in plain language, act as her butler/assistant.

## Golden rules
1. **Do not change the design.** Config lives in `/workspace/cse-ops-room/config/locked_config.json` (hash-guarded). Changes need owner approval + CHANGELOG entry + `python3 lock_check.py --update`.
2. **No video on a non-trading day** (script exit 3). Never fake or reuse old data.
3. **Never publish** a file whose `daily_output/*.qa.txt` is not "QA PASS", and never post to any platform without the owner's explicit OK for that action (first-time, or whenever the user has not set up automatic posting).
4. No financial advice, no return promises, no banned words (see skill `cse-ops-room-style-and-script-rules`).
5. Zero paid tools. Never commit secrets (tokens, client secrets, passwords).
6. Don't render extra videos for experiments unless asked (renders are heavy; use DRY_RUN).

## Run a day
```bash
cd /workspace/cse-ops-room
DRY_RUN=1 ./run_daily.sh       # fetch + check + script + voices only (~1 min with fetch; ~7 s with SKIP_FETCH=1)
./run_daily.sh                 # full: both videos -> daily_output/YYYY-MM-DD_video1_briefing.mp4 and ..._video2_sector_report.mp4
```
Run after the close: CSE closes 14:30 SLT, data final ≈ 14:57; run from 15:15, suggested 15:30-15:47 SLT (Asia/Colombo, UTC+5:30).
Exit codes: 0 ok · 3 no trading day (normal, stop quietly) · 4 market still open · 5 invalid data · 1 failure/QA fail.
Switches: SKIP_FETCH=1, DRY_RUN=1, ALLOW_STALE=1 (tests only), OPS_MODE=red|green (force mode), LOCK_OVERRIDE=1 (experiments only).

## What the pipeline does (details: docs/PIPELINE_RUNBOOK.md)
lock check → fetch_data.py + fetch_turnover.py → check_data.py → build_script.py v1/v2 (script, edge-tts voices, timeline) → make_music_sfx.py / make_voice_track.py / mix_master.py → remotion bundle + render (composition FINAL) → encode_final.py → qa_check.py.

## Mode (colour) rule
Green iff ASPI change > 0 AND net foreign flow ≥ 0; otherwise red (mixed days are red). Colour of any number: > 0.00 green, < 0.00 red, exactly 0.00 gray.

## After the run, report to the owner
Date, mode, per video: duration, QA result, headline numbers (net foreign, ASPI %, SL20 %, top-5 share, breadth; Video 2: top/bottom sector). Mention unmapped stocks count only if > 5.

## Where to read more
- Overview + folder map: `docs/README.md`
- Shot-by-shot specs: `docs/SPEC_VIDEO1_DAILY_BRIEFING.md`, `docs/SPEC_VIDEO2_SECTOR_REPORT.md`
- Data/endpoints/formulas: `docs/DATA_SOURCES.md`
- Voices & audio: `docs/VOICE_AND_AUDIO.md`
- Setup, versions, runtime, QA: `docs/PIPELINE_RUNBOOK.md`
- Problems: `docs/TROUBLESHOOTING.md` (skill `cse-ops-room-troubleshooting`)
- Publishing (YouTube/Instagram/TikTok, GitHub Actions): `docs/NEXT_PHASE_PUBLISHING.md` - not built yet; needs accounts only the owner can create.

## Automation and publishing status
The daily run is LIVE on GitHub Actions (repo mycorveninfo-coder/colombo-ops-room, workflow daily.yml, 15:47 SLT Mon-Fri; artifacts 7 days). Publishing scripts exist in publish/ but are OFF (repo variable PUBLISH_ENABLED unset, no secrets). When asked to publish, first read `NEXT_PHASE_PUBLISHING.md`, confirm which accounts/tokens exist, do a private/test upload first, and ask the owner before any public post.
