# place lines with sad pauses; cut at the quietest point between lines; build subtitles
import json,subprocess,numpy as np,wave
subprocess.run("ffmpeg -y -loglevel error -i au/vo.mp3 -ac 1 -ar 48000 au/vo.wav",shell=True,check=True)
x=np.frombuffer(wave.open('au/vo.wav').readframes(10**9),'<i2').astype(float)/32768;sr=48000
W=json.load(open('au/words.json'));ST=[.10,3.80,6.0,9.85,17.0,23.1,27.4,31.9]
env=np.convolve(x**2,np.ones(960)/960,'same');cut=[0]
for a,b in zip(W,W[1:]):
    lo=int((a[-1][2]-.12)*sr);hi=int((b[0][1]+.08)*sr);cut.append(lo+int(np.argmin(env[lo:hi])))
cut.append(len(x));D=35.2;o=np.zeros(int(D*sr));subs=[]
Y={'hundred','likes.','dollars!','shares.','more.','roof.','thousand','dollars.','myself.','tarp.','waterproof.','Twenty-two','tape.','sticky','kind.','Fourteen.','nails.','dollars...','Oops.','Forty-one','left.'}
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

# append the unchanged second half of the old cut (old 20.9 s -> 35.2 s)
S=35.2-20.9
o1=np.frombuffer(wave.open('au/voice.wav').readframes(10**9),'<i2');o2=np.frombuffer(wave.open('au/oldvoice.wav').readframes(10**9),'<i2')[int(20.9*sr):]
w=wave.open('au/voice.wav','w');w.setparams((1,2,sr,0,'NONE',''));w.writeframes(np.concatenate([o1,o2]).tobytes())
sb=json.load(open('subs.json'))+[dict(q,a=round(q['a']+S,3),b=round(q['b']+S,3)) for q in json.load(open('oldsubs.json')) if q['a']>20.8]
json.dump(sb,open('subs.json','w'))
