import json,subprocess
from concurrent.futures import ThreadPoolExecutor
W='bIHbv24MWmeRgasZH58o'
S="[roaring, shouting at the top of his lungs, monstrous and furious] THAT... WAS JUST... MY SHAAAAAA-DOOOOOOOOOOOOOOOOOOOW!!!"
J=[('s1',W,S,3,0.0),('s2','SOYHLrjzK2X1ezoPC6cr',S,3,0.0),('s3','N2lVS1w4EtoT3dr4eOWO',S,3,0.0),
('y2',W,"[calm, polite, deadpan] Excuse me. You spilled my tea.",5,.5),('y4',W,"[calm, modest] Please, get up. I'm just a normal guy.",5,.5),('y5',W,"[scared whisper] Oh no... He woke up.",5,.5)]
def go(j):
    n,v,t,s,st=j;d=json.dumps(dict(text=t,model_id='eleven_v3',seed=s,voice_settings=dict(stability=st)))
    subprocess.run(['curl','-sS','-m','90','-H','content-type: application/json','-d',d,'-o',f'au/{n}.mp3',f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128'])
    x=json.loads(subprocess.run(['curl','-sS','-m','90','-F','model_id=scribe_v1','-F',f'file=@au/{n}.mp3','https://api.elevenlabs.io/v1/speech-to-text'],capture_output=True,text=True).stdout or '{}')
    return n,x.get('text') or x,[(q['text'],q['start'],q['end']) for q in x.get('words',[]) if q.get('type')=='word']
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
