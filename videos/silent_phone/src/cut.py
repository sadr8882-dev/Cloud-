import numpy as np,json
from PIL import Image,ImageDraw
from scipy import ndimage as nd
k=2752/920
R={'frankB':dict(fb_money=(0,229),fb_despair=(233,460),fb_drink=(461.5,688),fb_rage=(691.5,920)),
'walk':{f'w{i}':r for i,r in enumerate([(5,193),(180,307),(300,463),(455,645),(622,752),(738,912)])},
'gamble':dict(g_hug=(0,229),g_push=(233,460.5),g_pray=(464.5,687),g_horror=(691.5,920)),
'girls':dict(a_full=(55,184),a_scared=(205,390),l_stand=(385,555),l_ears=(555,718),l_back=(700,895)),
'old':dict(o_front=(0,228),o_bag=(233,402),o_sit=(384,578),g_apple=(545,736),g_walk=(733,918))}
S={}
for sh,fs in R.items():
    im=np.asarray(Image.open(f'art/{sh}.png').convert('RGB')).astype(np.float32)/255;r,g,b=im[...,0],im[...,1],im[...,2];mx=np.maximum(r,b);q=g-mx
    a=1-np.clip((q-.10)/.5,0,1);rgb=np.stack([r,np.where(q>.02,np.minimum(g,mx+.02),g),b],-1)
    lab,n=nd.label(nd.binary_opening(a>.5,iterations=3))
    for nm,(x0,x1) in fs.items():
        x0,x1=int(x0*k),min(int(x1*k),im.shape[1]);A=a[:,x0:x1].copy();m=nd.binary_opening(A>.5,iterations=4);l2,n2=nd.label(m);sz=nd.sum(m,l2,range(1,n2+1));big=l2==np.argmax(sz)+1
        A*=nd.distance_transform_edt(~big)<9
        ys,xs=np.where(A>.3);p=4;ya,yb,xa,xb=max(ys.min()-p,0),min(ys.max()+p,A.shape[0]),max(xs.min()-p,0),min(xs.max()+p,A.shape[1])
        o=np.dstack([rgb[:,x0:x1],A])[ya:yb,xa:xb].copy()
        # ink on straight panel cuts
        for col,rng in((0,range(0,7)),(1,range(o.shape[1]-7,o.shape[1]))):
            if (o[:,rng[3],3]>.6).mean()>.03:
                for c in rng:w=o[:,c,3]>.5;o[w,c,:3]=(.10,.06,.05)
        z=o[...,3]<.6;ix=nd.distance_transform_edt(z,return_distances=False,return_indices=True);o[...,:3]=o[...,:3][ix[0],ix[1]]
        Image.fromarray((o*255).clip(0,255).astype(np.uint8),'RGBA').save(f'ch/{nm}.png');S[nm]=[o.shape[1],o.shape[0]]
json.dump(S,open('ch/sizes.json','w'));print(S)
B=Image.open('art/bg.png').convert('RGB');W,H=B.size
for n,(i,j) in dict(casino=(0,0),home=(1,0),room=(0,1),street=(1,1)).items():B.crop((i*W//2+6,j*H//2+6,(i+1)*W//2-6,(j+1)*H//2-6)).save(f'bg/{n}.png')
# contact with grid on heads
C=Image.new('RGB',(2000,1800),(70,90,120));d=ImageDraw.Draw(C)
for i,n in enumerate(['fb_drink','fb_rage','g_hug','g_push','g_pray','g_horror','fb_despair','a_scared','l_stand','o_front','g_apple','o_sit','l_ears','a_full','o_bag']):
    im=Image.open(f'ch/{n}.png');w=im.width;h=min(im.height,int(w*.95));c=im.crop((0,0,w,h));s=min(400/w,600/h);c=c.resize((int(w*s),int(h*s)));x,y=i%5*400,i//5*600;C.paste(c,(x,y),c)
    for t in range(0,w,100):d.line((x+t*s,y,x+t*s,y+h*s),fill=(255,0,255) if t%500==0 else (0,255,255))
    for t in range(0,h,100):d.line((x,y+t*s,x+w*s,y+t*s),fill=(255,0,255) if t%500==0 else (0,255,255))
    d.text((x+4,y+h*s+4),n,fill='yellow')
C.save('v.jpg')
