#!/usr/bin/env bash
# Assemble the 24 s vertical short (1080x1920, 24 fps) from a blender_scene.py render folder.
#
#   ./build_video.sh <render_dir> <output.mp4> [CTA_WORD]
#
# Timeline (mirrors the reference edit):
#   0.0– 2.5  intro: main shot + "Claude + Blender" badge
#   2.5–11.3  8 build stages x 1.1 s: Model, Color, Texture, Materials, Sky, Lights, Air, Rain
#  11.3–15.5  insert: crows on the wires against the sunset
#  15.5–24.0  finale: main shot, "Comment <WORD>" call to action from 19.0
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DIR="$(cd "${1:-./output}" && pwd)"
OUT="${2:-./alley_short.mp4}"
WORD="${3:-FOLDER}"
FPS=24
STAGE=1.1
command -v ffmpeg >/dev/null || { echo 'FFmpeg is required.' >&2; exit 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

python3 "$HERE/make_overlays.py" "$DIR" "$TMP/ov" --cta-word "$WORD" >/dev/null
NA=$(ls "$DIR"/frames_A/*.png | wc -l)
NB=$(ls "$DIR"/frames_B/*.png | wc -l)
ENC=(-c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p -r $FPS)
SCALE="scale=1080:1920:flags=lanczos"
GRADE="eq=contrast=1.03:saturation=1.04"

# intro: first 2.5 s of the main shot + badge (fades in/out)
ffmpeg -loglevel error -y -framerate $FPS -i "$DIR/frames_A/%04d.png" -loop 1 -i "$TMP/ov/badge.png" -filter_complex \
  "[0]$SCALE,$GRADE,trim=duration=2.5,setpts=PTS-STARTPTS[v];[1]format=rgba,trim=duration=2.5,fade=in:st=0.15:d=0.35:alpha=1,fade=out:st=2.05:d=0.3:alpha=1[o];[v][o]overlay=shortest=1,fade=in:st=0:d=0.4,fade=out:st=2.3:d=0.2:color=white" \
  "${ENC[@]}" "$TMP/s0.mp4"

# stages: still + slow push-in + UI
for k in 1 2 3 4 5 6 7 8; do
  FX=""; [ $k = 1 ] && FX=",fade=in:st=0:d=0.2:color=white"; [ $k = 8 ] && FX=",fade=out:st=0.95:d=0.15"
  ffmpeg -loglevel error -y -loop 1 -framerate $FPS -t $STAGE -i "$DIR/stage_$k.png" -loop 1 -t $STAGE -i "$TMP/ov/stage_$k.png" -filter_complex \
    "[0]$SCALE,scale=w='trunc(1080*(1.02+0.025*t/$STAGE)/2)*2':h=-2:eval=frame,crop=1080:1920,$GRADE[v];[v][1]overlay$FX,format=yuv420p" \
    "${ENC[@]}" -t $STAGE "$TMP/st$k.mp4"
done

# crow insert
LB=$(awk -v n="$NB" -v f=$FPS 'BEGIN{printf "%.4f", n/f}')
ffmpeg -loglevel error -y -framerate $FPS -i "$DIR/frames_B/%04d.png" -vf "$SCALE,$GRADE,fade=in:st=0:d=0.3,fade=out:st=$(awk -v l="$LB" 'BEGIN{print l-0.3}'):d=0.3" "${ENC[@]}" "$TMP/s9.mp4"

# finale + CTA
LA=$(awk -v n="$NA" -v f=$FPS 'BEGIN{printf "%.4f", n/f}')
ffmpeg -loglevel error -y -framerate $FPS -i "$DIR/frames_A/%04d.png" -loop 1 -i "$TMP/ov/cta.png" -filter_complex \
  "[0]$SCALE,$GRADE[v];[1]format=rgba,trim=duration=$LA,fade=in:st=3.5:d=0.35:alpha=1[o];[v][o]overlay=shortest=1,fade=in:st=0:d=0.3,fade=out:st=$(awk -v l="$LA" 'BEGIN{print l-0.6}'):d=0.6" \
  "${ENC[@]}" "$TMP/s10.mp4"

# chain: plain concat (fades are baked into the clips; stage changes are hard cuts like the reference)
CLIPS=("$TMP/s0.mp4" "$TMP/st1.mp4" "$TMP/st2.mp4" "$TMP/st3.mp4" "$TMP/st4.mp4" "$TMP/st5.mp4" "$TMP/st6.mp4" "$TMP/st7.mp4" "$TMP/st8.mp4" "$TMP/s9.mp4" "$TMP/s10.mp4")
IN=(); FC=""; i=0
for c in "${CLIPS[@]}"; do IN+=(-i "$c"); FC+="[$i:v]scale=1080:1920,setsar=1,fps=$FPS,format=yuv420p[c$i];"; i=$((i+1)); done
for j in $(seq 0 $((i-1))); do FC+="[c$j]"; done
FC+="concat=n=${#CLIPS[@]}:v=1:a=0"
TOTAL=0
for c in "${CLIPS[@]}"; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$c")
  TOTAL=$(awk -v a="$TOTAL" -v b="$d" 'BEGIN{printf "%.4f", a+b}')
done
prev=""

# soundtrack: synthesized rain + soft minor pad (no licensed music)
AF="anoisesrc=color=pink:amplitude=0.45:sample_rate=48000:seed=7,highpass=f=350,lowpass=f=8500[rain];"
AF+="anoisesrc=color=brown:amplitude=0.5:sample_rate=48000:seed=3,lowpass=f=160,volume=0.6[rumble];"
AF+="aevalsrc='0.05*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*0.2*t))+0.04*sin(2*PI*130.81*t)+0.035*sin(2*PI*164.81*t)+0.025*sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*0.13*t))':s=48000,"
AF+="lowpass=f=900,aecho=0.8:0.7:450|900:0.35|0.25[pad];"
AF+="[rain][rumble][pad]amix=inputs=3:normalize=0,aformat=channel_layouts=stereo,atrim=0:$TOTAL,"
AF+="afade=t=in:d=1.0,afade=t=out:st=$(awk -v t="$TOTAL" 'BEGIN{print t-1.2}'):d=1.2,alimiter=limit=0.8[a]"

ffmpeg -loglevel error -y "${IN[@]}" -filter_complex "${FC},format=yuv420p[v];${AF}" -map "[v]" -map "[a]" \
  -c:v libx264 -crf 17 -preset slow -profile:v high -pix_fmt yuv420p -r $FPS \
  -c:a aac -b:a 192k -movflags +faststart -t "$TOTAL" "$OUT"
echo "Created: $OUT (${TOTAL}s)"
