import json,subprocess,numpy as np,re
D=46.8;sr=48000;out=np.zeros(int(D*sr));F=int(D*30)
# take, who, start, trim a, trim b
L=[('M1_7','D',0,.1,2.0),('M1_7','D',2.25,2.86,4.55),('M2_3','D',4.25,.05,1.14),('M2_3','D',5.5,1.9,2.98),('M2_3','D',6.75,4.45,5.32),('M3_3','D',8.0,.1,1.74),('M3_3','D',9.75,2.24,3.1),('M3_3','D',10.65,3.5,4.68),
('M4_7','D',12.1,.08,1.28),('M4_7','D',13.5,2.08,3.9),('M4_7','D',15.65,4.78,7.38),('C1_7','C',18.6,.08,4.42),('G1_7','G',23.3,.05,2.48),('G1_7','G',25.75,2.85,5.36),('M5_3','D',28.45,.05,1.12),('G2_7','G',30.7,.12,2.62),
('B1_3','B',33.6,.05,1.22),('B1_3','B',34.95,1.7,2.72),('B1_3','B',36.1,3.2,4.45),('M6_3','D',37.95,.04,1.06),('M6_3','D',39.2,2.1,2.92),('M7_3','D',40.35,.08,1.0),('M7_3','D',41.65,2.14,3.62),('M8_3','D',43.8,.08,1.12),('M8_3','D',45.4,1.82,2.65)]
VI={'a':10,'e':11,'i':12,'y':12,'o':13,'u':14,'w':14,'m':1,'b':1,'p':1,'f':2,'v':2,'t':4,'d':4,'l':4,'n':8,'s':7,'z':7,'c':7,'k':5,'g':5,'r':9,'h':10,'j':6,'x':5,'q':5}
NUM={'10':'ten','11':'eleven'}
mo={k:[[0,0] for _ in range(F)] for k in'DCGB'};subs=[]
for f,k,s,a,b in L:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,'<i2')/32768.
    x=x[int(a*sr):int(b*sr)].copy();w=int(.12*sr);env=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))+1e-4
    x=x*np.minimum(.18/env,3)**.4;q=x[abs(x)>.015];x=np.tanh(x*(.17/np.sqrt((q**2).mean()))*1.05)/1.05
    x[:300]*=np.linspace(0,1,300);x[-1400:]*=np.linspace(1,0,1400);p=int(s*sr);n=min(len(x),len(out)-p);out[p:p+n]+=x[:n]
    W=[w for w in json.load(open(f'au/{f}.w.json')) if w['start']>=a-.06 and w['end']<=b+.12]
    for i in range(F):
        t=i/30-s+a+.03
        if a<=t<b:
            c=int((t-a)*sr);q=x[max(0,c-600):c+1500];am=float(min(1,np.sqrt((q**2).mean())/.19)) if len(q) else 0.
            v=0
            for w in W:
                if w['start']-.02<=t<w['end']+.03:
                    z=re.sub('[^a-z]','',NUM.get(re.sub(r'\W','',w['text']),w['text']).lower()) or 'a';z=re.sub('sh|ch','j',z).replace('th','d')
                    v=VI.get(z[min(len(z)-1,int((t-w['start'])/(w['end']-w['start']+.01)*len(z)))],10)
            mo[k][i]=[v,round(am,2)]
    # subtitle groups
    cur=[]
    for wi,w in enumerate(W):
        nx=W[wi+1]['text'] if wi+1<len(W) else ''
        cur.append(w);tx=' '.join(c['text'] for c in cur)
        tail=nx and re.search(r'[.,?!]$',nx) and len(tx)+len(nx)<19 and len(nx)<6
        if ((len(cur)==3 or len(tx)>13) and not tail) or nx=='11' or re.search(r'[.,?!]$',w['text']) or w is W[-1]:
            subs.append(dict(a=round(cur[0]['start']-a+s-.03,2),b=round(cur[-1]['end']-a+s+.05,2),t=re.sub(r'[.,]+$','',tx).upper()));cur=[]
for a,b in zip(subs,subs[1:]):a['b']=round(b['a'] if b['a']-a['b']<.45 else a['b']+.25,2)
subs[-1]['b']=D
KEYW='DIAMOND|GONE|OUTSIDE|FOOTPRINT|SNOW|ALL NIGHT|STORM|JUMP|BROKEN|FLASHLIGHT|TEA|LIE|NEVER|ONE OF YOU|DO YOU|11'
fix={'A 10 MILLION':'A $10 MILLION','IN 11 SECONDS':'IN 11 SECONDS'}
for x in subs:x['t']=fix.get(x['t'],x['t']);x['big']=bool(re.search(KEYW,x['t']))
json.dump(dict(subs=subs,mouth=mo,D=D),open('ep.json','w'));print([(x['a'],x['b'],x['t']) for x in subs])
subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','au/voice.wav'],input=(np.clip(out,-1,1)*32767).astype('<i2').tobytes())
