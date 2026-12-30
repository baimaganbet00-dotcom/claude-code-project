#!/usr/bin/env bash
# Render all frames in 4 parallel workers, then encode with original voice + quiet SFX.
# Usage: finish.sh <workdir> <output.mp4>   (expects overlay.html, frames/, base.mp4, sfx.wav in workdir)
set -e; W=$1; O=$2; D=$(cd "$(dirname "$0")" && pwd); N=$(ls "$W/frames" | wc -l); q=$(( (N+3)/4 ))
rm -rf "$W/out"
for k in 0 1 2 3; do s=$((k*q+1)); e=$(( (k+1)*q )); [ $e -gt $N ] && e=$N; node "$D/render.js" "$W" $s $e out & done; wait
mkdir -p "$(dirname "$O")"
ffmpeg -v error -y -framerate 30 -i "$W/out/%05d.jpg" -i "$W/base.mp4" -i "$W/sfx.wav" \
 -filter_complex "[1:a]aresample=48000[v];[v][2:a]amix=inputs=2:duration=first:normalize=0[a]" \
 -map 0:v -map "[a]" -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -vf "scale=1080:1920:flags=lanczos,setsar=1" \
 -c:a aac -b:a 192k -movflags +faststart -shortest "$O"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$O"
