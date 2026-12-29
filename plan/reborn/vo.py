import json,subprocess
from concurrent.futures import ThreadPoolExecutor
N='TX3LPaxmHKxFdv7VOQHJ';W='JBFqnCBsd6RMkjVDRZzb'
J=[('n1',N,"[quiet, breathless, sad smile] In three seconds, I'm going to die. And I'm smiling.",7,.5),
('n2',N,"[soft, lonely] This is me. Nobody here knows my name.",7,.5),
('n3',N,"[gentle, kind] Hey. Take mine. I'm not hungry.",7,.5),
('n4',N,"[calling out, hopeful] Lily! You dropped... [quietly, heartbroken] never mind.",7,.5),
('n5',N,"[screaming at the top of his lungs, desperate] LILY! STOOOOOOP!",7,0.0),
('n6',N,"[weak whisper, peaceful] She finally... looked at me.",7,.5),
('n7',N,"[confused, soft] Am I... dead?",7,.5),
('n8',N,"[worried] Is she okay?",7,.5),
('n9',N,"[stunned] Ninety... nine?!",7,.5),
('w1',W,"[calm, warm, ancient] Yes.",5,.5),
('w2',W,"[calm, warm, ancient] She lives. Because of you.",5,.5),
('w3',W,"[slow, mysterious] You always do this. This is death... number ninety-nine.",5,.5),
('w4',W,"[roaring, shouting at the top of his lungs, epic] NOW... WAKE UUUUUUUUUUUUP!!!",5,0.0)]
def go(j):
    n,v,t,s,st=j;d=json.dumps(dict(text=t,model_id='eleven_v3',seed=s,voice_settings=dict(stability=st)))
    subprocess.run(['curl','-sS','-m','90','-H','content-type: application/json','-d',d,'-o',f'au/{n}.mp3',f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128'])
    x=json.loads(subprocess.run(['curl','-sS','-m','90','-F','model_id=scribe_v1','-F',f'file=@au/{n}.mp3','https://api.elevenlabs.io/v1/speech-to-text'],capture_output=True,text=True).stdout or '{}')
    return n,x.get('text') or x,[(q['text'],q['start'],q['end']) for q in x.get('words',[]) if q.get('type')=='word']
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
