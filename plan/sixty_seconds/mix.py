import subprocess,numpy as np
SR=44100;N=int(58.0*SR);out=np.zeros((N,2))
def ld(n,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.01,fo=.2,sk=0,af='',g2=None):
    a=ld(n,af)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=max(1,int(fi*SR));o=min(k,int(fo*SR));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None]
    if g2 is not None:a*=np.geomspace(1,g2/g,k)[:,None]
    s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
put('fest',0,.034,13.0,.03,.9);put('taiko',0,.036,12.75,.02,.5)
for t in(8.9,10.0,11.0):put('whoosh',t,.05,.7)
put('snap',12.72,.03,.3);put('suck',12.5,.085,5.9,.5,1.5);put('wind',12.9,.018,7,1,1);put('wind',19,.020,6,1,1)
put('chk' if False else 'cloth',18.3,.03,.6);put('heart',20.0,.07,2.6,.4,.3);put('riser',21.0,.06,1.85,.6,.05)
put('boom',22.1,.10,1.5);put('whoosh',22.0,.08,.7);put('gasp',20.9,.0,.5)
put('roar',22.2,.016,15.6,1.5,1.5,g2=.05);put('roar',32,.030,15.9,2,.05,g2=.17);put('quake',33,.03,7,1,1);put('quake',39.5,.045,8.6,1,.1)
put('panic',23.0,.055,9,.2,1.2);put('panic',31.5,.020,8.5,1,2)
for i in range(24):put('thud',25.3+i*.31,.045 if i%2 else .055,.25)
put('cloth',24.4,.06,.7);put('cloth',33.2,.06,.9);put('wave',34.7,.05,5,.8,1.5);put('wave',39.6,.06,5,.8,1.2)
put('heart',42.6,.09,2.4,.3,.3);put('whoosh',46.25,.10,.7);put('riser',45.9,.07,1.4,.4,.03)
put('crash',47.25,.20,1.55,.02,.35);put('eboom',47.3,.16,1.5,.01,.4);put('impact',47.35,.12,1.4,.01,.4)
put('calm',49.4,.030,8.6,.8,.9);put('ding',51.0,.022,2.5,.01,1.5)
v=np.fromfile('au/voice.f32','<f4').astype(float)[:N];env=np.convolve(np.abs(v),np.ones(6000)/6000,'same');duck=1-.50*np.clip(env/.05,0,1);out*=duck[:,None];out[:len(v)]+=v[:,None]*1.15
out[int(48.45*SR):int(49.4*SR)]*=0;i=int(.03*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.15)/1.15
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14.6:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
