import numpy as np,json,sys
from PIL import Image
from scipy import ndimage as nd
S='/tmp/claude-0/s/166254205696/scratchpad/'
N={'jackA':['j_worry','j_shock','j_hope','j_mad'],'jackB':['j_cry','j_grease','j_cash','j_tin'],'jackF':['j_full','j_back','j_run','j_sit'],
'old':['o_sad','o_tin','o_pain','o_grave'],'noraA':['n_susp','n_cry','n_smile','n_env'],'noraB':['n_full','n_back','n_calm','n_angry'],
'emily':['e_happy','e_think','e_sleepy','e_party'],'walt':['b_grump','b_laugh','b_soot','b_wow'],'vince':['v_smug','v_point','v_rage','v_shock'],
'misc':['k_clerk','d_serious','d_smile','c_danny'],'crowd':['x_cheer','x_hat','x_news','x_ticket','x_red','x_teen','x_nurse'],'hug':['h_family','h_couple'],'horses':['z_lucky','z_rose']}
import os
out=json.load(open(S+'work/ch/sizes.json')) if sys.argv[1:] else {}
def one(sh):
    ns=N[sh]
    im=np.asarray(Image.open(S+f'art/{sh}.png').convert('RGB')).astype(np.float32)/255
    r,g,b=im[...,0],im[...,1],im[...,2]
    mx=np.maximum(r,b); k=g-mx
    a=1-np.clip((k-.12)/(.62-.12),0,1)
    # despill
    g2=np.minimum(g,mx+ .02+0*(g)) ; rgb=np.stack([r,np.where(k>0.02,g2,g),b],-1)
    # unmix dark edge
    a=np.where(a>.97,1,a)
    solid=a>.5
    it=5
    lab,n=nd.label(nd.binary_erosion(solid,iterations=it) if it>5 else nd.binary_opening(solid,iterations=5))
    B={'walt':[655,1387,2052],'crowd':[515,872,1298,1622,2015,2338]}.get(sh)
    if B:
        X=np.searchsorted(B,np.arange(solid.shape[1]));lab=np.zeros(solid.shape,int);n=len(ns)
        for q in range(n):
            l2,m2=nd.label(nd.binary_opening(solid&(X==q)[None],iterations=3));z2=nd.sum(l2>0,l2,range(1,m2+1));lab[l2==np.argmax(z2)+1]=q+1
    sz=nd.sum(solid,lab,range(1,n+1)); keep=np.argsort(sz)[::-1][:len(ns)]
    objs=nd.find_objects(lab)
    order=sorted(keep,key=lambda i:(objs[i][0].start if sh=='horses' else objs[i][1].start+objs[i][1].stop))
    big=[int(sz[i]) for i in order]; 
    dist=[nd.distance_transform_edt(lab!=i+1) for i in order]; own=np.argmin(dist,0)
    for j,(i,nm) in enumerate(zip(order,ns)):
        al=a*(own==j)*(dist[j]<(14 if it==5 else 200))
        ys,xs=np.where(al>.3);p=6
        y0,y1,x0,x1=max(ys.min()-p,0),min(ys.max()+p,al.shape[0]),max(xs.min()-p,0),min(xs.max()+p,al.shape[1])
        o=np.dstack([rgb,al])[y0:y1,x0:x1]
        # fill rgb under transparent w/ dark ink so filtering has no halo
        m=o[...,3]<.6; idx=nd.distance_transform_edt(m,return_distances=False,return_indices=True); o[...,:3]=o[...,:3][idx[0],idx[1]]
        Image.fromarray((o*255).clip(0,255).astype(np.uint8),'RGBA').save(S+f'work/ch/{nm}.png'); out[nm]=[int(x1-x0),int(y1-y0)]
    print(sh,len(order),big)
import concurrent.futures as cf
with cf.ThreadPoolExecutor(4) as p: list(p.map(one,sys.argv[1:] or N))
json.dump(out,open(S+'work/ch/sizes.json','w'))
