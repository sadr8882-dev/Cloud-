from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
bg=Image.open('bg1.png').convert('RGB');W,H=bg.size
bg=bg.crop((0,0,W,int(H*.72))).resize((1280,720)).filter(ImageFilter.GaussianBlur(9));bg=ImageEnhance.Color(ImageEnhance.Brightness(bg).enhance(.85)).enhance(1.3)
C=bg.convert('RGBA')
def put(n,h,x,y):
    im=Image.open(f'ch/{n}.png').convert('RGBA');im=im.crop(im.getbbox());im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    a=im.split()[3];m=Image.new('L',C.size,0);m.paste(a,(x,y));m=m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1))
    w=Image.new('RGBA',C.size,(255,255,255,255));w.putalpha(m);C.alpha_composite(w);C.paste(im,(x,y),im)
put('z_lucky',345,335,225);put('j_shock',1150,-90,25);put('e_happy',860,925,190)
d=ImageDraw.Draw(C)
d.text((1262,8),'$18,000',font=ImageFont.truetype('m900.ttf',158),fill='#ffd21f',stroke_width=14,stroke_fill='#111',anchor='ra')
d.text((640,590),'OR HER LIFE?',font=ImageFont.truetype('m900.ttf',88),fill='white',stroke_width=12,stroke_fill='#b5121b',anchor='ma')
C.convert('RGB').save('../One_Nose_thumbnail.jpg',quality=93)
