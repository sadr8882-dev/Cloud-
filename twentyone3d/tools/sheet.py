import sys,glob,os
from PIL import Image,ImageDraw
d=sys.argv[1];lo,hi=float(sys.argv[2]),float(sys.argv[3]);out=sys.argv[4]
fs=sorted([f for f in glob.glob(d+'/s_*.jpg') if lo<=float(os.path.basename(f)[2:-4])<hi],key=lambda f:float(os.path.basename(f)[2:-4]))
w,h=216,360;cols=8;W=Image.new('RGB',(w*cols,h*((len(fs)+cols-1)//cols)))
for k,f in enumerate(fs):
  im=Image.open(f).resize((w,h));ImageDraw.Draw(im).text((4,4),os.path.basename(f)[2:-4],fill=(255,40,40));W.paste(im,((k%cols)*w,(k//cols)*h))
W.save(out)
