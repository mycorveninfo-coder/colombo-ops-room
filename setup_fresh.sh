#!/usr/bin/env bash
# setup_fresh.sh - builds everything this project needs on a fresh Debian/Ubuntu x86-64 machine (also works on a GitHub Actions ubuntu runner).
# Idempotent. Needs sudo for apt. Pinned versions: see docs/PIPELINE_RUNBOOK.md.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; cd "$ROOT"
sudo apt-get update -y
sudo apt-get install -y ffmpeg python3 python3-venv fontconfig curl ca-certificates libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64 || sudo apt-get install -y libasound2
# Node 24 (pinned major). On a runner use actions/setup-node@v4 with node-version: 24 instead.
if ! node -v 2>/dev/null | grep -q '^v24'; then curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash - && sudo apt-get install -y nodejs; fi
# Fonts used by the video (Google Fonts, SIL Open Font License) -> user font dir
mkdir -p "$HOME/.fonts" && cp -r assets/fonts/*.ttf "$HOME/.fonts/" && fc-cache -f
# Python venv with pinned packages
python3 -m venv venv && ./venv/bin/pip install --no-cache-dir -r requirements.txt
# Node deps (exact versions from package-lock.json) + Remotion's headless Chrome
( cd app && npm ci --no-audit --no-fund && npx remotion browser ensure )
# Natural Earth land/coast geometry is committed (app/src/land.json, lka.json). Sector map is built on the first fetch.
echo "SETUP OK. Next: ./run_daily.sh   (dry test first:  DRY_RUN=1 ./run_daily.sh)"
