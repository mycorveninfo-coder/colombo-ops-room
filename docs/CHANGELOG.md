# CHANGELOG (decisions with dates)

## 16 Dec 2026 (17:32 SLT) - Public posting starts TODAY (owner request)
- Owner: start today, Video 1 at 19:07 and Video 2 at 21:07 SLT.
- Fresh v2 render on main started 17:33 SLT: run 49792070043, finished 18:12 SLT, success. Foreign-flow row dated 2026-12-16 (bought 56.4M, sold 246.3M, net outflow LKR 190.0M); ASPI 20976.09 (-0.07%); both QA PASS, 60 fps.
- `publish/publish_slot.py`: first publishing day moved to 2026-12-16. On 16 Dec only render runs on main with id >= 49792070043 are eligible, so 49773001271 (stale 15 Dec foreign figures) and 49780838407 (old design) can never be picked. Dry runs now use the same selection as live runs. If a newer render is still running, the slot waits for it.
- Dry runs (nothing posted), all picked run 49792070043: slot1 49800230189, slot2 49800254196, catchup 49800276616.

## 16 Dec 2026 (evening) - Automatic PUBLIC publishing at two evening slots
- Owner approved automatic public posting ("make it automatically go to publish ... publish those two videos in those two time ... go automatically").
- New workflow `.github/workflows/publish-slots.yml` + `publish/publish_slot.py`: **Video 1 at 19:07 SLT, Video 2 at 21:07 SLT, catch-up 22:41 SLT**, Mon-Fri, to YouTube Shorts (public), Instagram Reels and the Facebook Page "CSE daily". The daily render workflow no longer publishes (its publish steps removed).
- Safety: waits for a late render (cut-offs 20:45 / 22:30 / 23:15 SLT); skips quietly on holidays or failed renders; checks file date, QA PASS, timeline date and 60 fps (refuses old-design 30 fps videos, e.g. the 16 Dec 16:29 SLT scheduled render, which ran old code); marker tags `published/<date>/<video>/<platform>` prevent double posting; nothing before 17 Dec 2026. Manual runs are dry runs by default.
- `publish/common.py`: titles/descriptions now understand design v2 timelines (they crashed with `KeyError: 'shots'` before).
- Repo variables set: `PUBLISH_ENABLED` = `true`, `YT_PRIVACY` = `public` (16 Dec 2026, 17:29 SLT).
- Dry runs on GitHub (nothing posted): 49790831154 (slot1), 49791080058 (slot2), 49791097098 (catchup), 49791119086 (slot1, today).

## 16 Dec 2026 (late afternoon) - Fix: stale foreign-flow figures
- Problem: GitHub test run 49773001271 (16 Dec 2026 data, started 15:47 SLT) showed the 15 Dec foreign figures (-402.5M net, sold 480.9M, bought 78.4M). Cause: cse.lk `dailyMarketSummery` (foreign purchases/sales, each row carries `tradeDate`) is published later than the index/turnover data; at 15:47 SLT its newest row was still 15 Dec. The code took the first row (`[0][0]`) without checking its date. At 16:39 SLT the 16 Dec row was present (bought 56.4M, sold 246.3M, net -190.0M).
- Fix: new `check_dates.py --wait` (step 1b in `run_daily.sh`): the foreign row must be dated on the trading date (aspiData date). If it is not yet published, `dailyMarketSummery` is refetched every 3 min for up to 75 min (`FOREIGN_RETRY_S`, `FOREIGN_WAIT_MAX_S`). If still missing, the run stops with exit 5 `FOREIGN_DATA_NOT_READY` and no video is made - never an older day's figures. Every other dated source (marketSummery, snpData, allSectors, topGainers, tradeSummary) must also match the trading date, else exit 5 `DATE_MISMATCH`.
- `build_script_v2.py` (and old `build_script.py`) now pick the foreign row by trading date and stop if it is missing.
- `qa_check_v2.py` re-checks the dates against a snapshot of the data saved in `daily_output/<date>_data/`, checks the timeline date, and checks that Video 1 shows the trading day's net foreign flow. Cron unchanged (15:47 SLT): the run now waits for the data instead.
- Tested render-free (DRY_RUN): fresh data OK; simulated stale foreign data stops (exit 5) or waits and continues once the row appears; mismatched source date stops.

## 16 Dec 2026 (evening) - DESIGN V2 APPROVED and LOCKED, no images; merged to main
- Owner (Sir) approved the redesign-v2 samples with one change: **no images** ("images make it unprofessional"). Photo panels removed; those scenes now show the big Sri Lanka map with the cards. assets/images deleted. Everything else unchanged (audio of the finals is byte-identical to the approved samples).
- Local finals: out-v2/video1_briefing_v2_final.mp4 (58.29 s) and video2_sector_report_v2_final.mp4 (58.32 s), 60 fps, -14.1 LUFS, true peak -1.4 / -1.3 dBTP, QA PASS.
- GitHub test on redesign-v2 (run 49773001271, workflow_dispatch, allow_stale, 16 Dec 2026 data): success in 48 min 3 s (render 21.6 + 21.8 min). Both QA PASS, 60 fps, -14.1 LUFS, true peak -1.5 / -1.3 dBTP. Publishing steps skipped (PUBLISH_ENABLED unset).
- Merged redesign-v2 into main (normal merge). **New design lock: config/v2_config.json SHA-256 6ead8173f7cf...** (old lock 5ac45b301a06 superseded). Publishing stays OFF until the owner says "go public".

## 16 Dec 2026 (afternoon) - DESIGN V2 sample on branch redesign-v2 (NOT merged, waiting for owner approval)
- Owner asked for a redesign to match the reference "operations room" reels (approved change list, 16 Dec 2026). The 15 Dec lock (5ac45b301a06) is superseded only once she approves.
- New: opening on a night 3D Earth (NASA Black Marble/Blue Marble, three.js) with typed green "DATE / OPERATIONS ROOM / UPDATE" then a fly-in; two voices only (operator Aria +12 %/-4 Hz, commander Christopher +2 %/-14 Hz, brighter radio filter); commander gives full-sentence orders and closes with 3 facts + "Keep every counter under close watch."; operator opens "Sir," and signs off "Yes, sir. Monitoring all sectors."
- Original 122 BPM C minor music bed with mid/high content and true stereo; ducks about 5 dB under speech and rises in gaps; final -14 LUFS, true peak <= -1.0 dBTP.
- Sri Lanka close-up (NASA imagery) at 45 % of frame height, centred, 110 px above the middle, no tilt; brighter scenes, light rounded cards, small captions, photo panels from a 29-image library (assets/images, see LICENSES.md).
- 60 fps, H.264 capped at 5 Mb/s, AAC 192k stereo. Files: config/v2_config.json, build_script_v2.py, make_audio_v2.py, app/src/V2.tsx, encode_final_v2.py, qa_check_v2.py, sync_public_v2.sh, docs/DESIGN_V2.md. run_daily.sh uses DESIGN=v2 by default on this branch (DESIGN=v1 = old design). daily.yml unchanged.
- Samples: out-v2/video1_briefing_v2.mp4, out-v2/video2_sector_report_v2.mp4 (15 Dec 2026 data, red day), both QA PASS. Nothing published.

## 16 Dec 2026 (morning) - Instagram + Facebook connected via the Facebook Page token; safe tests; weekly token check
- Meta's "Instagram Login" setup now needs a business portfolio → switched to the **Facebook Login route**: Page "CSE daily" (`1544717868717458`) created, @dailyinfocse (`17841471311046806`) linked to it, one never-expiring Page token for both (app "Colombo Ops Room Publisher", `2141674370044547`).
- `publish/instagram_reel.py` rewritten for `graph.facebook.com/v21.0` with the Page token (`IG_ACCESS_TOKEN`); polls `status_code`; new `--no-publish` (container to FINISHED, no `media_publish`); temporary release now removed even when a video fails; `--refresh-token` removed (Instagram-Login only).
- `publish/facebook_reel.py`: added `--only video1_briefing|video2_sector_report`. Otherwise unchanged; worked as-is with `FB_PAGE_ID` + `FB_PAGE_ACCESS_TOKEN`.
- `.github/workflows/daily.yml`: removed the `IG_API_HOST` env (host is fixed to graph.facebook.com). Gates unchanged; `PUBLISH_ENABLED` still unset.
- GitHub secrets set: `IG_USER_ID`, `IG_ACCESS_TOKEN`, `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN`, `META_USER_TOKEN`.
- Tests: Facebook draft reel `1375546154583522` (unpublished); Instagram container `17914906608377035` FINISHED, not published; temporary release cleaned up.
- Added `publish/meta_token_health.py` + weekly workflow `meta-token-health` (Mondays 08:53 SLT). Docs updated (`MORNING_CHECKLIST.md`, `NEXT_PHASE_PUBLISHING.md` section 0b, `README.md`). Lock unchanged.

## 16 Dec 2026 (early morning) - Facebook Page Reels script; YouTube connected; morning checklist
- YouTube: channel "CSE daily" (`UCsyXV9unJ454Rwujjl5CMaA`) connected; secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` set; Google OAuth app published to production (needed the GitHub Pages home/privacy/terms pages). Private test uploads: https://youtu.be/Zb3Smoi8Grk (Daily Briefing), https://youtu.be/_FurgQlIfEU (Sector Report).
- Added `publish/facebook_reel.py`: Facebook Page Reels via the official Graph API Reels Publishing flow (start → binary upload to rupload.facebook.com → finish with `video_state` PUBLISHED/DRAFT → poll status), Graph API v27.0. Secrets `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN`; optional `FB_STATE`, `FB_API_VERSION`. Same caption builder as Instagram, QA PASS gate, `--dry-run`, `publish_log.jsonl`, tokens never printed. Dry-run on the 15 Dec 2026 files OK; refuses a file without QA PASS; nothing posted.
- `.github/workflows/daily.yml`: new step "Publish to Facebook (Page Reels)" after Instagram, gated by `PUBLISH_ENABLED == 'true'` AND `HAS_FB` (both FB secrets). All three publish steps now have `continue-on-error: true` so one platform failing does not block the others. `PUBLISH_ENABLED` still unset.
- Added `docs/MORNING_CHECKLIST.md`; updated `NEXT_PHASE_PUBLISHING.md` (new section 0a status) and `README.md`. Lock unchanged (5ac45b301a06); rendering, scripts, voices and colours untouched.

## 15 Dec 2026 (night) - Free automation live on GitHub Actions; publishing scripts (off)
- Repo published: https://github.com/mycorveninfo-coder/colombo-ops-room (public). Git author for project commits: Colombo Ops Room <dailyinfocse@gmail.com>. Brand name "Colombo Ops Room" (not final; used only in titles/captions of the publish scripts via `BRAND_NAME`, not on screen).
- Added `.github/workflows/daily.yml` (weekdays 10:17 UTC = 15:47 SLT; manual inputs allow_stale/force_mode; pip + node_modules/Chrome caches; exit 3 = success with notice; 7-day artifacts; keep-alive; publish steps gated by `PUBLISH_ENABLED` + secrets).
- `run_daily.sh`: `RENDER_CONCURRENCY` env override (speed only) and elapsed-seconds in log lines. Lock unchanged (5ac45b301a06).
- **First real run on GitHub (run 49606844148): success, 11 min 16 s job, run_daily 10 min 6 s (render 7 min 35 s).** cse.lk and edge-tts worked from GitHub's network.
- **Artifact verification vs the approved videos (same market day):** captions, shot list and payloads identical; shot starts within 0.001 s; durations 54.73 s / 54.93 s; 1080×1920 30 fps H.264 + AAC; 13.4 MB each; loudness -15.0 LUFS (approved -15.0), true peak -1.4/-1.5 dBFS; whole-video SSIM 0.986 / 0.986 against the approved files (differences = encoder/ffmpeg 6.1 vs 7.1 and grain; side-by-side stills visually identical); QA PASS incl. colour probes.
- Second run with warm caches (run 49610021171): success, 8 min 33 s job, QA PASS.
- Added `publish/youtube_upload.py`, `publish/youtube_get_refresh_token.py`, `publish/instagram_reel.py`, `publish/common.py` (stdlib only, not yet run against real accounts).

## 15 Dec 2026 - APPROVED & LOCKED
- Owner (Nethmi, "Batman") approved both final videos: `out-final/video1_briefing.mp4` (54.7 s, red) and `video2_sector_report.mp4` (54.9 s, red). Design locked. **No more video renders until the automation phase** (owner's instruction).
- Config extraction: all look/voice/wording/timing constants moved into `config/locked_config.json` with SHA-256 guard (`lock_check.py`) and an orchestrator (`run_daily.sh`). Proven zero-drift: spoken script text identical (after whitespace normalisation), timeline JSON identical, music/SFX/mix WAV md5 identical, 9 reference stills byte-identical. QA gate passes on both approved files.
- Added automatic guard rails: trading-day check (exit 3), market-open check, data sanity, banned words, QA gate (resolution/codec/duration/size/loudness/colour rule/colour probe).
- Documentation set created (this folder), skills drafts, git repository initialised.
- Documented honest notes: Commander "periods→commas" regex never ran in the approved render (kept OFF via config); old double-space in spoken sector names (normalised, no audible change); alarm siren starts at ≈0.1 s; green mode verified by stills/dry-run only; globe highlight stays red in green mode; hook is ≈11 s long.

## 15 Dec 2026 (earlier same day) - Iterations after the draft review (owner messages pt46u / pt48u)
- **COMB correction:** the first "where is the money going" used tradeSummary.turnover which omits block/crossing trades; switched to `companyInfoSummery.tdyTurnover` (COMB 29.8 % of market turnover; top-5 = 51.0 %). Replaced the earlier JKH/Sampath segment with the **top-5 turnover share** segment, ordered by the Commander.
- Removed the single top-gainer/top-loser segment (e.g. CityLand) from Video 1 in favour of more informative segments (money flow + breadth); moved all sector content to Video 2.
- Colour rule changed to: green above, red below, gray only if the value rounds to exactly 0.00 % (so S&P SL20 -0.01 % is red).
- Commander now only gives orders ("Operator. Foreign flow. Now.", "Give me the indices.", "Top performers. Report."); Operator acknowledges ("Copy, Commander." / "Yes sir.") and reports - Video 2 opens with a Commander order instead of reading the data.
- Video 2: added **TOP GAINERS / TOP DECLINERS company boxes** under each sector (top 3 each, "NONE TODAY" when empty).
- Wording: banned informal terms ("lagged", "sweep"…); formal Sri Lankan financial-press wording ("recorded gains", "declined", "came under selling pressure"). Fixed wording that wrongly implied the sector breakdown was in the other video; each video now points to the other on its end card.
- Added **green-day mode** (owner: "every day is not going to be red"): palette, music key/tempo, arcs inflow, wording inflow; factual only, no return promises.
- Max 4–5 data items per section; 0.5 s pause after every number; map moved to top-middle; foreign flow became the Video 1 hook.

## 15 Dec 2026 - Draft plan (two videos)
- Two-video daily plan agreed: **Video 1 Daily Briefing** and **Video 2 Sector Report**, each < 60 s; drafts (lower quality) rendered for review in `out-draft/`.

## 15 Dec 2026 (start) - First sample and language pivot
- First sample (`out-sample/`) built in the "Operations Room" style after analysing a reference reel's colours/typography/pace (`REFERENCE_STYLE_ANALYSIS.md`). **Pivot: Sinhala → English** for voices and captions (reasons: formal English is the language of Sri Lankan market reporting; reliable free neural English voices; cleaner TTS of numbers). The earlier Sinhala-era plan/code is kept in `legacy/` (workstream memory file: sinhala-geopolitics-video-channel was the previous idea).
- Style rule confirmed: inspired-by only; nothing copied from the reference creator.
- Zero-paid-tools rule (Grok Premium is only for one month).

## Template for future entries
```
## YYYY-MM-DD - short title (who approved)
- What changed (file/config key) · why · which videos affected · lock updated? (python3 lock_check.py --update) · QA result
```
