import subprocess,json,numpy as np
SR=44100;DUR=46.9;N=int(DUR*SR);out=np.zeros(N)
# file,start,end,at,tempo,who,gain
P=[('m1',.2,2.85,.15,1.2,'m',1),('m1',3.25,5.6,2.37,1.35,'m',1.05),('m2',1.12,3.5,4.35,1.2,'m',1),('m2',4.33,6.7,6.38,1.25,'m',.95),
('z1',.22,.62,8.65,1,'z',.8),('z1',.93,1.35,9.1,1,'z',.8),('z1',2.42,2.95,9.65,1,'z',.8),('g1',.08,4.0,10.9,1,'g',1.05),
('z2',.25,1.8,18.0,1,'z',.85),('z2',2.7,3.85,19.65,1,'z',.85),('g2',.12,.6,21.0,1,'g',1),('g2',1.02,1.55,21.5,1,'g',1),('g2',2.03,3.35,22.05,1,'g',1.05),
('z3',.22,1.85,23.9,1,'z',.85),('a1',.05,2.3,30.55,1,'c',.8),('a2',.05,1.9,30.6,.9,'g',.8),('a3',.05,2.4,30.52,1.05,'m',.7),
('z4',.08,1.2,33.1,1,'z',.9),('z4',1.52,3.0,34.3,1,'z',.9),('m3',.42,1.05,36.6,1,'m',.9),('m3',1.68,3.35,37.2,1,'m',.95),
('z5',.22,1.05,39.1,1,'z',.9),('z5',2.22,3.2,39.95,1,'z',.9),('e23',.12,3.62,41.2,1.2,'d',1.35),('e23',4.2,6.9,44.15,1,'d',1.5)]
M={k:np.zeros(int(DUR*60)+2) for k in 'mzgcd'}
for f,a,b,at,tp,w,g in P:
    fl=f'atrim={a}:{b},asetpts=N/SR/TB,atempo={tp}'
    if w=='m':fl+=',asetrate=44100*0.80,aresample=44100,atempo=1.25'
    if w=='d':fl+=',aecho=0.8:0.6:90|180:0.22|0.12'
    r=subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-af',fl,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(r,'<f4').astype(float).copy();x/=np.sqrt((x**2).mean())+1e-9;x=np.tanh(x*.45)/.45
    k=int(.008*SR);x[:k]*=np.linspace(0,1,k);k=int(.03*SR);x[-k:]*=np.linspace(1,0,k)
    s=int(at*SR);e=min(N,s+len(x));out[s:e]+=x[:e-s]*g*.16;print(f,at,round(e/SR,2))
    for i in range(int(at*60),min(len(M[w]),int(e/SR*60)+1)):
        q=x[max(0,int(i/60*SR)-s):max(0,int((i+1.6)/60*SR)-s)]
        if len(q):M[w][i]=max(M[w][i],min(1,np.sqrt((q**2).mean())/1.35))
J={k:[round(float(v),2) for v in np.convolve(m,[.25,.5,.25],'same')] for k,m in M.items()};json.dump(J,open('ep.json','w'))
out.astype('<f4').tofile('au/voice.f32')
