import numpy as np
from PIL import Image,ImageFilter
rs=np.random.RandomState(4)
def ld(f):return np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255
def blur(a,s):
    im=Image.fromarray((np.clip(a,0,1)*255).astype('u1'));return np.asarray(im.filter(ImageFilter.GaussianBlur(s))).astype(np.float32)/255
def nrm(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
    n=np.dstack([-dx,dy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return ((n*.5+.5)*255).astype('u1')
def save(n,c,h,k,q=90):
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(f'tex/{n}_c.jpg',quality=q);Image.fromarray(nrm(h,k)).save(f'tex/{n}_n.jpg',quality=92)
w1=ld('tex/w1_c.png');H,W,_=w1.shape
print(w1.shape)
walk=w1[60:-60,int(W*.17):int(W*.80)];w=walk.shape[1]
# paving: every slab is its own piece of the scan, worn edges, dirt in the joints
N=2048;n=4;c=N//n;C=np.zeros((N,N,3),'f4');Hh=np.zeros((N,N),'f4');yy,xx=np.mgrid[0:c,0:c].astype('f4')
for i in range(n):
    for j in range(n):
        s=int(min(w-4,470));y0=rs.randint(0,walk.shape[0]-s);x0=rs.randint(0,w-s);p=walk[y0:y0+s,x0:x0+s];p=np.rot90(p,rs.randint(4))
        p=np.asarray(Image.fromarray((p*255).astype('u1')).resize((c,c),Image.LANCZOS)).astype('f4')/255
        m=p.mean((0,1));p=p*(1+.35*(.47/m.mean()-1))*(.90+.2*rs.rand())*np.array([1.03+.03*rs.rand(),1.0,.94+.03*rs.rand()])
        e=np.minimum(np.minimum(xx,c-1-xx),np.minimum(yy,c-1-yy))
        g=blur(rs.rand(c//8,c//8).repeat(8,0).repeat(8,1)[...,None].repeat(3,2),7)[...,0];e=e+(g-.5)*9
        j2=np.clip(1-e/5.5,0,1);wr=np.clip(1-e/26,0,1)
        dirt=np.array([.17,.145,.11])*(0.7+.8*p.mean(2,keepdims=True))
        p=p*(1-.28*wr[...,None]**1.5);p=p*(1-j2[...,None])+dirt*j2[...,None]
        if rs.rand()<.45:
            mo=np.clip((g-.52)*7,0,1)*np.clip(1-e/17,0,1);p=p*(1-.7*mo[...,None])+np.array([.20,.24,.09])*.7*mo[...,None]
        lum=p.mean(2);C[i*c:i*c+c,j*c:j*c+c]=p
        Hh[i*c:i*c+c,j*c:j*c+c]=.35*(lum-blur(p,9).mean(2))*1.6+(1-np.clip(1-e/11,0,1)**2)*.55+(rs.rand()-.5)*(xx/c-.5)*.25+(rs.rand()-.5)*(yy/c-.5)*.25
save('pave',C,Hh,5.5)
# asphalt: random soft patches of the scan
a=Image.open('tex/w2_c.png').convert('RGB').rotate(-32.5,resample=Image.BICUBIC,expand=True);A=np.asarray(a).astype('f4')/255
L=A.mean(2)>.08;ys=np.where(L[:,L.shape[1]//2])[0];xs=np.where(L[L.shape[0]//2])[0];q=70;A=A[ys[0]+q:ys[-1]-q,xs[0]+q:xs[-1]-q];print('asphalt',A.shape,(A.mean(2)<.05).mean())
lo=blur(A,60);A=np.clip(A-lo+lo.mean((0,1)),0,1)
D=np.zeros((N,N,3),'f4');Q=np.full((N,N,1),1e-4,'f4');s=640
yy,xx=np.mgrid[0:s,0:s].astype('f4');r=np.hypot(yy-s/2,xx-s/2)/(s/2);mk=np.clip((1-r)*3,0,1)[...,None]**2
cand=[]
for _ in range(400):
    y0=rs.randint(0,A.shape[0]-s);x0=rs.randint(0,A.shape[1]-s);q_=A[y0:y0+s:4,x0:x0+s:4].mean(2);cand.append(((q_<q_.mean()*.72).mean(),y0,x0))
cand.sort();D[:]=A[cand[0][1]:cand[0][1]+s,cand[0][2]:cand[0][2]+s].mean((0,1))
for k in range(170):
    _,y0,x0=cand[rs.randint(25)] if k%28 else cand[rs.randint(150,300)];p=np.rot90(A[y0:y0+s,x0:x0+s],rs.randint(4));Y=(np.arange(s)+rs.randint(N))%N;X=(np.arange(s)+rs.randint(N))%N;ix=np.ix_(Y,X)
    w_=mk*(1.0 if k<60 else 1);D[ix]=D[ix]*(1-w_)+p*w_*(.92+.16*rs.rand());Q[ix]=np.maximum(Q[ix],w_)
print('uncovered',(Q<.5).mean());pass
save('asph',D,(D.mean(2)-blur(D,12).mean(2))*2.0,4)
# granite kerb strip, 8 m long
k=w1[40:-40,int(W*.872):int(W*.945)];print('kerb',k.shape);k=np.asarray(Image.fromarray((k*255).astype('u1')).rotate(90,expand=True).resize((4096,128),Image.LANCZOS)).astype('f4')/255
save('kerb',k*.95,(k.mean(2)-blur(k,6).mean(2))*2,4)
c=Image.new('RGB',(2100,1000));c.paste(Image.open('tex/pave_c.jpg').resize((1000,1000)),(0,0));c.paste(Image.open('tex/asph_c.jpg').resize((1000,870)),(1050,0));c.paste(Image.open('tex/kerb_c.jpg').resize((1050,60)),(1050,900));c.save('sh.jpg')
