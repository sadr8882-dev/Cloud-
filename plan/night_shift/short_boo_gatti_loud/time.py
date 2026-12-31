import json,subprocess,numpy as np
D=12.7;sr=48000;out=np.zeros(int(D*sr));F=int(D*30);mo={'X':[0]*F,'G':[0]*F}
S=[(.02,.5,'WHY DO'),(.5,.86,'GHOSTS'),(.86,1.2,'SAY'),(1.2,1.82,'BOO?!',1),(1.86,2.42,'WHY NOT'),(2.42,2.95,'HI?!',1),(3.0,3.55,'WHOA!',1),(3.58,4.02,'WHAT IS'),(4.02,4.32,'THAT'),(4.32,5.1,'NOISE?!',1),(5.12,5.7,"HE'S NOT"),(5.7,6.2,'TRYING TO'),(6.2,7.0,'SCARE YOU!',1),(7.1,7.85,"IT'S HIS..."),(7.95,8.72,"IT'S HIS...",1)]
L=[('a1','X',0,.18,3.1),('b1','X',2.95,.1,2.3),('d_3','X',5.1,.08,2.1),('e_2','X',7.05,.05,1.85),('g21_8','G',8.75,.08,1.62),('g21_8','G',10.38,2.12,4.6)]
for f,k,s,a,b in L:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,'<i2')/32768.
    x=x[int(a*sr):int(b*sr)].copy();w=int(.09*sr);env=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))+1e-4
    x=x*np.minimum((.30 if k=='G' else .24)/env,6 if k=='G' else 3.5)**(.45 if k=='G' else .6)*(1 if k=='G' else 1);q=x[abs(x)>.02];x=np.tanh(x*((.33 if k=='G' else .25)/np.sqrt((q**2).mean()))*1.1)/1.1
    x[:200]*=np.linspace(0,1,200);x[-900:]*=np.linspace(1,0,900);p=int(s*sr);n=min(len(x),len(out)-p);out[p:p+n]+=x[:n]
    for i in range(F):
        c=int((i/30-s)*sr)
        if 0<=c<len(x)-800:mo[k][i]=round(float(min(1,np.sqrt((x[max(0,c-300):c+1500]**2).mean())/.27)),2)
json.dump(dict(subs=[dict(a=x[0],b=x[1],t=x[2],big=len(x)>3) for x in S],mouth=mo,D=D),open('ep.json','w'))
subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','au/voice.wav'],input=(np.clip(out,-1,1)*32767).astype('<i2').tobytes())
