import json,subprocess
from concurrent.futures import ThreadPoolExecutor
S=dict(ding=("bright electronic queue number display ding-dong chime",1.2),flick=("fluorescent lamp flickering electric buzz and crackle",1.6),door=("huge old wooden door slowly creaking open, eerie wind",2.4),doom=("deep cinematic dark choir hit, ominous comedic entrance",3),scrib=("tiny pen scribbling on paper quickly",1.6),stamp=("heavy rubber stamp slam on desk",.7),umb=("umbrella popping open quickly, fwoomp",.7),squeal=("tiny cute ghost scared high pitched squeak",.8),knock=("three slow hollow knocks from inside a wooden box",1.6),shing=("metal blade shing sword ring, bright",1.2),hug=("squeaky toy squeeze hug, cute",.7),clothf=("cloth jacket thrown, flap whoosh and soft landing",.9),crick=("single cricket chirping in awkward silence",1.8),whip=("fast camera whip whoosh",.5),heavy=("three heavy slow footsteps in hall",2),hum=("quiet night office room tone, fluorescent hum, clock ticking",6))
def g(k):
    t,d=S[k];subprocess.run(["curl","-sS","-m","100","-H","content-type: application/json","-d",json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.5)),"-o",f"au/{k}.mp3","https://api.elevenlabs.io/v1/sound-generation"])
    return k,open(f'au/{k}.mp3','rb').read(60) if subprocess.run(['ffprobe','-v','error',f'au/{k}.mp3']).returncode else 'ok'
with ThreadPoolExecutor(3) as p:
    for r in p.map(g,S):print(*r,end='; ')
