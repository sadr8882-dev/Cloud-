import subprocess,json
D=50.6;w=json.load(open('wt.json'))
# file, start, LUFS, max length, loop
E=[('wind',0,-34,4,1),('wind',7.9,-36,4,1),('blizzard',24.6,-25,4.6,1),('wind',28.9,-33,6.8,1),('wind',35.6,-40,15,1),
('thud',.0,-24,2,0),('coins',w['likes.1']-.3,-24,1.5,0),('coins',w['shares.1']+.35,-24,1.5,0),('pop',w['two2'],-20,.6,0),('pop',w['Both2'],-20,.6,0),
('steps',11.75,-29,1,0),('pop',w['tarp,4']-.25,-21,.6,0),('pop',w['roll4']-.1,-21,.6,0),('pop',w['box4']-.1,-21,.6,0),('coins',w['Forty-one4']-.05,-23,1.5,0),
('creak',21.1,-28,1.6,0),('thud',22.95,-30,1.5,0),('tarp',25.1,-20,2,0),('dog',28.3,-22,1.5,0),
('ham1',29.55,-19,.45,0),('ham1',30.35,-19,.45,0),('ham1',31.15,-19,.45,0),('ham1',31.95,-19,.45,0),('ham1',35.67,-16,.6,0),
('lantern',39.45,-22,1.2,0),('pop',w['Fifteen9']-.05,-22,.6,0),('pop',w['Two10']-.05,-22,.6,0),('pop',w['comment11']-.05,-21,.6,0)]
subprocess.run("ffmpeg -y -loglevel error -i au/hammer.mp3 -af silenceremove=start_periods=1:start_threshold=-30dB,atrim=0:0.5,afade=t=out:st=0.35:d=0.15 au/ham1.wav",shell=True,check=True)
def L(f):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-stream_loop','3','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float([l for l in o.split('\n') if l.strip().startswith('I:')][-1].split()[1])
pth=lambda n:f"au/{n}.wav" if n=='ham1' else f"au/{n}.mp3"
lv={n:L(pth(n)) for n in {e[0] for e in E}};print(lv)
c=['ffmpeg','-y','-loglevel','error','-i','au/voice.wav'];f=[f'[0]loudnorm=I=-15.5:TP=-2:LRA=7,aresample=48000,apad=whole_dur={D}[v]'];m='[v]'
for i,(n,st,lu,ln,lp) in enumerate(E,1):
    if lp:c+=['-stream_loop','-1']
    c+=['-i',pth(n)];f.append(f'[{i}]aresample=48000,atrim=0:{ln},volume={min(20,lu-lv[n]):.1f}dB,afade=t=in:d={.3 if lp else .005},afade=t=out:st={ln-.3 if lp else max(0,ln-.1)}:d={.3 if lp else .1},adelay={int(st*1000)}:all=1[a{i}]');m+=f'[a{i}]'
f.append(f'{m}amix=inputs={len(E)+1}:duration=first:normalize=0,alimiter=limit=0.9:level=false,atrim=0:{D},afade=t=out:st={D-.5}:d=0.5[o]')
subprocess.run(c+['-filter_complex',';'.join(f),'-map','[o]','-ac','2','-ar','48000','au/mix.wav'],check=True)
