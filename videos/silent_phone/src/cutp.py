import numpy as np,json
from PIL import Image,ImageDraw
from scipy import ndimage as nd
k=2752/920
def key(sh):
    im=np.asarray(Image.open(f'art/{sh}.png').convert('RGB')).astype(np.float32)/255;r,g,b=im[...,0],im[...,1],im[...,2];mx=np.maximum(r,b);q=g-mx
    a=1-np.clip((q-.10)/.5,0,1);return np.dstack([r,np.where(q>.02,np.minimum(g,mx+.02),g),b,a])
# name: sheet, box in 920 units (y rel to panel), optional keep polygon, drop polygons
from scipy.interpolate import splprep,splev
tck,_=splprep(np.array([(175.5,152),(171,168),(161,183),(143,193.5),(124,196),(104,192),(90,181),(82,166),(79.5,150)]).T,s=0);JAW=[tuple(map(float,p)) for p in zip(*splev(np.linspace(0,1,60),tck))]
P={
'fr_head':('p_frank',(50,25,195,205),[(50,25),(195,25),(192,130),(177,150)]+JAW+[(77,146),(60,142),(50,110)],[]),
'fr_torso':('p_frank',(691.5,130,920,512),None,[[(897,130),(920,130),(920,262),(893,262),(893,200)]]),
'ol_head':('p_old',(965,25,1110,225),None,[]),
'ol_torso':('p_old',(1155,125,1420,500),None,[[(1155,180),(1186,180),(1203,262),(1199,330),(1199,436),(1155,436)],[(1420,180),(1400,180),(1381,262),(1387,330),(1387,436),(1420,436)]]),
'la_head':('p_old',(1480,30,1655,270),None,[]),
'la_torso':('p_old',(1650,165,1836,495),None,[]),
'an_head':('p_girls',(30,535-512,192,760-512),None,[]),
'an_torso':('p_girls',(212,640-512,390,1010-512),None,[[(212,690-512),(236,690-512),(248,735-512),(246,815-512),(212,815-512)],[(390,690-512),(364,690-512),(350,735-512),(354,770-512),(358,815-512),(390,815-512)]]),
'lc_head':('p_girls',(500,575-512,718,762-512),None,[]),
'lc_torso':('p_girls',(748,650-512,870,852-512),None,[]),
}
H=[('h_open',960,518,1155,768),('h_back',1190,518,1340,768),('h_fist',1425,518,1580,768),('h_point',1670,518,1800,768),('h_grip',945,815,1145,965),('w_open',1190,770,1350,1015),('w_back',1435,770,1565,1015),('c_open',1665,825,1790,980)]
for n,x0,y0,x1,y1 in H:P[n]=('p_hands',(x0,y0-512,x1,y1-512),None,[])
K={};S={}
for n,(sh,(x0,y0,x1,y1),keep,drop) in P.items():
    if sh not in K:K[sh]=key(sh)
    ox=0 if sh in('p_frank','p_girls') else 920
    X0,X1=int((x0-ox)*k),int((x1-ox)*k);Y0,Y1=int(y0*k),int(y1*k);X1=min(X1,2752);Y1=min(Y1,1536)
    o=K[sh][Y0:Y1,X0:X1].copy();M=Image.new('L',(o.shape[1]*2,o.shape[0]*2),255 if keep is None else 0);d=ImageDraw.Draw(M);f=lambda p:[((x-ox)*k*2-X0*2,y*k*2-Y0*2) for x,y in p]
    if keep:d.polygon(f(keep),fill=255)
    for q in drop:d.polygon(f(q),fill=0)
    m=np.asarray(M.resize((o.shape[1],o.shape[0]),Image.LANCZOS)).astype(np.float32)/255;o[...,3]*=m
    if drop or n=='fr_torso':
        L=Image.new('L',(o.shape[1]*2,o.shape[0]*2),0);dl=ImageDraw.Draw(L)
        for q in drop:dl.line(f(q+[q[0]]),fill=255,width=16,joint='curve')
        if n=='fr_torso':dl.rectangle((0,0,9,o.shape[0]*2),fill=255)
        L=np.asarray(L.resize((o.shape[1],o.shape[0]),Image.LANCZOS)).astype(np.float32)/255*(o[...,3]>.5)
        o[...,:3]=o[...,:3]*(1-L[...,None])+np.array([.10,.06,.05])*L[...,None]
    l,c=nd.label(o[...,3]>.5);sz=nd.sum(o[...,3]>.5,l,range(1,c+1));o[...,3]*=nd.distance_transform_edt(l!=np.argmax(sz)+1)<6
    z=o[...,3]<.6;ix=nd.distance_transform_edt(z,return_distances=False,return_indices=True);o[...,:3]=o[...,:3][ix[0],ix[1]]
    if n=='fr_head':
        L=Image.new('L',(o.shape[1]*3,o.shape[0]*3),0);ImageDraw.Draw(L).line([(x*k*3-X0*3,y*k*3-Y0*3) for x,y in JAW],fill=255,width=22,joint='curve');L=np.asarray(L.resize((o.shape[1],o.shape[0]),Image.LANCZOS)).astype(np.float32)/255
        o[...,:3]=o[...,:3]*(1-L[...,None])+np.array([.10,.06,.05])*L[...,None];o[...,3]=np.maximum(o[...,3],L)
    Image.fromarray((o*255).clip(0,255).astype(np.uint8),'RGBA').save(f'pp/{n}.png');S[n]=[o.shape[1],o.shape[0]]
# rabbit from l_back
im=Image.open('ch/l_back.png');im.crop((0,872,240,1340)).save('pp/rabbit.png')
def crop(src,out,fr=None,drop=[]):
    a=Image.open(f'ch/{src}.png');w,h=a.size;M=Image.new('L',a.size,255);d=ImageDraw.Draw(M)
    if fr:d.rectangle((0,int(h*fr),w,h),fill=0)
    for q in drop:d.polygon(q,fill=0)
    b=np.asarray(a).copy();b[...,3]=(b[...,3].astype(float)*np.asarray(M)/255).astype(np.uint8)
    if fr:
        l,c=nd.label(b[...,3]>120);sz=nd.sum(b[...,3]>120,l,range(1,c+1));b[...,3]=b[...,3]*(nd.distance_transform_edt(l!=np.argmax(sz)+1)<4)
        y=int(h*fr);b[y-7:y,:,:3]=[26,16,13]
    Image.fromarray(b).save(f'pp/{out}.png')
q=.608
crop('f_shout','s_shout',None,[[(x/q,y/q) for x,y in p] for p in ([(0,0),(155,0),(110,150),(95,225),(120,290),(95,345),(0,330)],[(372,285),(655,275),(655,350),(430,372),(345,388),(345,330)])])
crop('g_walk','g_top',.695);crop('o_bag','o_top',.733)
print(S)
def sheet(ns,cw,ch,cols,fn):
    C=Image.new('RGB',(cw*cols,ch*-(-len(ns)//cols)),(70,90,120));d=ImageDraw.Draw(C)
    for i,n in enumerate(ns):
        im=Image.open(f'pp/{n}.png') if n!='rab' else Image.open('ch/l_back.png');s=min(cw/im.width,(ch-14)/im.height);c=im.resize((int(im.width*s),int(im.height*s)));x,y=i%cols*cw,i//cols*ch;C.paste(c,(x,y),c)
        for t in range(0,im.width,50):d.line((x+t*s,y,x+t*s,y+im.height*s),fill=(255,0,255) if t%500==0 else (0,255,255) if t%100==0 else (0,120,130))
        for t in range(0,im.height,50):d.line((x,y+t*s,x+im.width*s,y+t*s),fill=(255,0,255) if t%500==0 else (0,255,255) if t%100==0 else (0,120,130))
        d.text((x+3,y+ch-13),n,fill='yellow')
    C.save(fn)
sheet(['fr_head','ol_head','la_head','an_head','lc_head','rab'],640,640,3,'v1.jpg')
sheet(['fr_torso','ol_torso','la_torso','an_torso','lc_torso','h_open','h_grip','c_open'],480,700,4,'v2.jpg')

a=np.asarray(Image.open('pp/s_shout.png')).copy();l,c=nd.label(a[...,3]>60);sz=nd.sum(a[...,3]>60,l,range(1,c+1));a[...,3]=a[...,3]*(nd.distance_transform_edt(l!=np.argmax(sz)+1)<4);Image.fromarray(a).save('pp/s_shout.png')
a=Image.open('ch/o_sit.png');M=Image.new('L',a.size,255);ImageDraw.Draw(M).polygon([(552,660),(580,655),(580,1033),(520,985),(518,880)],fill=0);b=np.asarray(a).copy();b[...,3]=(b[...,3].astype(float)*np.asarray(M)/255).astype(np.uint8);Image.fromarray(b).save('ch/o_sit.png')
