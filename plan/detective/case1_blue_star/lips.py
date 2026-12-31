# phoneme-level lip sync: forced alignment + CMU dictionary -> viseme weights at 60 fps
import json,re,os,subprocess,numpy as np,cmudict
from concurrent.futures import ThreadPoolExecutor
CD=cmudict.dict();src=open('time.py').read();ns={};exec(src[src.index('L=['):src.index('VI={')],ns);L=ns['L']
T={}
for f in('vo3.py','vo4.py','vo5.py'):
    for k,t in re.findall(r"\('([A-Z]\d)',\w,\"(.*?)\"\)",open(f).read()):T[k]=re.sub(r'\[.*?\]\s*','',t).strip()
def al(k):
    o=f'au/{k}.al.json'
    if not os.path.exists(o):subprocess.run(['curl','-sS','-m','90','-F',f'file=@au/{k}.mp3','--form-string','text='+T[k[:2]].replace('...',''),'-o',o,'https://api.elevenlabs.io/v1/forced-alignment'])
    return k,json.load(open(o))['characters']
with ThreadPoolExecutor(3) as p:A=dict(p.map(al,sorted({x[0] for x in L})))
SIL,PP,FF,TH,DD,KK,CH,SS,NN,RR,AA,E,I,O,U=range(15)
PH=dict(P=[(PP,1)],B=[(PP,1)],M=[(PP,1)],F=[(FF,1)],V=[(FF,.9)],TH=[(TH,.7)],DH=[(TH,.6)],T=[(DD,.35)],D=[(DD,.35)],K=[(KK,.5)],G=[(KK,.5)],NG=[(KK,.5)],CH=[(CH,.85)],JH=[(CH,.85)],SH=[(CH,.9)],ZH=[(CH,.9)],S=[(SS,.8)],Z=[(SS,.8)],N=[(NN,.5)],L=[(NN,.6)],R=[(RR,.8)],W=[(U,1)],Y=[(I,.6)],HH=[(AA,.18)],
 AA=[(AA,.62)],AE=[(AA,.55)],AH=[(AA,.38)],AO=[(O,.85)],AW=[(AA,.6),(U,.8)],AY=[(AA,.6),(I,.7)],EH=[(E,.9)],ER=[(RR,.8)],EY=[(E,.9),(I,.7)],IH=[(I,.6)],IY=[(I,.8)],OW=[(O,.95),(U,.9)],OY=[(O,.9),(I,.7)],UH=[(U,.7)],UW=[(U,1)])
LET=dict(P='p',B='b',M='m',F='fp',V='vf',TH='t',DH='t',T='td',D='d',K='ckqx',G='g',NG='n',CH='ct',JH='jg',SH='s',ZH='s',S='scx',Z='sz',N='nk',L='l',R='r',W='wou',Y='yi',HH='h')
def phones(w):
    r=CD.get(w.lower().replace("’","'"))
    return [re.sub(r'\d','',x) for x in r[0]] if r else None
def place(w,cs):
    P=phones(w)
    if not P:print('no word',w);P=['AH']
    n,m=len(P),len(cs);INF=9e9;C=np.full((n,m),INF);B=np.zeros((n,m),int)
    for i in range(n):
        for j in range(m):
            c=cs[j]['text'].lower();v=P[i] not in LET;cost=0 if(c in LET.get(P[i],'') or(v and c in'aeiouyw'))else 1
            cost+=.05*abs(i/max(1,n-1)-j/max(1,m-1))
            if i==0:C[i,j]=cost+.02*j;continue
            q=[C[i-1,k]+(.6 if k==j else 0) for k in range(j+1)];B[i,j]=int(np.argmin(q));C[i,j]=cost+min(q)
    j=int(np.argmin(C[-1]));J=[j]
    for i in range(n-1,0,-1):j=B[i,j];J.append(j)
    J=J[::-1];st=[]
    for i in range(n):
        same=[k for k in range(n) if J[k]==J[i]];a,b=cs[J[i]]['start'],cs[J[i]]['end'];st.append(a+(b-a)*same.index(i)/len(same))
    st[0]=cs[0]['start'];st.append(cs[-1]['end'])
    for i in range(1,n):st[i]=max(st[i],st[i-1]+.02)
    return [(P[i],st[i],max(st[i+1],st[i]+.03)) for i in range(n)]
D=float(re.search(r'\bD=([\d.]+)',src)[1]);N=int(D*60)+4;out={k:[[] for _ in range(N)] for k in'DCGB'}
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','au/voice.wav','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout,'<i2')/32768.
env=np.sqrt(np.convolve(v**2,np.ones(800)/800,'same'))
def ramp(t,s,e,at,rl):
    x=np.minimum(np.clip((t-s+at)/at,0,1),np.clip((e+rl-t)/rl,0,1));return x*x*(3-2*x)
tt=np.arange(N)/60
for k,who,s,a,b,_ in L:
    ch=A[k];w=[];cur=[]
    for c in ch+[dict(text=' ',start=0,end=0)]:
        if re.match(r"[A-Za-z']",c['text']):cur.append(c)
        elif cur:w.append(cur);cur=[]
    seg=[]
    for cs in w:
        if cs[0]['start']<a-.08 or cs[-1]['end']>b+.15:continue
        for p,x,y in place(''.join(c['text'] for c in cs),cs):
            V=PH[p];h=(y-x)/len(V);seg+=[(vi,am,x+i*h-a+s,x+(i+1)*h-a+s) for i,(vi,am) in enumerate(V)]
    W=np.zeros((15,N));dom=np.zeros(N);hold=np.zeros(N)
    for vi,am,x,y in seg:
        lip=vi in(PP,FF);r=ramp(tt,x,y,.055,.055 if not lip else .045)*(5 if lip else 2 if vi in(CH,U,O) else .7 if vi in(DD,NN,KK) else 1)
        W[vi]+=r*am;dom+=r;hold=np.maximum(hold,ramp(tt,x,y,.07,.09))
    W=W/np.maximum(dom,1e-6)*hold;ld=np.clip(np.interp(tt,np.arange(len(env))/16000,env)/.17,0,1.2)
    for vi in(AA,E,O,I):W[vi]*=.62+.5*ld
    for n in np.nonzero(hold>.01)[0]:out[who][n]=[[int(i),round(float(W[i,n]),3)] for i in range(1,15) if W[i,n]>.01]+[[99,round(float(min(1,ld[n]*hold[n])),2)]]
d=json.load(open('ep.json'));d['mouth']=out;json.dump(d,open('ep.json','w'));print({k:sum(map(bool,x)) for k,x in out.items()})
