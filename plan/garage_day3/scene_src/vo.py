import json,subprocess,base64
L=['In the last video, we got seven hundred and twenty-five likes!', 'Comments. Shares. One hundred and twenty new followers. Eight hundred fifty-five dollars!', 'And you all said the same thing. Clean. Clean. Clean the garage!', "Okay... you're right.", 'First, a shovel. Twenty-five dollars.', 'A broom, and trash bags. Twenty-eight.', 'And two big shelves. One hundred twenty.', 'The snow went out. The dog helped... sort of.', 'Twenty-three years of junk. Gone in one day.', 'But the walls... were falling apart. Holes everywhere!', 'So I bought bricks. Cement. Steel beams. Six hundred and fifty dollars!', 'I fixed every single hole. And lost almost all our money.', 'But then... my broom hit something.', "A steel door. In the floor. And Granny's key... doesn't fit.", 'Thirty-two dollars left. So tell me... how do we open it?']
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
