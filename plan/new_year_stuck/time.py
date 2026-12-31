import subprocess,json,numpy as np
SR=44100;DUR=40.85;N=int(DUR*SR);out=np.zeros(N)
P=[('n1',.08,2.4,.12,1,'n',1),('n1',3.22,3.95,2.72,1,'n',1.05),('n2',.2,2.75,4.1,1.05,'n',1),('n2',3.78,5.7,6.6,1,'n',1.15),
('n3',.1,1.06,12.9,1,'n',.95),('n3',2.18,3.35,14.05,1,'n',.95),('n4',.12,1.14,15.65,.85,'n',1.35),('n4',1.56,2.92,16.95,1,'n',1.3),('n5',.12,1.0,18.8,1,'n',.95),('n5',1.8,2.32,20.1,1,'n',.95),
('n6',0,.96,22.62,1,'n',1.05),('n6',1.36,2.66,23.3,1,'n',1.2),('g1',0,.5,24.85,1,'g',.8),('g1',1.3,1.72,25.3,1,'g',1.0),('g1',2.78,3.95,25.75,1,'g',1.2),('n7',1.22,2.42,27.25,1,'n',1.15),('g2',1.0,2.05,28.75,1,'g',1),('g3',.52,1.75,30.15,1,'g',1.2)]
for i,(a,b) in enumerate([(.18,.74),(1.08,1.6),(2.02,2.56),(3.1,3.66),(4.34,4.98)]):P.append(('c1',a,b,8.72+.74*i,1,'c',.85))
for i,(a,b) in enumerate([(.16,.82),(1.3,1.94),(2.42,3.0),(3.58,4.1),(4.76,5.3)]):P.append(('c2',a,b,8.72+.74*i,1,'c',.75))
for f,w,L,g in(('n8','n',[(.1,.96),(1.36,2.02),(2.08,2.82),(3.18,3.45),(3.5,4.45)],1.15),('g4','g',[(.16,1.2),(1.76,2.54),(2.54,3.2),(3.2,3.5),(3.58,4.62)],1.0)):
    for (a,b),at,tp in zip(L,[36.15,37.3,38.05,38.8,39.08],[1,1,1,1,.56]):P.append((f,a,b,at,tp,w,g*(1.2 if at>38.7 else 1)))
M={k:np.zeros(int(DUR*60)+2) for k in 'ngc'}
def ld(f,fl):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-af',fl,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,'<f4').astype(float).copy()
for f,a,b,at,tp,w,g in P:
    fl=f'atrim={a}:{b},asetpts=N/SR/TB,atempo={tp}'
    V=[fl]
    if w=='c':V=[fl+f',asetrate=44100*{q},aresample=44100,atempo={1/q:.4f},adelay={d}' for q,d in((1,0),(.84,22),(1.14,35),(1.3,14),(.92,48))]
    if f=='n4':V=[fl+',aecho=0.8:0.6:180|390|640:0.42|0.26|0.15']
    if f in('n8','g4') and at>38.7:V=[fl]+[fl+f',asetrate=44100*{q},aresample=44100,atempo={1/q:.4f},adelay={d}' for q,d in((.86,20),(1.2,34),(1.33,12))]
    x=None
    for i,v in enumerate(V):
        y=ld(f,v);y/=np.sqrt((y**2).mean())+1e-9;y*=1 if i==0 else .55
        if x is None:x=y
        else:
            n=max(len(x),len(y));x=np.pad(x,(0,n-len(x)));x+=np.pad(y,(0,n-len(y)))
    x/=np.sqrt((x**2).mean())+1e-9;x=np.tanh(x*.45)/.45
    k=int(.008*SR);x[:k]*=np.linspace(0,1,k);k=int(.03*SR);x[-k:]*=np.linspace(1,0,k)
    s=int(at*SR);e=min(N,s+len(x));out[s:e]+=x[:e-s]*g*.16;print(f,at,round(e/SR,2),end=' | ')
    for i in range(int(at*60),min(len(M[w]),int(min(e/SR,at+(b-a)/tp)*60)+1)):
        q=x[max(0,int(i/60*SR)-s):max(0,int((i+1.6)/60*SR)-s)]
        if len(q):M[w][i]=max(M[w][i],min(1,np.sqrt((q**2).mean())/1.35))
J={k:[round(float(v),2) for v in np.convolve(m,[.25,.5,.25],'same')] for k,m in M.items()};json.dump(J,open('ep.json','w'))
out.astype('<f4').tofile('au/voice.f32')
