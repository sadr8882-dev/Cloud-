import subprocess,json
D=65.5;w=json.load(open('wt.json'));W=lambda k:w[k]
T=lambda k,d=0:W(k)+d
E=[('fire',0,-36,22.0,1),('sting',0.0,-21,2.6,0),('rumble',0,-34,3.3,1),('beamhit',1.75,-20,1.0,0),
('pop',3.45,-21,.6,0),('steps',4.45,-22,.9,0),('sofa',5.28,-22,.7,0),('hearts',5.4,-23,1.9,0),('warm',5.3,-24,3.0,0),
('pop',T('guessed2',-.2),-21,.6,0),('magic',T('sister!2',-.12),-22,1.8,0),('hearts',T('sister!2'),-25,1.6,0),
('creak',14.25,-18,1.2,0),('gale',14.4,-31,1.9,1),('sad',15.5,-22,.8,0),
('jar',T('jar.3',-.33),-16,1.2,0),('coins',T('Five3',-.1),-19,1.4,0),('coins',T('Five3',.6),-20,1.4,0),('pop',T('Five3',.3),-23,.5,0),('magic',T('roof.3',-.1),-27,1.4,0),
('fire',22.2,-38,6.0,1),*[('coins',22.2+q,-22,1.1,0) for q in (.1,.75,1.55,2.35,3.3)],('register',T('ninety-six!4',-.1),-18,1.6,0),
('pop',T('Together,5'),-21,.6,0),('pop',T('Together,5',.55),-21,.6,0),('cheer',T('thousand.5',-.05),-24,2.6,0),('thud',T('roof!5',-.06),-14,.9,0),
('wind',33.2,-31,1.8,1),('planks',33.55,-17,1.3,0),('roofdrop',34.26,-15,1.0,0),('roofdrop',34.62,-15,1.0,0),('roofdrop',34.98,-14,1.4,0),('magic',35.4,-24,1.6,0),
('wind',38.4,-28,3.8,1),('steps',39.2,-28,1.1,0),('dog',40.6,-29,1.1,0),
('fw',42.35,-21,3.0,0),('cheer',42.6,-25,2.7,0),('dog',44.0,-25,1.1,0),
('paper',45.42,-20,.8,0),('keys',T('One9',-.05),-21,1.0,0),*[('paper',q,-20,.5,0) for q in (48.17,48.44,48.71)],
('fire',49.4,-34,3.4,1),('warm',49.6,-28,3.0,0),
*[('pop',52.95+i*.11,-27,.4,0) for i in range(15)],('cheer',53.2,-23,3.2,0),('register',54.6,-22,1.4,0),
('fire',56.5,-35,9.0,1),('coins',T('zero12'),-27,.8,0),('hearts',T('home.12'),-23,1.8,0),('warm',T('home.12'),-23,3.2,0),
('magic',62.95,-19,1.8,0),('pop',63.5,-22,.6,0)]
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
