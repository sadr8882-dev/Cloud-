O=rebirth2.mp4
[ $(ls seg/????.mp4 | wc -l) = 24 ] || { echo "segments missing"; exit 1; }
ls seg/????.mp4 | sed "s#.*#file '&'#" > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -i au/fin.wav -filter_complex "[0:v]ass=cap.ass[v]" -map "[v]" -map 1:a -c:v libx264 -preset faster -crf 18 -maxrate 22M -bufsize 32M -pix_fmt yuv420p -r 60 -c:a aac -b:a 256k -shortest -movflags +faststart $O
bash qa.sh
