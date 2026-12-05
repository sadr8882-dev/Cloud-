import json, urllib.request
cues={
 "m_dark":("dark cinematic ambient drone music, low cello and sub bass swell, suspenseful film score, slow",20),
 "m_piano":("soft melancholic solo piano music, slow tender nostalgic melody, film score",20),
 "m_epic":("epic cinematic orchestral trailer music build, ticking clock rhythm, driving strings ostinato and brass, rising intensity",20),
 "m_final":("emotional sad film score, slow piano with swelling strings and soft organ pad, bittersweet ending",20),
}
for k,(t,d) in cues.items():
    req=urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation",data=json.dumps({"text":t,"duration_seconds":d,"prompt_influence":0.6}).encode(),headers={"Content-Type":"application/json","xi-api-key":"x"})
    try: open(k+".mp3","wb").write(urllib.request.urlopen(req,timeout=300).read()); print("ok",k)
    except urllib.error.HTTPError as e: print("ERR",k,e.code,e.read()[:200])
