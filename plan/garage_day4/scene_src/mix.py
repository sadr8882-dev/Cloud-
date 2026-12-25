import subprocess,json
D=61.6;w=json.load(open('wt.json'));W=lambda k:w[k]
E=[('hearts',0,-22,2.8,0),('hearts',1.6,-24,2.6,0),('beamhit',3.72,-18,1.3,0),('crumble',3.75,-22,1.2,0),('coins',3.35,-20,1.4,0),
('pop',5.30,-22,.6,0),('pop',5.90,-22,.6,0),('coins',6.5,-20,1.5,0),('coins',7.05,-19,1.6,0),('wind',4.75,-36,3.6,1),
('steps',8.5,-27,1.1,0),('tear',W('can.2')-.05,-19,1.0,0),('coins',W('can.2')+.35,-22,1,0),
('paper',15.2,-23,1.5,0),('coins',15.5,-23,1.5,0),('register',W('Gone.3')-.1,-20,1.8,0),
('gale',17.8,-19,3.0,0),('wind',17.8,-26,4.9,1),('dog',19.3,-22,1.4,0),('roofdrop',20.66,-15,2.0,0),
('sled',22.8,-21,1.5,0),('thud',24.1,-18,1.0,0),('dog',22.9,-25,1.2,0),('coins',W('Three5')-.05,-23,1.2,0),('fire',W('Three5')+.05,-21,3.0,0),
('fire',26.5,-32,4.9,1),('drip',27.5,-20,.6,0),('drip',29.9,-20,.6,0),('plop',28.65,-19,1.0,0),
('fire',31.4,-36,16.4,1),('thud',31.65,-23,.8,0),('thud',32.0,-23,.8,0),('plop',W('Soup7')-.05,-20,1,0),('coins',W('Soup7')+.15,-23,1.2,0),('plop',W('Fish7')-.05,-20,1,0),('thud',W('bone7')-.25,-21,.9,0),('dog',W('bone7')+.45,-22,1.3,0),
*[('thud',a+k*.16,-23,.7,0) for a in (38.07,39.30,40.50) for k in range(4)],
('clang',W('Bolt8'),-17,1.5,0),('coins',W('cutters!8')+.1,-22,1.3,0),
('strain',43.75,-23,2.5,0),('beamhit',W('Three...9'),-24,.8,0),('beamhit',W('two...9'),-23,.8,0),('beamhit',W('one...9'),-22,.8,0),('snap',W('one...9')+.60,-14,1.4,0),('metal',W('one...9')+1.1,-20,1.2,0),('thud',W('one...9')+.95,-21,.9,0),
('magic',47.9,-23,3.0,0),('coins',48.4,-23,1.5,0),('coins',50.2,-24,1.5,0),('pop',48.2,-23,.6,0),
('hatch',52.05,-18,2.0,0),('rumble',52.2,-34,9.4,1),('ominous',54.0,-26,2.8,0),
('pop',W('Two12')-.05,-24,.6,0),('hiss',58.85,-20,1.2,0),('steps',59.75,-24,.95,0),('ominous',60.1,-19,1.5,0)]
def L(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-stream_loop','5','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float([l for l in o.split('\n') if l.strip().startswith('I:')][-1].split()[1])
pth=lambda n:f"au/{n}.wav" if n=='ham1' else f"au/{n}.mp3"
lv={n:L(pth(n)) for n in {e[0] for e in E}};print(lv)
c=['ffmpeg','-y','-loglevel','error','-i','au/voice.wav'];f=[f'[0]loudnorm=I=-15.5:TP=-2:LRA=7,aresample=48000,apad=whole_dur={D}[v]'];m='[v]'
for i,(n,st,lu,ln,lp) in enumerate(E,1):
    if lp:c+=['-stream_loop','-1']
    c+=['-i',pth(n)];f.append(f'[{i}]aresample=48000,atrim=0:{ln},volume={min(28,lu-lv[n]):.1f}dB,afade=t=in:d={.3 if lp else .005},afade=t=out:st={ln-.3 if lp else max(0,ln-.1)}:d={.3 if lp else .1},adelay={int(st*1000)}:all=1[a{i}]');m+=f'[a{i}]'
f.append(f'{m}amix=inputs={len(E)+1}:duration=first:normalize=0,alimiter=limit=0.9:level=false,atrim=0:{D},afade=t=out:st={D-.5}:d=0.5[o]')
subprocess.run(c+['-filter_complex',';'.join(f),'-map','[o]','-ac','2','-ar','48000','au/mix.wav'],check=True)
