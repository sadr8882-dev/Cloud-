import subprocess,numpy as np
SR=44100;N=int(46.9*SR);out=np.zeros((N,2))
def ld(n,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.01,fo=.2,sk=0,af=''):
    a=ld(n,af)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=max(1,int(fi*SR));o=min(k,int(fo*SR));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
low='asetrate=44100*0.6,aresample=44100'
for t in np.arange(0,46,3.2):put('quake',t,.012,3.6,.5,.5,af=low+',lowpass=f=220')
put('roar',0,.09,fo=.5);put('quake',0,.06,3.9,.6,.1);put('skid',3.9,.10);put('boom',4.0,.05,1.5,fo=1);put('heart',4.4,.05,1.9);put('whoosh',6.4,.09)
put('warp',10.25,.11,fo=.6);put('roar',11.3,.04,2,.1,.8);put('laser',14.4,.13,1.0,fo=.15)
put('boom',15.18,.24,fo=.6);put('eboom',15.18,.24,3.4,fo=1.6)
put('quake',25.4,.05,2.6,.8,.2);put('thunder',25.45,.09,2,fo=.8);put('whoosh',25.9,.07,af=low)
put('snap',27.86,.30);put('boom',28.0,.14,2.4,fo=1.4);put('dust',28.05,.09,fo=1)
put('thunder',30.45,.03,1.5,fo=.8)
put('glassb',35.95,.13,4.9,fo=.2);put('quake',36,.05,4.8,1.5,.1);put('heart',38.95,.09,1.7);put('eboom',40.72,.17,2.5,fo=1.4);put('glassb',40.72,.12,2,sk=2.6)
put('quake',41.2,.08,2.6,.3,.05);put('roar',40.95,.05,2.4,.3,.6,af=low);put('quake',43.75,.10,3.1,.05,.03);put('whoosh',41.4,.09);put('boom',43.78,.10,2.2,fo=1.2);put('thunder',43.8,.09,3.05,fo=.05)
v=np.fromfile('au/voice.f32','<f4').astype(float)[:N];env=np.convolve(np.abs(v),np.ones(6615)/6615,'same');env=np.clip(env/.06,0,1);out*=(1-.45*env)[:,None];out[:len(v)]+=v[:,None]*1.15
i=int(.025*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.2)/1.2
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
