import json, subprocess, urllib.request, sys
M="nPczCjzI2devNBz1zQrb"; F="pFZP5JQG7iQjIQuC4Bku"
lines=[
 ("v01",M,"Двадцать один.",0.35),
 ("v02",F,"Это тебе. Чтобы ты больше никогда не опаздывал.",0.55),
 ("v03",M,"Я верну тебя. Любой ценой.",0.3),
 ("v04",M,"Я пытался снова. И снова. И снова.",0.4),
 ("v05",M,"Последний раз. Я должен увидеть, кто за рулём.",0.35),
 ("v06",M,"Это всегда был я.",0.3),
 ("v07",M,"Конец я изменить не смогу. Но могу прожить последний день с тобой.",0.45),
 ("v08",F,"Не опаздывай.",0.6),
 ("v09",M,"Двадцать один.",0.3),
]
only=sys.argv[1:]
for n,v,t,stab in lines:
    if only and n not in only: continue
    body=json.dumps({"text":t,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":stab,"similarity_boost":0.8,"style":0.35,"use_speaker_boost":True}}).encode()
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128",data=body,headers={"Content-Type":"application/json","xi-api-key":"x"})
    open(n+".mp3","wb").write(urllib.request.urlopen(req).read())
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",n+".mp3","-ar","48000","-ac","1",n+".wav"])
    d=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",n+".wav"],capture_output=True,text=True).stdout.strip()
    print(n,d)
