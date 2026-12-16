#!/usr/bin/env bash
# sync_public_v2.sh - copies the committed design-v2 assets (NASA Earth/map textures, logo) into app/public (Remotion's static folder). Safe to re-run.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; cd "$ROOT"
mkdir -p app/public/tex app/public/brand
cp -u assets/earth/*.jpg app/public/tex/
cp -u assets/brand/logo.jpg app/public/brand/logo.jpg
echo "public assets synced: $(ls app/public/tex | wc -l) textures"
