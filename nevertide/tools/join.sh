#!/usr/bin/env bash
# Frames of the five shots + soundtrack -> one MP4.  tools/join.sh FRAMES_DIR SOUND.wav OUT.mp4   (FRAMES_DIR/s1 .. s5 hold NNNN.png, film frame numbers)
# Each shot is cleaned on its own, so nothing is averaged across a cut; then enlarged to 1920x804.
set -euo pipefail; D="$1"; WAV="$2"; OUT="$3"; T="$(mktemp -d)"; trap 'rm -rf "${T:?}"' EXIT
start=(0 0 144 288 408 552); count=(0 144 144 120 144 168)
for s in 1 2 3 4 5; do n=$(find "$D/s$s" -name '[0-9]*.png' | wc -l); [ "$n" = "${count[$s]}" ] || { echo "shot $s has $n of ${count[$s]} frames"; exit 1; }; done
for s in 1 2 3 4 5; do ffmpeg -v error -y -framerate 24 -start_number "${start[$s]}" -i "$D/s$s/%04d.png" -vf "format=gbrp16le,${CLEAN:-hqdn3d=1.2:1.2:5:5},scale=1920:804:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,${SHARP:-cas=0.35},format=yuv444p10le" -c:v libx264 -qp 0 -preset ultrafast "$T/$s.mkv" & done; wait
for s in 1 2 3 4 5; do echo "file '$T/$s.mkv'"; done > "$T/list"
ffmpeg -v error -y -f concat -safe 0 -i "$T/list" -i "$WAV" -map 0:v -map 1:a -vf "format=yuv420p" -c:v libx264 -preset slow -crf "${CRF:-14}" -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -t 30 -movflags +faststart "$OUT"
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,nb_read_frames,duration -of default=nw=1 "$OUT"; ls -la "$OUT"
