#!/bin/sh
# Usage: tools/add_music.sh in.mp4 out.mp4
# Mixes the quiet 30 s background track (looped) under the video's voice. Video stream is copied.
set -eu
D=$(cd "$(dirname "$0")/.." && pwd)
ffmpeg -y -i "$1" -stream_loop -1 -i "$D/assets/bgm30_quiet.wav" \
  -filter_complex "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$2"
