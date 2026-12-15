# TROUBLESHOOTING AND KNOWN GAPS

## In plain English
Everything here is something that **can** go wrong, or something we know is slightly imperfect but decided to keep so that every video stays identical. Read the matching section, apply the fix, and never "improve" the design on the side.

## 1. Voices (edge-tts) - the biggest external risk
- `edge-tts` talks to Microsoft's online "Read Aloud" service without an API key. It is **unofficial and free, with no guarantee**: Microsoft may rate-limit, change the protocol, or block cloud IP ranges (GitHub runners might be affected - untested).
- Symptoms: "TTS FAILED for line N", 403 / WebSocket errors, empty mp3.
- Fixes in order: (1) re-run (the build retries 6×); (2) `./venv/bin/pip install -U edge-tts` (then re-test one voice; update `requirements.txt` and record it in the CHANGELOG); (3) run the job from another network (e.g. your own box instead of GitHub).
- **Piper fallback plan (NOT implemented):** Piper (https://github.com/rhasspy/piper, MIT, offline neural TTS) has English voices (e.g. `en_US-ryan-high` for the Commander, `en_US-amy-medium` for the Operator). Using it would change the sound → counts as a design change; implement as optional env `TTS_ENGINE=piper`, keep edge-tts default, re-approve audio. Only needed if edge-tts stops working.

## 2. Data
| Problem | Cause / fix |
|---|---|
| exit 3 on a normal day | the data's date is not today: you ran before CSE published (try after 15:15 SLT), or the exchange really was closed |
| exit 4 | marketStatus still "Open"/"Pre-open" → run later |
| exit 5 "sector map misses N" | many new listings: run `fetch_data.py` again (it fills the map); if still failing, check companyProfile |
| cse.lk 403/429/timeouts | the site may block datacentre IPs or bursts; reduce threads (4 → 2 in `fetch_data.py`/`fetch_turnover.py`), run from another network |
| endpoint shape changed | build crashes with KeyError; inspect `data_live/<endpoint>.json`, fix the one field mapping and log it |
| **topLooser** returns 400 | known broken; decliners are derived from tradeSummary. Do not use it |
| marketSummery.trades (12,993) ≠ dailyMarketSummery.marketTrades (13,217) | two different CSE counters; the videos never show a trade count |
| turnover ranking | per-stock turnover must come from `companyInfoSummery.tdyTurnover` (includes block trades). tradeSummary.turnover alone made COMB look far smaller (**COMB correction**, 15 Dec). Only the top-30 *candidates* are checked; a stock with huge crossings but small normal turnover could be missed in theory (not seen) |

## 3. Unmapped stocks and sparse sectors
- Some traded symbols have no usable sector (15 Dec: CALI.U0000, CALU.U0000 unit trusts; CWL.N, HNBF.N/.X, MSL.N, TESS.N/.X whose profile sector names are old-style groups that do not exist in allSectors). They are simply left out of company boxes and listed in `audio_d/<name>.unmapped.json`. Fix, if it matters: add a `sector_alias` in config (design change) after confirming the correct sector.
- **Software & Services** has very few listed companies (15 Dec: only 1 traded stock mapped, and it was unchanged); its boxes often show **NONE TODAY** on both sides. That is correct, not a bug. Other sectors can also show NONE TODAY for gainers or decliners.
- Sector names are matched by letters only; a new CSE sector name needs an alias, otherwise its companies are skipped.

## 4. Script / wording
- **Hook is long (~11 s)** because three sequential lines (order, acknowledgement, net flow) + pauses. Accepted by the owner. Do not shorten without approval; if a day's total goes ≥ 59.5 s QA fails - the first thing to trim is a pause value in config (design change) rather than dropping lines.
- Very long company names: lead name is cut to the first two words (e.g. "Commercial Bank"). A few names read oddly in TTS ("Sampath Bank" fine; names with initials may be spelled out). Fix by adding a pronunciation alias (new config key) - not yet needed.
- **Banned words** stop the build. If a legitimate new word is flagged, check config `banned_words` before editing.
- All-gain or all-loss days: handled in code (fewer cards) but the visual result is not tested; run DRY_RUN and view stills before publishing the first time.
- **"commander periods → commas" history:** a regex meant to turn Commander full stops into commas never actually ran in the approved render (escape bug). The approved videos therefore use full stops. The bug is fixed in code, but the behaviour is kept OFF by config `voices.commander_periods_to_commas=false`. Switching it on would change the Commander's cadence (design change).
- Old build printed double spaces in some spoken sector names; the new one normalises them (TTS output unaffected).

## 5. Look and render
- Missing fonts → Chrome falls back silently and layouts shift. Run `fc-list | grep -i -E "michroma|orbitron|chakra|jetbrains"` - 4 families must appear. `setup_fresh.sh` installs them to ~/.fonts.
- Render out-of-memory / "Target closed": lower `render.concurrency` (config) to 4 or 2; re-run.
- Green mode (inflow + rising ASPI) was verified with synthetic stills and dry-run only. The intro globe's Sri Lanka highlight stays red in green mode (cosmetic). Before the **first real green day** publish, look at 2–3 stills (`cd app && npx remotion still …`).
- The alarm sound starts at ≈0.1 s (first line at 0.4 s) - expected.
- If the music sounds different than the approved videos → numpy/scipy versions changed (outputs are bit-identical only with the pinned versions). Keep `requirements.txt` pinned.

## 6. Environment
- `setup_fresh.sh` was written from the working box; a first real run on a fresh machine might need apt-package-name tweaks (e.g. `libasound2` vs `libasound2t64` - the script tries both).
- Disk: `node_modules` ≈ 750 MB, venv 230 MB, renders ≈ 13 MB each. Clean old `audio_d/` and `tts_d/` any time (they are regenerated).
- Durable storage: the working box may be replaced and wipes folders named dist/build/out/coverage/target and dot-caches. The two approved videos are therefore also copied to **approved_videos/** (not git-tracked; large). Copy them to your own cloud drive for a permanent archive.

## 7. Publishing-related (details in NEXT_PHASE_PUBLISHING.md)
- Uploads fail with quota/permission errors → see that file.
- Never auto-publish a video whose `.qa.txt` does not say "QA PASS".
