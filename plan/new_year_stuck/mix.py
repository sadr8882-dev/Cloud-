import subprocess,numpy as np
SR=44100;N=int(40.85*SR);out=np.zeros((N,2))
def ld(n,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.01,fo=.2,sk=0,af=''):
    a=ld(n,af)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=max(1,int(fi*SR));o=min(k,int(fo*SR));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
low='asetrate=44100*0.6,aresample=44100'
def bed(n,a,b,g,L=8,**k):
    t=a
    while t<b-.1:l=min(L+.4,b-t+.3);put(n,t,g,l,k.get('fi',.3),.4,af=k.get('af',''));t+=L
ice='asetrate=44100*0.7,aresample=44100'
bed('wind',0,8.5,.010,8,fi=.02);put('eboom',0,.09,1.6,fo=1.2,af=low);put('choir',0,.022,2.4,.1,.8,af=ice)
for i in range(5):put('snowstep',.05+i*.5,.06,.4)
put('impact',2.62,.07,1.4,fo=1);put('whoosh',3.92,.06,.6)
for i in range(4):put('scrib',4.05+i*.42,.05,.3)
put('impact',6.62,.12,1.8,fo=1.2);put('riser',7.5,.08,1.1,.2,.03)
bed('cheer',8.55,12.33,.05,3.5,fi=.03);bed('fw',8.6,12.3,.02,6)
for i in range(5):put('tick',8.7+i*.74,.13,.5);put('thud',8.7+i*.74,.09,.5)
put('riser',11.0,.13,1.32,.3,.01)
put('impact',12.34,.16,2.0,fo=1.4);put('eboom',12.34,.10,2.2,fo=1.6,af=low);put('glassb',12.36,.05,1.2,fo=.6);bed('wind',13.4,31,.008,8,fi=1.2);put('choir',13.0,.016,2.6,.6,.8,af=ice);put('heart',14.6,.05,1.2,.2,.3)
put('whoosh',15.45,.06,.5);put('whoosh',16.95,.08,.7,af=low);put('impact',15.62,.06,.9,fo=.6)
put('fireb',18.35,.012,2.7,.3,.3);put('sigh',18.35,.03,.6)
put('heart',21.1,.07,.75,.05,.05);put('ding',21.74,.10,1.2);put('snap',21.72,.05,.4)
put('impact',22.6,.12,1.2,fo=.8);put('whoosh',22.7,.07,.6);put('heart',23.2,.09,1.6,.05,.2,af='atempo=1.4')
put('magic',25.2,.03,1.2);put('snowstep',24.9,.05,.4);put('heart',27.1,.05,2.8,.2,.3);put('warm',28.4,.035,2.2,.4,.4)
put('whoosh',30.2,.06,.5);put('clothr',30.25,.04,.6)
put('ding',31.84,.09,1.2);put('magic',31.84,.08,1.2);put('impact',31.86,.10,1,fo=.7);put('riser',32.0,.14,1.55,.3,.01)
for x in(32.4,32.9,33.55):put('clang',x,.10,.6,fo=.4);put('thud',x,.13,.5)
put('eboom',33.56,.20,2.2,fo=1.4);put('impact',33.56,.17,2,fo=1.2);put('boom',33.6,.10,1.6,fo=1);bed('cheer',33.6,40.9,.075,3.5,fi=.02);bed('fw',33.6,40.9,.05,6,fi=.02);put('choir',33.7,.05,2.4,.1,.5)
for i in range(3):put('bell',33.6+i*1.15,.10,2.2,fo=1.6)
put('dog',34.2,.05,1);put('riser',37.9,.08,1.15,.2,.03);put('impact',39.05,.15,1.75,fo=1);put('boom',39.06,.11,1.7,fo=.9);put('choir',39.05,.07,1.8,.05,.05);put('bell',39.05,.09,1.8,fo=.6)
v=np.fromfile('au/voice.f32','<f4').astype(float)[:N];env=np.convolve(np.abs(v),np.ones(6615)/6615,'same');env=np.clip(env/.06,0,1);out*=(1-.45*env)[:,None];out[:len(v)]+=v[:,None]*1.15
i=int(.025*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.2)/1.2
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
