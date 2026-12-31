A=$1; B=$((A+103)); [ $B -gt 2451 ] && B=2451; o=$(printf 'seg/%04d' $A); T=seg/w_$A.mp4
[ -s $o.mp4 ] && exit 0
for try in 1 2 3; do node rv.js seg $A $B $T > $o.log 2>&1; if ! grep -qiE 'error|ERR|crash' $o.log && [ "$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $T 2>/dev/null)" = $((B-A)) ] && [ -z "$(ffmpeg -v error -threads 1 -i $T -f null - 2>&1 | head -1)" ]; then mv $T $o.mp4; echo "ok $A $(date +%T)"; exit 0; fi; echo "retry $A"; done; echo "FAILED $A"
