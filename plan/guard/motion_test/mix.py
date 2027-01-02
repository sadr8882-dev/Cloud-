import subprocess,numpy as np
SR=44100;N=int(11.9*SR);out=np.zeros((N,2))
def ld(n,af=''):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3']+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.01,fo=.2,sk=0,af=''):
    a=ld(n,af)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=max(1,int(fi*SR));o=min(k,int(fo*SR));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
low='asetrate=44100*0.6,aresample=44100'
def bed(n,a,b,g,L=8,**k):
    t=a
    while t<b-.1:l=min(L+.4,b-t+.3);put(n,t,g,l,k.get('fi',.3),.4,af=k.get('af',''));t+=L
H=[3.971,5.454,6.758]
bed('rain',0,11.9,.034,8,fi=.02);bed('storm',0,11.9,.014,9,fi=.05);bed('fire',0,3.6,.008,3.2)
put('bigthunder',.02,.07,2.4);put('doom',0,.06,2.3,.02,.6)
# blade dragged over the stones
rng=np.random.default_rng(3);n=int(3.35*SR);w=rng.normal(size=n);F=np.fft.rfft(w);q=np.fft.rfftfreq(n,1/SR);G=sum(g*np.exp(-((q-f)/(f*.035))**2) for f,g in((1850,1),(2900,1.1),(4300,.9),(6100,.6)))+.16*np.exp(-((q-2600)/2300)**2);a=np.fft.irfft(F*G,n)
t=np.arange(n)/SR;k=np.convolve(np.abs(rng.normal(size=n)),np.ones(900)/900,'same');k=(k-k.min())/(k.max()-k.min());walk=.45+.55*np.clip(np.sin(2*np.pi*(t-.2)/1.47),0,1);a=a/np.sqrt((a**2).mean())*walk*(.35+.9*k)*np.clip(t/.03,0,1)*np.clip((3.35-t)/.15,0,1);out[:n]+=(a*.030)[:,None]
for x,g in((.425,1),(1.183,.9),(1.892,1),(2.658,.9),(3.50,.7),(3.86,.8)):put('thud',x-.02,.10*g,.45);put('chk',x,.05*g,.3);put('boom',x-.01,.045*g,.5)
put('shing',3.38,.12,.9);put('cloth',3.45,.05,.8)
for i,h in enumerate(H):
    put('steps',h-1.5,.035+.01*i,1.25,.3,.1);put('whoosh',h-.20,.17,.55);put('shing',h-.02,.16,.8);put('slam',h,.17,.9);put('impact',h,.17,1.5,fo=1);put('thunder',h+.05,.05,1.2);put('thud',h+1.02,.11,.5);put('cloth',h+.1,.05,.6)
put('whoosh',5.62,.12,.5);put('cloth',5.7,.06,.6);put('riser',6.15,.06,.6,.3,.02);put('eboom',6.76,.19,2,fo=1);put('quake',6.76,.07,1.1,.02,.5)
put('chk',7.95,.05,.3);put('thud',8.0,.07,.4);put('thud',8.45,.07,.4);put('cloth',8.0,.05,.8)
put('heart',8.9,.10,1.35,.2,.2);put('riser',9.3,.10,.82,.5,.01);put('bigthunder',10.06,.15,1.8,fo=.2);put('fire',10.1,.04,1.7,.05,.1);put('doom',10.1,.10,1.75,.02,.1);put('impact',10.1,.13,1.7,fo=.5)
i=int(.025*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.2)/1.2
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())