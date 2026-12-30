#!/usr/bin/env bash
# Concatenate clips (in the order given) into base.mp4 at 30fps 1072x1920-ish, extract frames + per-clip WAVs.
# Usage: prep.sh <workdir> clip1.mp4 clip2.mp4 ...   Prints each clip's start offset and the total length.
set -e; W=$1; shift; mkdir -p "$W/frames" "$W/audio"; n=$#; i=0; ins=(); fc=""; off=0
for f in "$@"; do
  ins+=(-i "$f"); d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  echo "clip $((i+1)) offset=$off dur=$d  $(basename "$f")"; off=$(python3 -c "print(round($off+$d,4))")
  ffmpeg -v error -y -i "$f" -vn -ac 1 -ar 16000 "$W/audio/a$((i+1)).wav"
  fc+="[$i:v]fps=30,scale=1072:1920:force_original_aspect_ratio=increase,crop=1072:1920,setsar=1[v$i];"; i=$((i+1))
done
for ((k=0;k<n;k++)); do fc+="[v$k][$k:a]"; done; fc+="concat=n=$n:v=1:a=1[v][a]"
ffmpeg -v error -y "${ins[@]}" -filter_complex "$fc" -map "[v]" -map "[a]" -c:v libx264 -crf 14 -preset fast -c:a aac -b:a 192k "$W/base.mp4"
rm -f "$W"/frames/*.jpg; ffmpeg -v error -i "$W/base.mp4" -q:v 2 "$W/frames/%05d.jpg"
echo "total=$off frames=$(ls "$W/frames" | wc -l)"
