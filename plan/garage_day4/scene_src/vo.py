import json,subprocess,base64
L=['In one day, we got two thousand six hundred and fifty-nine likes!','Now we have two thousand, six hundred and twelve dollars!',"Remember this roof? Two days ago, I couldn't afford it. Today... I can.",'Two thousand dollars. Gone.','Goodbye, old roof!','And a stove. Three hundred.',"For the first time in twenty-three years... it's warm in here.",'You said: get some hot food. Soup for me. Fish for the cat. A bone for the dog.','And twelve of you said the same thing. Bolt cutters!','Three... two... one...','Someone said: a secret vault, full of money!',"But it's stairs. And the light... is already on.","Two hundred forty dollars left. So... who's down there?"]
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
