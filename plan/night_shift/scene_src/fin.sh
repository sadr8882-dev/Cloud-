ffmpeg -y -loglevel error $(for f in seg/?.mp4; do echo -i $f; done) -i au/fin.wav -filter_complex "concat=n=4:v=1[v]" -map "[v]" -map 4:a -r 30 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart night_shift_1_v2.mp4
ls -la night_shift_1_v2.mp4; ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,nb_read_packets,duration -of csv=p=0 night_shift_1_v2.mp4
(ffmpeg -hide_banner -nostats -i night_shift_1_v2.mp4 -vf "scale=270:-1,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-58dB:d=0.4" -an -f null - 2>&1 | grep -E "black_start|freeze_"; echo scan done) &
(ffmpeg -hide_banner -nostats -i night_shift_1_v2.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak") &
ffmpeg -y -loglevel error -i night_shift_1_v2.mp4 -vf "fps=2,scale=220:-1,tile=14x8" -frames:v 1 qa.jpg & wait
