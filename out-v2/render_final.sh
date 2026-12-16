#!/usr/bin/env bash
# renders the two design-v2 FINAL videos (no images) from app/src/v2_*.json + the approved audio_d mixes
set -uo pipefail
cd /workspace/cse-ops-room
mkdir -p out-v2/work
( cd app && npx remotion bundle src/v2_index.tsx --out-dir=../bundle_v2 --log=error ) || exit 1
for n in video1_briefing video2_sector_report; do
  S=$(date +%s)
  ( cd app && npx remotion render ../bundle_v2 OPSV2 ../out-v2/work/final_$n.silent.mp4 --props=src/v2_$n.json --codec=h264 --crf=14 --concurrency=8 --gl=swangle --muted --log=error ) > out-v2/work/render_final_$n.log 2>&1
  echo "$n RENDER_SECONDS $(( $(date +%s)-S ))" >> out-v2/work/times_final.txt
  ./venv/bin/python encode_final_v2.py out-v2/work/final_$n.silent.mp4 audio_d/v2_$n.mix.wav out-v2/${n}_v2_final.mp4 >/dev/null
  ./venv/bin/python qa_check_v2.py out-v2/${n}_v2_final.mp4 $n > out-v2/${n}_v2_final.qa.txt || true
done
echo ALLDONE >> out-v2/work/times_final.txt
