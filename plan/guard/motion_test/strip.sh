# strip.sh A B STEP COLS OUT : quick low-res strip
A=$1;B=$2;S=$3;C=$4;rm -f t/l*.jpg;L=($(seq $A $S $B));n=${#L[@]};q=$(((n+3)/4));for i in 0 1 2 3;do g="${L[@]:$((i*q)):$q}";[ -n "$g" ]&&node rvl.js t/l $g 2>&1|grep -iE "err"& done;wait
python3 - $C $5 <<'P'
import sys,glob
from PIL import Image,ImageDraw
F=sorted(glob.glob('t/l*.jpg'));C=int(sys.argv[1]);w,h=196,348;c=Image.new('RGB',(w*C,h*((len(F)+C-1)//C)))
for i,f in enumerate(F):c.paste(Image.open(f).resize((w,h)),(i%C*w,i//C*h));ImageDraw.Draw(c).text((i%C*w+4,i//C*h+4),f[3:7],fill='yellow')
c.save(sys.argv[2],quality=85)
P
