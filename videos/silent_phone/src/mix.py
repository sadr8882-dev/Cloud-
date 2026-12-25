import re
s=open('../work/mix.py').read()
a=s.index("info=json.load(open('shots_t.json'));");s=s.replace("info=json.load(open('shots_t.json'));","").replace("DUR=T['dur']+2.6","DUR=65.6")
i=s.index("L=T['lines'];sc={}");j=s.index("v,_=sf.read('voice.wav'")
E='''
snd('street',0,.12,8.2);snd('apples',.1,.6);snd('wind',5,.10,3)
for t in(.9,3.2,5.2,11.8,13.1,15.5,17.8,19.4,22.35,29.7,31.45,34.55,37.2,39.75,50.25,51.6):snd('whoosh',t-.14,.16)
snd('rewind',7.75,.5,2.3);snd('hit',10.03,.5);snd('crowd',10.05,.22,18);snd('chips',13.15,.4);snd('chips',15.85,.65);snd('cash',15.6,.2,1.6);snd('heart',17.9,.55,3.6)
snd('roulette',19.35,.55,4.2);snd('hit',21.42,.4);snd('riser',21.5,.22);snd('hit',23.5,.8);snd('ring',24.1,.16);snd('hit',24.05,.35)
for k in range(4):snd('tinclose',26.3+k*.2,.22)
snd('night',28.2,.12,15);snd('gulp',29.75,.6)
for k in range(9):snd('bottle',29.7+k*.16,.28)
snd('argue2',31.5,.45,5.1);snd('knock',33.2,.4);snd('heart',34.5,.6,2);snd('plate',36.58,.8);snd('hit',36.6,.6);snd('sob',40.4,.22)
snd('wind',43.0,.28,8);snd('clock',48.3,.3,3.2);snd('paper',48.6,.2);snd('paper',49.2,.2);snd('clock',50.3,.5,1.6);snd('wind',51.6,.12,6)
snd('sparkle',58.6,.35);snd('riser',60.9,.12,.7);snd('hit',61.6,.4);snd('phone',63.28,.6,1.4)
'''
s=s[:i]+"L=T['lines']\n"+E+s[j:]
open('mix_run.py','w').write(s)
