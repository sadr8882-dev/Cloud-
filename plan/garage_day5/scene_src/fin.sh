set -e
A=/home/user/Cloud-/assets/bgm30_quiet.wav
ffmpeg -y -loglevel error -i au/mix.wav -stream_loop -1 -i $A -filter_complex "[0:a]volume=1.7dB[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.77:level=disabled[a]" -map "[a]" -ar 48000 au/fin.wav &
ffmpeg -y -loglevel error $(for f in seg3/*.mp4; do echo -i $f; done) -filter_complex "concat=n=8:v=1[v]" -map "[v]" -r 30 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p vid.mp4 & wait
ffmpeg -y -loglevel error -i vid.mp4 -i au/fin.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart garage_day5_final.mp4
ls -la garage_day5_final.mp4; ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,nb_read_packets,duration -of csv=p=0 garage_day5_final.mp4
(ffmpeg -hide_banner -nostats -i au/fin.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak") &
(ffmpeg -hide_banner -nostats -i garage_day5_final.mp4 -vf "scale=270:-1,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-58dB:d=0.4" -an -f null - 2>&1 | grep -E "black_start|freeze_" || true; echo scan done) &
(rm -f t/q*.jpg; ffmpeg -y -loglevel error -i garage_day5_final.mp4 -vf "fps=1/1.4,scale=200:-1,tile=12x4" -frames:v 1 qa.jpg) &
wait
