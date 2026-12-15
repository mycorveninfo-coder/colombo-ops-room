# SPEC - VIDEO 1: DAILY BRIEFING (LOCKED 15 Dec 2026)

## In plain English
Video 1 is the "market close" briefing, about 55 seconds. The Commander asks, in short orders, for: foreign flow, the indices, where the money went, and market breadth. The Operator answers with the real numbers of the day. It ends by telling viewers the **Sector Report** is the next video. Every day it has **the same 8 shots in the same order**; only numbers and a few matching words change.

File: `video1_briefing` · Composition id `FINAL` · 1080×1920 · 30 fps · H.264+AAC · target 50–57 s, hard limit **< 59.5 s** · 8 shots · max 5 data items in any shot.
Timeline JSON produced by `build_script.py v1` → `app/src/video1_briefing.json`. All wording templates: `config/locked_config.json → script.v1`.

## 1. Shot list (timings of the approved 15 Dec 2026 render; real durations vary by ~±1 s with the voice length)
A shot lasts `max(target, time the last spoken line ends + its pause)`. Targets (config `timing.shot_targets_s.v1`): hook 5 · flow 5 · aspi 5 · sl20 4 · money 8 · breadth 6 · close 3.5 · end 4.5 s.

| # | Id | Start–End (15 Dec) | Speaks (C=Commander, O=Operator) | On screen below the map (card zone, y=960) |
|---|---|---|---|---|
| 1 | hook | 0.30–11.27 | C "Operator. Foreign flow. Now." · O "Copy, Commander. Foreign capital is leaving." · O "Net outflow: LKR 402.5M." | HOOK card, red (or green on an inflow day) |
| 2 | flow | 11.27–16.97 | O "Foreign sold: LKR 480.9M." · O "Foreign bought: LKR 78.4M." | FLOW card: two bars, then NET |
| 3 | aspi | 16.97–23.33 | C "Give me the indices." · O "Yes sir. ASPI closed up 0.05%." | KPI card: ASPI 20,991.77 + intraday chart |
| 4 | sl20 | 23.33–27.42 | O "S&P SL20 closed down 0.01%." | KPI card (no chart): S&P SL20 6,066.81 |
| 5 | money | 27.42–39.92 | C "Operator. Where is the money going? Report." · O "Turnover: LKR 1.61B." · O "51% of it went into five stocks." · O "Commercial Bank alone: 30%." | MONEY card: top-5 turnover table |
| 6 | breadth | 39.92–46.73 | C "Market breadth." · O "103 stocks advanced." · O "99 declined." · O "78 unchanged." | BREADTH card: 3-segment gauge |
| 7 | close | 46.73–50.23 | C "Stand by for the sector report." · O "Yes, Commander." | big pulsing "STAND BY" + "SECTOR REPORT // NEXT VIDEO" |
| 8 | end | 50.23–54.73 | (silent; music fades, last 1.6 s) | END CARD (full screen) |
Total 54.73 s (≈ 1640 frames). The map is on screen in shots 1–7 at y 340–940 (the intro globe covers shots 1's first 2.8 s).
Within a shot lines start 0.1 s after the shot start; each next line starts after the previous one ends + its pause (`timing`): after a **number line 0.5 s**, after an order 0.3 s, after the "Copy, Commander" acknowledgement 0.25 s, close acknowledgement 0.3 s.

## 2. Always-on elements (every shot)
Background, floor grid, HUD (top-left "CSE // OPS ROOM // DAILY BRIEFING", top-right "MARKET CLOSED"), corner brackets, caption block (y 110), disclaimer (y 1590), progress bar (y 1640), scanlines/vignette/grain. Exact sizes/colours: STYLE_BIBLE.md `5–7.
Intro title (0–2.7 s, left x 90, y 760, mono): line 1 date `dd/mm/yyyy` (34 px, white); line 2 "CSE OPERATIONS ROOM" typed 0.1–1.1 s (54 px, 700, #2ED32E glow); line 3 "DAILY BRIEFING" typed 1.0–1.7 s. Opacity keys [0, .2, 2.2, 2.7] s → [0, 1, 1, 0].

## 3. Shot details (positions in px on the 1080×1920 canvas)
All cards: width 940, centred (x 70–1010), top y 960; padding 18/28/14; 2 px border; white corner brackets; tag row Orbitron 21 px spacing 5 with blinking dot; 2 px white-25 % rule; footer row (mono 18 px, 60 % opacity) "CSE // OPS ROOM" left and "<DD MON YYYY HH:MM SLT>" right. Entry animation: spring (damping 16, stiffness 150) 3D flip (rotateX 25°→0, translateY 50→0), 5-frame flicker.

**1 hook.** Map arcs: RED, out of Colombo (green, into Colombo, if inflow). Card kind red (“down”) when net < 0, green when ≥ 0. Tag "BREAKING // NET FOREIGN OUTFLOW" (INFLOW). Big text `-LKR 402.5M` (`+LKR` for inflow) Michroma 92 px 700, white with 30 px glow in the direction colour. Sub-line mono 26 px "FOREIGN NET FLOW // COLOMBO STOCK EXCHANGE". Card appears 0.15 s after the shot starts. Alert vignette pulses (red mode).
**2 flow.** Card kind red if net < 0 else green. Tag "BREAKING // FOREIGN FLOW". Title Michroma 40 "CAPITAL OUTFLOW"/"CAPITAL INFLOW". Rows (mono 32): label (160 px wide: SOLD / BOUGHT) · bar (height 38, max length 440 px, longest = 100 %; SOLD red, BOUGHT green) · value "480.9M". Row 1 reveals when line 1 starts, bar and number grow 0.9 s ease-out (the number counts up with the bar); row 2 likewise on line 2. Rows are dim (15 %) until their line starts. Final "NET -LKR 402.5M" (Michroma 48, white + glow) appears 1.2 s after line 2 starts.
**3 aspi.** Card kind by direction (green / red / gray). Tag "INTEL // ALL SHARE PRICE INDEX". Title "ASPI" Michroma 40; value "20,991.77" Michroma 84 white + glow; change line mono 34 700 in direction colour: "▲ +0.05%   (+10.98 PTS)" (▼ for down, ■ for flat). Chart 860×240: intraday ASPI line (stroke 4, direction colour with drop-shadow), area under it 10 % fill, dashed amber PREV CLOSE line + label (mono 20), drawn 0.3–2.8 s. Data: 09:30–14:29 one-minute points.
**4 sl20.** Same KPI card, no chart. Tag "INTEL // S&P SL20 BLUE CHIPS", value "6,066.81", change "▼ -0.01%   (-0.70 PTS)" RED (any decline is red).
**5 money.** Card slate. Tag "MONEY FLOW // TOP 5 BY TURNOVER". Header row: "TURNOVER" (Michroma 30) left, "LKR 1.61B" (Michroma 58, glow BLUE) right, counts up 0.2→1.4 s. Five rows (appear from line 3 start, staggered 0.18 s; ticker only - no company names on the card), each 54 px high with a faint bottom rule: ticker (150 px, Michroma 30 700) · bar (flex, 26 px high, BLUE, scaled to the largest share, grows as line 3 plays, staggered 0.18 s) · share "29.8%" (110 px, mono 30 700) · day change (120 px, mono 24, direction colour, "+0.52%"). Row 1 highlighted (blue 18 % background) when line 4 ("<Name> alone: 30%") starts. Bottom: amber "TOP 5 = 51.0% OF TURNOVER" (Michroma 28, appears 0.6 s after line 3 starts) and small "SHARE // DAY CHG".
**6 breadth.** Card slate. Tag "MARKET BREADTH // STOCKS TRADED". Bar 70 px high, three segments proportional to advanced (green) / declined (red) / unchanged (gray), each grows 0.7 s when its line starts. Three counters (Michroma 86 px 700, direction colour, glow) over labels ADVANCED / DECLINED / UNCHANGED (Orbitron 24, spacing 4), dim (15 %) until their line. Footer mono 22: "<N> STOCKS TRADED // ADV/DEC RATIO 1.04".
**7 close.** No data card. Text "STAND BY" (Michroma 60, white, accent glow, pulsing alpha .65–1.0 at ~1 Hz, spacing 6) and below it a boxed label "SECTOR REPORT // NEXT VIDEO" (Orbitron 28, black box 70 %, 1 px accent-edge border).
**8 end card (≈ 4.5 s).** Full-screen black fade-in 0.35 s. Spinning globe (Natural Earth, radius 330, centre (540,560), lon 60°+8°/s, lat 10°, Sri Lanka marker in accent). Text stack from y 960, centred, gap 22: "CSE // OPS ROOM" (Michroma 60, accent + glow) · "DAILY BRIEFING" (Michroma 54, white) · date "15 DEC 2026" (mono 38) · button-style bar "NEXT VIDEO: SECTOR REPORT" (Orbitron 32 700, black text on accent) · "FOLLOW FOR TOMORROW" (Orbitron 36, white, pulsing) · "NOT FINANCIAL ADVICE" / "DATA: CSE.LK // 15 DEC 2026 14:57 SLT" (mono 24, steel). Music fades out over the last 1.6 s.

## 4. Script TEMPLATE (what is spoken / typed). Variables in {braces}; spoken text and caption differ only in how numbers are written.
Roles: **C** = COMMANDER (orders only), **O** = OPERATOR (acknowledges, reports). The Commander **never says a number**.

| Line | Spoken (TTS input) | Caption (on screen) |
|---|---|---|
| C hook order | Operator. Foreign flow. Now. | same |
| O hook ack | Copy, Commander. Foreign capital is {flow_verb}. | same |
| O net | Net {flow_noun}: {net_words} million rupees. | Net {flow_noun}: LKR {net_num}M. |
| O sold | Sold: {sell_words} million. | Foreign sold: LKR {sell_num}M. |
| O bought | Bought: {buy_words} million. | Foreign bought: LKR {buy_num}M. |
| C indices | Give me the indices. | same |
| O ASPI | Yes sir. A S P I closed {aspi_wd} {aspi_words} percent. | Yes sir. ASPI closed {aspi_wd} {aspi_num}%. |
| O SL20 | S and P S L twenty closed {sl_wd} {sl_words} percent. | S&P SL20 closed {sl_wd} {sl_num}%. |
| C money | Operator. Where is the money going? Report. | same |
| O turnover | Turnover: {turn_words} billion rupees. | Turnover: LKR {turn_num}B. |
| O top 5 | {top5_words} percent of it went into five stocks. | {top5_num}% of it went into five stocks. |
| O leader | {lead_name} alone: {lead_words} percent. | {lead_name} alone: {lead_num}%. |
| C breadth | Market breadth. | same |
| O advanced | {adv_words} stocks advanced. | {adv} stocks advanced. |
| O declined | {dec_words} declined. | {dec} declined. |
| O unchanged | {unch_words} unchanged. | {unch} unchanged. |
| C close | Stand by for the sector report. | same |
| O close ack | Yes, Commander. | same |

### Variable rules (code: `build_script.py`, config `data_rules.units`)
| Variable | Source & formula | Formatting |
|---|---|---|
| `net` | (foreign purchases − foreign sales) in LKR million = `(equityForeignPurchase − equityForeignSales)/1,000,000` | `m = abs(net)`; caption 1 decimal "402.5"; words via `dw(m,1)` → "four hundred two point five". Digits after the point are read one by one ("point zero five"). |
| `flow_verb / flow_noun` | net < 0 → "leaving" / "outflow"; net ≥ 0 → "flowing in" / "inflow" | hook card text "-LKR 402.5M" (outflow) or "+LKR 402.5M"; label "NET FOREIGN OUTFLOW/INFLOW"; map arcs direction; mode input |
| `sell / buy` | foreign sales / purchases in LKR M | 1 decimal; words "four hundred eighty point nine". Order always SOLD first, BOUGHT second |
| `wd` | sign of the index % **after rounding to 2 decimals**: >0 "up", <0 "down", =0 "flat at" | e.g. "closed up 0.05%", "closed down 0.01%", "closed flat at 0.00%" |
| `aspi_num / sl_num` | abs(percentage) with 2 decimals | spoken "zero point zero five". Value card shows level with thousands separators and 2 decimals (20,991.77) and points change with sign |
| `turn` | `marketSummery.tradeVolume` (LKR) ÷ 1e9 | **B (billion) with 2 decimals**: "1.61". Spoken "one point six one billion rupees". (Units rule: ≥ 1,000,000,000 → B; foreign flows are always M.) |
| `top5_num` | sum of the 5 largest per-stock turnovers (incl. block trades) ÷ total turnover × 100 | rounded to integer %, spoken as integer words ("fifty one"); card shows 1 decimal ("51.0%") |
| `lead_name` | the #1 stock's company name: remove " PLC", Title-Case, "&"→"and", **first two words** ("Commercial Bank") | `lead_num` = round(share %) integer |
| `adv / dec / unch` | counts over stocks traded today: change > 0 / < 0 / = 0 after 2-decimal rounding | integers; spoken words capitalised ("One hundred three") |
| Tickers on cards | symbol before "." ; keep ".X" suffix for the non-voting class (e.g. "HNB.X"); caption/TTS never say tickers | |
Number words: `iw()` integers up to 999,999 ("one hundred three"), `dw()` decimals digit-by-digit. Numbers are never rounded "up for effect": use Python's round() on the exact value (e.g. 402.505 → "402.5").
Banned-word guard: the build **stops** if any spoken/caption text contains a banned word, "nan" or "None".

### How wording/mode changes with the data (complete list - nothing else varies)
| Situation | Change |
|---|---|
| net foreign < 0 | "leaving"/"outflow", red hook & flow cards, red arcs out of Colombo |
| net foreign ≥ 0 | "flowing in"/"inflow", green hook & flow cards, green arcs into Colombo |
| index % > 0 / < 0 / = 0 | "up"/"down"/"flat at"; green/red/gray card and map outline |
| mode (green if ASPI change > 0 and net ≥ 0, else red) | palette, music key/tempo, siren, Commander label colour (see STYLE_BIBLE `2) |
| top-5 share / leader | numbers and the leader's name (any company can appear) |
| breadth counts | numbers and gauge proportions |

## 5. Durations and limits
- Typical total 52–57 s; QA fails if ≥ 59.5 s or < 40 s (config `qa`). If a day's lines are unusually long, the only safe shorteners are the shot targets/pauses in config - not removing a shot.
- Known long shot: the hook runs ≈ 11 s in total (because the Commander order, the acknowledgement and the net line are spoken in sequence with pauses).
- File size < 14 MB (typical 13.2 MB; encode params `encode`).
## 6. Data items per shot (limit 4–5)
hook 1 (net) · flow 2 · aspi 1 (+ chart) · sl20 1 · money 3 spoken + 5 table rows · breadth 3. (The 5-row table is one "item": a table of the top five.)
