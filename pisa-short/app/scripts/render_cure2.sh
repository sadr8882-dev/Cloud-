#!/bin/bash
# Renders "30 DAYS TO CURE" episode 2 in 150-frame chunks, 4 at a time (resumable, each chunk retried once on a hang),
# joins them and muxes cure-series/ep2/audio/mix.wav -> out/cure_ep2_raw.mp4
cd "$(dirname "$0")/.."
DIR=out/c2chunks; TOTAL=2130
export TMPDIR=$PWD/.remotion-tmp DIR TOTAL; mkdir -p $TMPDIR $DIR
one() { a=$1; b=$((a+149)); ((b>=TOTAL)) && b=$((TOTAL-1)); f=$DIR/c_$(printf %04d $a).mp4; [ -s "$f" ] && return
  for try in 1 2; do
    echo "chunk $a start (try $try) $(date +%T)"
    timeout 2400 npx remotion render src/index.ts CureEp2 "$f.tmp.mp4" --frames=$a-$b --scale=1 --concurrency=1 --codec=h264 --crf=16 \
      --props='{"part":1,"post":{"msaa":4,"shadow":2048,"dpr":0.6667}}' --gl=swangle \
      --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --log=error --timeout=300000 \
      > $DIR/log_$a.txt 2>&1 && mv "$f.tmp.mp4" "$f" && { echo "chunk $a done $(date +%T)"; return; }
    echo "chunk $a failed (try $try)"
  done; }
export -f one
seq 0 150 $((TOTAL-1)) | xargs -P4 -I{} bash -c 'one {}'
n=$(ls $DIR/c_*.mp4 | wc -l); [ $n -eq $(( (TOTAL+149)/150 )) ] || { echo "EXIT 1 ($n chunks)"; exit 1; }
ls $DIR/c_*.mp4 | sed "s|^$DIR/|file '|; s/$/'/" > $DIR/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $DIR/list.txt -i ../../cure-series/ep2/audio/mix.wav -map 0:v:0 -map 1:a:0 -vf fps=30 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -t $(echo "$TOTAL/30" | bc -l) out/cure_ep2_raw.mp4
echo "DONE $(date +%T)"; echo "EXIT 0"
