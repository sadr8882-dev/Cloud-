import json,subprocess,base64
from concurrent.futures import ThreadPoolExecutor
N='FGY2WhTYpPnrIDTdsKH5';P='Nggzl2QAXh3OijoXD116'
A=[("[dry, explaining] Why do ghosts say \"Boo\"... and not \"Hi\"? [leaning in] You see... he's not trying to scare you.",N),("[whispering, suspenseful] That sound outside your house, at 3 AM?",N),("[whispering] It's his...",N),("[shouting, ecstatic] BOO-GATTIIIII!",P),("[cute] Boo!",P),("[tired, sighs] Every. Single. Night.",N)]
J=[(i,s) for i in range(len(A)) for s in((3,8) if i!=4 else (3,))]
def go(a):
    i,s=a;t,v=A[i];d=json.loads(subprocess.run(["curl","-sS","-m","90","-H","content-type: application/json","-d",json.dumps(dict(text=t,model_id="eleven_v3",seed=s,voice_settings=dict(stability=.5 if v==N else 0.0,similarity_boost=.75))),f"https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128"],capture_output=True,text=True).stdout)
    if 'audio_base64' not in d:return a,str(d)[:200]
    f=f'au/l{i}_{s}';open(f+'.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open(f+'.json','w'))
    x=json.loads(subprocess.run(["curl","-sS","-F","model_id=scribe_v1","-F",f"file=@{f}.mp3","https://api.elevenlabs.io/v1/speech-to-text"],capture_output=True,text=True).stdout);W=[w for w in x.get('words',[]) if w['type']=='word'];json.dump(W,open(f+'.w.json','w'))
    return a,x.get('text'),W and (W[0]['start'],W[-1]['end'])
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
