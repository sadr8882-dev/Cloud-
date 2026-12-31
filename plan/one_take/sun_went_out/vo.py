import json,subprocess
from concurrent.futures import ThreadPoolExecutor
def go(k):
    b=json.dumps(dict(text="[nervous] I... I... [excited, heartfelt] I love you!",model_id='eleven_v3',voice_settings=dict(stability=[.0,.5,.5][k]),seed=11+k))
    f=f'au/love{k}.mp3';subprocess.run(['curl','-sS','-m','60','-o',f,'-H','content-type: application/json','-d',b,'https://api.elevenlabs.io/v1/text-to-speech/bIHbv24MWmeRgasZH58o?output_format=mp3_44100_128'])
    o=subprocess.run(['curl','-sS','-m','60','-F','model_id=scribe_v1','-F','file=@'+f,'https://api.elevenlabs.io/v1/speech-to-text'],capture_output=True,text=True).stdout
    try:j=json.loads(o);return k,j.get('language_code'),j.get('text'),[(w['text'],w['start'],w['end']) for w in j['words'] if w['type']=='word']
    except Exception:return k,o[:200],open(f,'rb').read(150)
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,range(3)):print(*r)
