import json,subprocess,numpy as np,soundfile as sf,sys
SR=48000;T=json.load(open('timeline.json'));DUR=65.6;N=int(DUR*SR)
def ld(k,p='sfx/%s.mp3'):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p%k,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
C={};bus=np.zeros((N+SR*12,2),np.float32)
def snd(k,t,g=.5,d=None,off=0,fade=.08):
    if k not in C:
        x=ld(k);x/=max(1e-4,np.abs(x).max());C[k]=x
    x=C[k][int(off*SR):]
    if d:
        n=int(d*SR)
        if len(x)<n:
            xf=int(.4*SR);y=x.copy()
            while len(y)<n:
                r=np.linspace(0,1,xf)[:,None];z=x.copy();y[-xf:]=y[-xf:]*(1-r)+z[:xf]*r;y=np.concatenate([y,z[xf:]])
            x=y
        x=x[:n]
    x=x.copy();f=min(int(fade*SR),len(x)//2);x[-f:]*=np.linspace(1,0,f)[:,None]
    if d and d>2:x[:f]*=np.linspace(0,1,f)[:,None]
    a=max(0,int(t*SR));bus[a:a+len(x)]+=x*g
L=T['lines']

snd('street',0,.12,8.2);snd('apples',.1,.6);snd('wind',5,.10,3)
for t in(.9,3.2,5.2,11.8,13.1,15.5,17.8,19.4,22.35,29.7,31.45,34.55,37.2,39.75,50.25,51.6):snd('whoosh',t-.14,.16)
snd('rewind',7.75,.5,2.3);snd('hit',10.03,.5);snd('crowd',10.05,.22,18);snd('chips',13.15,.4);snd('chips',15.85,.65);snd('cash',15.6,.2,1.6);snd('heart',17.9,.55,3.6)
snd('roulette',19.35,.55,4.2);snd('hit',21.42,.4);snd('riser',21.5,.22);snd('hit',23.5,.8);snd('ring',24.1,.16);snd('hit',24.05,.35)
for k in range(4):snd('tinclose',26.3+k*.2,.22)
snd('night',28.2,.12,15);snd('gulp',29.75,.6)
for k in range(9):snd('bottle',29.7+k*.16,.28)
snd('argue2',31.5,.45,5.1);snd('knock',33.2,.4);snd('heart',34.5,.6,2);snd('plate',36.58,.8);snd('hit',36.6,.6);snd('sob',40.4,.22)
snd('wind',43.0,.28,8);snd('clock',48.3,.3,3.2);snd('paper',48.6,.2);snd('paper',49.2,.2);snd('clock',50.3,.5,1.6);snd('wind',51.6,.12,6)
snd('sparkle',58.6,.35);snd('riser',60.9,.12,.7);snd('hit',61.6,.4);snd('phone',63.28,.6,1.4)
v,_=sf.read('voice.wav',dtype='float32');V=np.zeros(N,np.float32);V[:len(v)]=v
# duck sfx under voice
from scipy.ndimage import uniform_filter1d as uf;e=uf(np.abs(V).astype(np.float64),4800);duck=1-.45*np.clip(e/.05,0,1)
bus=bus[:N]*duck[:,None]*.62
# calm ambient piano (ElevenLabs Music), normalised to -40 dB RMS, almost constant level
bg=ld('calm_lvl.wav','%s');bg=bg*10**(-39/20)/np.sqrt((bg**2).mean());xf=int(1.0*SR);y=bg.copy()
while len(y)<N:
    r=np.linspace(0,1,xf)[:,None];y[-xf:]=y[-xf:]*(1-r)+bg[:xf]*r;y=np.concatenate([y,bg[xf:]])
y=y[:N];lift=1.0*(1+.25*(1-np.clip(e/.05,0,1)));lift=uf(lift,9600)
mix=V[:,None]*1.0+bus+y*lift[:,None];f=int(.35*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('mix_raw.wav',mix,SR,subtype='FLOAT')
subprocess.run("ffmpeg -v error -y -i mix_raw.wav -af 'loudnorm=I=-14:TP=-1.5:LRA=11' -ar 48000 mix.wav; ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | egrep 'I:|LRA:|Peak:'",shell=True)
for n,x in(('voice',V),('sfx',bus),('bgm',y*lift[:,None])):print(n,round(20*np.log10(np.sqrt((x**2).mean())),1))
