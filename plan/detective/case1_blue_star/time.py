import json,subprocess,numpy as np,re
D=59.2;sr=48000;out=np.zeros(int(D*sr));F=int(D*30)
# take, who, start, trim a, trim b
L=[('N1_11', 'D', 0.12, 0.08, 1.56, 0.75), ('N2_3', 'D', 1.75, 0.04, 1.16, 0.85), ('N2_3', 'D', 2.95, 1.5, 3.28, 0.9), ('N2_3', 'D', 4.78, 3.82, 4.7, 0.95), ('N3_3', 'D', 7.32, 0.02, 1.72, 1.15), ('N4_11', 'D', 9.1, 0.15, 1.5, 1.4), ('N5_3', 'D', 10.95, 0.14, 2.96, 1.2), ('N5_3', 'D', 13.85, 5.45, 6.46, 1.1), ('N5_3', 'D', 14.9, 7.34, 8.95, 1.2), ('M4_7', 'D', 16.68, 0.08, 1.28, 1.0), ('M4_7', 'D', 18.08, 2.08, 3.9, 1.0), ('M4_7', 'D', 20.23, 4.78, 7.38, 1.0), ('C1_7', 'C', 23.18, 0.08, 4.42, 1.0), ('G1_7', 'G', 27.88, 0.05, 2.48, 1.0), ('G1_7', 'G', 30.33, 2.85, 5.36, 1.0), ('M5_3', 'D', 33.03, 0.05, 1.12, 1.0), ('G2_7', 'G', 35.28, 0.12, 2.62, 1.0), ('B1_3', 'B', 38.18, 0.05, 1.22, 1.0), ('B1_3', 'B', 39.53, 1.7, 2.72, 1.0), ('B1_3', 'B', 40.68, 3.2, 4.45, 1.0), ('M6_3', 'D', 42.53, 0.04, 1.06, 1.0), ('M6_3', 'D', 43.78, 2.1, 2.92, 1.0), ('M7_3', 'D', 44.93, 0.08, 1.0, 1.0), ('M7_3', 'D', 46.23, 2.14, 3.62, 1.0), ('N6_3', 'D', 47.8, 0.05, 0.72, 1.15), ('N6_3', 'D', 48.55, 0.92, 1.52, 1.2), ('N6_3', 'D', 49.25, 1.84, 2.76, 1.25), ('N6_3', 'D', 50.25, 2.78, 4.28, 1.3), ('N7_3', 'D', 51.9, 0.12, 1.66, 1.4), ('N8_11', 'D', 53.62, 0.06, 0.95, 1.4), ('N8_11', 'D', 56.36, 1.54, 2.12, 1.45)]
VI={'a':10,'e':11,'i':12,'y':12,'o':13,'u':14,'w':14,'m':1,'b':1,'p':1,'f':2,'v':2,'t':4,'d':4,'l':4,'n':8,'s':7,'z':7,'c':7,'k':5,'g':5,'r':9,'h':10,'j':6,'x':5,'q':5}
NUM={'10':'ten','11':'eleven'}
mo={k:[[0,0] for _ in range(F)] for k in'DCGB'};subs=[]
for f,k,s,a,b,gn in L:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'au/{f}.mp3','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,'<i2')/32768.
    x=x[int(a*sr):int(b*sr)].copy();w=int(.12*sr);env=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))+1e-4
    x=x*np.minimum(.18/env,3)**.4;q=x[abs(x)>.015];x=np.tanh(x*(.17/np.sqrt((q**2).mean()))*1.05)/1.05
    x[:300]*=np.linspace(0,1,300);x[-1400:]*=np.linspace(1,0,1400);p=int(s*sr);n=min(len(x),len(out)-p);out[p:p+n]+=x[:n]*gn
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
subs[-1]['b']=56.95
KEYW='BLINK|DISAPPEAR|MOVE|COURSE|WHO DID|THIEF|IS$|DIAMOND|GONE|OUTSIDE|FOOTPRINT|SNOW|ALL NIGHT|STORM|JUMP|BROKEN|FLASHLIGHT|TEA|LIE|NEVER|ONE OF YOU|DO YOU|11'
fix={'A 10 MILLION':'A $10 MILLION','IN 11 SECONDS':'IN 11 SECONDS'}
for x in subs:x['t']=re.sub(r'(?<!\$)\b10 MILLION','$10 MILLION',x['t']);x['big']=bool(re.search(KEYW,x['t']))
json.dump(dict(subs=subs,mouth=mo,D=D),open('ep.json','w'));print([(x['a'],x['b'],x['t']) for x in subs])
subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','au/voice.wav'],input=(np.clip(out,-1,1)*32767).astype('<i2').tobytes())
