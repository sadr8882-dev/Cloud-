import subprocess,json,numpy as np
SR=44100;DUR=41.2;N=int(DUR*SR);out=np.zeros(N)
# file,start,end,at,tempo,who,gain
P=[('n1',.08,2.12,.12,1.0,'n',.95),('n1',3.3,3.78,2.35,1,'n',.95),('n1',4.62,7.5,2.85,1.06,'n',1),
('w1',.08,2.0,5.75,1,'w',1),('w2',.08,1.88,8.15,1,'w',1.1),('w2',2.5,3.42,11.15,1,'w',1.05),('w2',4.1,4.9,12.2,1,'w',1.05),
('w3',.1,1.3,13.4,1,'w',1.15),('w3',2.12,3.25,15.2,1,'w',1.3),('n2',.18,.75,16.95,1,'n',1.15),('n2',1.34,3.1,17.75,1,'n',1.15),
('w4',.05,1.25,19.7,1,'w',1.1),('w4',1.95,2.95,21.65,1,'w',1.05),('w4',3.6,5.05,22.75,1,'w',1.05),
('n3',.3,1.0,24.35,1,'n',1.1),('n3',1.72,2.65,25.1,1,'n',1.25),('w5',.1,1.1,26.2,1,'w',1.4),('w5',1.6,3.0,27.32,.85,'w',1.6),
('n4',.12,1.2,32.0,1,'i',.85),('n4',1.82,4.15,33.1,1,'i',.85),('m1',.05,.6,35.75,1,'m',.75),('m1',.85,1.65,36.35,1,'m',.75),('n4',4.9,5.4,37.4,1,'i',.95),('n5',.15,1.28,38.0,1,'i',1.0),('n5',2.26,4.1,39.15,.82,'i',1.45)]
M={k:np.zeros(int(DUR*60)+2) for k in 'nwmi'}
for f,a,b,at,tp,w,g in P:
    fl=f'atrim={a}:{b},asetpts=N/SR/TB,atempo={tp}'
    if w in 'ni':fl+=',asetrate=44100*0.955,aresample=44100,atempo=1.047'
    if w=='i':fl+=',aecho=0.8:0.5:55|95:0.22|0.14,highpass=f=120'
    if w=='w':fl+=',asetrate=44100*0.93,aresample=44100,atempo=1.04,bass=g=3:f=140,aecho=0.8:0.55:110|240:0.25|0.16'
    r=subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-af',fl,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(r,'<f4').astype(float).copy();x/=np.sqrt((x**2).mean())+1e-9;x=np.tanh(x*.45)/.45
    k=int(.008*SR);x[:k]*=np.linspace(0,1,k);k=int(.03*SR);x[-k:]*=np.linspace(1,0,k)
    s=int(at*SR);e=min(N,s+len(x));out[s:e]+=x[:e-s]*g*.16;print(f,at,round(e/SR,2))
    for i in range(int(at*60),min(len(M[w]),int(e/SR*60)+1)):
        q=x[max(0,int(i/60*SR)-s):max(0,int((i+1.6)/60*SR)-s)]
        if len(q):M[w][i]=max(M[w][i],min(1,np.sqrt((q**2).mean())/1.35))
J={k:[round(float(v),2) for v in np.convolve(m,[.25,.5,.25],'same')] for k,m in M.items()};json.dump(J,open('ep.json','w'))
out.astype('<f4').tofile('au/voice.f32')
