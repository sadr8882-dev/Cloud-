g(){ python3 -c "import json,sys;print(json.dumps(dict(text=sys.argv[1],duration_seconds=float(sys.argv[2]),prompt_influence=.5)))" "$2" $3 > au/$1.json; for k in 1 2; do curl -sS -m 90 -o au/$1.mp3 -H 'content-type: application/json' -d @au/$1.json "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"; ffprobe -v error -show_entries format=duration -of csv=p=0 au/$1.mp3 >/dev/null 2>&1 && break; head -c 200 au/$1.mp3; sleep 3; done; echo $1 $(ffprobe -v error -show_entries format=duration -of csv=p=0 au/$1.mp3); }
(g amb "peaceful summer evening meadow by a lake, soft birds singing, light breeze, no music, no voices" 11
g heart "nervous human heartbeat, close, deep thumps, clean" 4
g pop "cute magical sparkle burst with a soft pop, cartoon, love heart appears" 2)&
(g off "giant electrical power down, flickering buzz then deep descending shutdown into silence" 3
g night "eerie quiet night wind, low dark drone, no music" 7
g fly "long smooth whoosh rising from the ground up into outer space, air fading to silence" 5)&
(g crack "giant burning star cracking, deep rumble building up tension, energy charging louder and louder" 6
g boom "colossal star supernova explosion in space, huge deep bass blast with long rumbling tail" 8
g dive "fast long whoosh diving down from space through the atmosphere, wind roar" 4
g wave "approaching gigantic fire shockwave roar, building louder and louder until it covers everything" 5)& wait
