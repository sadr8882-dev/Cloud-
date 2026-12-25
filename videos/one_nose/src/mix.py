import json,subprocess,numpy as np,soundfile as sf,sys
SR=48000;info=json.load(open('shots_t.json'));T=json.load(open('timeline.json'));DUR=T['dur']+2.6;N=int(DUR*SR)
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
L=T['lines'];sc={}
for l in L:sc.setdefault(l['scene'],[l['s'],0])[1]=l['e']
ks=list(sc);
for i,k in enumerate(ks):sc[k][1]=sc[ks[i+1]][0] if i+1<len(ks) else DUR
# ambiences per set runs
AMB=dict(track=('crowd',.20),street=('street',.10),hosp=('hosp',.10),garage=('garage',.0),bets=('crowd',.07),pent=('night',.05),kid=(None,0),kitchen=(None,0))
i=0
while i<len(info):
    s=info[i];j=i
    while j+1<len(info) and info[j+1]['set']==s['set'] and bool(info[j+1].get('fire'))==bool(s.get('fire')) and info[j+1].get('g') in(s.get('g'),None,'day','dread','cold'):j+=1
    a,b=s['t0'],info[j]['t1'];k,g=AMB[s['set']]
    if s.get('fire'):k,g='fire',.22
    elif s['set']=='street' and s.get('g') in('night','fire'):k,g='night',.12
    if k:snd(k,a,g,b-a+.15,fade=.15)
    i=j+1
for s in info:
    t=s['t0']
    if s.get('whip'):snd('whoosh',t-.12,.17)
    if s.get('hit'):snd('hit',t,.42)
    elif s.get('zb'):snd('hit',t,.25)
    fx=s.get('fx') or []
    if 'money' in fx:snd('cash',t,.20,min(2,s['t1']-t+.3))
    for p in s.get('pr') or []:
        if p['p'] in('ticket','iou','envelope','note','names') and p.get('in'):snd('paper',t,.35)
        if p['p'].startswith('cal') and p.get('in'):snd('hit',t,.22);snd('paper',t,.25)
    if s['set']=='track' and any(c['c'][0]=='z' for c in s.get('ch') or []):snd('gallop',t,.30,s['t1']-t+.1)
    if s.get('g')=='mem' and s.get('flash'):snd('sparkle',t,.16)
def at(i,w=None,d=0):
    l=L[i];return (l['s'] if w is None else l['e'] if w=='e' else l['words'][w][1])+d
snd('coin',at(9,8),.45);snd('sob',at(5),.35);snd('sob',at(9),.25);snd('heart',at(12,'e',-.5),.75,at(13,'e')-at(12,'e')+.2);snd('flat',at(13,'e',-.15),.12,.95)
snd('glitch',at(14,None,-1.0),.4);snd('sparkle',at(14,None,-.2),.35);snd('tin',at(26,None,-.4),.5);snd('riser',at(27,None,-.2),.22);snd('heart',at(29),.6,2.6);snd('tinclose',at(31,2),.55)
snd('knock',at(32,None,-.55),.75);snd('riser',at(34,3),.18);snd('riser',at(40,14),.22);snd('garage',at(46,10),.28,3);snd('garage',at(47),.30,3.8)
snd('crank',at(48,None,-.2),.35,at(48,'e')-at(48)+.3);snd('engine',at(48,'e'),.62);snd('sparkle',at(62,20),.2)
snd('clock',at(68,None,-.2),.35,3);snd('siren',at(70),.18);snd('siren',at(79),.22,5);snd('crank',at(74),.40,at(74,'e')-at(74)-.5);snd('engine',at(74,'e',-.55),.6,1.6)
snd('rev',at(75,None,-.1),.45,at(75,'e')-at(75)+.2);snd('crash',at(75,'e',.02),.95);snd('hit',at(75,'e',.02),.8)
snd('hit',at(83),.4);snd('knock',at(83,None,-.7),.4);snd('riser',at(86),.18);snd('tape',at(92,'e',-.1),.6);snd('hit',at(92),.35);snd('cop',at(94),.55)
snd('clock',at(96),.25,6);snd('heart',at(98,6),.4,3);snd('heart',at(100,'e'),.75,1.7);snd('sparkle',at(101),.35);snd('party',at(102),.30);snd('party',at(103),.15)
snd('tin',at(105,8,-.1),.55);snd('hit',at(106),.35);snd('riser',at(106,12),.22);snd('heart',at(107,7),.45,5);snd('clock',at(109),.5,at(110,'e')-at(109));snd('hit',at(109),.4);snd('riser',at(110,None,-1),.25);snd('bus',at(110,'e',.1),.65,510.08-at(110,'e',.1));snd('hit',510.06,1.0);snd('hit',at(110,'e',.12),.5)
v,_=sf.read('voice.wav',dtype='float32');V=np.zeros(N,np.float32);V[:len(v)]=v
# duck sfx under voice
from scipy.ndimage import uniform_filter1d as uf;e=uf(np.abs(V).astype(np.float64),4800);duck=1-.45*np.clip(e/.05,0,1)
bus=bus[:N]*duck[:,None]*.62
# owner's bgm, looped, slightly lifted in pauses
bg=ld('/home/user/Cloud-/assets/bgm30_quiet.wav','%s');xf=int(1.0*SR);y=bg.copy()
while len(y)<N:
    r=np.linspace(0,1,xf)[:,None];y[-xf:]=y[-xf:]*(1-r)+bg[:xf]*r;y=np.concatenate([y,bg[xf:]])
y=y[:N];lift=.62*(1+.5*(1-np.clip(e/.05,0,1)));lift=uf(lift,9600)
mix=V[:,None]*1.0+bus+y*lift[:,None];f=int(.35*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('mix_raw.wav',mix,SR,subtype='FLOAT')
subprocess.run("ffmpeg -v error -y -i mix_raw.wav -af 'loudnorm=I=-14:TP=-1.5:LRA=11' -ar 48000 mix.wav; ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | egrep 'I:|LRA:|Peak:'",shell=True)
for n,x in(('voice',V),('sfx',bus),('bgm',y*lift[:,None])):print(n,round(20*np.log10(np.sqrt((x**2).mean())),1))
