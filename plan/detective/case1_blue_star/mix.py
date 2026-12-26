import subprocess,json
D=46.8
E=[('storm',0,-37,46.8,1),('power',2.2,-17,1.2,0),('gasp',2.6,-24,1.2,0),('glass',3.0,-17,1.5,0),('scream',3.25,-22,.8,0),('thunder',5.0,-25,2.8,0),('whip',7.9,-29,.4,0),('thunder',10.95,-23,2.8,0),('whip',12.0,-29,.4,0),('storm',13.45,-28,5.0,0),
('whip',18.42,-28,.4,0),('whip',23.12,-28,.4,0),('thunder',25.75,-29,2.4,0),('click',29.85,-19,.2,0),('click',30.15,-19,.2,0),('click',30.4,-19,.2,0),('click',30.62,-19,.2,0),('heart',29.7,-28,3.8,0),('whip',33.42,-28,.4,0),('glass',34.9,-29,1.0,0),
('thunder',37.8,-25,2.8,0),('heart',38.0,-24,5.6,0),('whip',40.15,-27,.4,0),('storm',40.85,-28,.6,0),('whip',41.4,-27,.4,0),('riser',43.1,-24,2.2,0),('boom',45.32,-15,1.2,0),('slam',45.32,-18,.9,0),('thunder',45.4,-19,1.4,0)]
def L(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-stream_loop','5','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float([l for l in o.split('\n') if l.strip().startswith('I:')][-1].split()[1])
lv={n:L(f'au/{n}.mp3') for n in {e[0] for e in E}};print(lv)
c=['ffmpeg','-y','-loglevel','error','-i','au/voice.wav'];f=[f'[0]loudnorm=I=-15.5:TP=-2:LRA=7,aresample=48000,apad=whole_dur={D}[v]'];m='[v]'
for i,(n,st,lu,ln,lp) in enumerate(E,1):
    if lp:c+=['-stream_loop','-1']
    c+=['-i',f'au/{n}.mp3'];fo=min(.3 if lp else .12,ln/3);f.append(f'[{i}]aresample=48000,atrim=0:{ln},volume={min(28,lu-lv[n]):.1f}dB,afade=t=in:d={.3 if lp else .005},afade=t=out:st={ln-fo}:d={fo},adelay={int(st*1000)}:all=1[a{i}]');m+=f'[a{i}]'
f.append(f'{m}amix=inputs={len(E)+1}:duration=first:normalize=0,alimiter=limit=0.9:level=false,atrim=0:{D},afade=t=out:st={D-.03}:d=0.03[o]')
subprocess.run(c+['-filter_complex',';'.join(f),'-map','[o]','-ac','2','-ar','48000','au/mix.wav'],check=True)
