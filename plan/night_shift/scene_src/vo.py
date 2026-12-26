import json,subprocess,base64
from concurrent.futures import ThreadPoolExecutor
L=json.load(open('lines.json'))
V=[('N','FGY2WhTYpPnrIDTdsKH5',dict(stability=.6,similarity_boost=.8,style=.15,speed=.95)),('D','8TMmdpPgqHKvDOGYP2lN',dict(stability=.4,similarity_boost=.8,style=.35,speed=1.0)),('D2','nPczCjzI2devNBz1zQrb',dict(stability=.4,similarity_boost=.8,style=.35,speed=1.0)),('P','Nggzl2QAXh3OijoXD116',dict(stability=.35,similarity_boost=.8,style=.4,speed=1.0))]
def go(a):
    k,v,s=a;I=[i for i,l in enumerate(L) if l[0]==k[0]];T="\n\n".join(L[i][1] for i in I)
    d=json.loads(subprocess.run(["curl","-sS","-m","110","-H","content-type: application/json","-d",json.dumps(dict(text=T,model_id="eleven_multilingual_v2",seed=7,voice_settings=s)),f"https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128"],capture_output=True,text=True).stdout)
    if 'audio_base64' not in d:return k,str(d)[:200]
    open(f'au/v_{k}.mp3','wb').write(base64.b64decode(d['audio_base64']));A=d['alignment'];st,en=A['character_start_times_seconds'],A['character_end_times_seconds'];p=0;o={}
    for i in I:
        k0=T.index(L[i][1],p);p=k0;w=[]
        for x in L[i][1].split(' '):w.append([x,st[p],en[p+len(x)-1]]);p+=len(x)+1
        o[i]=w
    json.dump(o,open(f'au/w_{k}.json','w'));return k,[(i,round(w[-1][2]-w[0][1],2)) for i,w in o.items()]
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,V):print(*r)
