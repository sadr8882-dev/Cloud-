import json,subprocess,numpy as np
D=15.0;sr=48000;out=np.zeros(int(D*sr));F=int(D*30);mo={'N':[0]*F,'P':[0]*F};subs=[]
L=[('l0_3','N',.05,[('Why do',0,2),('ghosts say',2,4),('“BOO”',4,5,1),('and not',5,7),('“Hi”?',7,8),('You see...',8,10),("he's not",10,12),('trying to',12,14),('scare you.',14,16)]),
('l1_8','N',5.25,[('That sound',0,2),('outside',2,3),('your house',3,5),('at 3 AM?',5,8,1)]),('l2_8','N',8.40,[("It's his...",0,2)]),
('x1','P',9.36,[('BOO-GATTI!',0,1,1)]),('l5_3','N',12.35,[('Every.',0,1),('Single.',1,2),('Night.',2,3)]),('l4_3','P',14.22,[('Boo!',0,1,1)])]
for f,k,s,C in L:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,'<i2')/32768.
    q=x[abs(x)>.01];x=np.clip(x*((.24 if f=='x1' else .18)/np.sqrt((q**2).mean())),-.95,.95);p=int(s*sr);n=min(len(x),len(out)-p);out[p:p+n]+=x[:n]
    for i in range(F):
        a=int((i/30-s)*sr)
        if 0<=a<len(x)-1600:
            e=np.sqrt((x[a:a+1600]**2).mean());mo[k][i]=2 if e>.17 else 1 if e>.05 else 0
    W=[(w['start'],w['end']) for w in json.load(open(f'au/{f}.w.json'))] if f[0]=='l' else [(.08,2.04)]
    for j,c in enumerate(C):
        a=s+W[c[1]][0];b=s+W[C[j+1][1]][0] if j+1<len(C) else s+W[min(c[2],len(W))-1][1]+.25
        if b-a>1.3 and j+1<len(C):b=s+W[c[2]-1][1]+.3
        subs.append(dict(a=round(a,3),b=round(min(b,D),3),t=c[0],k=k,**({'big':1} if len(c)>3 else {})))
for p,q in zip(subs,subs[1:]):p['b']=min(p['b'],q['a'])
json.dump(dict(subs=subs,mouth=mo,D=D),open('ep.json','w'));print(subs)
subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','au/voice.wav'],input=(np.clip(out,-1,1)*32767).astype('<i2').tobytes())
