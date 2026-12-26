import subprocess,json
D=62.6;w=json.load(open('wt.json'));W=lambda k:w[k]
T=lambda k,d=0:W(k)+d
E=[('hearts',0.0,-22,2.8,0),('hearts',1.6,-24,2.6,0),('thud',3.72,-21,.8,0),('pop',4.0,-22,.6,0),('wind',0,-38,5.2,1),
('pop',5.8,-22,.6,0),('pop',6.4,-22,.6,0),('coins',6.9,-20,1.5,0),('coins',7.6,-19,1.6,0),('wind',5.3,-36,3.8,1),
('steps',9.3,-26,1.1,0),('paper',T('home.2',-.15),-21,1.2,0),('hearts',T('home.2',.05),-25,1.8,0),
('wind',14.0,-34,5,1),*[('unroll',14.42+k*.3,-22,1.2,0) for k in range(4)],('coins',T('wallpaper!3'),-22,1.2,0),('planks',T('And3',.12),-17,1.4,0),('planks',T('And3',.75),-19,1.2,0),('coins',T('floor!3'),-22,1.2,0),
('wind',19.0,-28,1.9,1),('radiator',T('heating.4',-.32),-15,1.2,0),('radiator',T('heating.4',-.12),-17,1.1,0),('coins',T('heating.4',.15),-22,1.2,0),('icebreak',T('Bye,4',.45),-17,1.2,0),('icebreak',T('Bye,4',.75),-20,1.1,0),
('fire',23.2,-37,29.8,1),('drip',24.4,-22,.6,0),('drip',26.2,-23,.6,0),('dog',26.7,-26,1.1,0),
('sofa',T('bed.6',-.13),-16,.8,0),('coins',T('bed.6'),-24,1,0),('sofa',T('bed.6',.49),-18,.8,0),('unroll',T('carpet.6',-.12),-22,.9,0),('sofa',T('lamp.6',-.09),-22,.6,0),('snap',T('lamp.6',.04),-27,.4,0),('magic',T('lamp.6',.08),-27,1.6,0),('thud',T('Granny,6',.2),-20,.8,0),
('plop',T('Soup7',-.05),-20,1,0),('coins',T('Soup7',.15),-23,1.2,0),('plop',T('Fish7',-.05),-20,1,0),('thud',T('bone7',-.25),-21,.9,0),('dog',T('bone7',.45),-22,1.3,0),
*[('thud',a+k*.16,-23,.7,0) for a in (40.05,40.0+(W('Bolt8')-.22-40.0)*.36,40.0+(W('Bolt8')-.22-40.0)*.68) for k in range(4)],
('clang',W('Bolt8'),-17,1.5,0),('coins',T('cutters!8',.1),-22,1.3,0),
('strain',44.95,-23,2.4,0),('beamhit',W('Three...9'),-24,.8,0),('beamhit',W('two...9'),-23,.8,0),('beamhit',W('one...9'),-22,.8,0),('snap',T('one...9',.60),-14,1.4,0),('metal',T('one...9',1.1),-20,1.2,0),('thud',T('one...9',.95),-21,.9,0),
('hatch',48.62,-18,2.0,0),('pop',48.8,-23,.6,0),('tear',T('No.10',-.05),-22,.8,0),('ominous',50.8,-25,2.2,0),
('rock',53.0,-25,4.7,0),('fire',53.0,-33,9.6,1),('drip',T('hot.11'),-24,.6,0),
('steps',57.0,-25,.9,0),('sting',57.75,-20,3.0,0),('rumble',57.75,-34,4.8,1),('ominous',60.6,-24,2.0,0),('beamhit',61.55,-17,1.0,0)]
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
