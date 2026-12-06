import json, subprocess, urllib.request, sys
ADAM="pNInz6obpgDQGcFmaJgB"; ANNA="EXAVITQu4vr4xnSDxMaL"
L=[
 ("v01",ADAM,"[whispers] Twenty-one."),
 ("v02",ADAM,"[softly] One morning... Anna gave him a watch."),
 ("v03",ANNA,"[warmly] So you're never late again."),
 ("v04",ADAM,"[sad, slow] That night... he was late."),
 ("v05",ADAM,"[shaking, determined] I'll bring you back. Whatever it takes."),
 ("v06",ADAM,"[ominous] So he built a machine... that could break time."),
 ("v07",ADAM,"[intense] He went back. Again. And again. And again."),
 ("v08",ADAM,"[exhausted] One last time. I need to see who's driving."),
 ("v09",ADAM,"[shocked whisper] It was always me."),
 ("v10",ADAM,"[softly] He couldn't change the ending... [pause] but he could live the day before it."),
 ("v11",ANNA,"[smiling] Don't be late."),
 ("v12",ADAM,"[whispers, crying] Twenty-one."),
]
only=sys.argv[1:]
for n,v,t in L:
    if only and n not in only: continue
    body=json.dumps({"text":t,"model_id":"eleven_v3","voice_settings":{"stability":0.5}}).encode()
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128",data=body,headers={"Content-Type":"application/json","xi-api-key":"proxy-injected"})
    try: open(n+".mp3","wb").write(urllib.request.urlopen(req).read())
    except urllib.error.HTTPError as e: print("ERR",n,e.code,e.read()[:300]); continue
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",n+".mp3","-ar","48000","-ac","1","-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",n+".wav"])
    d=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",n+".wav"],capture_output=True,text=True).stdout.strip()
    print(n,d)
