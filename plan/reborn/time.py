import subprocess,json,numpy as np
SR=44100;DUR=66.3;N=int(DUR*SR);out=np.zeros(N)
# file,start,end,at,tempo,who,gain
P=[('n1',.05,2.72,.12,1.12,'n',.9),('n1',3.92,4.92,2.95,1,'n',.9),('n2',2.18,3.75,6.7,1,'n',.9),('n3',.1,1.8,12.45,1,'n',.95),('n3',2.12,2.95,14.35,1,'n',.95),
('n4',.05,2.45,19.5,1,'n',1),('n4',3.28,4.15,22.35,1,'n',.85),('n5',.05,.75,27.85,1,'n',1.15),('n5',1.02,2.05,28.6,.8,'n',1.3),('n6',.12,2.68,36.8,1,'n',.8),('n7',.06,.6,45.95,1,'n',.85),('n7',1.38,2.05,46.75,1,'n',.85),
('w1',.25,.95,48.45,1,'w',1),('n8',.22,1.38,49.6,1,'n',.95),('w2',.2,2.32,51.15,1,'w',1),('w3',.1,4.7,55.1,1,'w',1),('n9',.08,1.95,60.0,1,'n',.95),('w4',.12,.72,62.15,1,'w',1.3),('w4',1.3,3.36,62.95,.68,'w',1.6)]
M={k:np.zeros(int(DUR*60)+2) for k in 'nw'}
for f,a,b,at,tp,w,g in P:
    fl=f'atrim={a}:{b},asetpts=N/SR/TB,atempo={tp}'
    if w=='n':fl+=',asetrate=44100*1.045,aresample=44100,atempo=0.957'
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
