import subprocess,numpy as np,sys
def feat(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,'<i2').astype(float)
    x=x/np.sqrt((x**2).mean());f0=[];M=[];ed=np.geomspace(80,7600,27)
    fr=np.fft.rfftfreq(1024,1/16000);B=[(fr>=a)&(fr<b) for a,b in zip(ed,ed[1:])];B=[q for q in B if q.any()]
    for i in range(0,len(x)-1024,400):
        w=x[i:i+1024]*np.hanning(1024)
        if (w**2).mean()<.05:continue
        a=np.fft.irfft(abs(np.fft.rfft(w,4096))**2)[:400];k=40+a[40:270].argmax()
        if a[k]>.45*a[0]:f0.append(16000/k)
        S=abs(np.fft.rfft(w))**2;M.append([np.log(S[q].mean()+1e-6) for q in B])
    m=np.array(M).mean(0);return np.percentile(f0,[10,50,90]).round(),m-m.mean(),len(x)/16000
r=feat('../g8/au/vo.mp3');print('day3',r[0])
for f in ['../g5/au/vo.mp3']+sys.argv[1:]:
    q=feat(f);print(f,q[0],'spectrum distance',round(float(np.sqrt(((q[1]-r[1])**2).mean())),3),'sec',round(q[2],1))
