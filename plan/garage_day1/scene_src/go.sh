cd /tmp/claude-0/s/850048788910/scratchpad/g3; npx esbuild scene.js --bundle --outfile=scene.b.js --log-level=error || exit 1
rm -f r_*.log; a=($@); for k in 0 1 2; do l=""; for((i=k;i<${#a[@]};i+=3)); do l="$l ${a[i]}"; done; [ -n "$l" ] && (timeout 110 node run.js $l > r_$k.log 2>&1 &) ; done; sleep 2; while pgrep -f "node run.js" >/dev/null; do sleep 1; done; cat r_*.log
python3 -c "
from PIL import Image
import sys
f=['o%s.jpg'%i for i in sys.argv[1:]];c=Image.new('RGB',(600*len(f),1067))
for i,x in enumerate(f):c.paste(Image.open(x).resize((600,1067)),(600*i,0))
c.save('sh.jpg')" $@
