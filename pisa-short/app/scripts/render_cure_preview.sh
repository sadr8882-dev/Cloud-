#!/bin/bash
# Animated preview of "30 DAYS TO CURE ep1": 4 parallel 120-frame chunks, joined to out/cure_preview.mp4 (silent)
cd "$(dirname "$0")/.."
export TMPDIR=$PWD/.remotion-tmp; mkdir -p $TMPDIR out/cpchunks; rm -f out/cpchunks/*
one() { a=$1; b=$((a+149));
  npx remotion render src/index.ts CureEp1 out/cpchunks/c_$(printf %04d $a).mp4 --frames=$a-$b --scale=1 --concurrency=1 --codec=h264 --crf=18 \
  --props='{"part":1,"post":{"msaa":4,"shadow":2048,"dpr":0.6667}}' --gl=swangle --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell \
  --log=error --timeout=300000 > out/cpchunks/log_$a.txt 2>&1 && echo "chunk $a done $(date +%T)" || echo "chunk $a FAILED"; }
export -f one
seq 0 150 599 | xargs -P4 -I{} bash -c 'one {}'
(cd out/cpchunks && ls c_*.mp4 | sed "s/.*/file '&'/" > list.txt)
ffmpeg -v error -y -f concat -safe 0 -i out/cpchunks/list.txt -vf fps=30,scale=720:1280 -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart out/cure_preview.mp4 && echo "EXIT 0" || echo "EXIT 1"
