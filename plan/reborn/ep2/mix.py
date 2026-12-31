import subprocess,numpy as np
SR=44100;N=int(41.2*SR);out=np.zeros((N,2))
def ld(n,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.01,fo=.2,sk=0,af=''):
    a=ld(n,af)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=max(1,int(fi*SR));o=min(k,int(fo*SR));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
low='asetrate=44100*0.6,aresample=44100'
def bed(n,a,b,g,L=8,**k):
    t=a
    while t<b-.1:l=min(L+.4,b-t+.3);put(n,t,g,l,k.get('fi',.3),.4,af=k.get('af',''));t+=L
bed('storm',0,8,.012,5.5,fi=.02,af=low);put('eboom',.02,.10,2.0,fo=1.4)
for i in range(6):put('magic',.1+i*.27,.028+.004*i,.7)
put('choir',.0,.05,2.4,.3,.6);put('heart',2.2,.06,3.3,.1,.6,af='atempo=0.8');put('warm',5.6,.03,2.2,.3,.5);put('magic',6.1,.045,1.7);put('riser',6.6,.10,1.3,.2,.05);put('whoosh',7.65,.10)
put('impact',7.9,.13,2,fo=1.4);bed('fire',7.9,16.75,.03,8,fi=.05);bed('storm',7.9,16.8,.03,5.5,fi=.05);put('quake',7.9,.04,2.6,fo=.8);put('roar11',8.0,.055,1.9,fo=.4);put('quake',8.6,.05,.8);put('quake',9.3,.05,.6)
put('whoosh',9.65,.08,.7);put('roar4',9.8,.17,1.25,fo=.1);put('boom',10.05,.09,1,fo=.7)
put('heart',11.0,.09,2.2,.05,.2);put('gasp',12.45,.05);put('whoosh',12.5,.05,.7);put('roar11',12.65,.035,.7,fo=.3,af='asetrate=44100*0.75,aresample=44100')
put('doom',13.25,.11,2.4,fo=.8);put('thunder',13.5,.11,2.4,fo=.8);put('thunder',15.12,.10,1.6,fo=.3);put('shing',15.2,.05,1.2);put('riser',15.7,.11,1.1,.1,.03);put('boom',15.05,.10,1.4,fo=.8)
put('whoosh',16.72,.10);put('heaven',16.8,.035,2.6,.1,.6);put('gasp',16.82,.05,.5)
put('warm',19.6,.04,2.2,.3,.6);put('magic',19.8,.05,1.2);put('impact',20.75,.12,1.6,fo=1.1);put('choir',20.7,.07,1.2,.1,.6)
put('whoosh',21.42,.05,.6);put('ding',21.72,.06,1.2);put('ding',21.96,.035,.8);put('ding',22.26,.035,.8);put('ding',22.6,.045,1);bed('storm',21.4,26,.010,5.5,af=low)
put('heart',24.2,.07,1.9,.05,.2,af='atempo=1.3');put('choir',26.05,.13,3,.2,.3);put('quake',26.1,.09,3,.2,.3);put('riser',26.0,.12,1.35,.1,.05);put('eboom',27.3,.17,1.8,fo=1);put('dive',27.35,.10,2,.05,.4);put('whoosh',27.4,.08);put('warp',27.6,.08,1.6,.2,.3)
put('birds',29.7,.035,6,1.2,.6);put('birds',35.4,.03,5.8,.5,.05);put('warm',29.6,.04,3.2,.8,1);put('creak',31.0,.03,1.2,.1,.4);put('cloth',31.4,.03,1.2,.1,.4);put('heart',33.0,.035,2.6,.4,.6,af='atempo=0.8');put('warm',34.3,.03,3,.6,1)
put('riser',37.9,.07,1.25,.2,.03);put('impact',39.12,.14,1.9,fo=1.2);put('choir',39.15,.06,2,.05,.05);put('boom',39.15,.09,1.6,fo=1)
v=np.fromfile('au/voice.f32','<f4').astype(float)[:N];env=np.convolve(np.abs(v),np.ones(6615)/6615,'same');env=np.clip(env/.06,0,1);out*=(1-.45*env)[:,None];out[:len(v)]+=v[:,None]*1.15
i=int(.025*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.2)/1.2
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
