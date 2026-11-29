#!/bin/bash
# waits for render_cure2.sh, burns cap_ep2.ass -> cure-series/ep2/cure_ep2_final.mp4 and _720.mp4
cd "$(dirname "$0")/.."
until grep -q "EXIT" out/cure2_render.log; do sleep 30; done
grep -q "EXIT 0" out/cure2_render.log || { echo "RENDER FAILED" > out/cure2_post.log; exit 1; }
E=../../cure-series/ep2
ffmpeg -v error -y -i out/cure_ep2_raw.mp4 -vf "ass=$E/cap_ep2.ass:fontsdir=/home/user/Cloud-/tools/fonts" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a copy $E/cure_ep2_final.mp4
ffmpeg -v error -y -i $E/cure_ep2_final.mp4 -vf scale=720:1280 -c:v libx264 -profile:v main -level 3.1 -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -ar 44100 -movflags +faststart $E/cure_ep2_720.mp4
echo POSTDONE > out/cure2_post.log
