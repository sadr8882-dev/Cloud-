cd /tmp/claude-0/s/850048788910/scratchpad/g3; D=37.6
# like/share/list highlight times come from wt.json
read A B C1 C2 C3 <<< $(python3 -c "
import json;w=json.load(open('wt.json'));print(*[int(1000*x) for x in (w['like7'],w.get('share7',w.get('share,7')),w['light,9'],w['window,9'],w['stove?9'])])")
ffmpeg -y -loglevel error -i au/voice.wav -stream_loop -1 -i au/wind.mp3 -i au/steps.mp3 -i au/thud.mp3 -i au/creak.mp3 -stream_loop -1 -i au/drip.mp3 -i au/paper.mp3 -i au/pop.mp3 -i au/dog.mp3 -filter_complex "
[0]loudnorm=I=-15.5:TP=-2:LRA=7,aresample=48000,apad=whole_dur=$D[v];
[1]loudnorm=I=-33,aresample=48000,atrim=0:$D,volume='if(between(t,10.95,30.1)+gte(t,33.4),0.4,1)':eval=frame,afade=t=in:d=0.3[w];
[2]loudnorm=I=-29,aresample=48000,asplit[s1][s2];[s1]atrim=0:3.8,afade=t=out:st=3.4:d=0.4,adelay=4000:all=1[a1];[s2]atrim=0:1.3,afade=t=out:st=1.1:d=0.2,adelay=7800:all=1[a2];
[3]loudnorm=I=-20,aresample=48000,adelay=10050:all=1[a3];[4]loudnorm=I=-30,aresample=48000,adelay=7700:all=1[a4];
[5]loudnorm=I=-35,aresample=48000,atrim=0:19.1,afade=t=out:st=18.5:d=0.6,adelay=10950:all=1[a5];
[6]loudnorm=I=-26,aresample=48000,adelay=16700:all=1[a6];
[7]volume=-9dB,aresample=48000,asplit=5[p1][p2][p3][p4][p5];[p1]adelay=$A:all=1[q1];[p2]adelay=$B:all=1[q2];[p3]adelay=$C1:all=1[q3];[p4]adelay=$C2:all=1[q4];[p5]adelay=$C3:all=1[q5];
[8]loudnorm=I=-31,aresample=48000,adelay=29950:all=1[a8];
[v][w][a1][a2][a3][a4][a5][a6][q1][q2][q3][q4][q5][a8]amix=inputs=14:duration=first:normalize=0,alimiter=limit=0.9,atrim=0:$D,afade=t=out:st=37.1:d=0.5[o]" -map "[o]" -ac 2 -ar 48000 au/mix.wav
