import numpy as np,json
from PIL import Image,ImageDraw
from scipy import ndimage as nd
k=2752/920
R={'n_despair':dict(fb_despair=(0,920)),'n_hug':dict(g_hug=(0,920)),'n_shout':dict(f_shout=(0,920)),'n_drink':dict(fb_drink=(0,920))}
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
        Image.fromarray((o*255).clip(0,255).astype(np.uint8),'RGBA').save(f'ch/{nm}.png');S[nm]=[xa,ya,o.shape[1],o.shape[0]]
print(S)
# contact with grid on heads
C=Image.new('RGB',(1600,1600),(70,90,120));d=ImageDraw.Draw(C)
for i,n in enumerate(['fb_despair','g_hug','f_shout','fb_drink']):
    im=Image.open(f'ch/{n}.png');w=im.width;h=min(im.height,int(w*1.2));c=im.crop((0,0,w,h));s=min(800/w,780/h);c=c.resize((int(w*s),int(h*s)));x,y=i%2*800,i//2*800;C.paste(c,(x,y),c)
    for t in range(0,w,100):d.line((x+t*s,y,x+t*s,y+h*s),fill=(255,0,255) if t%500==0 else (0,255,255))
    for t in range(0,h,100):d.line((x,y+t*s,x+w*s,y+t*s),fill=(255,0,255) if t%500==0 else (0,255,255))
    d.text((x+4,y+h*s+4),n,fill='yellow')
C.save('v.jpg')
