A=$1; B=$((A+300)); o=$(printf 'seg/%04d' $A)
[ -s $o.mp4 ] && exit 0
for try in 1 2; do node rv.js seg $A $B ${o}_t.mp4 > $o.log 2>&1 && ! grep -qiE 'error|ERR' $o.log && [ "$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 ${o}_t.mp4)" = 300 ] && mv ${o}_t.mp4 $o.mp4 && exit 0; done; echo "FAILED $A"
