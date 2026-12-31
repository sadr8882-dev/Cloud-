// ---- cover shots (after the film): hero with the star, truck right behind him
const cov=(o)=>(u,t)=>{C(o.c,o.l,o.f,o.fd,o.ap);night({wt:o.wt||3.9,tx:o.tx,tz:o.tz,ty:o.ty||0,rim:6,hi:o.hi??.16,pl:[[-1.5,1.7,1.6,.5,'#7a9cff'],[1.7,1.5,1.5,.7,'#ffb070'],[.15,1.9,2.3,o.k||5,'#ffe0c0']]});
 FC(X.noW,N,S.NOAH,o.m,o.mo||0,0,0,9);X.noW.SH.forEach(q=>q.visible=true);on(X.noW,o.x||0,0,0,o.ry||0,[.02,0,o.tl||0],[.24,1.0,.52],[-.50,.60,.12],.03);step(X.noW,.1,.3);
 X.st.visible=true;X.st.scale.setScalar(1.35);hold(X.st,X.noW,1,[-.02,.15,.10],[0,0,-.12]);
 if(o.li){FC(X.li,'l',S.LILY,'calm',0,0,1.6,0,2);walk(X.li,o.li[0],o.li[1],1.25,.25,{A:.42,h:[.2,0],a:[.14,1.04,.40]});hold(X.ph,X.li,1,[-.05,.11,.02],[-.75,0,0])}};
SH.push([66.3,67.3,cov({c:[.12,.80,3.0],l:[.22,1.16,0],f:44,fd:2.8,ap:.16,tx:1.9,tz:-9.6,ty:-.16,m:'tear',x:-.12})],
[67.3,68.3,cov({c:[.0,.70,3.1],l:[.10,1.18,0],f:46,fd:2.9,ap:.14,tx:.15,tz:-8.6,m:'tear',x:0,tl:.05})],
[68.3,69.3,cov({c:[.25,.62,3.1],l:[.12,1.22,0],f:46,fd:2.9,ap:.14,tx:1.3,tz:-8.8,ty:-.10,m:'tear',x:-.08,ry:.1})]);
