cd /tmp/claude-0/s/850048788910/scratchpad/g11; python3 build.py || exit 1; npx esbuild scene.js --bundle --outfile=scene.b.js --log-level=error || exit 1; rm -f t/f*.jpg
for g in "$@"; do timeout 400 node rv.js t/f $g | grep -v '^[0-9]' & done; wait
python3 - <<'P'
from PIL import Image
import glob
f=sorted(glob.glob('t/f*.jpg'));n=min(8,len(f));w=2400//n;h=w*16//9;c=Image.new('RGB',(w*n,h*((len(f)+n-1)//n)))
for i,x in enumerate(f):c.paste(Image.open(x).resize((w,h)),(w*(i%n),h*(i//n)))
c.save('sh.jpg')
P
