import json,subprocess
from concurrent.futures import ThreadPoolExecutor
N='FGY2WhTYpPnrIDTdsKH5';D='nPczCjzI2devNBz1zQrb'
A=[('a',"[dry, curious] Why do people see a light... at the end of the tunnel?",N,.5),('b',"[leaning in, dry] You see... it's not heaven.",N,.5),('c',"[whispering, suspenseful] That light, coming closer... and closer?",N,.5),('d',"[whispering] It's the Grim...",N,.5),
('e',"[shouting, ecstatic] JEEPER!",D,0.0),('e2',"[screaming with joy] JEEEEPER! Woohoo!",D,0.0),('f',"[cheerful, friendly] Need a ride?",D,.5),('g',"[flat, bored] I'll walk.",N,.5)]
J=[(a,s) for a in A for s in(3,8)]
def go(q):
    (n,t,v,st),s=q;f=f'au/{n}_{s}';subprocess.run(["curl","-sS","-m","90","-H","content-type: application/json","-d",json.dumps(dict(text=t,model_id="eleven_v3",seed=s,voice_settings=dict(stability=st,similarity_boost=.75))),"-o",f+".mp3",f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128"])
    x=json.loads(subprocess.run(["curl","-sS","-F","model_id=scribe_v1","-F",f"file=@{f}.mp3","https://api.elevenlabs.io/v1/speech-to-text"],capture_output=True,text=True).stdout);W=[w for w in x.get('words',[]) if w['type']=='word'];json.dump(W,open(f+'.w.json','w'));return n,s,x.get('text'),[(w['start'],w['end']) for w in W]
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
