import subprocess,numpy as np
SR=44100;N=int(34*SR);out=np.zeros((N,2))
def ld(n):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4').reshape(-1,2).astype(float);return a/np.sqrt((a**2).mean()+1e-9)
def put(n,t,g,l=None,fi=.02,fo=.3,sk=0):
    a=ld(n)[int(sk*SR):];a=a[:int(l*SR)] if l else a;a=a.copy();k=len(a);i=int(fi*SR);o=int(fo*SR);a[:i]*=np.linspace(0,1,i)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];s=int(t*SR);e=min(N,s+k);out[s:e]+=a[:e-s]*g
put('amb',0,.055,9.2,.05,.5);put('heart',0,.10,2.55,.05,.15);put('pop',2.55,.15);put('pop',5.55,.08);put('off',8.35,.17,fo=.8)
put('night',9.6,.05,6.9,.8,2);put('fly',12.3,.12,5,.8,1.6);put('crack',18.0,.13,5.6,1.5,.05)
put('boom',23.68,.30,8,.005,2.5);put('dive',27.2,.13,4,.8,.8);put('wave',29.0,.20,5,1.6,.12)
i=int(.10*SR);out[-i:]*=np.linspace(1,0,i)[:,None]
out=np.tanh(out*1.1)/1.1
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=18','-ar','44100','au/fin.wav'],input=out.astype('<f4').tobytes())
