import json,subprocess,numpy as np
L=json.load(open('lines.json'));sr=48000;D=49.7
ST=[.2,2.9,5.55,8.45,11.75,12.45,13.3,14.2,16.25,17.2,21.35,23.1,24.4,26.0,27.75,30.12,32.85,35.95,37.1,41.5,43.5,46.95]
pre={'N':'','D2':'asetrate=44100*.93,aresample=44100,atempo=1.0753,aecho=.9:.5:28:.13,','P':'asetrate=44100*1.06,aresample=44100,atempo=.9434,'}
def rd(k,f=None):
    x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f or f'au/v_{k}.mp3','-af',pre[k]+'loudnorm=I=-16:TP=-2','-ac','1','-ar',str(sr),'-f','s16le','-'],capture_output=True).stdout,'<i2')/32768.;return x
out=np.zeros(int(D*sr));subs=[];mouth={k:np.zeros(int(D*30)+2) for k in 'NDP'};wt={}
for k,tk,use in(('N','a',{15,19}),('N','b',{2,4,6,10,17}),('N','c',{0,8,21}),('D2',0,0),('P',0,0)):
    x=rd(k,f'tk/{tk}.mp3' if tk else None);W={int(i):w for i,w in json.load(open(f'tk/{tk}.json' if tk else f'au/w_{k}.json')).items()};I=sorted(W);env=np.convolve(x**2,np.ones(960)/960,'same');cut=[0]
    for a,b in zip(I,I[1:]):
        lo=int((W[a][-1][2]-.05)*sr);hi=int((W[b][0][1]+.05)*sr);hi=max(hi,lo+100);cut.append(lo+int(np.argmin(env[lo:hi])))
    cut.append(len(x))
    for j,i in enumerate(I):
        if use and i not in use:continue
        s=x[cut[j]:cut[j+1]].copy();e=np.abs(s);on=np.where(e>.02)[0];s=s[max(0,on[0]-600):on[-1]+2400];head=(cut[j]+max(0,on[0]-600))/sr
        q_=s[abs(s)>.01];lv=.178/np.sqrt((q_**2).mean()) if use else 1;f=300;s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);p=int(ST[i]*sr);n=min(len(s),len(out)-p);out[p:p+n]+=np.clip(s[:n]*lv,-.95,.95);d=ST[i]-head;K=k[0]
        r=np.array([np.sqrt((s[q:q+1600]**2).mean()) for q in range(0,len(s),1600)]);m=np.where(r>.13,2,np.where(r>.035,1,0));p0=int(ST[i]*30);m=m[:len(mouth[K])-p0];mouth[K][p0:p0+len(m)]=m
        ch=[];C=[]
        for w in W[i]:
            ch.append(w)
            if len(ch)==3 or w[0][-1] in '.,?!' and not(len(w[0])<5 and w[0][-1]==',') or sum(len(q[0]) for q in ch)>12:C.append(ch);ch=[]
        if ch:C.append(ch)
        for q,c in enumerate(C):
            a=c[0][1]+d;b=C[q+1][0][1]+d if q+1<len(C) else ST[i]+len(s)/sr+.12
            subs.append(dict(a=round(a-.03,3),b=round(b-.03,3),t=' '.join(z[0] for z in c).rstrip('.,'),k=K))
        for q,w in enumerate(W[i]):wt[f'{i}.{q}']=round(w[1]+d,2)
        print(i,K,ST[i],'->',round(ST[i]+len(s)/sr,2),[z['t'] for z in subs[-len(C):]])
subs=[z for z in subs if not(z['a']<2.4 or z['a']>46.8)]
subs+=[dict(a=.2,b=.95,t='Number',k='N'),dict(a=.95,b=2.5,t='666!',k='N',big=1),dict(a=46.9,b=47.6,t='Number',k='N'),dict(a=47.6,b=49.5,t='667!',k='N',big=1)]
subs.sort(key=lambda s:s['a'])
for a,b in zip(subs,subs[1:]):a['b']=min(a['b'],b['a'])
json.dump(dict(subs=subs,mouth={k:v.astype(int).tolist() for k,v in mouth.items()},wt=wt,D=D),open('ep.json','w'))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','au/voice.wav'],input=(np.clip(out,-1,1)*32767).astype('<i2').tobytes())
