> **DESIGN V2 IS LOCKED (16 Dec 2026, owner approved, NO images).** The daily run uses design v2 by default (`DESIGN=v2`). Lock file: `config/v2_config.json`, SHA-256 `6ead8173f7cf9a3ca5750f984e4785d09e2bf9f49e29914770ee8fa87e3c227c`. It replaces the 15 Dec 2026 design (hash 5ac45b301a06), which is kept only for `DESIGN=v1`. Full rules: `docs/DESIGN_V2.md`. The text below describes the old 15 Dec design where it differs.
# CSE Operations Room - Daily Sri Lanka Stock Market Videos

> Status: **DESIGN LOCKED on 15 Dec 2026** (approved by the owner). Last updated 16 Dec 2026.

## In plain English (for the owner)

Every trading day this project can make **two short vertical videos (under 60 seconds each)** about the Colombo Stock Exchange (CSE), in English, in a dark "command room" style:

1. **Video 1 - Daily Briefing**: foreign investors' money flow, the two main indices (ASPI and S&P SL20), where the money went (top 5 stocks by turnover), and market breadth (how many stocks went up, down, or stayed the same).
2. **Video 2 - Sector Report**: all 20 market sectors on one heat grid, then the top 3 sectors that recorded gains and the top 3 that declined, each with its best and worst companies.

A **Commander** (deep voice) only gives short orders. An **Operator** (AI-style female voice) answers "Copy, Commander" and reports the numbers. The pictures, colours, voices, music and wording are **locked**: tomorrow's videos look and sound the same; **only the numbers (and the matching words such as "up/down", "outflow/inflow") change**.

If the day's market is mostly good (index up and foreign money coming in) the whole look switches to **green**. Otherwise it is **red**. The rule is automatic and is written down in this folder.

Nothing here costs money: all tools are free and open (Remotion for individuals, FFmpeg, edge-tts, Python, Node.js, public cse.lk data).

**Automatic daily run: LIVE (free) on GitHub Actions** - every weekday at 15:47 Sri Lanka time the two videos are made and checked; download them from the repo's Actions page (kept 7 days): https://github.com/mycorveninfo-coder/colombo-ops-room/actions . **Posting is ON and automatic since 16 Dec 2026** (owner approved): Video 1 Daily Briefing goes out at **19:07 SLT** and Video 2 Sector Report at **21:07 SLT**, Monday-Friday, to YouTube Shorts (public), Instagram Reels @dailyinfocse and Facebook Reels on the Page "CSE daily"; a catch-up run at 22:41 SLT posts anything a slot missed. First posting day: Thu 17 Dec 2026. **YouTube is connected** (channel "CSE daily", private test uploads done); Instagram and Facebook are connected too (safe tests: Facebook draft, Instagram prepared but not published) - see `MORNING_CHECKLIST.md` and `NEXT_PHASE_PUBLISHING.md` section 0b.

## Quick start (technical)

```bash
cd /workspace/cse-ops-room
./run_daily.sh                                   # full day: fetch -> script -> voices -> music -> mix -> render -> encode -> QA
DRY_RUN=1 SKIP_FETCH=1 ./run_daily.sh            # safe test: scripts/timelines/voices only, no render (about 7 s)
SKIP_FETCH=1 ./run_daily.sh                      # reuse data already in data_live/
```

Output: `daily_output/YYYY-MM-DD_video1_briefing.mp4` and `daily_output/YYYY-MM-DD_video2_sector_report.mp4` (plus .qa.txt and .timeline.json for each).
Exit codes: 0 ok, **3 = no trading day (no video - normal on weekends/holidays)**, 4 = market still open, 5 = invalid data, 1 = failure/QA fail.

Fresh machine: `./setup_fresh.sh` (see PIPELINE_RUNBOOK.md).

GitHub Actions: `.github/workflows/daily.yml` (schedule 15:47 SLT Mon-Fri, manual "Run workflow" with allow_stale / force_mode). Timed publishing: `.github/workflows/publish-slots.yml` + `publish/publish_slot.py`. Platform scripts: `publish/youtube_upload.py`, `publish/youtube_get_refresh_token.py`, `publish/instagram_reel.py`, `publish/facebook_reel.py`.

## Document index

| Document | What it answers |
|---|---|
| `README.md` | This page: overview, folder map, how to run, index |
| `SPEC_VIDEO1_DAILY_BRIEFING.md` | Locked shot-by-shot spec of Video 1: timings, every on-screen element, script template and rules |
| `SPEC_VIDEO2_SECTOR_REPORT.md` | Same for Video 2 (sector picking, company boxes, "NONE TODAY", wrap) |
| `STYLE_BIBLE.md` | The look: palette (red/green), fonts, HUD, globe/map, motion, colour rule, copyright rule, wording list |
| `VOICE_AND_AUDIO.md` | Voices, processing chain, dialogue rules, pauses, music, SFX, mix, loudness, exact ffmpeg |
| `DATA_SOURCES.md` | Every cse.lk endpoint, fields, formulas, caching, holidays, run time |
| `PIPELINE_RUNBOOK.md` | Every script, order, pinned versions, setup from scratch, runtime, QA, failure handling, GitHub Actions notes |
| `TROUBLESHOOTING.md` | Known gaps and fixes |
| `NEXT_PHASE_PUBLISHING.md` | Free hosting, YouTube / Instagram / Facebook / TikTok requirements with official links; what YOU must create |
| `MORNING_CHECKLIST.md` | Short list of the owner's remaining steps (watch the private YouTube tests, say "go public") and current status |
| `CHANGELOG.md` | Decisions with dates |
| `REFERENCE_STYLE_ANALYSIS.md` | Measured analysis of the reference reel the style was *inspired by* (nothing copied) |
| `skills/*.md` | Three skill drafts (daily videos / style & script rules / troubleshooting) |
| `../config/locked_config.json` | **Machine-readable lock**: all style constants, voices, timings, wording templates, thresholds. Code reads it. |

## Folder map (/workspace/cse-ops-room)

| Path | Purpose |
|---|---|
| `run_daily.sh` | The one command that makes both videos (see above) |
| `setup_fresh.sh` | Installs everything on a fresh Debian/Ubuntu machine |
| `config/locked_config.json`, `config/locked_config.sha256` | The lock and its fingerprint (`lock_check.py` compares them) |
| `fetch_data.py`, `fetch_turnover.py` | Download the day's data from cse.lk into `data_live/`; build `sector_map.json` |
| `check_data.py` | Decides "is there a video today?" (holiday/weekend/market-open/invalid data) |
| `build_script.py` | Data -> locked script -> voices (edge-tts) -> timeline JSON (`app/src/video*.json`) |
| `make_music_sfx.py`, `make_voice_track.py`, `mix_master.py` | Original music + SFX, voice track, ducked mix at -15 LUFS |
| `app/` | Remotion (React) video project: `src/Final.tsx` = the whole look; `src/final_index.tsx` = entry; `src/land.json`, `src/lka.json` = map geometry |
| `encode_final.py`, `qa_check.py`, `lock_check.py` | Final H.264/AAC encode, automatic quality gate, lock verifier |
| `assets/fonts/` | The 4 font families used (SIL OFL) |
| `requirements.txt`, `app/package.json`, `app/package-lock.json` | Pinned Python / Node dependencies |
| `sector_map.json` | Cache: stock symbol -> CSE sector (built from cse.lk) |
| `data_live/` | Today's raw cse.lk data (git-ignored) |
| `audio_d/`, `tts_d/` | Generated audio and voice clips (git-ignored, rebuilt daily) |
| `daily_output/` | Final videos (git-ignored) |
| `.github/workflows/daily.yml` | Free daily automation on GitHub Actions (live) |
| `publish/` | YouTube + Instagram + Facebook publishing scripts, plus `publish_slot.py` (timed slots, marker tags) |
| `docs/` | This documentation (+ `docs/templates/daily.yml.example` = GitHub Actions template, inactive) |
| `approved_videos/` | Durable copy of the two approved 15 Dec 2026 videos (git-ignored) |
| `legacy/` | Earlier prototypes (Sinhala-era pipeline, v1 sample, drafts). Kept for history; **not used** |
| `out-final/`, `out-sample/`, `out-draft/` | The approved 15 Dec 2026 videos, the first sample, the review drafts (git-ignored; large) |

## The five rules that must never be broken

1. **Same plan every day.** Do not change shots, colours, fonts, voices, wording templates, pauses or order. Change numbers only. (Changing the lock needs a CHANGELOG entry and `python3 lock_check.py --update`.)
2. **Real data only.** Never invent a number. No trading day = no video.
3. **0.5 s pause after every spoken number**; the Commander only orders and never reads data.
4. **Colour rule:** up = green, down = red, only an exact 0.00% (after rounding) is gray.
5. **No advice, no promises, no hype words** ("not financial advice" stays on screen). See the banned list in STYLE_BIBLE.md.

## The lock file in one table (config/locked_config.json top-level keys)
| Key | Holds |
|---|---|
| video | size, fps, composition id, duration limits, timezone |
| schedule | close time, suggested run time (SLT and UTC cron), note |
| mode | green/red rule and the OPS_MODE override name |
| colour_rule | rounding decimals for the red/green/gray rule |
| timing | pauses, lead-ins, shot target durations (v1, v2) |
| data_rules | top-N sizes, unit divisors/decimals, sector aliases, display/spoken aliases, excluded index names |
| voices | the two voices (voice/rate/pitch/volume), FX chains, TTS retry/parallel settings |
| audio | sample rate, music (tempo, chords, gains, seed), SFX, mix (sidechain, loudnorm), QA audio limits |
| render / encode | Remotion crf & concurrency; final ffmpeg encode settings |
| style | fonts, colours, palettes (red/green), layout px, motion constants, end-globe settings |
| script | every wording template (v1, v2), card texts, end-card texts |
| banned_words / approved_wording | wording guard lists |
| qa | duration/size/line limits and the colour-probe switch |
Edit rule: any edit changes the SHA-256 → run_daily.sh refuses to run until you run python3 lock_check.py --update (do that only for an approved design change, with a CHANGELOG entry).
