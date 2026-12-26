# place lines with sad pauses; cut at the quietest point between lines; build subtitles
import json,subprocess,numpy as np,wave
subprocess.run("ffmpeg -y -loglevel error -i au/vo.mp3 -ac 1 -ar 48000 au/vo.wav",shell=True,check=True)
x=np.frombuffer(wave.open('au/vo.wav').readframes(10**9),'<i2').astype(float)/32768;sr=48000
W=json.load(open('au/words.json'));ST=[.10,4.45,12.0,18.9,21.3,24.2,28.1,32.7,36.9,41.2,45.6,51.4,57.1,60.5,65.9]
env=np.convolve(x**2,np.ones(960)/960,'same');cut=[0]
for a,b in zip(W,W[1:]):
    lo=int((a[-1][2]-.12)*sr);hi=int((b[0][1]+.08)*sr);cut.append(lo+int(np.argmin(env[lo:hi])))
cut.append(len(x));D=71.0;o=np.zeros(int(D*sr));subs=[]
Y={'bricks.','Cement.','beams.','hole.','money.','Thirty-two','apart.','everywhere!','hundred','twenty-five','likes!','Comments.','Shares.','followers.','fifty-five','dollars!','Clean.','garage!','right.','shovel.','dollars.','broom,','bags.','Twenty-eight.','shelves.','twenty.','out.','helped...','of.','junk.','day.','something.','door.','floor.','fit.','eighty-two','left.','open?'}
for i,l in enumerate(W):
    s=x[cut[i]:cut[i+1]].copy();f=480;s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f)
    p=int((ST[i]-l[0][1])*sr)+cut[i];
    if p<0:s=s[-p:];p=0
    n=min(len(s),len(o)-p);o[p:p+n]+=s[:n];d=ST[i]-l[0][1];ch=[];
    for w in l:
        ch.append(w)
        if len(ch)==3 or w[0][-1] in '.,?!' or sum(len(q[0]) for q in ch)>13: subs.append(ch);ch=[]
    if ch:subs.append(ch)
    for c in subs[len(subs)-0:]:pass
    L=[c for c in subs if isinstance(c,list)]
    subs=[c for c in subs if not isinstance(c,list)]
    for k,c in enumerate(L):
        a=c[0][1]+d;b=(L[k+1][0][1] if k+1<len(L) else c[-1][2]+.35)+d
        T=' '.join(q[0] for q in c).rstrip('.,').replace('...','')
        subs.append(dict(a=round(a-.03,3),b=round(b-.03,3),t=T,y=c[-1][0] in Y))
    print(i,round(ST[i],2),round(l[-1][2]+d,2),[s['t'] for s in subs[-len(L):]])
json.dump(subs,open('subs.json','w'));json.dump({w[0]+str(i):w[1]+ST[i]-l[0][1] for i,l in enumerate(W) for w in l},open('wt.json','w'))
oo=(np.clip(o,-1,1)*32767).astype('<i2');w=wave.open('au/voice.wav','w');w.setparams((1,2,sr,0,'NONE',''));w.writeframes(oo.tobytes())


q=json.load(open('wt.json'))
for i,l in enumerate(W):
    seen=set()
    for w in l:
        if w[0] not in seen:q['^'+w[0]+str(i)]=w[1]+ST[i]-l[0][1];seen.add(w[0])
json.dump(q,open('wt.json','w'))
