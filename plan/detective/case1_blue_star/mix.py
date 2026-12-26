import subprocess,json
D=59.2
E=[('storm',0,-38,59.2,1),('heart',0.0,-25,5.7,0),('click',2.86,-17,.15,0),('click',3.81,-17,.15,0),('click',4.76,-16,.15,0),('boom',2.86,-24,.7,0),('boom',3.81,-23,.7,0),('boom',4.76,-21,.7,0),('riser',3.75,-23,1.95,0),
('blackout',5.68,-12,2.4,0),('glass',6.05,-14,1.5,0),('scream',6.35,-18,.9,0),('bigthunder',6.42,-19,2.5,0),('gasp',7.32,-24,1.2,0),('boom',8.25,-18,1.0,0),('impact',9.05,-15,2.0,0),('boom',10.2,-15,1.0,0),('gasp',10.22,-20,.8,0),('thunder',14.95,-22,2.4,0),('whip',16.58,-28,.4,0),('storm',18.03,-28,5.0,0),
('whip',23.0,-28,.4,0),('whip',27.7,-28,.4,0),('thunder',30.33,-28,2.4,0),('click',34.43,-19,.2,0),('click',34.73,-19,.2,0),('click',34.98,-19,.2,0),('click',35.2,-19,.2,0),('heart',34.28,-28,3.8,0),('whip',38.0,-28,.4,0),('glass',39.48,-29,1.0,0),
('thunder',42.38,-25,2.8,0),('heart',42.6,-24,5.2,0),('boom',47.75,-16,.7,0),('boom',48.5,-16,.7,0),('boom',49.2,-15,.9,0),('whip',47.7,-20,.4,0),('whip',48.45,-20,.4,0),('whip',49.15,-20,.4,0),('riser',49.9,-23,1.95,0),('impact',51.86,-15,2.0,0),('bigthunder',51.9,-18,2.2,0),
('boom',53.55,-15,.9,0),('heart',54.4,-17,2.5,0),('boom',54.55,-19,.5,0),('boom',55.15,-18,.5,0),('boom',55.75,-17,.5,0),('riser',54.98,-19,1.95,0),('blackout',56.93,-10,2.2,0),('glass',57.05,-15,1.4,0),('scream',57.05,-16,.9,0),('impact',57.52,-9,1.68,0),('bigthunder',57.5,-11,1.7,0),('bigthunder',58.3,-13,.9,0)]
def L(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-stream_loop','5','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float([l for l in o.split('\n') if l.strip().startswith('I:')][-1].split()[1])
lv={n:L(f'au/{n}.mp3') for n in {e[0] for e in E}};print(lv)
c=['ffmpeg','-y','-loglevel','error','-i','au/voice.wav'];f=[f'[0]loudnorm=I=-15.5:TP=-2:LRA=7,aresample=48000,apad=whole_dur={D}[v]'];m='[v]'
for i,(n,st,lu,ln,lp) in enumerate(E,1):
    if lp:c+=['-stream_loop','-1']
    c+=['-i',f'au/{n}.mp3'];fo=min(.3 if lp else .12,ln/3);f.append(f'[{i}]aresample=48000,atrim=0:{ln},volume={min(28,lu-lv[n]):.1f}dB,afade=t=in:d={.3 if lp else .005},afade=t=out:st={ln-fo}:d={fo},adelay={int(st*1000)}:all=1[a{i}]');m+=f'[a{i}]'
f.append(f'{m}amix=inputs={len(E)+1}:duration=first:normalize=0,alimiter=limit=0.9:level=false,atrim=0:{D},afade=t=out:st={D-.12}:d=0.12[o]')
subprocess.run(c+['-filter_complex',';'.join(f),'-map','[o]','-ac','2','-ar','48000','au/mix.wav'],check=True)
