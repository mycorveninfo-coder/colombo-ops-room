# DESIGN V2 - LOCKED 16 Dec 2026 (no images)

Approved by the owner on 16 Dec 2026 (samples approved, with images removed). Lock: `config/v2_config.json`, SHA-256 `6ead8173f7cf9a3ca5750f984e4785d09e2bf9f49e29914770ee8fa87e3c227c` (checked by `lock_check.py`). Replaces the 15 Dec 2026 lock (5ac45b301a06). Changes need the owner's approval, a CHANGELOG entry and `python3 lock_check.py --update`.

## Rules
- **Format:** 1080x1920, **60 fps**, H.264 CRF 20 capped at 5 Mb/s, AAC 192k **stereo**. Each video under 60 s (QA 35-59.5 s).
- **No images / photo panels.** Visuals are the 3D Earth, the Sri Lanka map, the sector grid and the cards only.
- **Opening (~4 s):** black space, glowing night 3D Earth (NASA Black Marble + Blue Marble, public domain) with Sri Lanka outlined in cyan; green monospace text types on: the date ("16 DECEMBER 2026"), "OPERATIONS ROOM", then "UPDATE" (Video 2: "SECTOR UPDATE"), block cursor, faint scanlines; then a fly-in to Sri Lanka. At the end the camera pulls back to the Earth and the end card shows the logo, CSE DAILY / OPERATIONS ROOM and the next/previous video.
- **Map:** Sri Lanka close-up (NASA relief + city lights, cyan outline), island about **45 % of frame height**, horizontally centred, centre about 110 px above the vertical middle (y ~ 850), no tilt, gentle breathing only.
- **Look:** dark but brighter scenes; light rounded semi-transparent cards at the bottom: red for falls, green for rises, slate for neutral. Small 1-2 line captions at the top with role label (OPERATOR green, COMMANDER red / cyan on green days). No grid floor, no ticker. Bottom line: "CSE DAILY · NOT FINANCIAL ADVICE · DATA: CSE.LK".
- **Colours:** any rise green, any fall (even -0.01 %) red, only exactly 0.00 % gray. Red mode unless ASPI up AND net foreign >= 0.
- **Voices: two only.** OPERATOR en-US-AriaNeural +12 %, -4 Hz. COMMANDER en-US-ChristopherNeural **+2 %, -14 Hz** (deep, calm, slow). Both with a bright radio filter. No analyst.
- **Dialogue:** operator opens with "Sir, ...", reports the numbers, confirms "Yes, sir.", signs off "Yes, sir. Monitoring all sectors." Commander speaks full-sentence real orders, often echoing the fact as a question ("Pulled out? How heavy was the selling?"), and closes with the day's three facts + "Keep every counter under close watch." Never clipped labels like "Report.". Templates in config/v2_config.json "script"; data-driven, true numbers, banned words unchanged.
- **Music:** original numpy synthesis, ~122 BPM, C minor, pulsing 8th-note bass C / A-flat / B (green days C / A-flat / E-flat / B-flat), heartbeat kick, supersaw pads, tremolo strings, ticking hats, arpeggio, risers; mid/high content, true stereo. Ducks about 5 dB under speech with smooth ramps and rises to near full level in gaps. Final **-14 LUFS**, true peak <= -1.0 dBTP.
- **Content rules unchanged:** Video 1 opens with foreign money flow; simple Sri Lankan English; no advice or promised returns; Video 1 = Daily Briefing, Video 2 = Sector Report.
- **Tools:** all free and daily-automatic: edge-tts, numpy/scipy, FFmpeg, Remotion + three.js, public cse.lk data.
- **Runtime:** GitHub Actions about 48 min per daily run at 60 fps (render about 22 min per video).
