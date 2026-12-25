import json,base64,urllib.request,os,sys,concurrent.futures as cf
V=dict(N='nPczCjzI2devNBz1zQrb',F='cjVigY5qzO86Huf0OWal',O='pqHfZKP75CvOlQylNhV4',G='XrExE9yKIg1WjnnlVkGX',L='Nggzl2QAXh3OijoXD116',A='EXAVITQu4vr4xnSDxMaL')
# speaker | pause after | text
S='''G|.35|[warm, polite] Here you go, sir. Have a nice day.
N|.35|That woman is his daughter. [quietly] She has no idea he exists.
N|.7|And it all started... with eleven minutes.
N|.25|Frank Doyle, 1998. Nine years of family savings. Forty-three thousand dollars.
F|.9|[desperate, breathing hard] Red. Come on... please. RED!
N|.5|Black. Eleven minutes... and everything was gone.
N|.3|He never told them the truth. He just started drinking.
N|.25|Then, he started shouting. [pause] And then... he started hitting.
L|.3|[whispering, scared] Mommy... is Daddy sick?
A|.8|[whispering, voice trembling] Close your eyes, baby. Count to ten.
N|.6|One winter morning, Anna was gone. And Lily was given to another family.
N|.4|Twenty-seven years. He waited for one phone call.
O|1.0|[old, broken, tearful] I'm sorry, Lily. I should have told the truth... that first morning.
L|.5|[innocent, curious] Daddy? Why are you sleeping on the floor?'''
L=[dict(zip(('sp','pause','text'),l.split('|'))) for l in S.split('\n')]
json.dump(L,open('voice/lines.json','w'))
def go(i):
    f=f'voice/{i:02d}'
    if os.path.exists(f+'.json'):return i,'have'
    l=L[i];b=dict(text=l['text'],model_id='eleven_v3',voice_settings=dict(stability=.5,similarity_boost=.8),seed=11)
    try:d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V[l['sp']]}/with-timestamps?output_format=mp3_44100_128",json.dumps(b).encode(),{'xi-api-key':'dummy','Content-Type':'application/json'}),timeout=100))
    except Exception as e:return i,getattr(e,'read',lambda:repr(e))()[:200]
    open(f+'.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open(f+'.json','w'));return i,round(d['alignment']['character_end_times_seconds'][-1],2)
with cf.ThreadPoolExecutor(3) as p:print(list(p.map(go,range(len(L)))))
