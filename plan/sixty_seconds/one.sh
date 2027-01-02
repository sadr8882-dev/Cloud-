n=$(printf %04d $1); [ -s seg/$n.mp4 ] || { node rv.js seg $1 $2 seg/w_$n.mp4 > seg/$n.log 2>&1 && mv seg/w_$n.mp4 seg/$n.mp4; }
