O=sun_went_out_v2.mp4
ffmpeg -y -loglevel error -i new/0.mp4 -i seg/0.mp4 -i seg/1.mp4 -i seg/2.mp4 -i new/1.mp4 -i new/2.mp4 -i new/3.mp4 -i new/f0.mp4 -i new/f1.mp4 -i new/f2.mp4 -i new/f3.mp4 -i au/fin.wav -filter_complex "[1:v]trim=start_frame=360,setpts=PTS-STARTPTS[a];[3:v]trim=end_frame=150,setpts=PTS-STARTPTS[b];[5:v]trim=end_frame=280,setpts=PTS-STARTPTS[c];[6:v]trim=start_frame=90,setpts=PTS-STARTPTS[d];[0:v][a][2:v][b][4:v][c][7:v][8:v][9:v][10:v][d]concat=n=11:v=1[v];[11:a]alimiter=limit=0.70:level=disabled[s]" -map "[v]" -map "[s]" -c:v libx264 -preset faster -crf 18 -maxrate 22M -bufsize 30M -pix_fmt yuv420p -r 60 -c:a aac -b:a 256k -movflags +faststart $O
ls -la $O; ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 $O
(ffmpeg -hide_banner -nostats -i $O -vf "scale=270:-1,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-62dB:d=0.4" -an -f null - 2>&1 | grep -E "black_start|freeze_"; echo scan done)&
(ffmpeg -hide_banner -nostats -i $O -vn -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak")&
ffmpeg -y -loglevel error -i $O -vf "fps=2,scale=200:-1,tile=12x6" -frames:v 1 qa.jpg &
python3 - <<'P' &
import subprocess,numpy as np
b=subprocess.run(['ffmpeg','-v','error','-i','sun_went_out_v2.mp4','-vf','scale=90:160,format=gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(b,'u1').reshape(-1,160,90).astype(float);d=np.abs(np.diff(a,axis=0)).mean((1,2))
m=np.array([np.median(d[max(0,i-8):i+9]) for i in range(len(d))]);print('sudden changes at frames',[(i+1,round(d[i],1)) for i in range(len(d)) if d[i]>4*m[i]+3])
P
wait
