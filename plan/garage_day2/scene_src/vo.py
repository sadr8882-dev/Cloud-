import json,subprocess,base64
L=['A new roof costs two thousand dollars. I have fifty-eight.', 'A hundred likes. Eight shares. That was you.', 'And two comments. Both said: patch the roof.', "I can't buy a roof. But I can fix a hole.", 'One tarp, one roll of tape, one box of nails. Forty-one dollars.', 'The boards were free. Granny never threw anything away.', 'The wind took the tarp... The dog brought it back.', 'Then, for the first time in twenty-three years, it stopped snowing inside.', 'But that hole... was my only light.', 'So I bought a lantern. Fifteen dollars.', 'Two dollars left.', 'Now every comment is fifty cents too. So tell me... what do we fix next?']
t="\n\n".join(L)
b={"text":t,"model_id":"eleven_multilingual_v2","seed":7,"voice_settings":{"stability":.42,"similarity_boost":.8,"style":.25,"speed":.92}}
r=subprocess.run(["curl","-sS","-m","90","-H","content-type: application/json","-d",json.dumps(b),"https://api.elevenlabs.io/v1/text-to-speech/CFgcNEVREMP9MVQcf5kU/with-timestamps?output_format=mp3_44100_128"],capture_output=True,text=True).stdout
d=json.loads(r);open('au/vo.mp3','wb').write(base64.b64decode(d['audio_base64']));a=d['alignment'];c=a['characters'];s=a['character_start_times_seconds'];e=a['character_end_times_seconds']
i=0;out=[]
for l in L:
    k=t.index(l,i);i=k+len(l);w=[];p=k
    for x in l.split(' '):
        w.append([x,round(s[p],2),round(e[p+len(x)-1],2)]);p+=len(x)+1
    out.append(w);print(w[0][1],w[-1][2],l)
json.dump(out,open('au/words.json','w'))
