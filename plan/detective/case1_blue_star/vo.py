import json,subprocess
from concurrent.futures import ThreadPoolExecutor
D=dict(a="[screaming, furious] A TEN MILLION DOLLAR DIAMOND... is GONE! [shouting] And the thief is STILL HERE!",b="[shouting, commanding] NOBODY MOVE!!!",c="[whispering fast, tense] The glass... the snow... the flashlight... [gasps loudly] WAIT!!!",d="[shouting, triumphant] I KNOW WHO DID IT!!! [building up] It was...",e="[screaming at the top of his lungs, very long] YOUUUUUUUUUUUUUUU!!!")
VD=['pNInz6obpgDQGcFmaJgB','JBFqnCBsd6RMkjVDRZzb','x70vRnQBMBu4FAYhjJbO']
J=[(f'{k}{i}',v,t) for k,t in D.items() for i,v in enumerate(VD)]
J+=[(f'ch{i}',v,"[panicking, crying, voice cracking] I was BAKING! Look at me! LOOK AT ME!",3) for i,v in enumerate(['cjVigY5qzO86Huf0OWal','iP95p4xoKVk53GoZ742B'])]
J+=[(f'gu{i}',v,"[defensive, loud] I was OUTSIDE all night! [nervous laugh] In the STORM!",3) for i,v in enumerate(['nPczCjzI2devNBz1zQrb','CwhRBWXzGAHq8TQ4Fs17'])]
J+=[(f'bu{i}',v,"[terrified, posh British butler] The lights went OUT! [wailing] I dropped the TEA!",3) for i,v in enumerate(['onwK4e9ZLuTAKqWW03F9'])]
def go(j):
    n,v,t=j[:3];d=json.dumps(dict(text=t,model_id='eleven_v3',seed=j[3] if len(j)>3 else 5,voice_settings=dict(stability=0.0)))
    subprocess.run(['curl','-sS','-m','90','-H','content-type: application/json','-d',d,'-o',f'au/{n}.mp3',f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128'])
    x=json.loads(subprocess.run(['curl','-sS','-F','model_id=scribe_v1','-F',f'file=@au/{n}.mp3','https://api.elevenlabs.io/v1/speech-to-text'],capture_output=True,text=True).stdout or '{}')
    W=[dict(text=w['text'],start=w['start'],end=w['end']) for w in x.get('words',[]) if w.get('type')=='word'];json.dump(W,open(f'au/{n}.w.json','w'))
    return n,x.get('text'),[(w['text'],w['start'],w['end']) for w in W]
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
