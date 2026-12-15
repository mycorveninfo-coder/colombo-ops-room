# CHANGELOG (decisions with dates)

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
