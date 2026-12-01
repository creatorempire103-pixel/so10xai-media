#!/usr/bin/env bash
# Normalise any raw clip to the template's canvas: 1080x1920, 30fps, -14 LUFS.
# usage: prep.sh <in.mp4> <out.mp4> [start_sec] [duration_sec]
set -euo pipefail
in="$1"; out="$2"; ss="${3:-0}"; dur="${4:-}"
t=(); [ -n "$dur" ] && t=(-t "$dur")
ffmpeg -hide_banner -loglevel error -y -ss "$ss" "${t[@]}" -i "$in" \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=contrast=1.05:saturation=1.05,unsharp=5:5:0.5" \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 "$out"
echo "wrote $out"
