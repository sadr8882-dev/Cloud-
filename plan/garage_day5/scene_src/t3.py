import json,subprocess,base64
from concurrent.futures import ThreadPoolExecutor
def lines(f):
    o=open(f).read();ns={};exec(o[o.index('L=['):o.index('\nt=')],ns);return ns['L']
P=lines('../g8/vo.py')
L=["My granny is gone. So who just said my name?", "You told me: hug her!", "And one of you guessed it. It's not Granny. It's her sister!", "She gave me Granny's old jar. Five hundred and four dollars... for the roof.", "And you? You gave me one thousand, four hundred and ninety-six!", "Together, that's exactly two thousand. The roof!", "No more holes. No more snow.", "Forty garages in a row. Ours was the worst.", "Now look at it.", "Day one. One key... and zero dollars.", "Granny wanted to fix it for me. She ran out of time.", "But you fixed it.", "I have zero dollars again. But now... I have a home."]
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
    for r in p.map(go,[('f73',73,5),('f31',31,6),('f59',59,6),('f23',23,6),('f12',12,5),('f88',88,6)]):print(*r)
