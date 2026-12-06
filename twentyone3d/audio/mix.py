import numpy as np, subprocess, wave
SR=48000; DUR=74.5; N=int(SR*DUR)
def load(f):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def norm(x,db): r=np.sqrt(np.mean(x**2)+1e-12); return x*(10**(db/20)/r)
out=np.zeros((N,2),np.float32)
# the portal ignition scene (4 s) was inserted at 22.8: cues written in old times shift with TM
CUT,INS=22.8,4.0
TM=lambda t: t+INS if t>=CUT else t
def place(x,t,g=0,fi=0,fo=0,length=None,start_in=0,absolute=False):
    if not absolute: t=TM(t)
    x=x[int(start_in*SR):]
    if length: x=x[:int(length*SR)]
    x=x*(10**(g/20)); n=len(x)
    if n==0: return
    if fi>0: k=min(n,int(fi*SR)); x[:k]*=np.linspace(0,1,k)[:,None]
    if fo>0: k=min(n,int(fo*SR)); x[n-k:]*=np.linspace(1,0,k)[:,None]
    s=int(max(0,t)*SR); e=min(N,s+n); out[s:e]+=x[:e-s]
def reverb(x,decay=.3):
    y=x.copy()
    for i,d in enumerate((0.031,0.047,0.071,0.097,0.13)):
        k=int(d*SR); y[k:]+=x[:-k]*decay*(0.8**i)
    return y
V={i:norm(load(f'v{i:02d}.wav'),-18) for i in range(1,13)}
M={k:norm(load(f'{k}.mp3'),-26) for k in ['m_dark','m_piano','m_epic','m_final']}
S={k:norm(load(f'{k}.mp3'),-22) for k in ['rain','car_pass','screech','crash','whoosh_tm','warp','heartbeat','tick','watch_open','door','spark','hit','birds','powerup','lever']}
# rain bed
rain=np.concatenate([S['rain']]*4)[:N]; env=np.zeros(N)
def seg(a,b,v): env[int(TM(a)*SR):int(TM(b)*SR)]=v
seg(0,8.8,1);seg(7.4,8.8,.4);seg(15,19.6,1);seg(19.6,24.8,.12);seg(24.8,34.8,.75);seg(34.8,38.6,.12);seg(38.6,44.2,.9);seg(45.8,48,.8);seg(48,52.6,.1);seg(56.2,59.8,.25);seg(59.8,66.8,1);seg(66.8,70.5,.6);env[int(70.5*SR+INS*SR):]=.6
k=int(.25*SR);c=np.cumsum(np.concatenate([np.zeros(k//2),env,np.full(k-k//2,env[-1])]));env=(c[k:]-c[:-k])[:N]/k;env=np.pad(env,(0,N-len(env)),'edge')
env[:SR]*=np.linspace(0,1,SR); out+=rain*env[:,None]*.9
# music
place(M['m_dark'],0,1,fi=1.5,fo=1.2,length=8.9)
place(M['m_piano'],8.8,8,fi=.4,fo=1.5,length=10.8)
place(M['m_epic'],19.6,3,fi=.3,fo=.8,length=23.0)
place(M['m_dark'],38.6,-1,fi=.4,fo=.05,length=5.6,start_in=9)
place(M['m_final'],48.0,4,fi=.8,fo=3.0,length=20.0)
sfx=lambda k,t,g=0,**kw: place(S[k],t,g,**kw)
def crash(tc,g=0):
    sfx('car_pass',tc-3.0,g-3,fi=1.2,length=3.2,fo=.3); sfx('screech',tc-.9,g-2); sfx('crash',tc-.09,g+1); sfx('hit',tc-.5,g-4)
crash(4.4)
sfx('hit',7.4-.5,-6,fo=1)
sfx('birds',8.8,-10,fi=.5,fo=.5,length=4.8); sfx('tick',13.6,-4,length=1.4,fo=.3); sfx('watch_open',13.7,-3)
sfx('spark',19.6,-5,length=1.8,fo=.3); 
# ignition: lever clunk, the machine spins up node by node, the portal tears open at 25.2
A=dict(absolute=True)
sfx('lever',23.42,-2,**A); sfx('spark',23.5,-7,length=.9,fo=.3,**A)
sfx('powerup',23.6,0,start_in=1.4,fi=.1,**A); sfx('tick',23.8,-9,length=1.4,fo=.2,**A)
sfx('whoosh_tm',25.2-2.87,0,**A); sfx('hit',25.2-.5,0,fo=1.2,length=2.0,**A); sfx('warp',25.2-.3,-2,**A); sfx('spark',25.3,-6,length=1.4,fo=.5,**A)
for i in range(5):
    s=24.8+i*2; sfx('warp',s-.5,-5); sfx('tick',s,-12,length=2,fo=.2)
    sfx('screech',s+1.56-.6,-6,length=.55,fo=.1); sfx('crash',s+1.56-.09,-3,length=.42,fo=.15)
sfx('warp',38.6-.5,-3); sfx('car_pass',39.6,-6,fi=1,length=4.5,fo=.2); sfx('heartbeat',39.0,0,length=5.2,fi=.5,fo=.05)
sfx('hit',44.2-.5,0,fo=1.4,length=2.0)
sfx('warp',52.6-.9,-4); sfx('birds',52.6,-12,fi=.5,fo=.6,length=3.6)
sfx('door',56.4,-8); sfx('door',59.0,-6)
crash(63.2); sfx('watch_open',64.05,-2); sfx('tick',64.1,-6,length=1.1,fo=.3)
VT={1:5.7,2:9.1,3:12.0,4:15.1,5:17.45,6:20.3,7:29.2,8:39.1,9:50.0,10:52.4,11:61.5,12:69.7}
for i,t in VT.items():
    v=V[i]
    if i in (1,9,12): v=reverb(v,.3)
    place(v,t,4 if i in (1,12) else 2,absolute=True)
out=out/max(np.max(np.abs(out)),1e-6)*.89
with wave.open('mix.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes())
print('ok')
