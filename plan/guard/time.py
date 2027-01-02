import subprocess,json,numpy as np
SR=44100;DUR=63.2;N=int(DUR*SR);out=np.zeros(N)
# file,start,end,at,tempo,who,gain
P=[('h1',.15,2.35,.15,1,'k',1.2),('h1',2.78,4.72,2.35,1,'k',1.2),
('h2',.2,2.92,4.95,1,'k',1.1),('h2',3.24,3.95,7.75,1,'k',1.15),('h2',4.24,4.98,8.5,1,'k',1.15),('h2',5.42,6.4,9.3,1,'k',1.15),('h2',7.44,8.1,10.45,1,'k',1.0),('h2',8.68,9.95,11.2,1,'k',1.0),
('g1',.05,2.1,12.6,1,'g',1.1),('y1',1.34,3.4,14.6,1,'b',1.15),('g2',.16,3.1,17.0,1,'g',.95),('y2',.05,2.3,19.9,1,'b',1.3),('g3',.14,2.65,22.35,1,'g',.9),('y3',.1,.95,25.0,1,'b',1.0),
('h3',.14,1.62,26.3,1,'k',1.0),('h3',2.34,3.85,27.95,1,'k',1.0),('h3',4.42,5.06,29.55,1,'k',1.0),('h3',5.92,9.7,30.35,1,'k',1.05),
('h4',.1,1.0,34.3,1,'k',1.1),('h4',1.78,2.4,35.6,1,'k',1.1),('h4',3.24,4.2,36.7,1,'k',1.2),
('c1',.06,2.15,38.0,1,'c',1.25),('c1',2.58,3.75,40.1,1,'c',1.5),('h5',.18,.85,41.6,1,'k',1.0),('h5',1.55,2.56,42.5,1,'k',1.1),
('c2',.12,1.1,47.0,1,'c',1.35),('c2',1.98,2.85,48.1,1,'c',1.55),
('h6',.5,2.4,51.2,1,'k',1.05),('h6',3.58,4.6,53.25,1,'k',1.05),('c3',.1,1.8,55.6,1,'c',1.45),('g4',.98,1.65,57.9,1,'g',1.0),
('h7',.1,.78,59.3,1,'k',1.15),('h7',3.3,5.4,60.35,.8,'k',1.8)]
M={k:np.zeros(int(DUR*60)+2) for k in 'kgbc'}
for f,a,b,at,tp,w,g in P:
    fl=f'atrim={a}:{b},asetpts=N/SR/TB,atempo={tp}'
    if w=='k':fl+=',asetrate=44100*0.9,aresample=44100,atempo=1.11,bass=g=3:f=140,aecho=0.8:0.5:45|90:0.18|0.1'
    if w=='g':fl+=',asetrate=44100*1.06,aresample=44100,atempo=0.943'
    if w=='c':fl+=',aecho=0.8:0.5:130|260:0.22|0.12'
    r=subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-af',fl,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(r,'<f4').astype(float).copy();x/=np.sqrt((x**2).mean())+1e-9;x=np.tanh(x*.45)/.45
    k=int(.008*SR);x[:k]*=np.linspace(0,1,k);k=int(.03*SR);x[-k:]*=np.linspace(1,0,k)
    s=int(at*SR);e=min(N,s+len(x));out[s:e]+=x[:e-s]*g*.16;print(f,at,round(e/SR,2))
    for i in range(int(at*60),min(len(M[w]),int(e/SR*60)+1)):
        q=x[max(0,int(i/60*SR)-s):max(0,int((i+1.6)/60*SR)-s)]
        if len(q):M[w][i]=max(M[w][i],min(1,np.sqrt((q**2).mean())/1.35))
J={k:[round(float(v),2) for v in np.convolve(m,[.25,.5,.25],'same')] for k,m in M.items()};json.dump(J,open('ep.json','w'))
out.astype('<f4').tofile('au/voice.f32')
