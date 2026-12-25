import json,re,sys,os,base64,urllib.request,concurrent.futures as cf
V=dict(N='nPczCjzI2devNBz1zQrb',J='iP95p4xoKVk53GoZ742B',O='pqHfZKP75CvOlQylNhV4',W='EXAVITQu4vr4xnSDxMaL',E='Nggzl2QAXh3OijoXD116',V='N2lVS1w4EtoT3dr4eOWO',B='8TMmdpPgqHKvDOGYP2lN',D='XrExE9yKIg1WjnnlVkGX',K='CwhRBWXzGAHq8TQ4Fs17',A='TX3LPaxmHKxFdv7VOQHJ',C='cjVigY5qzO86Huf0OWal')
L=[];sc=None
for l in open('/home/user/Cloud-/videos/one_nose/script.txt'):
    l=l.strip()
    if l.startswith('## '): sc=l[3:];continue
    if not l or l[0]=='#': continue
    s,p,t=[x.strip() for x in l.split('|',2)]
    L.append(dict(i=len(L),scene=sc,sp=s,pause=float(p),text=t))
json.dump(L,open('lines.json','w'),indent=1)
sel=[int(x) for x in sys.argv[1:]] or range(len(L))
def go(i):
    l=L[i];f=f'{i:03d}'
    if os.path.exists(f+'.json'): return f,'skip'
    body=dict(text=l['text'],model_id='eleven_v3',voice_settings=dict(stability=0.5,similarity_boost=0.8),seed=7)
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V[l['sp']]}/with-timestamps?output_format=mp3_44100_128",json.dumps(body).encode(),{'xi-api-key':'dummy','Content-Type':'application/json'})
    try: d=json.load(urllib.request.urlopen(r,timeout=120))
    except urllib.error.HTTPError as e: return f,e.code,e.read()[:300]
    open(f+'.mp3','wb').write(base64.b64decode(d['audio_base64']))
    json.dump(d['alignment'],open(f+'.json','w'))
    return f,round(d['alignment']['character_end_times_seconds'][-1],2)
with cf.ThreadPoolExecutor(3) as p:
    for r in p.map(go,sel): print(*r,flush=True)
