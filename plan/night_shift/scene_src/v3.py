import json,subprocess,base64
from concurrent.futures import ThreadPoolExecutor
L=json.load(open('lines.json'));I=[i for i,l in enumerate(L) if l[0]=='N']
TG={0:'[tired, calling out]',2:'[dry, unimpressed]',4:'[bored]',6:'[bored]',8:'[sighs]',10:'[curious]',15:'[casual, slightly amused]',17:'[flat]',19:'[suddenly worried]',21:'[tired, calling out]'}
def go(a):
    n,model,st,seed=a;T='';pos={}
    for i in I:
        if 'v3' in model:T+=TG[i]+' '
        pos[i]=len(T);T+=L[i][1]+'\n\n'
    vs=dict(stability=st,similarity_boost=.75,style=0 if 'v3' in model else .45,speed=1.0)
    d=json.loads(subprocess.run(["curl","-sS","-m","100","-H","content-type: application/json","-d",json.dumps(dict(text=T.strip(),model_id=model,seed=seed,voice_settings=vs)),"https://api.elevenlabs.io/v1/text-to-speech/FGY2WhTYpPnrIDTdsKH5/with-timestamps?output_format=mp3_44100_128"],capture_output=True,text=True).stdout)
    if 'audio_base64' not in d:return n,str(d)[:300]
    open(f'tk/{n}.mp3','wb').write(base64.b64decode(d['audio_base64']));A=d['alignment'];s,e=A['character_start_times_seconds'],A['character_end_times_seconds'];o={}
    for i in I:
        p=pos[i];w=[]
        for x in L[i][1].split(' '):w.append([x,s[p],e[p+len(x)-1]]);p+=len(x)+1
        o[i]=w
    json.dump(o,open(f'tk/{n}.json','w'));t=json.loads(subprocess.run(["curl","-sS","-F","model_id=scribe_v1","-F",f"file=@tk/{n}.mp3","https://api.elevenlabs.io/v1/speech-to-text"],capture_output=True,text=True).stdout).get('text')
    return n,[round(w[-1][2]-w[0][1],2) for w in o.values()],t
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,[('a','eleven_v3',.5,3),('b','eleven_v3',.5,21),('c','eleven_v3',0.0,8),('d','eleven_multilingual_v2',.3,5)]):print(*r)
