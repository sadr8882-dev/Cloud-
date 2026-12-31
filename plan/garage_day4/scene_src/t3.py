import json,subprocess,base64
from concurrent.futures import ThreadPoolExecutor
def lines(f):
    o=open(f).read();ns={};exec(o[o.index('L=['):o.index('\nt=')],ns);return ns['L']
P=lines('../g8/vo.py')
L=["In one day, we got two thousand six hundred and fifty-nine likes!","Now we have two thousand, six hundred and twelve dollars!","I could buy this roof. But a roof... is not a home.","So I bought beautiful wallpaper! And a real wooden floor!","Then, real heating. Bye, ice!","For the first time in twenty-three years... it's warm in here.","A bed. A carpet. A lamp. And Granny, on the wall.","You said: get some hot food. Soup for me. Fish for the cat. A bone for the dog.","And twelve of you said the same thing. Bolt cutters!","Three... two... one...","A vault full of money? No. It's a room.","And the tea... is still hot."]
def go(a):
    n,seed,k=a;T="\n\n".join(P[:k])+"\n\n"+"\n\n".join(L)
    b={"text":T,"model_id":"eleven_multilingual_v2","seed":seed,"voice_settings":{"stability":.42,"similarity_boost":.8,"style":.25,"speed":.92}}
    d=json.loads(subprocess.run(["curl","-sS","-m","110","-H","content-type: application/json","-d",json.dumps(b),"https://api.elevenlabs.io/v1/text-to-speech/CFgcNEVREMP9MVQcf5kU/with-timestamps?output_format=mp3_44100_128"],capture_output=True,text=True).stdout)
    if 'audio_base64' not in d:return n,str(d)[:200]
    open(f'tk/{n}_full.mp3','wb').write(base64.b64decode(d['audio_base64']));A=d['alignment'];s=A['character_start_times_seconds'];e=A['character_end_times_seconds'];i0=T.index(L[0]);cut=(e[T.index(P[k-1])+len(P[k-1])-1]+s[i0])/2
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{cut:.3f}','-i',f'tk/{n}_full.mp3','-b:a','192k',f'tk/{n}.mp3']);i=i0;out=[]
    for l in L:
        k0=T.index(l,i);i=k0+len(l);w=[];p=k0
        for x in l.split(' '):w.append([x,round(s[p]-cut,2),round(e[p+len(x)-1]-cut,2)]);p+=len(x)+1
        out.append(w)
    json.dump(out,open(f'tk/{n}_words.json','w'));return n,[round(l[-1][2]-l[0][1],2) for l in out]
with ThreadPoolExecutor(3) as p:
    for r in p.map(go,[('a47',47,6),('a59',59,6),('a73',73,5)]):print(*r)
