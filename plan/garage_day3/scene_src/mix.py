import subprocess,json
D=71.0;w=json.load(open('wt.json'));B7,B8,B9,B10=36.65,w['The7']-.1,40.9,45.35
W=lambda k:w[k]
E=[('wind',0,-35,20.9,1),('wind',32.35,-35,8.6,1),('wind',41.6,-27,3.8,1),('wind',51.2,-33,3,1),('wind',56.8,-42,14.2,1),
('hearts',0,-22,2.8,0),('hearts',1.5,-26,2.2,0),('coins',W('twenty-five0')+.2,-20,1.5,0),
('pop',W('Comments.1')-.05,-20,.6,0),('pop',W('Shares.1')-.05,-20,.6,0),('pop',W('followers.1')+.5,-24,.6,0),('coins',W('Eight1'),-21,1.5,0),('coins',W('fifty-five1'),-23,1.5,0),
('thud',W('same2')-.05,-21,1.2,0),('thud',W('^Clean.2')-.05,-20,1.2,0),('thud',W('Clean.2')-.05,-20,1.2,0),('thud',W('Clean2')-.05,-18,1.2,0),
('plop',18.8,-19,1,0),('sneeze',W("you're3")-.72,-20,.8,0),
('metal',W('shovel.4')-.05,-21,1.2,0),('shovel',W('shovel.4')+.05,-24,1.4,0),('coins',W('Twenty-five4'),-22,1.4,0),
('broom',W('broom,5')-.35,-22,1.3,0),('bag',W('trash5')-.05,-20,1.2,0),('coins',W('Twenty-eight.5'),-22,1.3,0),
('metal',W('two6')-.05,-17,1.3,0),('metal',W('big6'),-16,1.3,0),('coins',W('One6'),-20,1.5,0),
('shovel',32.4,-20,1.6,0),('shovel',B8,-24,2.2,0),('dog',B8+.1,-23,1.4,0),('plop',W('helped...7')+.1,-18,1,0),('plop',W('helped...7')+.7,-20,1,0),
('broom',36.7,-23,2.4,0),('bag',37.5,-23,1.4,0),('metal',37.9,-22,1,0),('metal',38.15,-22,1,0),('coins',W('Gone8')+.05,-22,1.4,0)]+[('pop',38.5+k*.15,-25,.4,0) for k in range(8)]+[
('crumble',W('walls...9')-.05,-18,2,0),('crumble',W('were9')-.05,-22,2,0),('crumble',W('apart.9')-.05,-21,2,0),('creak',W('Holes9')-.3,-22,1.6,0),('beamhit',W('Holes9')-.05,-18,1.3,0),('crumble',W('everywhere!9')-.05,-18,1.6,0),
('crumble',W('bricks.10')-.05,-21,1.2,0),('thud',W('Cement.10')-.05,-17,1.2,0),('thud',W('Cement.10')+.11,-20,1.2,0),('beamhit',W('Steel10')-.03,-18,1.2,0),('beamhit',W('Steel10')+.13,-20,1.2,0),('register',W('Six10')-.1,-22,1.8,0),('coins',W('fifty10'),-21,1.5,0),
('trowel',51.2,-22,2.4,0),('beamhit',51.85,-21,1.1,0),('beamhit',52.25,-21,1.1,0),('beamhit',52.75,-20,1.1,0),('pop',W('lost11')+.15,-22,.6,0),
('broom',56.95,-22,2.0,0),('clang',W('hit12'),-15,1.5,0),
('rumble',60.3,-34,5.3,1),('rumble',65.6,-33,5.4,1),('keys',W('And13')+.5,-20,1.5,0),('clang',W("doesn't13")+.32,-25,1,0),
('pop',W('Thirty-two14')-.05,-22,.6,0),('pop',W('tell14'),-23,.6,0),('beamhit',W('how14')-.1,-19,1,0),('beamhit',W('how14')+.52,-19,1,0),('beamhit',W('how14')+1.14,-19,1,0)]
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
