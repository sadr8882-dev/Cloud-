import subprocess,numpy as np
SR=44100;N=int(37.2*SR);out=np.zeros((N,2))
def ld(n):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.02,fo=.3,sk=0):
    a=ld(n)[int(sk*SR):];a=a[:int(l*SR)] if l else a;a=a.copy();k=len(a);i=int(fi*SR);o=int(fo*SR);a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
put('amb',0,.055,9.2,.05,.5);put('heart',0,.10,2.55,.05,.15);put('pop',2.6,.10);put('pop',5.55,.08);put('off',8.35,.17,fo=.8)
put('night',9.6,.05,6.9,.8,2);put('fly',12.3,.12,5,.8,1.6);put('crack',18.0,.13,5.6,1.5,.05)
put('boom',23.68,.30,8,.005,2.5);put('dive',25.5,.12,3.4,.6,.8);put('wave',28.2,.11,3.6,1.6,1.2);put('pull',31.0,.14,2.9,.3,.5);put('quake',31.7,.16,2.75,1.0,.04);put('eboom',34.38,.36,2.82,.005,.10)
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','au/voice.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'<f4')[:N]
env=np.zeros(N);env[int(.5*SR):int(3.5*SR)]=1;env=np.convolve(env,np.ones(4410)/4410,'same');out*=(1-.55*env)[:,None];out[:len(v)]+=v[:,None]*.55
i=int(.10*SR);out[-i:]*=np.linspace(1,0,i)[:,None]
out=np.tanh(out*1.1)/1.1
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
