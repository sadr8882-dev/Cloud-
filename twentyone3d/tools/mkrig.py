import sys,os,base64,json,io;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from glbread import *
from PIL import Image
S=(sys.argv[1] if len(sys.argv)>1 else '.').rstrip('/')+'/'  # folder with the downloaded Sketchfab GLBs
out={}
def b64(a):return base64.b64encode(np.ascontiguousarray(a,dtype=np.float32).tobytes()).decode()
def b64u8(a):return base64.b64encode(np.ascontiguousarray(a,dtype=np.uint8).tobytes()).decode()
def meshdata(f,pred):
  j,acc=load(f);M=nodemats(j);res=[]
  for i,n in enumerate(j['nodes']):
    if 'mesh' in n and pred(n.get('name','')):
      for pr in j['meshes'][n['mesh']]['primitives']:
        p=acc(pr['attributes']['POSITION']);nr=acc(pr['attributes']['NORMAL']);I=acc(pr['indices']).reshape(-1,3)
        uv=acc(pr['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in pr['attributes'] else np.zeros((len(p),2))
        W=M[i];P=(np.c_[p,np.ones(len(p))]@W.T)[:,:3];N=nr@W[:3,:3].T;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        res.append((P,N,uv,I))
  return res
# ---------- BODY (Roblox-Boy, R15) ----------
(P,N,UV,I),=meshdata(S+'bodies/effb0ff878504caa893774716b648c7f.bin',lambda n:True)
# weld identical positions per component and keep indexed geometry; label each vertex by component
key=np.round(P,4);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel()
par=list(range(inv.max()+1))
def f(a):
  while par[a]!=a: par[a]=par[par[a]];a=par[a]
  return a
for t in inv[I]:
  ra=f(t[0]);par[f(t[1])]=ra;par[f(t[2])]=ra
root=np.array([f(inv[v]) for v in range(len(P))])
lab=np.zeros(len(P),np.uint8)
ys=P[:,1];xs=P[:,0]
for r in np.unique(root):
  m=root==r;mn=P[m].min(0);mx=P[m].max(0)
  if mn[1]>3.8: lab[m]=9   # head -> dropped
  elif mx[1]<2.3: lab[m]=1 if mx[0]<0.05 else 2   # legs
  else: lab[m]=0
keep=lab!=9;tk=keep[I].all(1);I2=I[tk];remap=-np.ones(len(P),int);remap[keep]=np.arange(keep.sum());I2=remap[I2]
out['BODY']={'p':b64(P[keep]),'n':b64(N[keep]),'c':b64u8(lab[keep]),'i':base64.b64encode(I2.astype(np.uint16).tobytes()).decode()}
print('body verts',keep.sum(),'tris',len(I2),'labels',np.bincount(lab[keep]))
# ---------- HAIR Alex: hair09 from collection 02 ----------
def fit_hair(P,wtarget=1.42,top=1.2,dz=-0.02):
  mn,mx=P.min(0),P.max(0);s=wtarget/(mx[0]-mn[0]);Q=P.copy();Q[:,0]-= (mn[0]+mx[0])/2;Q[:,1]-=mx[1];Q[:,2]-=(mn[2]+mx[2])/2;Q*=s;Q[:,1]+=top;Q[:,2]+=dz;return Q
hd=meshdata(S+'dl/bd74c3f6166c41778474cbe0485dda1d.glb',lambda n:n.startswith('hair09'))
P,N,UV,I=hd[0];Q=fit_hair(P);pos=Q[I].reshape(-1,3);nor=N[I].reshape(-1,3)
out['HAIR_ALEX']={'p':b64(pos),'n':b64(nor)}
print('alex hair verts',len(pos))
# hair08 too (alt)
# ---------- HAIR Anna: from R6 girl ----------
gd=meshdata(S+'bodies/2fd3ff8d8709434286fa13652333de0f.bin',lambda n:n=='Object_5')
P,N,UV,I=gd[0];cu=UV[I].mean(1);hair=(cu[:,0]<.25)&(cu[:,1]>.19)&(cu[:,1]<.45)
Ih=I[hair];hc=np.array([-1.545,6.10,0.59]);s=1.2/1.17
Q=(P-hc)*s;Q[:,0]*=-1;Q[:,2]*=-1;Q[:,1]+=1.0
Nq=N.copy();Nq[:,0]*=-1;Nq[:,2]*=-1
uvq=UV.copy();uvq[:,0]=uvq[:,0]/0.25;uvq[:,1]=(uvq[:,1]-0.1953)/0.25
out['HAIR_ANNA']={'p':b64(Q[Ih].reshape(-1,3)),'n':b64(Nq[Ih].reshape(-1,3)),'uv':b64(uvq[Ih].reshape(-1,2))}
im=Image.open(S+'gtex/g1.png').convert('RGB').crop((0,200,256,456));bio=io.BytesIO();im.save(bio,'JPEG',quality=88)
out['HAIR_ANNA']['tex']='data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode()
print('anna hair tris',len(Ih), 'bbox',Q[Ih.ravel()].min(0).round(2),Q[Ih.ravel()].max(0).round(2))
js='window.RIG='+json.dumps(out)+';'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','rig.js'),'w').write(js);print('rig.js',len(js))
