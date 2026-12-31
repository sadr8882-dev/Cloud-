import subprocess,json
D=49.7
E=[('hum',0,-41,49.7,1),('ding',.02,-19,1.2,0),('flick',.05,-31,1.0,0),('whip',.92,-25,.5,0),('whip',2.36,-23,.5,0),
('door',2.45,-20,2.4,0),('doom',2.75,-22,3,0),('squeal',4.78,-23,.8,0),('pop',5.03,-21,.6,0),('whip',5.32,-26,.5,0),('paper',5.75,-22,.8,0),
('heavy',7.0,-17,1.6,0),('whip',8.25,-26,.5,0),
('scrib',17.15,-23,.85,0),('scrib',18.0,-23,1.0,0),('shing',19.75,-25,1.2,0),('whip',19.27,-27,.5,0),
('umb',22.45,-15,.7,0),('hug',22.75,-26,.5,0),('pop',24.3,-23,.6,0),
('whip',28.45,-23,.5,0),('shing',28.6,-18,1.2,0),('magic',28.65,-24,1.4,0),
('clothf',31.5,-17,.9,0),('squeal',32.05,-22,.7,0),('whip',32.62,-26,.5,0),('hearts',32.8,-24,1.8,0),('hug',33.0,-22,.6,0),('hug',34.3,-24,.6,0),('warm',32.8,-28,3,0),
('stamp',36.25,-13,.7,0),('whip',36.92,-27,.5,0),('paper',38.3,-23,.7,0),('whip',39.57,-27,.5,0),('steps',39.9,-28,.8,0),('thud',40.85,-18,.9,0),
('crick',41.0,-27,1.0,0),('doom',42.2,-30,1.4,0),
('knock',43.1,-14,1.1,0),('flick',43.1,-27,1.0,0),('squeal',44.25,-25,.6,0),('knock',46.0,-17,.45,0),('ding',46.38,-18,1.2,0),('whip',46.87,-26,.5,0)]
def L(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-stream_loop','5','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float([l for l in o.split('\n') if l.strip().startswith('I:')][-1].split()[1])
lv={n:L(f'au/{n}.mp3') for n in {e[0] for e in E}};print(lv)
c=['ffmpeg','-y','-loglevel','error','-i','au/voice.wav'];f=[f'[0]loudnorm=I=-15.5:TP=-2:LRA=7,aresample=48000,apad=whole_dur={D}[v]'];m='[v]'
for i,(n,st,lu,ln,lp) in enumerate(E,1):
    if lp:c+=['-stream_loop','-1']
    c+=['-i',f'au/{n}.mp3'];fo=min(.3 if lp else .12,ln/3);f.append(f'[{i}]aresample=48000,atrim=0:{ln},volume={min(28,lu-lv[n]):.1f}dB,afade=t=in:d={.3 if lp else .005},afade=t=out:st={ln-fo}:d={fo},adelay={int(st*1000)}:all=1[a{i}]');m+=f'[a{i}]'
f.append(f'{m}amix=inputs={len(E)+1}:duration=first:normalize=0,alimiter=limit=0.9:level=false,atrim=0:{D},afade=t=out:st={D-.25}:d=0.25[o]')
subprocess.run(c+['-filter_complex',';'.join(f),'-map','[o]','-ac','2','-ar','48000','au/mix.wav'],check=True)
