import subprocess,json,numpy as np
SR=44100;DUR=38.7;N=int(DUR*SR);out=np.zeros(N)
# file,start,end,at,tempo,who,gain
P=[('n1',.15,1.2,.12,1,'i',1.05),('n1',1.32,2.45,1.22,1,'i',1.05),('n1',2.98,4.06,2.5,1,'i',1),('n1',4.64,5.66,3.56,1.08,'i',1.05),('n1',5.84,6.7,4.5,1,'i',1.3),
('n2',.16,.76,5.35,1,'i',.95),('n2',2.1,2.74,5.95,1,'i',1.1),('n2',3.28,4.3,6.65,1,'i',1.35),('n3',.68,1.14,7.95,1,'i',.95),('n3',1.42,2.35,8.5,1,'i',.95),
('n4',.8,1.3,11.0,1,'i',1.3),('n4',1.56,2.9,11.4,1.08,'i',1.3),('n4',3.28,4.5,12.72,1,'i',1.2),('n4',4.68,5.6,13.88,1,'i',1.35),
('m1',.14,2.35,14.9,1.05,'m',1.4),('n5',.1,1.0,18.9,1,'i',1.1),('n5',1.12,1.76,19.78,1,'i',1.3),('n5',2.06,2.78,20.42,1.05,'i',1.15),('n5',3.34,4.08,21.12,1,'i',1.35),
('n6',.04,.74,23.02,1,'i',1.35),('n6',1.06,2.45,23.62,1.3,'i',1.35),('n7',.2,2.3,26.56,.9,'x',.9),('m2',.1,.78,30.45,1,'m',.9),('m2',1.48,1.92,31.15,1,'m',.95),
('k1',.1,.66,33.25,1,'k',1.15),('k1',1.18,1.86,34.7,1,'k',1.25),('k1',2.58,5.05,36.08,1,'k',1.7)]
M={k:np.zeros(int(DUR*60)+2) for k in 'nmikx'}
for f,a,b,at,tp,w,g in P:
    fl=f'atrim={a}:{b},asetpts=N/SR/TB,atempo={tp}'
    if w=='i':fl+=',asetrate=44100*0.955,aresample=44100,atempo=1.047'
    if w=='i':fl+=',aecho=0.8:0.5:55|95:0.22|0.14,highpass=f=120'
    if w=='k':fl+=',asetrate=44100*0.86,aresample=44100,atempo=1.14,bass=g=3:f=140,aecho=0.8:0.55:110|240:0.25|0.16'
    r=subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-af',fl,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(r,'<f4').astype(float).copy();x/=np.sqrt((x**2).mean())+1e-9;x=np.tanh(x*.45)/.45
    k=int(.008*SR);x[:k]*=np.linspace(0,1,k);k=int(.03*SR);x[-k:]*=np.linspace(1,0,k)
    s=int(at*SR);e=min(N,s+len(x));out[s:e]+=x[:e-s]*g*.16;print(f,at,round(e/SR,2))
    for i in range(int(at*60),min(len(M[w]),int(e/SR*60)+1)):
        q=x[max(0,int(i/60*SR)-s):max(0,int((i+1.6)/60*SR)-s)]
        if len(q):M[w][i]=max(M[w][i],min(1,np.sqrt((q**2).mean())/1.35))
M['n']=np.maximum(M['i'],0)
J={k:[round(float(v),2) for v in np.convolve(m,[.25,.5,.25],'same')] for k,m in M.items()};json.dump(J,open('ep.json','w'))
out.astype('<f4').tofile('au/voice.f32')
