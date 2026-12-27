from PIL import Image,ImageDraw
L=[f't/d{i:04d}.jpg' for i in range(0,5400,30)]
for p in range(3):
    c=Image.new('RGB',(2400,1080))
    for i,x in enumerate(L[p*60:p*60+60]):
        m=Image.open(x).convert('RGB').resize((152,270));c.paste(m,(i%15*160,i//15*270));ImageDraw.Draw(c).text((i%15*160+3,i//15*270+3),'%.1f'%(int(x[-8:-4])/60),fill='yellow')
    c.save(f't/sb{p}.jpg')
