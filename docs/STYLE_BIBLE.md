# STYLE BIBLE - the "Operations Room" look (LOCKED 15 Dec 2026)

## In plain English
The videos feel like you are a commander in a dark control room while an AI operator reports to you: near-black background, glowing blue-grid floor, a tilted glowing map of Sri Lanka, cards that snap in like holograms, typed captions, scanlines, a ticking music bed and short sound effects. **Red** means falling / alert, **green** means rising, **gray** only means exactly unchanged. The mood switches to an overall **green look** on a good day. The look is copied from nobody: it is *inspired by* the "operations room" idea, built from scratch with free tools.

All numbers below are the same numbers stored in `config/locked_config.json` (`style.*`). The video code (`app/src/Final.tsx`) reads them from that file, so they cannot silently drift. (Proof on 15 Dec 2026: 9 test frames rendered before and after wiring the config were byte-identical.)

## 1. Colour rule (the most important rule)
Applies to **every** coloured thing that shows a change: index cards, rank cards, the map outline, heat-grid tiles, stock lists, breadth numbers, bars, arrows.

| Value (rounded to 2 decimals) | Colour | Hex |
|---|---|---|
| > 0.00 | GREEN | `#2ED32E` (`colors.up`) |
| < 0.00 (even -0.01%) | RED | `#E0353C` (`colors.down`) |
| exactly 0.00 | GRAY | `#8d96a6` (`colors.flat`) |

Code: `sgn(x) = 1 if round(x,2)>0 else -1 if round(x,2)<0 else 0` in `build_script.py` and `Final.tsx`. `qa_check.py` verifies direction vs sign and probes the real pixels of the rendered card.
Example from the approved Video 1: ASPI +0.05% (green), S&P SL20 -0.01% (red).

## 2. Mode switch (red day / green day)
Rule (config `mode`): **green if ASPI change > 0 AND net foreign flow >= 0, otherwise red.** Mixed days (like 15 Dec: ASPI +0.05% but heavy foreign outflow) are RED. `OPS_MODE=green|red` forces a mode.

| Item | RED mode | GREEN mode |
|---|---|---|
| Accent (`acc`) | `#E0353C` | `#19E68C` |
| Card deep / edge | `#6b0d0f` / `#8a2a2e` | `#0a4a3a` / `#1fa57a` |
| Card gradient top → bottom | `#7a1014` → `#4a080a` | `#0f6a50` → `#06382c` |
| Accent RGB (glows) | `224,53,60` | `25,230,140` |
| Background glow (`bg`) | `#0a1426` (navy) | `#04231f` (deep teal) |
| Commander label colour | `#ff4a50` | `#22d3ee` (cyan) |
| Extra atmosphere | pulsing red vignette on negative hook/flow shots | pulsing green glow all the time |
| Arcs on the map | RED arcs flow OUT of Colombo (outflow) | GREEN arcs flow INTO Colombo (inflow) |
| Music | A-minor feel, 104 BPM, siren at the very start | C-major feel, 112 BPM, no siren |
| Wording | "Foreign capital is leaving. Net outflow" | "Foreign capital is flowing in. Net inflow" |

Everything else (layout, fonts, shots, voices, timings, other wording) is identical. Green mode is verified by **stills + dry-run only** (no full green video has been rendered with the final pipeline). Known quirk: the intro globe's Sri Lanka marker stays red in green mode (`acc={DOWN}` in the globe-intro call) - cosmetic; fix only via a documented design change.
Green-day excitement is **factual only** ("recorded gains", "advanced", "inflow"). Never "you could make X%", never promises.

## 3. Full palette (hex)
| Name | Hex | Used for |
|---|---|---|
| Pure black | `#000000` | page background outer |
| Deep navy | `#03050c` | radial background mid |
| Grid line | `#0f1117` | scrolling background grid (90 px, 2 px lines) |
| Blue (map/HUD) | `#4472b3` | neutral glow, corner brackets, floor grid (alpha .35), radar rings, neutral map outline |
| Ice | `#9ec3ff` | map scanlines, graticule |
| Text | `#E8EEF2` | all light text |
| Slate / slate edge | `#16181d` / `#454e5d` | neutral cards |
| Steel / flat | `#8d96a6` | secondary text, unchanged values |
| Amber | `#f2b33d` | "MARKET CLOSED", PREV CLOSE line, top-5 total |
| Operator label | `#2ED32E` | caption role label OPERATOR (and intro title) |
| Card backgrounds | up `#0f3a17→#06170a`, down `#7a1014→#3a0608`, slate `#1b1e25→#16181d`, flat `#22262e→#16181d` | card gradients (180°) |
| Card edges | up `#2a9a3a`, down `#b0303a`, flat `#6b7482`, slate `#454e5d` | 2 px borders |
| Card glows (rgba .38) | up 46,211,46 · down 224,53,60 · slate 68,114,179 · flat 120,130,145 | box-shadow 40 px |

## 4. Fonts (files in `assets/fonts/`, all SIL Open Font License, from Google Fonts)
| Role | CSS stack (config `fonts`) | Used for |
|---|---|---|
| `cap` | Michroma, Orbitron | captions (38 px), card titles, big numbers, end-card titles |
| `hud` | Orbitron | HUD labels, card tag rows, role labels (30 px, 700, letter-spacing 8) |
| `body` | 'Chakra Petch' | sector names, company names |
| `mono` | 'JetBrains Mono' | numbers in lists, footers, disclaimers, intro title |
Fonts must be installed on the rendering machine (`setup_fresh.sh` copies them to ~/.fonts). If a font is missing Chrome silently falls back and the look breaks - QA frame check will not catch it; see TROUBLESHOOTING.

## 5. Layout grid (1080 x 1920, config `layout`) - the bottom is NOT looked at
| Zone | Y (px) | Content |
|---|---|---|
| HUD bar | 58 | left: blinking dot + "CSE // OPS ROOM // DAILY BRIEFING \| SECTOR REPORT" (Orbitron 22, spacing 4); right: "MARKET CLOSED" (mono 22, amber) |
| Caption | 110 → ~300 | role label + typed caption box (max width 1000) |
| **Map (top-middle)** | 340 → 940 | Sri Lanka map 1080 x 600 with 3D tilt |
| **Card zone** | 960 → ~1550 | one card per shot, width 940 centred |
| Heat grid (Video 2) | 360 → ~1150 | replaces map |
| Disclaimer | 1590 | "NOT FINANCIAL ADVICE // DATA: CSE.LK // <date time SLT>" mono 24 |
| Progress bar | 1640 | 400 px wide, centred at x 340 |
| Corner brackets | (40,40) (1040,40) (40,1880) (1040,1880) | 60 px L-shapes, blue, alpha .6 |
Nothing important may be placed below y ≈ 1600 (phone UI covers it).

## 6. Globe, map and background
- **Intro globe (0 → 2.8 s):** orthographic globe of the world coastlines (Natural Earth 110m land, public domain) zooms from orbit into Sri Lanka: longitude 30° → 80.7°, latitude 20° → 8°, radius 330 → 330+2400 px (cubic ease-in-out over 2.6 s), centre (540,640). Fades out 2.0–2.8 s while the flat map fades in. Graticule every 15°; blue rim glow; Sri Lanka highlighted.
- **Sri Lanka map:** Natural Earth 10 m polygon (758 points, `app/src/lka.json`). Fill radial `#13213a→#070b14`, outline 4 px with 8 px glow in the *direction colour* (red outflow / green inflow / card direction) or blue when neutral. 3D tilt: rotateX 22° ± 4°·sin(0.5t), rotateZ ± 2.5°·sin(0.3t), scale 1 ± 0.04·sin(0.6t), perspective 1500, origin 50% 60%. Drop shadow copy 14 px below. Scanlines every 22 px moving 30 px/s inside the island (alpha .35). 3 dashed radar rings (radius 0.2/0.34/0.48 × 1080). Rotating radar sweep wedge (60°/s, blue alpha .08). **Colombo** pin at lon 79.86 lat 6.93: pulsing ring (period 0.83 s) + label box "COLOMBO".
- **Capital-flow arcs (hook & map shots only):** 7 quadratic curves to the map edges ([40,60],[1040,40],[30,330],[1050,250],[300,20],[800,15],[1040,520]), stroke 3.5 px with glow; drawn progressively from 2.2 s to 4.2 s of the hook (staggered 0.1 each), then a white 7 px dot travels along each (speed 0.55 /s). Direction: out = Colombo → edge (red), in = edge → Colombo (green).
- **Background:** radial gradient at (50%,32%): mode bg → `#03050c` at 45% → black at 80%; scrolling grid 12 px/s; perspective **floor grid** (rotateX 68°, 120 px cells, blue alpha .35, scrolls 60 px/s, masked fade); scanlines (2 px dark every 5 px, alpha .25); vignette (transparent at 55% → black .72); grain overlay (4–7 % white, overlay blend); frame-synchronised.

## 7. Motion rules ("constant movement")
- Camera: scale 1.03 ± 0.02·sin(0.4t) + **punch-in** 0.07 → 0 over 0.45 s (ease-out cubic) at the start of every shot; drift x 12·sin(0.27t), y 8·sin(0.21t) px.
- **Cut effect** (first 0.14 s of each shot except the first): random shake ±9 px + faint ice-blue flash (screen blend, alpha .08).
- Cards: spring (damping 16, stiffness 150) with 3D flip-in (rotateX 25° → 0, translateY 50 px → 0), first 5 frames flicker (alpha alternates .3/1), blinking status dot (10 Hz), white corner brackets.
- Captions: centred, UPPER-CASE (CSS text-transform), role label above the box (OPERATOR green / COMMANDER red-or-cyan), typewriter, finishes in min(60 % of the voice line, 0.03 s × characters); blinking block cursor; visible from line start −0.05 s to +0.55 s after the line ends.
- Bars/numbers count up with ease-out cubic (0.9–1.4 s); the ASPI line chart draws 0.3 → 2.8 s.
- Nothing is ever static for more than ~1 s.

## 8. Shot grammar (what each card type looks like)
See the two SPEC files for pixel details. Card types: `hook` (big number card), `flow` (sold/bought bars), `kpi` (index value + change + optional chart), `money` (top-5 turnover table), `breadth` (3-segment gauge), `cmd` (big pulsing words), `grid` (20 heat tiles), `rank` (sector card + gainers/decliners boxes), `end` (end card).

## 9. Copyright / originality rule (inspired-by only)
- The idea "operations room with a commander and an AI operator" is a general genre; **no frame, text, voice, music, logo, photo, layout file or recording of the reference creator (Conflictly) is used.** The reference reel (`/workspace/reels/…`, not in git) was only *measured* for general colour/pace ideas (see `REFERENCE_STYLE_ANALYSIS.md`).
- All visuals are drawn in code; map data are public domain (Natural Earth); fonts are OFL; music and SFX are generated by our own code (`make_music_sfx.py`); voices are stock neural TTS voices (no cloning of any real person).
- Do **not** reuse, download, re-upload, dub or translate anyone else's video. Do not use the reference creator's name, logo or "Conflictly" branding anywhere (title, hashtags, description).
- Every video carries "NOT FINANCIAL ADVICE" and "DATA: CSE.LK".

## 10. Wording lists (config `banned_words`, `approved_wording`)
**Approved:** recorded gains · declined · closed higher / closed lower · came under selling pressure · advanced · unchanged · outflow / inflow · top performers · decliners · "Copy, Commander." · "Yes sir." · "Yes, Commander." · "Report." · "Out."
**Banned (build fails if they appear in any caption or spoken line):** lagged, lag, crash, plunge, plummet, skyrocket, moon, guaranteed, sure profit, you will make, buy now, sell now, double your money, get rich, boom.
Also never: predictions ("will rise"), return promises ("make 40%"), advice ("you should invest"), informal slang, Sri-Lankan-unfamiliar words. Use formal, plain English familiar in Sri Lanka's financial press.
Allowed excitement on green days: facts only - e.g. "103 stocks advanced", "Net inflow: LKR 402.5M", "recorded gains".
