#!/usr/bin/env bash
# Render chosen frames and tile them with the Instagram Reels unsafe zones shaded red, for a visual check.
# Usage: preview.sh <workdir> <out.png> frame1 frame2 ...
set -e; W=$1; P=$2; shift 2; D=$(cd "$(dirname "$0")" && pwd); rm -rf "$W/prev"
for i in "$@"; do node "$D/render.js" "$W" $i $i prev & done; wait
ffmpeg -v error -y -pattern_type glob -i "$W/prev/*.jpg" -vf "drawbox=x=0:y=0:w=1072:h=220:color=red@0.25:t=fill,drawbox=x=0:y=1500:w=1072:h=420:color=red@0.25:t=fill,drawbox=x=0:y=0:w=60:h=1920:color=red@0.25:t=fill,drawbox=x=952:y=0:w=120:h=1920:color=red@0.25:t=fill,scale=300:-1,tile=$#x1" -frames:v 1 "$P"
