O=he_waited_blocks.mp4
[ $(ls seg/????.mp4 | wc -l) = 18 ] || { echo "segments missing"; exit 1; }
ls seg/????.mp4 | sed "s#.*#file '&'#" > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -i au/fin.wav -filter_complex "[0:v]ass=cap.ass[v];[1:a]volume=2.8dB,alimiter=limit=0.70:level=disabled[s]" -map "[v]" -map "[s]" -c:v libx264 -preset faster -crf 19 -maxrate 18M -bufsize 28M -pix_fmt yuv420p -r 60 -c:a aac -b:a 256k -movflags +faststart $O
ls -la $O; ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 $O
(ffmpeg -hide_banner -nostats -i $O -vf "scale=270:-1,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-62dB:d=0.4" -an -f null - 2>&1 | grep -E "black_start|freeze_"; echo scan done)&
(ffmpeg -hide_banner -nostats -i $O -vn -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak")&
(ffmpeg -y -loglevel error -i $O -vf "fps=1,scale=200:-1,tile=15x6" -frames:v 1 qa.jpg)&
(ffmpeg -y -loglevel error -i $O -vn -b:a 96k au/final_chk.mp3; curl -sS -m 90 -F model_id=scribe_v1 -F file=@au/final_chk.mp3 https://api.elevenlabs.io/v1/speech-to-text | cut -c1-300;echo)&
python3 - <<'P' &
import subprocess,numpy as np
b=subprocess.run(['ffmpeg','-v','error','-i','he_waited_blocks.mp4','-vf','scale=90:160,format=gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(b,'u1').reshape(-1,160,90).astype(float);d=np.abs(np.diff(a,axis=0)).mean((1,2))
m=np.array([np.median(d[max(0,i-8):i+9]) for i in range(len(d))]);print('sudden changes',[(i+1,round((i+1)/60,2),round(d[i],1)) for i in range(len(d)) if d[i]>4*m[i]+2])
P
wait
