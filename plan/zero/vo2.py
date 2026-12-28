import json,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
T="[screaming at the top of her lungs, holding the vowel for a very long time] ZEEEE-ROOOOOOOOOOOOOOOOOO!!! [even louder, long scream] DIIIIII-NNEEEEEEEEEEEEEEEEERRR!!!"
J=[(f'e{i}{s}',v,s) for i,v in enumerate(['XrExE9yKIg1WjnnlVkGX','FGY2WhTYpPnrIDTdsKH5','pFZP5JQG7iQjIQuC4Bku']) for s in(3,9)]
def go(j):
    n,v,s=j;d=json.dumps(dict(text=T,model_id='eleven_v3',seed=s,voice_settings=dict(stability=0.0)))
    subprocess.run(['curl','-sS','-m','90','-H','content-type: application/json','-d',d,'-o',f'au/{n}.mp3',f'https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128'])
    b=subprocess.run(['ffmpeg','-v','error','-i',f'au/{n}.mp3','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout;a=np.frombuffer(b,'<f4');e=[np.sqrt((a[i:i+1600]**2).mean()) for i in range(0,len(a)-1600,1600)]
    return n,round(len(a)/16000,2),''.join(' .:-=+*#%@'[min(9,int(x*28))] for x in e)
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,J):print(*r)
