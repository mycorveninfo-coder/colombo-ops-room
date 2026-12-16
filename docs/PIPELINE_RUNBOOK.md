> **DESIGN V2 IS LOCKED (16 Dec 2026, owner approved, NO images).** The daily run uses design v2 by default (`DESIGN=v2`). Lock file: `config/v2_config.json`, SHA-256 `6ead8173f7cf9a3ca5750f984e4785d09e2bf9f49e29914770ee8fa87e3c227c`. It replaces the 15 Dec 2026 design (hash 5ac45b301a06), which is kept only for `DESIGN=v1`. Full rules: `docs/DESIGN_V2.md`. The text below describes the old 15 Dec design where it differs.
# PIPELINE RUNBOOK

## In plain English
One command (`./run_daily.sh`) does everything in a fixed order: download the day's data → check that it was a trading day → write the script → create the voices → create the music → mix → draw the video frames → encode the files → run automatic quality checks. If any step fails the run **stops and no video is published**. A "dry run" (`DRY_RUN=1`) does only the first half in ~7 seconds so you can test safely.

## 1. Order of execution (`run_daily.sh`, 8 steps; set -euo pipefail)
| Step | Script | Reads | Writes | Notes |
|---|---|---|---|---|
| 0 | `lock_check.py` | `config/locked_config.json`, `config/locked_config.sha256` | - | stops if the lock was edited without `--update` (bypass for experiments only: `LOCK_OVERRIDE=1`) |
| 1 | `fetch_data.py` then `fetch_turnover.py` | cse.lk | `data_live/*.json`, `sector_map.json`, `data_live/turnoverLeaders.json` | skipped with `SKIP_FETCH=1` |
| 2 | `check_data.py` | `data_live` | - | exit 3 no trading day / 4 market open / 5 invalid. `ALLOW_STALE=1` for tests |
| 3 | `build_script.py v1`, `build_script.py v2` | config, data, sector map | `app/src/video1_briefing.json`, `app/src/video2_sector_report.json` (props for Remotion), `audio_d/<name>.tl.json`, `.say.json`, `.unmapped.json`, `tts_d/<name>/rNN.mp3, fNN.wav` | calls edge-tts (needs internet). **DRY_RUN=1 exits here (0)** |
| 4 | `make_music_sfx.py`, `make_voice_track.py`, `mix_master.py` (per video) | timeline, config | `audio_d/<name>.music.wav, .sfx.wav, .voice.wav, .mix.wav` | deterministic |
| 5 | `npx remotion bundle src/final_index.tsx --out-dir=bundle_final` (in `app/`) | `app/src/*`, config (imported at build time), fonts | `bundle_final/` | |
| 6 | `npx remotion render bundle_final FINAL <silent.mp4> --props=src/<name>.json --codec=h264 --crf=16 --concurrency=8 --muted` | bundle + props | `daily_output/work/<name>.silent.mp4` | the slow step |
| 7 | `encode_final.py` | silent video + mix | `daily_output/YYYY-MM-DD_<name>.mp4` | work dir deleted afterwards |
| 8 | `qa_check.py` | final mp4, timeline | `daily_output/YYYY-MM-DD_<name>.qa.txt` (+ `.timeline.json` copy) | FAIL → file renamed `…FAILED_QA.mp4`, exit 1 |
Output names: **`YYYY-MM-DD_video1_briefing.mp4`** and **`YYYY-MM-DD_video2_sector_report.mp4`** (date = the market date from the data, SLT).
Environment switches: `SKIP_FETCH`, `DRY_RUN`, `ALLOW_STALE`, `OPS_MODE=red|green`, `LOCK_OVERRIDE`, `DATA_DIR`, `OUT_DIR`, `EDGE_TTS_BIN`.
Exit codes: **0** ok · **3** no trading day (normal) · **4** market still open · **5** invalid data · **1** failure/QA fail/lock mismatch.

## 2. Scripts reference
| File | Purpose |
|---|---|
| `config/locked_config.json` | single source of truth for style, voice, audio, timing, wording, thresholds, QA limits |
| `lock_check.py [--update]` | SHA-256 guard of the config (`config/locked_config.sha256`); `--update` only after a documented design change |
| `fetch_data.py [dir]` | all endpoints + sector map (stdlib only) |
| `fetch_turnover.py [dir]` | per-stock turnover leaders (top-30 candidates) |
| `check_data.py [dir]` | trading-day and data-quality gate |
| `build_script.py v1\|v2 [dir] [auto\|red\|green] [--print-say]` | wording + numbers + voices + timeline. `--print-say` prints the spoken/caption script only (no TTS) |
| `make_music_sfx.py <name>` | music bed + SFX |
| `make_voice_track.py <name>` | places voice clips on the timeline |
| `mix_master.py <name>` | sidechain mix + loudnorm |
| `app/src/Final.tsx`, `final_index.tsx` | the video (React/Remotion). Reads props JSON + config |
| `encode_final.py` | final H.264/AAC mux |
| `qa_check.py <mp4> <name>` | automatic QA gate (see `4) |
| `setup_fresh.sh` | install everything on Debian/Ubuntu |
| `publish/youtube_upload.py`, `youtube_get_refresh_token.py`, `instagram_reel.py` | publishing (off by default; see NEXT_PHASE_PUBLISHING.md section 0) |
| `.github/workflows/daily.yml` | GitHub Actions daily job (section 8) |
| `legacy/` | old prototypes (Sinhala-era timeline code, draft renderers) - not used |

## 3. Pinned dependencies (the versions the approved videos were made with)
| Tool | Version |
|---|---|
| OS | Debian 13 (trixie) x86-64, 8 cores, 15 GB RAM |
| Python | 3.13.5 |
| pip packages (`requirements.txt`) | edge-tts 7.4.2 · numpy 2.5.5 · scipy 1.18.1 · aiohttp 3.14.5 · aiosignal 1.4.0 · aiohappyeyeballs 2.7.1 · attrs 26.1.0 · certifi 2026.11.20 · frozenlist 1.8.0 · idna 3.22 · multidict 7.2.1 · propcache 0.5.4 · tabulate 0.10.0 · typing_extensions 4.16.0 · yarl 1.25.1 |
| Node.js | v24.22.3 (major 24 required) |
| npm (`app/package-lock.json`) | remotion, @remotion/cli, @remotion/renderer, @remotion/bundler **4.0.380** · react / react-dom **19.1.0** · typescript 5.6.3 · @types/react 19.1.0 |
| FFmpeg | 7.1.6 (Debian 13 package; any 6.x/7.x with sidechaincompress, loudnorm, aecho works) |
| Browser | Chrome Headless Shell downloaded by `npx remotion browser ensure` (version chosen by Remotion 4.0.380) |
| Fonts | files in `assets/fonts/` (Chakra Petch, JetBrains Mono, Michroma, Orbitron) |
Remotion licence: free for individuals and companies of up to 3 people (check https://www.remotion.dev/docs/license before commercial use by a larger company).

## 4. Automatic QA (`qa_check.py`) - a video that fails is never to be published
Checks: 1080×1920, H.264 video + AAC audio · duration 40–59.5 s · size ≤ 14 MB · integrated loudness -15 ±1.5 LUFS and true peak ≤ -1 dBTP · ≥ 8 spoken lines, each ≥ 0.2 s · no empty/NaN/None captions, no banned words · timeline total within 0.5 s of the file duration · colour rule: every rank card / KPI card direction equals the sign of its number · **colour probe:** it decodes a frame from the middle of each such shot and tests that the card pixels are red-ish for declines, green-ish for gains, gray for exactly flat.
Not checked automatically (look at one frame/skim occasionally): fonts missing, overlapping text with very long names, odd sector names.

## 5. From-scratch setup (fresh Debian/Ubuntu, x86-64, sudo)
```bash
git clone <repo-url> cse-ops-room && cd cse-ops-room
./setup_fresh.sh                   # apt packages, Node 24, fonts -> ~/.fonts, venv + pip pins, npm ci, Remotion browser
DRY_RUN=1 ./run_daily.sh           # fetch + build scripts only (needs internet to cse.lk + edge-tts); exit 0 on a trading day after close
./run_daily.sh                     # the real thing
```
(The setup script is tested here only in parts: this box already had the tools; first run on a truly fresh machine may need small apt-package-name fixes - see TROUBLESHOOTING.)
Re-verify the lock any time: `python3 lock_check.py` → "lock ok".

## 6. Measured runtime
**GitHub Actions, ubuntu-24.04 standard runner (4 vCPU / 16 GB), first real run 15 Dec 2026 (run 49606844148), RENDER_CONCURRENCY=4, cold caches:**
| Phase | Time |
|---|---|
| Set-up (checkout, Python 3.13, Node 24, apt ffmpeg, fonts, pip, npm ci + Remotion browser) | ≈ 1 min (npm ci 18 s, apt 23 s, pip 12 s) |
| 1 fetch cse.lk (all endpoints + 30 turnover calls) | 29 s |
| 3 scripts + edge-tts voices (both videos) | 8 s |
| 4 music/SFX/voice/mix | 8 s |
| 5 bundle | 3 s |
| **6 render both videos** | **7 min 35 s** |
| 7 encode both | 1 min 33 s |
| 8 QA | 10 s |
| **run_daily.sh total** | **10 min 6 s** |
| **Whole job (incl. artifact upload)** | **11 min 16 s** |
**Second run (same day, warm caches, run 49610021171): job 8 min 33 s, run_daily.sh 7 min 56 s (render 5 min 49 s), both QA PASS** (true peak -1.2 / -1.5 dBTP, limit -1.0). Render time varies between runners. Budget ≈ 10-12 minutes per day (public-repo standard runners are free and unlimited). Dry run on the box ≈ 7 s. The box (8 cores) renders with concurrency 8 and should be faster.
Memory: concurrency 4 ran fine on the 16 GB runner. `RENDER_CONCURRENCY` (env) overrides `render.concurrency` from the config without touching the lock (speed only, picture unchanged).

## 7. Failure handling
| Symptom | Meaning | Action |
|---|---|---|
| exit 3 | not a trading day | nothing to do; no video |
| exit 4 | ran too early | re-run after 15:15 SLT |
| exit 5 | data missing/odd | read the message; rerun later; if persistent see TROUBLESHOOTING |
| TTS FAILED | edge-tts endpoint problem | retry later; see fallback plan |
| lock mismatch | someone edited config | revert, or if intended: CHANGELOG + `lock_check.py --update` |
| QA FAIL | picture/audio out of bounds | do not publish; read `.qa.txt`; re-run once; then troubleshoot |
| Remotion/Chrome crash | memory/missing libs | lower concurrency; re-run `setup_fresh.sh` |
Everything is idempotent: re-running overwrites today's outputs.

## 8. Running automatically - GitHub Actions (LIVE since 15 Dec 2026)
Workflow: `.github/workflows/daily.yml` in https://github.com/mycorveninfo-coder/colombo-ops-room (public repo → standard runners are free).
- **Schedule:** `17 10 * * 1-5` (UTC) = **15:47 SLT, Monday-Friday**. Off the :00 minute because GitHub delays/drops jobs at the top of the hour. On a holiday the run ends green with the notice "No trading day" (exit 3 = success, no files).
- **Manual run:** Actions tab → daily-videos → "Run workflow" (inputs `allow_stale` = test on non-fresh data / market not closed, `force_mode` = auto|red|green). Or API: `POST /repos/mycorveninfo-coder/colombo-ops-room/actions/workflows/daily.yml/dispatches` with `{"ref":"main","inputs":{"allow_stale":"false","force_mode":"auto"}}`.
- **Steps:** checkout → setup-python 3.13 (pip cache) → setup-node 24 → apt ffmpeg + fontconfig → fonts to ~/.fonts → venv from `requirements.txt` → cache `app/node_modules` (incl. Remotion's Chrome) keyed on `package-lock.json` → `npm ci` + `remotion browser ensure` on cache miss → `./run_daily.sh` (TZ=Asia/Colombo, RENDER_CONCURRENCY=4) with a summary in the run page → artifact `daily-videos-<run_id>` (2 mp4 + .qa.txt + .timeline.json + run_daily.log), **kept 7 days** → keep-alive. (The old publish steps inside this workflow were removed on 16 Dec 2026; publishing is timed, see "Timed publishing" below.)
- **Exit codes:** 3 → success + notice; 4/5/1 → red run (GitHub emails the repo owner); log uploaded as `run-log-<run_id>`.
- **Keep-alive:** if the last commit is ≥ 45 days old the job commits `.github/keepalive.txt` (author colombo-ops-room-bot <dailyinfocse@gmail.com>) so GitHub does not disable the schedule after 60 days of inactivity.
- **Publishing:** done later by the separate workflow `publish-slots.yml` (see "Timed publishing" below), not by this job.
- **Network check (15 Dec 2026):** cse.lk answered all calls from the GitHub runner (fetch 29 s, no 403/429) and edge-tts produced all voices (8 s). No blocking observed. If that changes: run on the box with cron (below) - same scripts.
- **Box fallback (cron):** `47 15 * * 1-5 cd /workspace/cse-ops-room && TZ=Asia/Colombo ./run_daily.sh >> daily.log 2>&1`.
- Never put secrets in the repo; use Settings → Secrets and variables → Actions.
- Runner differences vs the box: ffmpeg 6.1.1 (Ubuntu) instead of 7.1.6, Python 3.13 from setup-python. Output verified equivalent (see CHANGELOG 15 Dec night: identical script/timeline, whole-video SSIM 0.986, loudness -15.0 LUFS both).

## Foreign-flow date check (added 16 Dec 2026)
CSE publishes the foreign-flow table (`dailyMarketSummery`) later than the index data: on 16 Dec 2026 it was still showing 15 Dec at 15:47 SLT and had the 16 Dec row by 16:39 SLT.
Step 1b (`check_dates.py --wait`) checks that the foreign row's `tradeDate` equals the trading date. If not, it refetches every 3 minutes for up to 75 minutes. If the row never arrives, the run stops with exit code 5 (`FOREIGN_DATA_NOT_READY`) and makes no video, so a previous day's foreign figures are never shown.
The same step checks that marketSummery, snpData, allSectors, topGainers and tradeSummary are dated on the trading date (`DATE_MISMATCH`, exit 5). The QA gate repeats the date check on a snapshot saved as `daily_output/<date>_data/`.
Settings: `FOREIGN_RETRY_S` (default 180), `FOREIGN_WAIT_MAX_S` (default 4500). The cron stays at 15:47 SLT.

## Timed publishing (LIVE since 16 Dec 2026, owner approved automatic public posting)
Workflow `.github/workflows/publish-slots.yml` (**publish-slots**) + script `publish/publish_slot.py`. Free, public repo.

| Slot | Cron (UTC) | SLT | Posts |
|---|---|---|---|
| slot 1 | `37 13 * * 1-5` | 19:07 Mon-Fri | Video 1 Daily Briefing, to YouTube Shorts (public), Instagram Reel, Facebook Page Reel |
| slot 2 | `37 15 * * 1-5` | 21:07 Mon-Fri | Video 2 Sector Report, to the same three platforms |
| catch-up | `11 17 * * 1-5` | 22:41 Mon-Fri | anything from today still missing (keeps at least 90 min between Video 1 and Video 2) |

Why these times: Sri Lankan guides put the weekday evening peak at 18:00-20:00 / 18:00-21:00 (W3 Media Agency, "Best times to post on social media in Sri Lanka 2025"; Tectera, "Best time to post on Instagram in Sri Lanka": weekdays 18:00-21:00 for Reels). South-Asian YouTube Shorts guidance gives 19:00-21:00 (IST = SLT), and Facebook evenings 19:00-21:00. 19:07 is inside the peak and normally after the render; 21:07 is at the end of the peak, 2 h later.

What a slot does:
1. Stops if repo variable `PUBLISH_ENABLED` is not `true`, or the date is before 17 Dec 2026 (`PUBLISH_FIRST_DATE`).
2. Finds today's (SLT) daily-videos runs on `main`. If the render is still running or has not started (GitHub cron delay), it checks again every 2 min until a cut-off: slot 1 20:45, slot 2 22:30, catch-up 23:15 SLT. Still unfinished at the cut-off: the job fails (red X, email).
3. No trading day / holiday (render made no artifact) or failed render: skips quietly (green).
4. Downloads artifact `daily-videos-<run_id>` and checks the slot's video: file date = today, `QA PASS`, timeline `asOf` = today, 60 fps (design v2). Otherwise it is not posted.
5. For each platform it creates the marker tag `published/<date>/<video>/<platform>` BEFORE uploading, then uploads, then marks it done. A marker that exists is never posted again (safe re-runs). If an upload fails the job turns red and the marker stays, so it is not retried blindly: check the platform, and delete the marker tag only if the video is really not there.
6. If slot 1 missed Video 1 (very late render), slot 2 posts Video 1 first and waits so Video 2 follows at least 90 min later.

Manual run: Actions, publish-slots, Run workflow. It is a **dry run by default** (finds, downloads and checks the files, prints titles/captions, posts nothing, writes no markers). Inputs: `slot` (slot1/slot2/catchup), `dry_run` (default true), `date` (dry run only, to look at an earlier day).
Switches (repo variables): `PUBLISH_ENABLED` = `true`, `YT_PRIVACY` = `public`, `FB_STATE` (default PUBLISHED), `IG_UPLOAD_MODE` (default release). To pause all posting set `PUBLISH_ENABLED` to `false`.
Dry-run tests 16 Dec 2026 (16 Dec v2 render artifact of run 49773001271): slot1 49790831154, slot2 49791080058, catchup 49791097098, slot1 without date 49791119086. All success, nothing posted.
