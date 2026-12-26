n=$1;u=$2
for t in 1 2 3; do l=$(curl -sS -m 30 https://api.sketchfab.com/v3/models/$u/download | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['glb']['url'] if 'glb' in d else 'ERR '+str(d)[:150])" 2>&1|tail -1); case $l in http*) break;; esac; sleep 8; done
case $l in http*) curl -sS -m 100 -o m/$n.glb "$l"; echo $n $(stat -c%s m/$n.glb) $(head -c4 m/$n.glb);; *) echo $n $l;; esac
curl -sS -m 30 https://api.sketchfab.com/v3/models/$u > m/$n.json
