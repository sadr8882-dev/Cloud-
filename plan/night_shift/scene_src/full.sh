cd /tmp/claude-0/s/850048788910/scratchpad/n1
node rv.js seg 0 373 seg/0.mp4 & node rv.js seg 373 746 seg/1.mp4 & node rv.js seg 746 1119 seg/2.mp4 & node rv.js seg 1119 1491 seg/3.mp4 & wait; for i in 0 1 2 3; do ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 seg/$i.mp4; done
