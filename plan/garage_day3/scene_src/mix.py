import subprocess,json
D=60.4;w=json.load(open('wt.json'))
E=[('wind',0,-37,21.4,1),('wind',33.7,-37,10.4,1),('wind',44.1,-42,16.3,1),
('hearts',0,-22,2.8,0),('hearts',1.5,-26,2.2,0),('coins',w['twenty-five0']+.2,-20,1.5,0),
('pop',w['Comments.1']-.05,-20,.6,0),('pop',w['Shares.1']-.05,-20,.6,0),('pop',w['followers.1']+.55,-23,.6,0),('coins',w['Eight1'],-21,1.5,0),('coins',w['fifty-five1'],-23,1.5,0),
('thud',w['thing.2']+.1,-20,1.2,0),('thud',w['Clean.2']-.05,-20,1.2,0),('thud',w['Clean2']-.05,-18,1.2,0),
('plop',18.9,-19,1,0),('sneeze',w["you're3"]-.72,-20,.8,0),
('metal',w['shovel.4']-.05,-21,1.2,0),('shovel',w['shovel.4']+.05,-24,1.4,0),('coins',w['Twenty-five4'],-22,1.4,0),
('broom',w['broom,5']-.35,-22,1.4,0),('bag',w['trash5']-.05,-20,1.2,0),('coins',w['Twenty-eight.5'],-22,1.3,0),
('metal',w['two6']-.05,-17,1.3,0),('metal',w['big6'],-16,1.3,0),('coins',w['One6'],-20,1.5,0),
('shovel',33.85,-20,2.1,0),('shovel',36.0,-24,2.2,0),('dog',36.0,-23,1.4,0),('plop',w['helped...7']+.1,-18,1,0),('plop',w['helped...7']+.7,-20,1,0),
('broom',39.4,-23,2.4,0),('bag',40.1,-23,1.4,0),('metal',40.5,-22,1,0),('metal',40.8,-22,1,0),('coins',w['Gone8']+.05,-22,1.4,0)]+[('pop',41.05+k*.16,-25,.4,0) for k in range(8)]+[
('broom',44.2,-22,2.45,0),('clang',w['hit9'],-15,1.5,0),
('rumble',47.6,-35,4,1),('rumble',51.0,-35,9.4,1),('keys',w['And10']+.5,-20,1.5,0),('clang',w["doesn't10"]+.32,-25,1,0),
('pop',w['Six11']-.05,-22,.6,0),('pop',w['tell11'],-23,.6,0),('thud',w['break11']-.1,-17,1,0),('thud',w['break11']+.52,-17,1,0),('thud',w['break11']+1.14,-17,1,0)]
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
