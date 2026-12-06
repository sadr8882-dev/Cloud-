import numpy as np, subprocess, wave
SR=48000; DUR=69.0; N=int(SR*DUR)
def load(f):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def rms_norm(x,target_db):
    r=np.sqrt(np.mean(x**2)+1e-12); return x*(10**(target_db/20)/r)
out=np.zeros((N,2),np.float32)
def place(x,t,gain_db=0,fi=0,fo=0,length=None,start_in=0):
    x=x[int(start_in*SR):]
    if length: x=x[:int(length*SR)]
    x=x*(10**(gain_db/20)); n=len(x)
    if fi>0: k=min(n,int(fi*SR)); x[:k]*=np.linspace(0,1,k)[:,None]
    if fo>0: k=min(n,int(fo*SR)); x[n-k:]*=np.linspace(1,0,k)[:,None]
    s=int(t*SR); e=min(N,s+n); out[s:e]+=x[:e-s]
def reverb(x,decay=.35,delays=(0.031,0.047,0.071,0.097,0.13)):
    y=x.copy()
    for i,d in enumerate(delays):
        k=int(d*SR); y[k:]+=x[:-k]*decay*(0.8**i)
    return y
V={i:rms_norm(load(f't_v0{i}.wav'),-18) for i in range(1,10)}
M={k:rms_norm(load(f'{k}.mp3'),-26) for k in ['m_dark','m_piano','m_epic','m_final']}
S={k:load(f'{k}.mp3') for k in ['rain','car_pass','screech','crash','whoosh_tm','warp','heartbeat','tick','watch_open','door','spark','hit','birds']}
S={k:rms_norm(v,-22) for k,v in S.items()}
# --- rain bed with envelope
rain=np.concatenate([S['rain']]*4)[:N]
env=np.zeros(N)
def seg(a,b,v): env[int(a*SR):int(b*SR)]=v
seg(0,8.8,1); seg(7.2,8.8,.35); seg(8.8,14.4,0); seg(14.4,18.6,1); seg(18.6,23.2,.12); seg(23.2,33.2,.7); seg(33.2,37.8,.12)
seg(37.8,43.0,.9); seg(43.0,45.4,0); seg(45.4,47.2,.8); seg(47.2,51,.12); seg(51,54.8,0); seg(54.8,58.2,.25); seg(58.2,65,1); seg(65,69,.6)
k=int(.25*SR); c=np.cumsum(np.concatenate([np.zeros(k//2),env,np.full(k-k//2,env[-1])]));env=(c[k:]-c[:-k])[:N]/k;env=np.pad(env,(0,N-len(env)),'edge'); env[:int(1.0*SR)]*=np.linspace(0,1,int(1.0*SR))
out+=rain*env[:,None]*0.9
# --- music (+3 dB vs base)
place(M['m_dark'],0.0,1,fi=1.5,fo=1.2,length=8.9)
place(M['m_piano'],8.8,8,fi=.4,fo=1.5,length=9.8)
place(M['m_epic'],18.6,3,fi=.3,fo=.6,length=19.3)
place(M['m_dark'],37.8,-1,fi=.4,fo=.05,length=5.2,start_in=9)
place(M['m_final'],47.2,4,fi=.8,fo=3.0,length=20.0)
# --- SFX
sfx=lambda k,t,g=0,**kw: place(S[k],t,g,**kw)
sfx('car_pass',1.2,-2,fi=.8); sfx('screech',3.75,-2); sfx('crash',4.25,1); sfx('hit',4.25,-3)
sfx('hit',7.2,-6,fo=1)
sfx('birds',8.8,-10,fi=.5,fo=.5,length=3.8); sfx('tick',12.6,-4,length=1.8,fo=.3); sfx('watch_open',12.75,-3)
sfx('spark',18.6,-5,length=1.2,fo=.3); sfx('whoosh_tm',19.7,-1)
for i in range(5):
    s=23.2+i*2; sfx('warp',s,-5); sfx('screech',s+1.15,-6,length=.45,fo=.1); sfx('crash',s+1.56,-3,length=.42,fo=.15); sfx('tick',s,-12,length=2,fo=.2)
sfx('warp',37.8,-3); sfx('car_pass',38.6,-6,fi=1); sfx('heartbeat',39.0,0,length=4.0,fi=.5,fo=.05)
sfx('hit',43.0,0,fo=1.8,length=2.2)
sfx('warp',51.0,-6); sfx('birds',51.0,-12,fi=.5,fo=.6,length=3.8)
sfx('door',57.3,-6)
sfx('car_pass',58.8,-3,fi=.8); sfx('screech',61.6,-3); sfx('crash',62.15,0); sfx('watch_open',62.4,-2); sfx('tick',62.4,-6,length=1,fo=.3)
# --- voice (unchanged level, light reverb on whispers)
vt={1:5.6,2:9.4,3:16.1,4:24.3,5:33.8,6:45.6,7:47.5,8:56.4,9:63.9}
for i,t in vt.items():
    v=V[i]
    if i in (1,9,6): v=reverb(v,.3)
    place(v,t,4 if i in (1,9) else 2)
# duck music/sfx under voice slightly: simple sidechain
venv=np.zeros(N)
for i,t in vt.items(): venv[int(t*SR):int((t+len(V[i])/SR)*SR)]=1
# loop-friendly: fade last .4s to rain level and first frames from 0
mx=np.max(np.abs(out)); out=out/max(mx,1e-6)*0.89
out=np.clip(out,-1,1)
with wave.open('mix.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())
print('peak',mx)
