# pv.sh COLS "frames" "frames" : parallel previews
C=$1; shift; L=""; rm -f t/p*.jpg; i=0
for g in "$@"; do i=$((i+1)); timeout 110 node rv.js t/p $g 2>&1 | grep -v '^T$' | cut -c1-500 & for x in $g; do L="$L t/p$(printf %04d $x).jpg"; done; done; wait
python3 - $C $L <<'P'
import sys,os
from PIL import Image,ImageDraw
C=int(sys.argv[1]);L=sys.argv[2:];w=2160//C;h=w*16//9;c=Image.new('RGB',(w*C,h*((len(L)+C-1)//C)))
for i,p in enumerate(L):
    if os.path.exists(p):c.paste(Image.open(p).resize((w,h)),(i%C*w,i//C*h))
    ImageDraw.Draw(c).text((i%C*w+6,i//C*h+6),p[-8:-4],fill='yellow')
c.save('sh.jpg',quality=88)
P
