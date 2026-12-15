# Conflictly "Operations Room" ep.226 — measured style notes
Source: /workspace/reels/instagram_DfSexoWoioD.mp4 (1080x1920, VP9 60 fps, 69.5 s, AAC 44.1 kHz stereo). Frames: ref/f_*.png (1 fps), ref/sheet_1-2.png, ref/full_*.png.

## Palette (median-cut quantisation of full-res frames + pixel masks)
| Role | Hex | Notes |
|---|---|---|
| Background | #000000 (62% of frame) / #03050c deep navy | near-pure black, space around globe |
| Grid / map land | #0f1117, #15151a, #26282e, #313336 | dark slate terrain in close-up map shots |
| Role label (OPERATOR / ANALYST) | #2ED32E (measured avg 46,211,46) | bright terminal green, small spaced caps |
| Role label (COMMANDER) | red, ~#E0353C | red = authority/alert |
| Caption text | #E8EEF2-ish white on black box | uppercase, wide extended techno face |
| "BREAKING" card | fill #6b0d0f / #66090b, edge ~#8a2a2e (137,41,47), dark #1a070b | red = threat / breaking |
| "INTEL UPDATE" card | fill #16181d / #101116, edge #454e5d, text #646e7e | neutral slate = information |
| Globe atmosphere rim | #4472b3 (68,114,179) | cold blue glow |
| Highlighted country | white outline + flag pin, lit lighter grey fill | one country lit at a time |
| Intro title | #2ED32E monospaced, date in white | "03/11/2026 / OPERATIONS ROOM / UPDATE" typed on |

## Typography
- Captions: uppercase, wide extended sans (Michroma/Eurostile-like), ~32-36 px at 1080 wide, centred at top (y ≈ 12-20%), black background box.
- Role tag above caption: tiny bold green/red caps with wide tracking.
- Cards: small mono tag line ("● BREAKING", "● INTEL UPDATE"), a rule, big flag + wide-caps country name, a one-line sentence-case summary, a footer in tiny mono ("CONFLICTLY // OPS ROOM ... 01:23").
- Intro: monospaced green terminal text typed on.

## Layout / HUD
- Top band: role + caption. Middle: globe/map (hero). Lower middle: one card (red or slate) plus a photo tile under it. Bottom: thin white progress line (~40% width, centred). Lots of black negative space.

## Motion & pacing
- Camera never stops: slow globe rotation, then fly-in zooms from orbit to country-level map (~23 s, ~30 s, ~46 s), slow drift on maps.
- Highlight: country outline lights, circular "lens" zoom on Latvia; flag pins pop.
- Cards slide/fade up with a brief flicker; captions change per voice line (about every 2-5 s); the visual "scene" (map + card) holds ~8-12 s while 2-4 lines play over it.
- Transitions: hard cuts with short glitch/flash, plus zoom-through-globe moves. Final ~14 s = app promo (red phone render).

## Audio
- Music bed is continuous (silencedetect at -35 dB found no gaps): dark, pulsing synth bed. Loudness -18.3 LUFS integrated, LRA only 2.3 LU (heavily compressed, constant pressure), true peak -2.3 dBTP.
- Voices: pitch tracking shows a ~190-250 Hz voice (operator, female-range, calm) alternating with a ~100-125 Hz voice (commander, deep male). Analyst lines sit in between. Voices are dry-ish, close, radio-clean (band-limited, compressed), never slowed.
- Structure: Operator reports -> Commander short question/order -> Analyst context -> Operator "Yes, sir. Monitoring all sectors." sign-off. SFX: whooshes/booms on scene changes, UI blips.

## Applied to CSE version (what we kept / changed)
- Kept: black/navy bg, green operator / red commander tags, red = falling/outflow/alert, green = rising, slate = neutral info, blue glow for the map, typed uppercase captions, card grammar, constant drift + zoom punches + glitch cuts, scanlines, compressed music bed, sign-off line.
- Changed: Sri Lanka map (Natural Earth, public domain) instead of a globe; charts/heat grid/ticker cards instead of photos; English script; original code-synthesised music & SFX; edge-tts voices (no cloning).
