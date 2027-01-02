import subprocess,numpy as np
SR=44100;N=int(63.2*SR);out=np.zeros((N,2))
def ld(n,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.01,fo=.2,sk=0,af=''):
    a=ld(n,af)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=max(1,int(fi*SR));o=min(k,int(fo*SR));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
low='asetrate=44100*0.6,aresample=44100'
def bed(n,a,b,g,L=8,**k):
    t=a
    while t<b-.1:l=min(L+.4,b-t+.3);put(n,t,g,l,k.get('fi',.3),.4,af=k.get('af',''));t+=L
bed('rain',0,12.4,.030,8,fi=.02);bed('fire',0,12.3,.006,6)
put('doom',0,.09,2.3,.02,.5);put('riser',.05,.05,.3,.05,.05);put('shing',.18,.08,.9);put('bigthunder',.05,.07,2.2)
put('roar11',1.12,.05,.5,.05,.1);put('whoosh',1.45,.14,.5);put('slam',1.60,.16,1);put('shing',1.61,.17,.9);put('impact',1.61,.17,1.4,fo=1);put('thud',2.3,.10,.4)
put('thunder',2.5,.09,2.2);put('doom',2.45,.07,2.3,.05,.6);put('thunder',4.2,.06,1)
def hit(t,g=1):put('whoosh',t-.12,.13*g,.45);put('shing',t,.14*g,.7);put('slam',t,.13*g,.8);put('impact',t,.13*g,1.1,fo=.8);put('thud',t+.75,.08*g,.4)
bed('steps',4.9,6.9,.03,4);hit(5.83);hit(6.90,1.1)
put('ding',7.72,.08,.8);put('shing',8.47,.10,.7);put('growl',9.25,.10,1.1,.05,.2);put('heart',9.3,.10,1.1,.02,.2)
put('warm',10.9,.04,1.8,.5,.3);put('creak',11.0,.04,.9);put('riser',11.9,.06,.63,.3,.02)
bed('birds',12.5,26.2,.020,8,fi=.3);bed('wind',12.5,26.2,.006,8);put('warm',12.5,.03,4,.2,1)
for k in range(13):put('cloth',12.75+k*.30,.028,.15,fo=.06)
put('magic',17.0,.05,2.4,.4,.6);put('warp',18.2,.04,1.2);put('cloth',19.9,.06,.4);put('thud',20.5,.10,.4);put('heart',19.9,.08,2.2,.05,.3);put('magic',22.3,.025,2.5,.3,.6);put('heart',24.0,.06,2,.05,.3)
bed('fire',26.2,31.9,.012,6,fi=.4);put('warm',26.3,.03,4,.5,1);put('choir',26.4,.016,5,.8,1);put('cloth',30.0,.05,.4);put('shing',30.6,.04,.6);put('slam',31.12,.10,.6);put('impact',31.12,.09,1,fo=.7)
bed('wind',31.9,36.6,.014,8,fi=.1);put('slam',32.38,.14,.7);put('impact',32.38,.14,1.2,fo=.9);put('whoosh',34.18,.08,.5);put('birds',34.25,.02,1.2);put('whoosh',35.42,.08,.5);put('wind',35.5,.05,1.1,.05,.1)
put('bigthunder',36.62,.15,2.4);put('impact',36.63,.13,1.2,fo=.9);bed('rain',36.6,63.2,.030,8,fi=.05)
put('horn',39.9,.07,1.6,.05,.3);put('roar11',40.3,.07,1.3,.05,.3);bed('steps',40.1,41.5,.05,4,fi=.1);put('thunder',40.25,.11,1.3,fo=.2)
put('heart',41.6,.12,2.1,.02,.2);put('doom',41.55,.04,2.2,.1,.4);put('riser',43.0,.07,.72,.3,.02)
for a,g in((44.17,1),(44.47,.9),(44.77,1),(45.03,1.05)):hit(a,g)
put('whoosh',45.36,.13,.5);put('riser',45.4,.10,.48,.1,.01);put('eboom',45.9,.19,1.6,fo=.8);put('slam',45.9,.18,1);put('quake',45.9,.11,1.3,.02,.3);put('thud',46.5,.09,.4);put('thud',46.7,.08,.4)
bed('fire',48.05,48.75,.05,2,fi=.1);put('eboom',48.77,.17,1.0,fo=.5);put('boom',48.77,.17,.9);put('whoosh',49.1,.16,.55)
put('eboom',49.64,.21,2.4,fo=1.4);put('impact',49.64,.19,2,fo=1.4);put('slam',49.64,.15,1);put('quake',49.65,.10,1.6,.02,.6);put('shing',49.9,.09,1);put('thud',50.45,.13,.5);put('cloth',50.5,.07,.5);put('chk',50.75,.08,.4)
put('heart',51.3,.07,3.4,.1,.4);put('choir',51.4,.014,4,.8,1);put('creak',54.35,.10,1.1);put('wood',54.4,.05,.8);put('warm',54.4,.05,1.4,.5,.3)
put('growl',55.6,.04,1,.1,.2);put('thunder',56.6,.11,1.2,fo=.3)
put('warm',57.65,.05,2.6,.2,.5);put('magic',57.7,.035,2,.2,.5);put('choir',57.7,.02,2.5,.4,.3);put('riser',59.3,.13,1.05,.4,.01)
put('eboom',60.62,.19,2.5,fo=.5);put('impact',60.62,.18,2,fo=1.2);put('bigthunder',60.64,.13,2.5,fo=.3);put('choir',60.5,.08,2.65,.1,.05);put('quake',60.62,.09,2.5,.05,.05);put('shing',60.62,.10,1);put('slam',61.3,.15,1);put('boom',61.3,.14,1.6,fo=.6);put('roar11',61.3,.07,1.2,.05,.2);put('thunder',62.25,.14,.95,fo=.05);put('impact',62.22,.13,.95,fo=.05)
v=np.fromfile('au/voice.f32','<f4').astype(float)[:N];env=np.convolve(np.abs(v),np.ones(6615)/6615,'same');env=np.clip(env/.06,0,1);out*=(1-.45*env)[:,None];out[:len(v)]+=v[:,None]*1.15
i=int(.025*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.2)/1.2
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
