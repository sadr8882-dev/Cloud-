cd /tmp/claude-0/s/850048788910/scratchpad/g4; rm -f seg/*
node rv.js seg 0 420 seg/0.mp4 & node rv.js seg 420 790 seg/1.mp4 & node rv.js seg 790 1170 seg/2.mp4 & node rv.js seg 1170 1518 seg/3.mp4 & wait
printf "file '%s'\n" 0.mp4 1.mp4 2.mp4 3.mp4 > seg/l.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i seg/l.txt -c copy vid.mp4; ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 vid.mp4
