import subprocess,numpy as np
SR=44100;N=int(38.7*SR);out=np.zeros((N,2))
def ld(n,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.01,fo=.2,sk=0,af=''):
    a=ld(n,af)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=max(1,int(fi*SR));o=min(k,int(fo*SR));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
low='asetrate=44100*0.6,aresample=44100'
def bed(n,a,b,g,L=8,**k):
    t=a
    while t<b-.1:l=min(L+.4,b-t+.3);put(n,t,g,l,k.get('fi',.3),.4,af=k.get('af',''));t+=L
bed('wind',0,26.5,.010,8,fi=.02);put('doom',0,.05,2.3,.02,.5);put('heart',.1,.08,2.2,.02,.2);put('creak',1.3,.04,1.0)
put('riser',2.4,.06,1.9,.3,.05);put('growl',2.75,.10,2.0,.3,.3);put('thud',4.42,.16,.5);put('impact',4.42,.14,1.0,fo=.7);put('glassb',4.44,.05,.7,fo=.4)
put('creak',5.3,.035,1.2);put('cloth',6.65,.04,.5);put('heart',5.3,.05,2.3,.1,.2)
put('warm',8.0,.02,1.3,.3,.3)
put('wood',9.53,.20,2.4);put('impact',9.55,.18,1.6,fo=1);put('boom',9.56,.10,1.4,fo=1);put('roar4',9.85,.13,1.3,fo=.3);put('thud',10.1,.10,.4);put('thud',10.45,.10,.4)
put('heart',11.0,.09,3.6,.05,.2,af='atempo=1.5')
for i in range(9):put('cloth',12.7+i*.23,.03,.2,fo=.08)
put('growl',12.6,.05,2.2,.3,.3)
put('whoosh',14.8,.09,.5);put('impact',14.95,.10,1,fo=.7);put('growl',16.2,.07,1.0,.2,.2)
put('roar11',17.15,.17,1.45,.05,.12);put('quake',17.2,.06,1.4,.1,.1);put('riser',17.5,.06,1.0,.2,.02)
put('shing',18.58,.06,1.0);put('ding',18.6,.13,1.4);put('magic',18.65,.05,1.5);put('warp',18.55,.05,.8,fo=.5)
put('riser',21.0,.05,.93,.3,.01);put('ding',21.96,.10,.9);put('impact',21.98,.14,1.1,fo=.8)
put('whoosh',24.75,.09,.6,af=low);put('roar4',24.75,.07,.85,fo=.2);put('gasp',25.66,.13,.8,fo=.1);put('riser',25.65,.10,.88,.2,.01)
put('cry',26.55,.13,2.9,.01,.5);put('cry',26.6,.08,2.8,.01,.5,af='asetrate=44100*0.7,aresample=44100');put('eboom',26.56,.17,2.4,fo=1.4);put('impact',26.56,.16,2,fo=1.4)
put('wood',27.56,.20,1.8);put('boom',27.58,.15,2,fo=1.2);put('whoosh',27.7,.12,.8);put('wood',28.76,.11,1.6);put('roar11',28.3,.06,1.5,.1,.8,af='atempo=1.3');put('quake',27.6,.08,2.2,.05,.8)
bed('wind',30.0,33.0,.012,8,fi=.6);put('thud',30.0,.06,.5);put('creak',30.15,.03,.8);put('ding',32.2,.07,.9);put('pop',32.18,.12,.4)
put('doom',33.0,.09,2.6,.1,.6);bed('fire',33.0,38.7,.012,6,fi=.1);put('warp',33.35,.08,.9);put('thunder',33.55,.10,1.4)
put('impact',34.72,.13,1.3,fo=1);put('growl',34.5,.06,1.4,.2,.3);put('riser',35.0,.13,1.05,.3,.01)
put('eboom',36.06,.17,2.6,fo=.6);put('impact',36.06,.17,2,fo=1.2);put('thunder',36.08,.12,2.5,fo=.3);put('roar11',36.15,.10,2.5,.05,.1);put('roar4',36.3,.08,2.2,.05,.1);put('choir',36.1,.05,2.55,.1,.05);put('quake',36.1,.08,2.55,.05,.05);put('thunder',37.55,.12,1.1,fo=.05)
v=np.fromfile('au/voice.f32','<f4').astype(float)[:N];env=np.convolve(np.abs(v),np.ones(6615)/6615,'same');env=np.clip(env/.06,0,1);out*=(1-.45*env)[:,None];out[:len(v)]+=v[:,None]*1.15
i=int(.025*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.2)/1.2
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
