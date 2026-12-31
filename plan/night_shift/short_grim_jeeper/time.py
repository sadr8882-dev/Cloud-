import json,subprocess,numpy as np
D=16.4;sr=48000;out=np.zeros(int(D*sr));F=int(D*30);mo={'N':[0]*F,'D':[0]*F,'P':[0]*F};subs=[]
# file, who, place start, cut from, cut to, chunks
L=[('a_3','N',0.0,0,3.95,[('Why do',0,2),('people see',2,4),('a LIGHT',4,6,1),('at the end',6,9),('of the tunnel?',9,12)]),
('b_8','N',4.0,0,1.95,[('You see...',0,2),("it's not",2,4),('heaven.',4,5)]),
('c_3','N',5.95,0,2.25,[('That light...',0,2),('coming closer...',2,4)]),('c_3','N',8.05,2.6,3.8,[('and closer?',4,6)]),
('d_3','N',9.45,0,1.35,[("It's the Grim...",0,3)]),('h2_3','D',10.62,1.22,3.4,[('JEEPER!',2,3,1),('Beep beep!',3,5)]),
('f_3','D',12.75,0,1.0,[('Need a ride?',0,3)]),('g_3','N',14.05,0,1.25,[("I'll walk.",0,2)])]
for f,k,s,ca,cb,C in L:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,'<i2')/32768.
    x=x[int(ca*sr):int(cb*sr)].copy();q=x[abs(x)>.01];x=np.clip(x*((.23 if f=='h2_3' else .18)/np.sqrt((q**2).mean())),-.95,.95);x[:300]*=np.linspace(0,1,300);x[-600:]*=np.linspace(1,0,600);p=int(s*sr);n=min(len(x),len(out)-p);out[p:p+n]+=x[:n]
    for i in range(F):
        a=int((i/30-s)*sr)
        if 0<=a<len(x)-1600:
            e=np.sqrt((x[a:a+1600]**2).mean());mo[k][i]=2 if e>.17 else 1 if e>.05 else 0
    W=[(w['start']-ca+s,w['end']-ca+s) for w in json.load(open(f'au/{f}.w.json'))]
    for j,c in enumerate(C):
        a=W[c[1]][0];b=W[C[j+1][1]][0] if j+1<len(C) else W[c[2]-1][1]+.3
        if b-W[c[2]-1][1]>.5:b=W[c[2]-1][1]+.4
        subs.append(dict(a=round(a,3),b=round(min(b,D),3),t=c[0],k=k,**({'big':1} if len(c)>3 else {})))
for p,q in zip(subs,subs[1:]):p['b']=min(p['b'],q['a'])
json.dump(dict(subs=subs,mouth=mo,D=D),open('ep.json','w'));print([(x['a'],x['b'],x['t']) for x in subs])
subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','au/voice.wav'],input=(np.clip(out,-1,1)*32767).astype('<i2').tobytes())
