cd /workspace/cse-ops-room/app
for n in green_mode_preview video1_briefing_draft video2_sectors_draft; do
  npx remotion render src/draft_index.tsx DRAFT ../out-draft/$n.silent.mp4 --props=src/$n.json --codec=h264 --crf=26 --scale=0.75 --concurrency=8 --muted --log=error > ../out-draft/$n.render.log 2>&1
  ffmpeg -v error -y -i ../out-draft/$n.silent.mp4 -i ../audio_d/$n.mix.wav -map 0:v -map 1:a -vf scale=720:1280 -c:v libx264 -crf 25 -preset fast -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 128k -shortest ../out-draft/$n.mp4
  echo done $n >> ../out-draft/progress.txt
done
