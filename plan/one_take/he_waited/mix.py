import subprocess,numpy as np
SR=44100;D=90;N=D*SR;out=np.zeros((N,2));C={}
def ld(n):
    if n not in C:
        b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
        a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);C[n]=a/np.sqrt((a**2).mean()+1e-9)
    return C[n]
def put(n,t,g,l=None,fi=.02,fo=.3,sk=0):
    a=ld(n)[int(sk*SR):];a=(a[:int(l*SR)] if l else a).copy();k=len(a);i=int(min(fi*SR,k/2));o=int(min(fo*SR,k/2));a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
def loop(n,a,b,g,x=1.2):
    L=len(ld(n))/SR-.3;t=a
    while t<b-.4:
        l=min(L,b-t+.01);put(n,t,g,l,x,x);t+=L-x
# weather beds, slow cross-fades between seasons
loop('sea',0,57,.030);loop('birds',0,16,.028,2.5);loop('autumn',13.4,26.8,.040,2.4);loop('bliz',24.2,37.6,.050,2.4);loop('birds',35.6,50.6,.030,2.4)
loop('autumn',49.6,54.0,.040,1.4);loop('bliz',52.8,56.6,.045,1.3);loop('birds',55.4,58.6,.028,1.0)
loop('tick',46,57.6,.018,.8);loop('rain',56.8,69.3,.055);loop('dawn',69.2,90,.022);loop('sea',69.4,90,.030)
# seasons turning
for t in(13.9,25.0,35.6,46.4,50.4,53.4):put('whoosh',t,.022,2.6,.9,1.3)
# goodbye
put('whine',.2,.030,3,.1,.5);put('cloth',4.1,.05);put('horn',5.6,.045);put('door',6.3,.045);put('steps',6.1,.035);put('stepsbus',7.0,.03);put('stepsbus',7.9,.035);put('door2',8.95,.05);put('leave',9.4,.085,5.6,.2,2.2);put('bark',9.7,.055);put('tumble',10.75,.030);put('whine',11.3,.045,2.6)
# autumn, winter, spring
put('arrive',16.6,.060,5,.8,1.2);put('door',19.05,.04);put('door2',21.8,.035);put('steps',20.4,.030);put('steps',21.6,.026);put('leave',21.8,.040,5,.4,2);put('sigh',23.3,.050)
for t in(27.0,28.6):put('snowstep',t,.035,1.8,.05,.5)
put('whine',30.3,.030,2.4);put('cloth',31.9,.05);put('cloth',32.8,.070);put('snowstep',35.6,.028,1.8);put('snowstep',37.2,.016,1.5);put('cloth',36.7,.06);put('bark2',41.3,.045)
put('pass',50.3,.040,3.6,.5,1.2);put('pass',54.0,.040,3.4,.5,1.2)
# night
put('thunder',60.6,.090,5,.02,1.5);put('pass',62.6,.085,5,.9,1.6);put('whine',65.0,.040,2.0,.1,.6);put('heart',63.8,.055,3.6,.8,.9);put('sigh',66.5,.075);put('lamp',67.55,.016)
# return
put('arrive',69.3,.065,5,1.2,1);put('door',71.95,.05);put('stepsbus',72.5,.03);put('steps',73.8,.035);put('steps',74.8,.033);put('steps',77.6,.032);put('cloth',79.0,.045);put('cloth',80.2,.03)
put('pup2',81.4,.030,2.6,.05,.6);put('cloth',82.7,.05);put('cloth',84.4,.04);put('pup2',84.8,.045,3.0);put('bark2',86.6,.035);put('birds',84.5,.026,5.5,1.5,1)
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','au/voice.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'<f4')[:N].astype(float)
S=[(.45,5.7,.62),(76.0,76.6,.95),(80.5,81.6,1.0),(82.3,83.1,.8)]
env=np.zeros(N)
for a,b,g in S:
    i,j=int(a*SR),int(b*SR);env[i:j]=1;out[i:j]+=0
    x=v[int((a-.05)*SR):int((b+.05)*SR)];r=np.sqrt((x**2).mean()+1e-9);v[int((a-.05)*SR):int((b+.05)*SR)]=x/r*.155
K=8820;c=np.cumsum(np.r_[np.zeros(K),env,np.zeros(K)]);env=((c[2*K:]-c[:-2*K])/(2*K))[:N];env=np.pad(env,(0,N-len(env)))
out*=(1-.55*np.clip(env,0,1))[:,None];out+=v[:,None]
i=int(.8*SR);out[-i:]*=np.linspace(1,0,i)[:,None];out=np.tanh(out*1.1)/1.1
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
for k in range(0,90,5):print(k,round(20*np.log10(np.sqrt((out[k*SR:(k+5)*SR]**2).mean())+1e-9),1),end=' | ')
