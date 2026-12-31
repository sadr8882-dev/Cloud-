from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np
im=Image.open('cov/c3030.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS)
im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.06)
a=np.asarray(im).astype('f4');y=np.linspace(0,1,1920)[:,None,None]
g=np.clip((y-.52)/.12,0,1)*.78;a=a*(1-g)+np.array([8,10,26])*g
im=Image.fromarray(a.clip(0,255).astype('uint8'))
B='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'
def line(t,y,size,col):
    global im
    f=ImageFont.truetype(B,size);w=f.getlength(t);x=(1080-w)/2
    sh=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(sh).text((x,y+8),t,font=f,fill=(0,0,0,230),stroke_width=12,stroke_fill=(0,0,0,230))
    im=Image.alpha_composite(im.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(im).text((x,y),t,font=f,fill=col,stroke_width=5,stroke_fill=(16,18,34));im=im.convert('RGB');print(t,round(x),round(x+w))
line('STUCK ON',1130,130,(255,250,244));line('DEC 31',1262,215,(255,200,60));line('1000 TIMES',1480,120,(255,250,244)) if False else None
im.save('cover_newyear.jpg',quality=95)
s=Image.new('RGB',(1200,960));s.paste(im.resize((540,960)),(0,0));s.paste(im.crop((0,240,1080,1680)).resize((540,720)),(600,0));s.save('cov/chk.jpg')
