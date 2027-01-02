# voice track: pieces (file, from, to, at, gain, filter)
import subprocess,numpy as np,json
SR=44100;TT=58.0
V=[('n1',.1,3.75,.25),('n1',5.0,6.35,4.35),('n1',7.35,9.56,6.25),('h1',.25,2.76,8.45),('k1',.1,2.0,10.75),('r1',.1,2.84,13.35),('h2',0,2.4,18.1),('k2',.05,1.0,21.35),('k2',1.3,3.86,22.85),('h3',.3,3.2,26.5),('k3',.05,1.3,29.55),('k3',1.42,2.19,30.95),('k4',.25,2.03,34.05),('h4',.1,99,35.85),('k5',.05,1.5,39.95),('k5',1.7,3.31,41.5),('h5',.95,3.97,44.2),('n2',.05,1.9,50.9),('n2',2.35,4.98,53.1)]
GN=dict(k2=1.25,k4=1.25,h5=1.4,r1=1.1,n1=.95,n2=.95)
out=np.zeros(int(TT*SR));tr={}
for n,a,b,t in V:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'<f4').astype(float)
    act=x[np.abs(x)>.02];x=x/np.sqrt((act**2).mean())*.13*GN.get(n,1);x=x[int(a*SR):int(b*SR)].copy();k=int(.02*SR);x[:k]*=np.linspace(0,1,k);x[-3*k:]*=np.linspace(1,0,3*k);s=int(t*SR);e=min(len(out),s+len(x));out[s:e]+=x[:e-s];tr.setdefault(n[0],np.zeros(len(out)))[s:e]+=x[:e-s]
out.astype('<f4').tofile('au/voice.f32');E={}
for k,x in tr.items():
    n=int(TT*60);w=SR//60;r=np.sqrt((x[:n*w].reshape(n,w)**2).mean(1));r=np.convolve(r,[.25,.5,.25],'same');E[k]=[round(float(min(1,v/.17)),2) for v in r]
json.dump(E,open('ep.json','w'));print({k:len(v) for k,v in E.items()})
