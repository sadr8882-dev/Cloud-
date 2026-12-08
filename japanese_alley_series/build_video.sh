#!/usr/bin/env bash
# Assemble the 5 build-stage stills + the final animated shot into a vertical
# 1080x1920 / 24 fps short (~24 s) with crossfades, captions and a rain ambience track.
#
#   ./build_video.sh <render_dir> <output.mp4> [title]
#
# <render_dir> is the --out folder of blender_scene.py (stage PNGs + frames/).
set -euo pipefail

DIR="$(cd "${1:-./output}" && pwd)"
OUT="${2:-./japanese_alley_short.mp4}"
TITLE="${3:-RAINY ALLEY}"
FPS=24
XF=0.5          # crossfade length, seconds
STAGE_LEN=2.6   # each stage still on screen (including its fades)
HOLD_LEN=2.6    # intro/outro

command -v ffmpeg >/dev/null || { echo 'FFmpeg is required.' >&2; exit 1; }
FONT_BOLD=$(fc-match -f '%{file}' 'DejaVu Sans:bold' 2>/dev/null || true)
FONT_REG=$(fc-match -f '%{file}' 'DejaVu Sans' 2>/dev/null || true)
fontopt() { [ -n "$1" ] && printf "fontfile='%s'" "$1" || printf "font='Sans'"; }
FB=$(fontopt "$FONT_BOLD"); FR=$(fontopt "$FONT_REG")

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# 1) final shot from the PNG sequence
NFRAMES=$(ls "$DIR"/frames/*.png | wc -l)
[ "$NFRAMES" -gt 0 ] || { echo "No frames in $DIR/frames" >&2; exit 1; }
ffmpeg -loglevel error -y -framerate $FPS -start_number 1 -i "$DIR/frames/%04d.png" \
  -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -crf 14 -preset medium "$TMP/final.mp4"
FINAL_LEN=$(awk -v n="$NFRAMES" -v f=$FPS 'BEGIN{printf "%.4f", n/f}')

# 2) stills: slow push-in (Ken Burns) + caption bar
still() { # src dst seconds caption subcaption
  local frames; frames=$(awk -v s="$3" -v f=$FPS 'BEGIN{printf "%d", s*f}')
  local vf="scale=2160:3840,zoompan=z='1+0.0007*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${frames}:s=1080x1920:fps=${FPS}"
  if [ -n "$4" ]; then
    vf+=",drawbox=x=0:y=ih-260:w=iw:h=260:color=black@0.45:t=fill"
    vf+=",drawtext=${FB}:text='$4':fontsize=78:fontcolor=white:x=70:y=h-215"
    vf+=",drawtext=${FR}:text='$5':fontsize=38:fontcolor=white@0.75:x=74:y=h-115"
  fi
  ffmpeg -loglevel error -y -loop 1 -t "$3" -i "$1" -vf "$vf,format=yuv420p" -r $FPS \
    -c:v libx264 -crf 14 -preset medium "$2"
}
still "$DIR/05_rain.png"     "$TMP/c0.mp4" $HOLD_LEN  "" ""
still "$DIR/01_model.png"    "$TMP/c1.mp4" $STAGE_LEN "01  MODEL"   "geometry · buildings · street"
still "$DIR/02_texture.png"  "$TMP/c2.mp4" $STAGE_LEN "02  TEXTURE" "materials · wet asphalt · glass"
still "$DIR/03_lighting.png" "$TMP/c3.mp4" $STAGE_LEN "03  LIGHTS"  "street lamps · neon signs"
still "$DIR/04_sky.png"      "$TMP/c4.mp4" $STAGE_LEN "04  SKY"     "night sky · mist"
still "$DIR/05_rain.png"     "$TMP/c5.mp4" $STAGE_LEN "05  RAIN"    "rain · reflections"
cp "$TMP/final.mp4" "$TMP/c6.mp4"
# outro: last rendered frame
LAST=$(ls "$DIR"/frames/*.png | tail -1)
still "$LAST" "$TMP/c7.mp4" $HOLD_LEN "" ""

# 3) crossfade chain + titles
LENS=($HOLD_LEN $STAGE_LEN $STAGE_LEN $STAGE_LEN $STAGE_LEN $STAGE_LEN $FINAL_LEN $HOLD_LEN)
INPUTS=(); for i in $(seq 0 7); do INPUTS+=(-i "$TMP/c$i.mp4"); done
FC=""; prev="[0:v]"; acc=${LENS[0]}
for i in $(seq 1 7); do
  off=$(awk -v a="$acc" -v x=$XF 'BEGIN{printf "%.4f", a-x}')
  FC+="${prev}[$i:v]xfade=transition=fade:duration=$XF:offset=$off[v$i];"
  prev="[v$i]"
  acc=$(awk -v a="$acc" -v l="${LENS[$i]}" -v x=$XF 'BEGIN{printf "%.4f", a+l-x}')
done
TOTAL=$acc
OUT_START=$(awk -v t="$TOTAL" -v h=$HOLD_LEN 'BEGIN{printf "%.3f", t-h+0.3}')
FC+="${prev}drawtext=${FB}:text='${TITLE}':fontsize=96:fontcolor=white:x=(w-text_w)/2:y=300"
FC+=":alpha='if(lt(t,0.3),0,if(lt(t,0.9),(t-0.3)/0.6,if(lt(t,2.0),1,max(0,1-(t-2.0)/0.5))))'"
FC+=",drawtext=${FR}:text='FROM BLOCKOUT TO CINEMATIC':fontsize=40:fontcolor=white@0.85:x=(w-text_w)/2:y=420"
FC+=":alpha='if(lt(t,0.5),0,if(lt(t,1.1),(t-0.5)/0.6,if(lt(t,2.0),1,max(0,1-(t-2.0)/0.5))))'"
FC+=",drawtext=${FB}:text='NEW STREET EVERY EPISODE':fontsize=54:fontcolor=white:x=(w-text_w)/2:y=h-330"
FC+=":enable='gte(t,$OUT_START)':alpha='min(1,(t-$OUT_START)/0.6)'"
FC+=",fade=t=in:st=0:d=0.6,fade=t=out:st=$(awk -v t="$TOTAL" 'BEGIN{printf "%.3f", t-0.8}'):d=0.8,format=yuv420p[v]"

# 4) rain ambience (synthesized noise: no licensing issues) + distant rumble
AF="anoisesrc=color=pink:amplitude=0.5:sample_rate=48000:seed=7,highpass=f=400,lowpass=f=9000,volume=0.55[rain];"
AF+="anoisesrc=color=brown:amplitude=0.6:sample_rate=48000:seed=3,lowpass=f=180,volume=0.7[low];"
AF+="anoisesrc=color=white:amplitude=0.25:sample_rate=48000:seed=11,highpass=f=2500,"
AF+="volume='0.15+0.15*sin(2*PI*t*0.37)':eval=frame[drops];"
AF+="[rain][low][drops]amix=inputs=3:normalize=0,aformat=channel_layouts=stereo,"
AF+="atrim=0:$TOTAL,afade=t=in:d=1.2,afade=t=out:st=$(awk -v t="$TOTAL" 'BEGIN{printf "%.3f", t-1.5}'):d=1.5,alimiter=limit=0.7[a]"

ffmpeg -loglevel error -y "${INPUTS[@]}" -filter_complex "${FC}${AF}" -map "[v]" -map "[a]" \
  -c:v libx264 -crf 17 -preset slow -profile:v high -pix_fmt yuv420p -r $FPS \
  -c:a aac -b:a 192k -movflags +faststart -t "$TOTAL" "$OUT"
echo "Created: $OUT  (${TOTAL}s)"
