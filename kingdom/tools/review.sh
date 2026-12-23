#!/usr/bin/env bash
# All six cameras of one stage, two at a time, plus one contact sheet.
# tools/review.sh <folder> [sample|final] [extra shot.mjs options]
set -e
cd "$(dirname "$0")/.."
out=${1:?folder}; set=${2:-sample}; shift; shift || true
if [ "$set" = sample ]; then v=(s_hero s_bridge s_court s_down s_alley s_up); else v=(hero bridge courtyard down street up); fi
mkdir -p "$out"
for i in 0 2 4; do
  node tools/shot.mjs --shots "${v[$i]},${v[$((i+1))]}" --out "$out" --size 1920x1080 --q high "$@" &
done
wait
node tools/sheet.mjs "$out/sheet.jpg" $(for x in "${v[@]}"; do ls "$out/$x".{png,jpg} 2>/dev/null | head -1; done) --cols 2 --width 960
