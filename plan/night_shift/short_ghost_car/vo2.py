import json,subprocess,base64
from concurrent.futures import ThreadPoolExecutor
P='Nggzl2QAXh3OijoXD116'
A=[('x1',"[shouting] Boooooo-GATTI!",.5,3),('x2',"[screaming with joy] BOO! GATTIIII!",0.0,5),('x3',"[excited, yelling] It's a Boo-gatti! Woohoo!",.5,7),('x4',"[shouting] BOOO-GAH-TEEEE!",0.0,9)]
def go(a):
    n,t,st,s=a;d=json.loads(subprocess.run(["curl","-sS","-m","90","-H","content-type: application/json","-d",json.dumps(dict(text=t,model_id="eleven_v3",seed=s,voice_settings=dict(stability=st,similarity_boost=.75))),f"https://api.elevenlabs.io/v1/text-to-speech/{P}?output_format=mp3_44100_128"],capture_output=True).stdout[:0] or b'{}')
def g2(a):
    n,t,st,s=a;subprocess.run(["curl","-sS","-m","90","-H","content-type: application/json","-d",json.dumps(dict(text=t,model_id="eleven_v3",seed=s,voice_settings=dict(stability=st,similarity_boost=.75))),"-o",f"au/{n}.mp3",f"https://api.elevenlabs.io/v1/text-to-speech/{P}?output_format=mp3_44100_128"])
    x=json.loads(subprocess.run(["curl","-sS","-F","model_id=scribe_v1","-F",f"file=@au/{n}.mp3","https://api.elevenlabs.io/v1/speech-to-text"],capture_output=True,text=True).stdout);return n,x.get('text'),[(w['text'],w['start'],w['end']) for w in x.get('words',[]) if w['type']=='word']
S=dict(rev=("supercar engine aggressive revving at night, loud V8, turbo spool",2.6),far=("distant muffled sports car engine rumble heard from inside a bedroom, window rattling",3),drift=("supercar full throttle fly-by, tires screeching drift, exhaust backfire pops",4),ign=("supercar ignition cold start roar",1.3),boom=("deep cinematic bass drop impact",1.2),myst=("soft mysterious tiptoe pizzicato, comedic mystery sting",3))
def g(k):
    t,d=S[k];subprocess.run(["curl","-sS","-m","100","-H","content-type: application/json","-d",json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.5)),"-o",f"au/{k}.mp3","https://api.elevenlabs.io/v1/sound-generation"]);return k,subprocess.run(['ffprobe','-v','error',f'au/{k}.mp3']).returncode
with ThreadPoolExecutor(3) as p:
    for r in p.map(lambda f:f(),[lambda a=a:g2(a) for a in A]+[lambda k=k:g(k) for k in S]):print(*r)
