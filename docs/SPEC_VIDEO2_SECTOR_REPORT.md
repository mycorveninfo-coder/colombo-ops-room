# SPEC - VIDEO 2: SECTOR REPORT (LOCKED 15 Dec 2026)

## In plain English
Video 2 is the "sector" video (about 55 s). The Commander orders the sector report; the Operator says how many sectors rose, fell or stayed flat; a colour **heat grid** shows all 20 sectors; then the **three best** and **three worst** sectors are shown one by one. Each sector card also lists that sector's **three biggest gaining companies** and **three biggest declining companies** (or "NONE TODAY" if there are none). It ends with a one-line summary and the sign-off "Understood. Keep monitoring. Out."

File: `video2_sector_report` · composition `FINAL` · 1080×1920 · 30 fps · < 59.5 s · 10 shots. Builder: `python3 build_script.py v2` → `app/src/video2_sector_report.json`. Templates: `config/locked_config.json → script.v2`. Look: same as Video 1 (STYLE_BIBLE.md); the intro title's third line reads "SECTOR REPORT" and the HUD says "CSE // OPS ROOM // SECTOR REPORT".

## 1. Shot list (approved 15 Dec 2026 render, red mode)
Targets (config `timing.shot_targets_s.v2`): open 4 · grid 5 · each rank card 3.5 · wrap 4 · end 4.5 s (a shot lasts the longer of target and the speech + pause).

| # | Id | Start–End | Speaks | Card |
|---|---|---|---|---|
| 1 | open | 0.30–7.68 | C "Operator. Sector report. Now." · O "Copy, Commander. Twenty sectors scanned." | map + big "SECTOR REPORT" / "20 S&P/CSE INDUSTRY GROUPS" |
| 2 | grid | 7.68–12.95 | O "Fourteen sectors recorded gains." · O "Five declined." · O "One unchanged." | HEAT GRID (20 tiles) |
| 3 | g0 | 12.95–18.32 | C "Top performers. Report." · O "Insurance: up 2.42 percent" | RANK card #1 gainer |
| 4 | g1 | 18.32–22.06 | O "Software and Services: up …" | RANK card #2 |
| 5 | g2 | 22.06–26.52 | O "Commercial and Professional Services: up …" | RANK card #3 |
| 6 | l0 | 26.52–33.07 | C "Decliners. Report." · O "Telecommunication Services: down 0.62 percent" | RANK card #1 decliner |
| 7 | l1 | 33.07–36.57 | O "Energy: down …" | RANK card #2 |
| 8 | l2 | 36.57–40.89 | O "Consumer Durables and Apparel: down …" | RANK card #3 |
| 9 | wrap | 40.89–50.41 | O "Insurance recorded the strongest gains." · O "Telecommunication Services came under the most selling pressure." · C "Understood. Keep monitoring. Out." | "REPORT COMPLETE" + "14 GAINED // 5 DECLINED // 1 UNCHANGED" |
| 10 | end | 50.41–54.91 | (silent) | END CARD |
Total 54.91 s. Pauses: after number lines 0.5 s; after each **sector line 0.6 s**; after orders/short lines 0.3 s.
Same always-on elements as Video 1 (SPEC_VIDEO1 `2).

## 2. Script TEMPLATE
| Line | Spoken | Caption |
|---|---|---|
| C open | Operator. Sector report. Now. | same |
| O open ack | Copy, Commander. {n_words} sectors scanned. | Copy, Commander. {n} sectors scanned. |
| O up | {up_words} sectors recorded gains. | {up} sectors recorded gains. |
| O down | {dn_words} declined. | {dn} declined. |
| O flat | {fl_words} unchanged. | {fl} unchanged. |
| C order (first gainer only) | Top performers. Report. | same |
| O gainer ×3 | {sector_spoken}: up {pct_words} percent. | {sector_display}: up {pct_num}%. |
| C order (first decliner only) | Decliners. Report. | same |
| O decliner ×3 | {sector_spoken}: down {pct_words} percent. | {sector_display}: down {pct_num}%. |
| O wrap-top | {sector_spoken} recorded the strongest gains. | {sector_display} recorded the strongest gains. |
| O wrap-bottom | {sector_spoken} came under the most selling pressure. | {sector_display} came under the most selling pressure. |
| C sign-off | Understood. Keep monitoring. Out. | same |
Rank card tags: gainers "RECORDED GAINS // #1..#3"; decliners "DECLINED // #1..#3". Wrap card small line: "{up} GAINED // {dn} DECLINED // {fl} UNCHANGED". The Commander never reads a figure.

### Variable rules
| Variable | Rule |
|---|---|
| `n` | number of sectors in `allSectors` after excluding the two index names (config `excluded_index_names`: "S&P SL20", "ALL SHARE PRICE INDEX") - normally **20**. |
| `up / dn / fl` | sectors with round(pct,2) >0 / <0 / =0. `up+dn+fl = n`. Words capitalised ("Fourteen"). |
| Gainers | the **3 sectors with the highest pct among those > 0** (sorted descending). If fewer than 3 gained, show only those (fewer cards). |
| Decliners | the **3 lowest pct among those < 0**, worst first (-0.62 before -0.57 …). If fewer than 3 declined, fewer cards. |
| Gainer/decliner ties | stable sort of the API order - no special rule. |
| `pct_words` | spoken digits after the point one by one, 2 decimals: 2.42 → "two point four two"; -0.08 → (decliner line uses abs) "zero point zero eight". |
| `sector_display` | API sector name, `sector_display_alias` applied ("Real Estate Management&Development" → "Real Estate Mgmt & Development"). |
| `sector_spoken` | `sector_spoken_alias` ("Real Estate Management&Development" → "Real Estate"), then "&" → " and " ("Software & Services" → "Software and Services"). |
| Wrap lines | use gainer #1 and decliner #1. If there are no gainers (or no decliners) that wrap line is skipped (code adapts; the video gets shorter). |
| Tickers | symbol before the "." and ".X" kept: `LGL.X0000` → "LGL.X"; `CINS.X0000` → "CINS.X". |

## 3. Shot details (px; same card chrome as Video 1)
**1 open (cmd card).** Map visible with the intro globe (0–2.8 s). Centre text "SECTOR REPORT" Michroma 60, white, accent glow, pulsing; small boxed label "20 S&P/CSE INDUSTRY GROUPS" (Orbitron 28).
**2 grid (heat grid replaces the map; top 360, left 40, width 1000).** 20 tiles, 4 columns × 5 rows, gap 8, each 128 px tall, **sorted best → worst, left→right, top→bottom**. Tile: sector name (Chakra Petch 20, 2 lines max, 46 px block) + % (JetBrains Mono 36 px 700, e.g. "+2.42%", "-0.62%", "0.00%"). Tile colour: up `rgba(46,211,46, 0.2+0.6·k)`, down `rgba(224,53,60, 0.3+0.6·k)`, flat `rgba(100,110,126,.4)` where k = min(1, |pct| / 2.5). Tiles fade in one by one every 0.06 s (each 0.2 s long, first at 0.1 s), with perspective flip (rotateX 18° → 6° over 1 s). A summary line under the grid (Michroma 34, spacing 3, centred, 26 px below the grid): "14 GAINED // 5 DECLINED // 1 UNCH" (green / red / gray); each part is dim (15 %) until the Operator says it. Under it a steel caption (Orbitron 20, spacing 4): "SECTOR HEAT // S&P/CSE INDUSTRY GROUPS". Tile names are upper-cased, white text, 1 px white-22 % border, padding 8/10. The map is **not** shown during the grid shot (the grid takes the map position).
**3–8 rank cards (the same layout for all six).**
- Tag row: "RECORDED GAINS // #1" (green) or "DECLINED // #1" (red).
- Sector name: Michroma 44 px (36 px if the name is longer than 26 characters), spacing 3, white.
- Big % : Michroma 92 px 700, direction colour with glow; "+2.42%" / "-0.62%".
- Strength bar: 18 px high, centred zero line, fill length = min(1, |pct| / 3) of half-width, direction colour.
- Two boxes side by side (equal width, flex 1, gap 14, padding 10/14, 1 px border in the box colour at 53 % alpha, background black 35 %): left "TOP GAINERS" (green title, Orbitron 18 spacing 3), right "TOP DECLINERS" (red title). Rows mono 30 px, height 42: "SCAP  +8.25%" (ticker left, % right, direction colour). Up to **3 rows per box**: gainers sorted by highest %, decliners by lowest %, **only stocks that actually traded today** (volume > 0) and mapped to that sector. When a box has no company it shows **"NONE TODAY"** (mono, steel).
- Reveal: gainers box at 0.6 s after the card appears, decliners box at 0.9 s, rows staggered 0.15 s.
- Under the boxes (mono 18, steel): "<n> LISTED STOCKS MAPPED TO THIS SECTOR (CSE.LK)" (n = traded stocks mapped to the sector). The normal card footer (CSE // OPS ROOM + timestamp) follows.
Direction colours follow the colour rule on **each row** (a company with -0.00 would be gray - practically never).
Example (15 Dec 2026): Insurance +2.42% - gainers SCAP +8.25, COOP +3.23, AAIC +1.37; decliners ATL -3.60, JINS -0.26, CINS.X -0.17. Software & Services +2.03% - gainers **NONE TODAY**, decliners **NONE TODAY** (sector has very few listed companies; see TROUBLESHOOTING). Commercial & Professional Services +1.77% - EML +4.35 / PARA -6.22, EXT -0.91. Telecommunication Services -0.62% - none / DIAL -0.85, SLTL -0.23. Energy -0.57% - none / LGL.X -3.06, LGL -1.87, LIOC -0.20. Consumer Durables & Apparel -0.08% - TAP +3.57, DPL +1.53, GREG +0.91 / MGT -0.60, HEXP -0.18.
**9 wrap (cmd card).** "REPORT COMPLETE" (Michroma 60, accent, pulsing) + small boxed "14 GAINED // 5 DECLINED // 1 UNCHANGED". The map is visible again.
**10 end card.** Same structure as Video 1: "CSE // OPS ROOM" · "SECTOR REPORT" · date · "PREVIOUS VIDEO: DAILY BRIEFING" · "FOLLOW FOR TOMORROW" · disclaimer + data timestamp.

## 4. How company boxes are computed (full details in DATA_SOURCES.md `6)
1. All stocks that traded today (tradeSummary rows with tradevolume > 0).
2. Map each symbol → sector using `sector_map.json` (built from companyProfile). Sector names from the company profile differ slightly from `allSectors` names → both are normalised (lower-case letters only) and aliases from config `sector_alias` applied (e.g. "Application Software" → Software & Services; "Property & Casualty Insurance" → Insurance).
3. Per sector: gainers = traded stocks with round(pct,2) > 0 sorted by pct desc, top 3; decliners = < 0 sorted by pct asc, top 3.
4. Stocks that cannot be mapped are **not shown** and logged in `audio_d/video2_sector_report.unmapped.json` (15 Dec: 8 symbols - CALI.U, CALU.U (unit trusts, no sector), CWL.N, HNBF.N, HNBF.X, MSL.N, TESS.X, TESS.N (mapped to the older CSE "GICS-like" groups that have no matching sector in allSectors)).

## 5. Edge cases (already handled in code)
| Case | Behaviour |
|---|---|
| < 3 gainers or decliners | fewer cards; wrap lines adapt; duration shorter |
| All sectors up (rare) | 0 decliners: decliner section & its Commander order are skipped; wrap has only the top line + sign-off. **Not visually tested** - verify with a dry run first |
| Sector with no traded companies in a list | "NONE TODAY" |
| A sector with exactly 0.00% | gray tile, counts as "unchanged", never ranked |
| Very long sector name | font 36 px if > 26 characters; display alias if configured |
| Day with partial/odd sector data | `check_data.py` stops with exit 5 (needs ≥ 15 sectors and non-empty tradeSummary) |
