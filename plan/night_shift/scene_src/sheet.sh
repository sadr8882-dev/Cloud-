cd /tmp/claude-0/s/850048788910/scratchpad/n1; cat ep_head.js ep_tail.js > ep.js; npx esbuild ep.js --bundle --outfile=ep.b.js --log-level=error || exit 1; rm -f t/f*.jpg
for g in "$@"; do timeout 260 node rv.js t/f $g > t/log_$RANDOM.txt 2>&1 & done; wait; cat t/log_*.txt | grep -v '^[0-9]' | sort | uniq -c | head; cat t/log_*.txt | grep '^[0-9]' | awk '{s+=$2;n++}END{print n,"frames avg ms",s/n}'; rm -f t/log_*.txt
python3 - <<'P'
from PIL import Image,ImageDraw
import glob
f=sorted(glob.glob('t/f*.jpg'));n=min(9,len(f));w=2700//n;h=w*16//9;c=Image.new('RGB',(w*n,h*((len(f)+n-1)//n)))
for i,x in enumerate(f):
    c.paste(Image.open(x).resize((w,h)),(w*(i%n),h*(i//n)));ImageDraw.Draw(c).text((w*(i%n)+4,h*(i//n)+4),x[-8:-4],fill='yellow')
c.save('sh.jpg')
P
