import json, urllib.request, sys, subprocess
sfx={
 "rain":("heavy rain falling on city street at night, steady downpour, puddles, no thunder",20),
 "car_pass":("car approaching fast on wet road at night, engine and tire spray getting closer",4),
 "screech":("car tires screeching on wet asphalt, hard braking",2.5),
 "crash":("car crash impact, metal crunch and glass shattering, single hit, cinematic",3),
 "whoosh_tm":("sci-fi time machine charging up then huge deep energy whoosh boom, cinematic",5),
 "warp":("short time travel warp swoosh with reverse reverb, sci-fi transition",1.5),
 "heartbeat":("slow heavy heartbeat, cinematic, deep low thumps",6),
 "tick":("old pocket watch ticking, close up, steady",6),
 "watch_open":("pocket watch lid clicking open, metal click",1),
 "door":("front door opening and closing softly, house interior",2.5),
 "spark":("electric sparks and welding in a garage workshop",4),
 "hit":("deep cinematic boom impact hit with sub bass",3),
 "birds":("morning birds chirping outside a kitchen window, calm, distant",8),
}
music={
 "m_dark":("Dark cinematic ambient drone, low strings and sub bass pulses, suspense, rain mood, slow, no drums",12000),
 "m_piano":("Tender melancholic solo piano, warm and nostalgic, slow tempo, simple memorable melody, cinematic",16000),
 "m_epic":("Epic cinematic orchestral build, ticking clock percussion, rising strings and brass, driving ostinato, Hans Zimmer style, intense",22000),
 "m_final":("Emotional cinematic finale, sad piano with swelling strings, slow, bittersweet, Interstellar style organ pad, ends softly",22000),
}
only=sys.argv[1:]
def post(url,body,out):
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","xi-api-key":"x"})
    try:
        open(out,"wb").write(urllib.request.urlopen(req,timeout=300).read()); print("ok",out)
    except urllib.error.HTTPError as e: print("ERR",out,e.code,e.read()[:300])
for k,(t,d) in sfx.items():
    if only and k not in only: continue
    post("https://api.elevenlabs.io/v1/sound-generation",{"text":t,"duration_seconds":d,"prompt_influence":0.5},k+".mp3")
for k,(t,ms) in music.items():
    if only and k not in only: continue
    post("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128",{"prompt":t,"music_length_ms":ms,"force_instrumental":True},k+".mp3")
