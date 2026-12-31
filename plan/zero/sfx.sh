g(){ [ -s au/$1.mp3 ] || curl -sS -m 90 -o au/$1.mp3 -H 'content-type: application/json' -d "{\"text\":\"$2\",\"duration_seconds\":$3,\"prompt_influence\":0.5}" "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"; echo $1 $(file -b au/$1.mp3 | cut -c1-40); }
(g laser "massive barrage of sci-fi laser beams charging and firing together" 2;g dust "huge army dissolving into dust, magical shimmering disintegration, sparkling" 3)&
(g snap "single finger snap with giant deep bass shockwave impact" 2;g glassb "enormous glass sky cracking slowly then shattering, huge" 5)&
(g warp "many spaceships warping in one after another, deep sci-fi booms" 3;g skid "giant monster skidding to a stop, screeching brakes, cartoon" 1.5)&
wait
