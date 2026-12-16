# Design v2 (branch redesign-v2) - SAMPLE, waiting for the owner's approval

Agreed with the owner on 16 Dec 2026 after comparing our videos with the reference "operations room" reels.
Supersedes the 15 Dec visual lock (hash 5ac45b301a06) **once approved**. Until then main is unchanged.

## What changed
| Area | v1 (15 Dec lock) | v2 |
|---|---|---|
| Opening | tiny globe, busy screen at 1 s | night 3D Earth (NASA Black Marble), green typed "DATE / OPERATIONS ROOM / UPDATE" (V2: "SECTOR UPDATE"), block cursor, scanlines, then a fly-in to Sri Lanka |
| Voices | operator + fast commander (+18 %, -6 Hz) | **two voices only**: operator Aria (+12 %, -4 Hz) and commander Christopher **+2 %, -14 Hz** (deep, calm), brighter radio filter (low-pass 9-9.5 kHz + presence/high shelf) |
| Commander | clipped labels ("Market breadth.") | full-sentence orders, echo questions ("Pulled out? How heavy was the selling?"), closes with 3 facts + "Keep every counter under close watch." |
| Operator | | opens with "Sir, ...", confirms "Yes, sir.", signs off "Yes, sir. Monitoring all sectors." |
| Music | quiet, mono, mostly sub-bass | original numpy synth, 122 BPM, C minor, 8th-note bass C / A-flat / B (green days C / A-flat / E-flat / B-flat), heartbeat kick, supersaw pads, tremolo strings, ticking hats, arpeggio, risers; true stereo; ducks smoothly 5 dB under speech (about 6.5 LU under the voice) and comes back up in gaps |
| Loudness | -15 LUFS | **-14 LUFS**, true peak <= -1.0 dBTP (limiter at 4x oversampling, ceiling -1.6 dBFS) |
| Map | small tilted outline, about 28 % of height | NASA relief + city-light close-up with cyan outline, **island 45 % of frame height**, centre at y = 850 (110 px above the middle), no tilt |
| Look | flat, dark, square HUD cards, grid floor, ticker | 3D Earth fly-in/out, brighter, light rounded semi-transparent cards (red falls / green rises / slate neutral), small 1-2 line captions, no grid floor or ticker |
| Images | none | 29 illustrative images (assets/images, see LICENSES.md) in framed panels with a slow Ken Burns move, auto-picked by topic and sector (images.json) |
| Quality | 30 fps, 1.85 Mb/s cap | **60 fps**, H.264 CRF 20 capped at **5 Mb/s**, AAC 192k stereo |

## Files
- config/v2_config.json (+ v2_config.sha256): wording templates, voices, timing, audio, encode, style.
- build_script_v2.py: data -> script (templates), edge-tts voices, scenes, timeline; drops optional lines / shortens beats so each video stays under 59.5 s.
- make_audio_v2.py: music + SFX + voice + ducked mix + loudness/true-peak master.
- app/src/V2.tsx, app/src/v2_index.tsx: Remotion composition OPSV2 (three.js globe, rendered with --gl=swangle).
- sync_public_v2.sh: copies assets/ into app/public before bundling.
- encode_final_v2.py, qa_check_v2.py (adds fps, stereo, music-in-gaps check, card colour vs sign).
- run_daily.sh: DESIGN=v2 is the default on this branch; DESIGN=v1 runs the old locked design.

## Everything daily is made by free tools
edge-tts voices, numpy/scipy music and SFX, FFmpeg, Remotion + three.js, public cse.lk data. The only AI-made content is the fixed one-time image library (and no audio/video/script is AI-generated).

## Speed
Local box (8 vCPU): see CHANGELOG for measured times. GitHub runner (4 vCPU) estimate: about 2x the local time.
If the daily run becomes too slow, set video.fps to 30 in config/v2_config.json (documented design change) - this halves render time.
