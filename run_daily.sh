#!/usr/bin/env bash
# run_daily.sh - ONE command produces today's two videos. Zero-cost tools only. See docs/PIPELINE_RUNBOOK.md.
#   ./run_daily.sh                      full run (fetch -> script -> voices -> music -> mix -> render -> encode -> QA)
#   SKIP_FETCH=1 ./run_daily.sh         reuse the data already in data_live/ (no network to cse.lk)
#   DRY_RUN=1 SKIP_FETCH=1 ./run_daily.sh   data check + script/timeline/voices only, NO render (safe test)
#   ALLOW_STALE=1 ...                   accept data that is not from today (testing only)
#   OPS_MODE=red|green ...              force the colour mode (normally automatic from the data)
#   RENDER_CONCURRENCY=4 ...            override render threads (speed/memory only; picture unchanged)
#   DESIGN=v1 ...                       old 15 Dec design (default is v2, the 16 Dec redesign)
# Exit codes: 0 ok | 3 no trading day (no video, this is NORMAL on weekends/holidays) | 4 market still open | 5 invalid data | 1 other failure / QA fail
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; cd "$ROOT"
DATA="${DATA_DIR:-$ROOT/data_live}"; OUTDIR="${OUT_DIR:-$ROOT/daily_output}"; PY="$ROOT/venv/bin/python"
NAMES="video1_briefing video2_sector_report"
log(){ echo "[$(date '+%F %T %Z')] (+${SECONDS}s) $*"; }

log "0/8 lock check (style/voice/wording must match the approved lock)"
if [ "${LOCK_OVERRIDE:-0}" != "1" ]; then "$PY" lock_check.py; fi

if [ "${SKIP_FETCH:-0}" != "1" ]; then
  log "1/8 fetch CSE data -> $DATA"
  "$PY" fetch_data.py "$DATA" && "$PY" fetch_turnover.py "$DATA"
else log "1/8 fetch skipped (SKIP_FETCH=1)"; fi

log "1b/8 date check: every source must be dated on the trading date; wait for the foreign-flow row (dailyMarketSummery) if CSE has not published it yet"
"$PY" check_dates.py "$DATA" --wait

log "2/8 data sanity + trading-day check"
set +e; "$PY" check_data.py "$DATA"; RC=$?; set -e
if [ $RC -ne 0 ]; then log "STOP (exit $RC) - no video will be made today."; exit $RC; fi

DESIGN="${DESIGN:-v2}"
if [ "$DESIGN" = "v2" ]; then
  # ---------------- DESIGN V2 (approved redesign, 16 Dec 2026): 3D Earth, big island, 2 voices, new music ----------------
  log "3/8 [v2] build scripts, timelines and voices (edge-tts)"
  for v in v1 v2; do "$PY" build_script_v2.py $v "$DATA" auto; done
  if [ "${DRY_RUN:-0}" = "1" ]; then log "DRY RUN finished: scripts/timelines/voices built, nothing rendered."; exit 0; fi
  log "4/8 [v2] music + sfx + voice + ducked mix (-14 LUFS, true peak <= -1 dBTP)"
  for n in $NAMES; do "$PY" make_audio_v2.py v2_$n; done
  log "5/8 [v2] sync assets + bundle the video project"
  ./sync_public_v2.sh
  ( cd app && npx remotion bundle src/v2_index.tsx --out-dir="$ROOT/bundle_v2" --log=error )
  DAY="$("$PY" - <<'PYEOF'
import json,datetime as dt
d=json.load(open("app/src/v2_video1_briefing.json"))["asOf"]
print(dt.datetime.strptime(d.split(" SLT")[0].title(),"%d %b %Y %H:%M").strftime("%Y-%m-%d"))
PYEOF
)"
  mkdir -p "$OUTDIR/work"
  CONC="${RENDER_CONCURRENCY:-$("$PY" -c "import json;print(json.load(open('config/v2_config.json'))['render']['concurrency'])")}"
  # step2 readability: render once at CRF 18 (config render.crf 14 gave ~45 MB files, over the 40 MB QA limit); the final step copies this video, no second compression.
  CRF="${RENDER_CRF:-18}"
  GL="$("$PY" -c "import json;print(json.load(open('config/v2_config.json'))['render']['gl'])")"
  log "6/8 [v2] render (1080x1920, concurrency $CONC, gl $GL) for $DAY"
  for n in $NAMES; do
    ( cd app && npx remotion render "$ROOT/bundle_v2" OPSV2 "$OUTDIR/work/$n.silent.mp4" --props=src/v2_$n.json --codec=h264 --crf=$CRF --concurrency=$CONC --gl=$GL --muted --image-format=png --color-space=bt709 --log=error )
    log "   rendered $n"
  done
  log "7/8 [v2] encode final files (H.264 <= 5 Mb/s + AAC stereo)"
  for n in $NAMES; do "$PY" encode_final_v2.py "$OUTDIR/work/$n.silent.mp4" "audio_d/v2_$n.mix.wav" "$OUTDIR/${DAY}_$n.mp4" >/dev/null; done
  rm -rf "$OUTDIR/work"
  log "8/8 [v2] QA gate (incl. data-date re-check against the data snapshot)"
  FAILED=0
  mkdir -p "$OUTDIR/${DAY}_data" && cp "$DATA"/*.json "$OUTDIR/${DAY}_data/"
  for n in $NAMES; do
    cp "app/src/v2_$n.json" "$OUTDIR/${DAY}_$n.timeline.json"
    if ! DATA_DIR="$OUTDIR/${DAY}_data" "$PY" qa_check_v2.py "$OUTDIR/${DAY}_$n.mp4" $n | tee "$OUTDIR/${DAY}_$n.qa.txt"; then mv -f "$OUTDIR/${DAY}_$n.mp4" "$OUTDIR/${DAY}_$n.FAILED_QA.mp4"; FAILED=1; fi
  done
  ls -la "$OUTDIR"
  if [ $FAILED -ne 0 ]; then log "QA FAILED - do not publish. See docs/TROUBLESHOOTING.md"; exit 1; fi
  log "DONE: $OUTDIR/${DAY}_video1_briefing.mp4 and ${DAY}_video2_sector_report.mp4"
  exit 0
fi
# ---------------- OLD DESIGN (DESIGN=v1, locked 15 Dec 2026) ----------------
log "3/8 build scripts, timelines and voices (edge-tts)"
for v in v1 v2; do "$PY" build_script.py $v "$DATA" auto; done
if [ "${DRY_RUN:-0}" = "1" ]; then log "DRY RUN finished: scripts/timelines/voices built, nothing rendered."; exit 0; fi

log "4/8 music + sfx + voice track + mix (-15 LUFS)"
for n in $NAMES; do "$PY" make_music_sfx.py $n; "$PY" make_voice_track.py $n; "$PY" mix_master.py $n >/dev/null; done

log "5/8 bundle the video project"
( cd app && npx remotion bundle src/final_index.tsx --out-dir="$ROOT/bundle_final" --log=error )

DAY="$("$PY" - <<'PYEOF'
import json,datetime as dt
d=json.load(open("app/src/video1_briefing.json"))["asOf"]
print(dt.datetime.strptime(d.split(" SLT")[0].title(),"%d %b %Y %H:%M").strftime("%Y-%m-%d"))
PYEOF
)"
mkdir -p "$OUTDIR/work"; CONC="${RENDER_CONCURRENCY:-$("$PY" -c "import json;print(json.load(open('config/locked_config.json'))['render']['concurrency'])")}"; CRF="$("$PY" -c "import json;print(json.load(open('config/locked_config.json'))['render']['crf'])")"
log "6/8 render (1080x1920, concurrency $CONC, crf $CRF) for $DAY"
for n in $NAMES; do
  ( cd app && npx remotion render "$ROOT/bundle_final" FINAL "$OUTDIR/work/$n.silent.mp4" --props=src/$n.json --codec=h264 --crf=$CRF --concurrency=$CONC --muted --log=error )
done
log "7/8 encode final files (H.264 + AAC)"
for n in $NAMES; do "$PY" encode_final.py "$OUTDIR/work/$n.silent.mp4" "audio_d/$n.mix.wav" "$OUTDIR/${DAY}_$n.mp4" >/dev/null; done
rm -rf "$OUTDIR/work"
log "8/8 QA gate"
FAILED=0
for n in $NAMES; do
  if ! "$PY" qa_check.py "$OUTDIR/${DAY}_$n.mp4" $n | tee "$OUTDIR/${DAY}_$n.qa.txt"; then mv "$OUTDIR/${DAY}_$n.mp4" "$OUTDIR/${DAY}_$n.FAILED_QA.mp4"; FAILED=1; fi
  cp "app/src/$n.json" "$OUTDIR/${DAY}_$n.timeline.json"
done
ls -la "$OUTDIR"
if [ $FAILED -ne 0 ]; then log "QA FAILED - do not publish. See docs/TROUBLESHOOTING.md"; exit 1; fi
log "DONE: $OUTDIR/${DAY}_video1_briefing.mp4 and ${DAY}_video2_sector_report.mp4"
