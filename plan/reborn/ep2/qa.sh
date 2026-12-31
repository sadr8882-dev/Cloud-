O=rebirth2.mp4; ls -la $O; ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 $O
(ffmpeg -hide_banner -nostats -i $O -vf "scale=270:-1,blackdetect=d=0.05:pix_th=0.06,freezedetect=n=-62dB:d=0.3" -an -f null - 2>&1 | grep -E "black_start|freeze_"; echo scan done)&
(ffmpeg -hide_banner -nostats -i $O -vn -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak:")&
for k in 0 1 2; do ffmpeg -y -loglevel error -ss $(python3 -c "print($k*13.8)") -t 13.8 -i $O -vf "fps=3.6,scale=150:-1,tile=16x5" -frames:v 1 qa$k.jpg & done
(ffmpeg -y -loglevel error -i $O -vn -b:a 96k au/chk.mp3; curl -sS -m 90 -F model_id=scribe_v1 -F file=@au/chk.mp3 https://api.elevenlabs.io/v1/speech-to-text | cut -c1-900;echo)&
wait
