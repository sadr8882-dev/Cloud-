import json,subprocess
from concurrent.futures import ThreadPoolExecutor
G='SOYHLrjzK2X1ezoPC6cr';C='N2lVS1w4EtoT3dr4eOWO';W='bIHbv24MWmeRgasZH58o';A='pNInz6obpgDQGcFmaJgB'
J=[('m1',C,"[roaring, shouting] I ate NINE GALAXIES! And YOU are NEXT!"),('m2',C,"[gasps] [terrified, screaming] WAIT! It's HIM?! Nope! Nope! NOPE!"),
('z1',W,"[shy, awkward] Oh. Um... hi."),('g1',G,"[furious battle cry, screaming] TEN THOUSAND GODS! ATTAAAAACK!"),
('z2',W,"[shy, apologetic] Um... sorry. You spilled my tea."),('g2',G,"[shocked, panicking] NOT... EVEN... A SCRATCH?!"),
('z3',W,"[quiet, calm, serious] I really don't like fighting."),('a1',A,"[shouting in awe] ALL HAIL ZERO!"),('a2',G,"[shouting in awe] ALL HAIL ZERO!"),('a3',C,"[shouting in awe] ALL HAIL ZERO!"),
('z4',W,"[embarrassed, flustered] Oh no, please! I'm just a normal guy!"),('m3',C,"[trembling, terrified] What... is... THAT?!"),('z5',W,"[terrified whisper] Oh no... Not her."),
('d1','FGY2WhTYpPnrIDTdsKH5',"[angry mother screaming at the top of her lungs, extremely long] ZEROOOOOOOOO!!! DINNEEEEEEEEEERRR!!!"),('d2','XrExE9yKIg1WjnnlVkGX',"[angry mother screaming at the top of her lungs, extremely long] ZEROOOOOOOOO!!! DINNEEEEEEEEEERRR!!!")]
def go(j):
    n,v,t=j;d=json.dumps(dict(text=t,model_id='eleven_v3',seed=5,voice_settings=dict(stability=0.0 if v!=W else .5)))
    subprocess.run(['curl','-sS','-m','90','-H','content-type: application/json','-d',d,'-o',f'au/{n}.mp3',f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128'])
    x=json.loads(subprocess.run(['curl','-sS','-m','90','-F','model_id=scribe_v1','-F',f'file=@au/{n}.mp3','https://api.elevenlabs.io/v1/speech-to-text'],capture_output=True,text=True).stdout or '{}')
    w=[dict(text=w['text'],start=w['start'],end=w['end']) for w in x.get('words',[]) if w.get('type')=='word'];json.dump(w,open(f'au/{n}.w.json','w'))
    return n,x.get('text') or x,[(q['text'],q['start'],q['end']) for q in w]
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
