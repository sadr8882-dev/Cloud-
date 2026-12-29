import subprocess,numpy as np
SR=44100;N=int(66.3*SR);out=np.zeros((N,2))
def ld(n,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.01,fo=.2,sk=0,af=''):
    a=ld(n,af)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=max(1,int(fi*SR));o=min(k,int(fo*SR));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
low='asetrate=44100*0.6,aresample=44100'
def rain(a,b,g,**k):
    t=a
    while t<b:l=min(10.5,b-t+.4);put('rain',t,g,l,k.get('fi',.25),.4);t+=10
rain(0,4.1,.07,fi=.01);put('eboom',0,.10,2.4,fo=1.5);put('thorn',.1,.05,2.4,fo=.5,af=low);put('heart',2.55,.12,1.6);put('whoosh',3.85,.09,1.2)
for t in(4.2,8.9):put('hall',t,.035,4.9 if t<5 else 5,.3,.4)
put('thud',5.13,.16,1.2);put('whoosh',5.05,.05,1);put('paper',5.35,.12);put('thud',5.8,.10,1);put('laugh',5.5,.085);put('laugh',7.7,.055,1.5)
put('hall',12.2,.018,5,.4,.8);put('sob',9.4,.055,1.9);put('sob',11.0,.085,1.9);put('paper',13.4,.03,.6);put('belly',16.3,.15)
put('hall',17.5,.022,5,.3,1);put('steps',17.6,.05,1.7);put('magic',18.35,.035,1.0);put('steps',19.3,.05,2);put('steps',21.2,.025,2,fo=.8)
rain(23.5,32.6,.075);put('thunder',23.7,.10,3.4,fo=1.5);put('steps',24.0,.025,2)
put('thorn',26.1,.13,1.9,fo=.4);put('skid',26.4,.09,1.8);put('storm',26.1,.03,6,.2,.4);put('run',29.95,.11,1.4);put('riser',30.75,.11,2,fo=.05);put('thorn',30.6,.12,2.05,fo=.05);put('brake',31.4,.10);put('whoosh',31.8,.12,.9);put('gasp',31.95,.05)
put('impact',32.7,.20,2.2,fo=1.6);put('glass',33.0,.045,1.2)
rain(34.4,41.6,.028,fi=1.5);put('gasp',35.2,.07);put('heart',34.6,.05,4,.8,.5,af='atempo=0.8');put('heart',38.3,.045,2.9,.1,.8,af='atempo=0.65');put('heart',41.35,.09,.75,.01,.2,af='atempo=0.65')
put('sigh',40.0,.03,1.6);put('riser',41.6,.05,1.3,.4,.2);put('whoosh',42.6,.07);put('warm',42.8,.06,3.2,.4,1);put('heaven',44.6,.05,2.5,.3,1);put('magic',45.0,.05,2,fo=1)
for t in(46.5,52,57.5):put('storm',t,.010,6,.8,.8,af=low)
put('warm',48.2,.03,3,.4,1);put('heaven',53.6,.05,2.5,.4,1)
for i in range(5):put('eboom',57.65+i*.32,.045+.012*i,1.0,fo=.7);put('magic',57.65+i*.32,.02,.8)
put('choir',60.2,.12,6,.6,.05);put('heart',59.9,.07,2);put('riser',61.1,.07,2,.1,.1);put('quake',62.1,.05,4,.6,.05);put('eboom',62.95,.16,3.2,fo=1);put('thunder',64.6,.09,1.7,fo=.05);put('boom',64.85,.10,1.4,fo=.05)
v=np.fromfile('au/voice.f32','<f4').astype(float)[:N];env=np.convolve(np.abs(v),np.ones(6615)/6615,'same');env=np.clip(env/.06,0,1);out*=(1-.45*env)[:,None];out[:len(v)]+=v[:,None]*1.15
s0=int(33.15*SR);s1=int(34.3*SR)
i=int(.025*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.2)/1.2
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
