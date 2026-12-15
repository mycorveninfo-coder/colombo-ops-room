---
name: cse-ops-room-style-and-script-rules
description: Use when writing, checking or changing anything about the look, wording, voices, numbers formatting or colours of the CSE Operations Room videos, when reviewing a video script for compliance, or when someone proposes a design change. Contains the locked style rules and wording rules.
---
# CSE Operations Room - style and script rules (LOCKED 15 Dec 2026)

Full detail: `docs/STYLE_BIBLE.md`, `docs/VOICE_AND_AUDIO.md`, `docs/SPEC_VIDEO1_DAILY_BRIEFING.md`, `docs/SPEC_VIDEO2_SECTOR_REPORT.md`. Machine copy: `config/locked_config.json` (code reads it).

## Look in one paragraph
Dark "operations room": black/navy background, scrolling blue floor grid, tilted glowing Sri Lanka map at top-middle (y 340-940), cards below (y 960+, width 940), typed captions at the top (y 110), HUD "CSE // OPS ROOM // <VIDEO NAME>" + "MARKET CLOSED", scanlines, vignette. Fonts: Michroma (captions/big numbers), Orbitron (HUD/labels), Chakra Petch (names), JetBrains Mono (numbers). Nothing important below y 1600.

## Colour rules
- Number > 0.00 (after rounding to 2 dp) → green #2ED32E. < 0.00 → red #E0353C. Exactly 0.00 → gray #8d96a6. (S&P SL20 -0.01 % is RED.)
- Red mode (default) accent #E0353C, navy bg, siren at start, arcs flow OUT. Green mode (ASPI up AND net foreign ≥ 0) accent #19E68C, teal bg, arcs flow IN, brighter music (112 BPM), wording inflow.
- Commander label red (#ff4a50) / cyan (#22d3ee) in green mode; Operator label #2ED32E.

## Voice rules
- COMMANDER (en-US-ChristopherNeural, +18 %, -6 Hz) gives ORDERS only; never reads data or numbers.
- OPERATOR (en-US-AriaNeural, +10 %, -4 Hz) answers "Copy, Commander." / "Yes sir." / "Yes, Commander." and reports facts.
- 0.5 s pause after every spoken number (0.6 s after Video-2 sector lines). Max 4-5 data items per section.
- Music original (numpy synth), voices louder than music (sidechain), final loudness -15 LUFS, true peak ≤ -1 dBTP.

## Number formatting
- Foreign flows: LKR million, 1 decimal ("LKR 402.5M"); turnover: LKR billion, 2 decimals ("LKR 1.61B"); index changes and sector % : 2 decimals; shares of turnover: integer % spoken, 1 decimal on card; counts: integers.
- Speech: digits after the point read one by one ("zero point zero five"); "A S P I", "S and P S L twenty"; "million rupees"/"billion rupees".
- Direction words from the ROUNDED value: up / down / flat at; outflow (net < 0) vs inflow (net ≥ 0).
- Never invent, estimate or round "for effect". If a number is missing, the build stops.

## Approved vs banned wording
Use: recorded gains, declined, advanced, unchanged, closed higher/lower, came under selling pressure, outflow, inflow, top performers, decliners, "Understood. Keep monitoring. Out."
Banned (build stops): lagged, lag, crash, plunge, plummet, skyrocket, moon, guaranteed, sure profit, you will make, buy now, sell now, double your money, get rich, boom. Also no predictions ("will rise"), no advice ("you should invest"), no slang, no return promises on green days - facts only.
Each video must show "NOT FINANCIAL ADVICE" and "DATA: CSE.LK".

## Originality / copyright
Inspired by the general "operations room" genre only. Do not copy frames, text, voices, music, logos or names from the reference creator (Conflictly) or anyone else; do not reuse or re-upload third-party video. Visuals are code-drawn, map data is Natural Earth (public domain), fonts are OFL, music/SFX are our own synthesis.

## Structure that must not change
Video 1 (8 shots): hook (foreign net flow) → flow (sold/bought) → ASPI → S&P SL20 → money (top-5 turnover share + leader) → breadth → "stand by for the sector report" → end card (NEXT VIDEO: SECTOR REPORT).
Video 2 (10 shots): open → heat grid (20 sectors) → top-3 gainer sector cards → top-3 decliner sector cards (each with TOP GAINERS / TOP DECLINERS company boxes, "NONE TODAY" if empty) → wrap (strongest + most selling pressure + "Understood. Keep monitoring. Out.") → end card (PREVIOUS VIDEO: DAILY BRIEFING).
Durations: each < 59.5 s (typical 52-57 s).

## Changing the design (only with the owner's approval)
1. Edit `config/locked_config.json` (or `app/src/Final.tsx`). 2. `python3 lock_check.py --update`. 3. Add a CHANGELOG entry (date, what, why, who approved). 4. Re-render and re-approve both videos. 5. Update the affected docs.
