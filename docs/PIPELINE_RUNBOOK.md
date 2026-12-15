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

## 6. Expected runtime (8-core / 15 GB box)
Dry run ≈ 7 s. Music/voice/mix ≈ 1 min per video. Bundle ≈ 30 s. **Render ≈ several minutes per video** (1,650 frames, concurrency 8; both approved videos were rendered in one session without hitting limits; exact end-to-end time was not stopwatch-measured - measure on first scheduled run and record it here). Encode ≈ 1 min per video. Expect **15–40 minutes total**; a free GitHub-hosted runner (4 vCPU / 16 GB for public repos) is likely 1.5–2× slower - still far below the 6-hour job limit, but **test it once manually**.
Memory: Remotion with concurrency 8 uses ≈ 6–10 GB; lower `render.concurrency` in the config (this changes speed only, not the picture) if a runner runs out of memory.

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

## 8. Running automatically (design only - not set up yet)
- **Cron on a box/server:** `30 15 * * 1-5 cd /path/cse-ops-room && TZ=Asia/Colombo ./run_daily.sh >> daily.log 2>&1` (15:30 SLT, Mon-Fri). Needs the machine on at that time.
- **GitHub Actions (free for public repos, see NEXT_PHASE_PUBLISHING.md):** cron is in **UTC** → 15:30 SLT = **10:00 UTC**. Avoid the busy top of the hour (delays): use e.g. `'17 10 * * 1-5'` (15:47 SLT). Steps: checkout → setup-node 24 → `./setup_fresh.sh` (cache npm, pip, Remotion browser) → `./run_daily.sh` → upload the mp4s as artifacts/release → publish (next phase). Scheduled workflows in a public repo are **auto-disabled after 60 days without repository activity** → add a tiny "heartbeat" commit/keep-alive step. Template to adapt: `docs/templates/daily.yml.example`.
- Never put secrets into the repo or into the config; use the platform's secret store.
