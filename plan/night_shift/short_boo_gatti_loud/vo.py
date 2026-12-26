import json,subprocess
from concurrent.futures import ThreadPoolExecutor
MX=['KkvpDwoNUVJ9YEZwTpmb','yl2ZDV1MzN4HbQJbMihG','TX3LPaxmHKxFdv7VOQHJ'];GH=['SOYHLrjzK2X1ezoPC6cr','N2lVS1w4EtoT3dr4eOWO']
T=dict(a="[shouting] WHY do ghosts say BOO?! [yelling] Why not HI?!",b="[panicking, screaming] WHAT IS THAT NOISE?!",c="[terrified, shouting] He's not trying to SCARE you! [gasps] It's his... It's his...")
G=dict(g1="[screaming with joy, very long] BOOOOOOOOO-GATTIIIIIIIII!!!",g2="[shouting like a sports commentator, extremely long scream] BUUUUUUUUUUU... GAAATTIIIIIIIIII!!!")
J=[(f'{k}{i}',v,t) for k,t in T.items() for i,v in enumerate(MX)]+[(f'{k}{i}_{s}',v,t,s) for k,t in G.items() for i,v in enumerate(GH) for s in(3,8)]
def go(j):
    n,v,t=j[:3];d=json.dumps(dict(text=t,model_id='eleven_v3',seed=j[3] if len(j)>3 else 5,voice_settings=dict(stability=0.0)))
    subprocess.run(['curl','-sS','-m','90','-H','content-type: application/json','-d',d,'-o',f'au/{n}.mp3',f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128'])
    x=json.loads(subprocess.run(['curl','-sS','-F','model_id=scribe_v1','-F',f'file=@au/{n}.mp3','https://api.elevenlabs.io/v1/speech-to-text'],capture_output=True,text=True).stdout or '{}')
    W=[dict(text=w['text'],start=w['start'],end=w['end']) for w in x.get('words',[]) if w.get('type')=='word'];json.dump(W,open(f'au/{n}.w.json','w'))
    return n,x.get('text'),[(w['text'],w['start'],w['end']) for w in W]
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
