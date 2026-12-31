g(){ [ -s au/$1.mp3 ] || curl -sS -m 90 -o au/$1.mp3 -H 'content-type: application/json' -d "{\"text\":\"$2\",\"duration_seconds\":$3,\"prompt_influence\":0.5}" "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"; echo $1 $(file -b au/$1.mp3 | cut -c1-40); }
(g laugh "group of teenagers laughing mockingly in a school hallway" 2.5;g sob "little boy sniffling and sobbing quietly" 2)&
(g belly "loud funny hungry stomach growl" 1.3;g thorn "huge truck air horn blasting, long, approaching" 2.5)&
(g choir "heavenly epic choir swell, ethereal, rising to a huge climax" 6;g hall "busy school hallway ambience, chatter, footsteps" 5)&
wait
