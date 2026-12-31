import parselmouth
from parselmouth.praat import call
for n in('liam1','liam2','will1','alex1'):
    s=parselmouth.Sound(f'v/{n}.wav');p=s.to_pitch(None,75,600);m=call(p,'Get quantile',0,0,.5,'Hertz')
    o=call(s,'Change gender',75,600,1.20,max(245,min(m*1.12,268)),1.0,1.0);o.save(f'v/boy_{n}.wav','WAV')
