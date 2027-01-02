// ================= motion =================
const TT=58.0,T5=49.3,CL={},D=DIM;
const hm=(K,t,c)=>{let i=0;while(i<K.length-2&&K[i+1][0]<=t)i++;const a=K[i],b=K[i+1],z=K[Math.max(0,i-1)],d=K[Math.min(K.length-1,i+2)],h=b[0]-a[0],u=cl((t-a[0])/h),m0=i?(b[c]-z[c])/(b[0]-z[0])*h:0,m1=(d[c]-a[c])/((d[0]-a[0])||1)*h;return(2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*m0+(-2*u**3+3*u*u)*b[c]+(u**3-u*u)*m1};
const mkClip=async n=>{const fb=await new FBXLoader().loadAsync('/m/'+n+'.fbx'),an=fb.animations.sort((a,b)=>b.duration-a.duration)[0],S=mkSrc(fb,[an],MRB,.01),D0=an.duration,loco=/run|walk/.test(n),F=Math.round(D0*60),J=[];let mn=9;for(let i=0;i<=F;i++){const q=S('x',Math.min(D0-1e-3,i/60));delete q.N;J.push(q);mn=Math.min(mn,q.aL.y,q.aR.y)}
 const c0=J[0].hL.clone().add(J[0].hR).multiplyScalar(.5),c1=J[F].hL.clone().add(J[F].hR).multiplyScalar(.5),adv=loco?c1.z-c0.z:0;const A=[];J.forEach((q,i)=>{for(const k in q){q[k].x-=c0.x;q[k].z-=c0.z+adv*i/F}const P=retar(q,{a0:mn,wd:.02});P.hf=P.neck.clone().add(P.cz.clone().setY(P.cz.y*.35).normalize());P.hu=P.neck.clone().add(P.cy.clone().lerp(V(0,1,0),.5).normalize());P.so=P.wR.clone();P.sy=P.wR.clone().add(V(0,1,0));P.sx=P.wR.clone().add(V(1,0,0));A.push(P)});
 // gentle smoothing + seamless loop
 const a=new Float32Array((F+1)*NP*3);A.forEach((P,i)=>pack(P,a,i));let g=gauss(a,F+1,NP*3,1.5);if(!loco){const m=Math.min(30,F>>2);for(let i=0;i<m;i++){const w=sm(i/m),q=F-m+i;for(let c=0;c<NP*3;c++)g[q*NP*3+c]=mix(g[q*NP*3+c],g[i*NP*3+c],w)}}
 const off=loco?0:Math.min(30,F>>2);const kL=(D.th+D.sh)/(J[0].hL.distanceTo(J[0].kL)+J[0].kL.distanceTo(J[0].aL))*.985;CL[n]={a:g,F,L:F-off,adv:adv*kL,D:D0,o:off}};
const clip=(n,u)=>{const c=CL[n],f=((u*60%c.L)+c.L)%c.L+c.o,i=Math.min(c.F-1,Math.floor(f)),k=f-i,P={},q=i*NP*3,a=c.a;PT.forEach((m,j)=>{const b=q+j*3,e=b+NP*3;P[m]=V(a[b]*(1-k)+a[e]*k,a[b+1]*(1-k)+a[e+1]*k,a[b+2]*(1-k)+a[e+2]*k)});return P};
const run=(n,s)=>clip(n,s/CL[n].adv*CL[n].D); // phase from distance: the feet do not slip
const xf=(P,x,y,z,ry,k=1)=>{const c=Math.cos(ry),s_=Math.sin(ry);for(const n of PT){const v=P[n],X_=v.x*k,Z=v.z*k;v.set(x+X_*c+Z*s_,y+v.y*k,z-X_*s_+Z*c)}return P};
const fix=(P,k=1,f=V(0,0,.2))=>{for(const q of['L','R']){P['k'+q]=ik(P['h'+q],P['a'+q],D.th*k,D.sh*k,P['k'+q].clone().addScaledVector(f,k));P['e'+q]=ik(P['s'+q],P['w'+q],D.ua*k,D.fa*k,P['e'+q])}return P};
const lp=(A,B,w,k=1)=>{if(w<=0)return A;if(w>=1)return B;for(const n of PT)A[n].lerp(B[n],w);return fix(A,k)};
// posed body from a few handles (character space, full-size units)
const stand=(o={})=>{const P={},p=o.p||[0,.915,0],ln_=o.l||[0,0],tw=o.tw||0;P.pel=V(...p);const up=V(ln_[0],1,ln_[1]).normalize(),hx=V(Math.cos(o.hy||0),0,-Math.sin(o.hy||0)),up0=V(ln_[0]*.5,1,ln_[1]*.5).normalize();P.mid=P.pel.clone().addScaledVector(up0,D.m0);const[cx,cy,cz]=fr(V(Math.cos(tw),0,-Math.sin(tw)),up);P.neck=P.mid.clone().addScaledVector(cy,D.m1);
 for(const q of['L','R']){const s_=q=='L'?1:-1;P['h'+q]=P.pel.clone().addScaledVector(hx,s_*D.hw);P['a'+q]=V(...(o['a'+q]||[s_*.17,D.an,0]));P['k'+q]=ik(P['h'+q],P['a'+q],D.th,D.sh,o['k'+q]?V(...o['k'+q]):P['h'+q].clone().add(V(s_*.08,-.3,.6)));P['t'+q]=P['a'+q].clone().add(V(...(o['t'+q]||[s_*.03,-.02,.2])));P['s'+q]=P.mid.clone().addScaledVector(cx,s_*D.sw).addScaledVector(cy,D.sy+(o.sh||0));const w=o['w'+q]?V(...o['w'+q]):P['s'+q].clone().add(V(s_*.07,-.60,.06));P['e'+q]=ik(P['s'+q],w,D.ua,D.fa,o['e'+q]?V(...o['e'+q]):P['s'+q].clone().add(V(s_*.35,-.45,-.25)));P['w'+q]=w}
 const h=o.h||[0,0];P.hf=P.neck.clone().add(V(Math.sin(h[1])*Math.cos(h[0]),-Math.sin(h[0]),Math.cos(h[1])*Math.cos(h[0])));P.hu=P.neck.clone().add(cy.clone().lerp(V(0,1,0),.6)).add(V(h[2]||0,0,0));P.so=P.wR.clone();P.sy=P.so.clone().add(V(0,1,0));P.sx=P.so.clone().add(V(1,0,0));return P};
const look=(P,g,w=1,mx=1.15)=>{const f=V(...fr(P.sL.clone().sub(P.sR),P.neck.clone().sub(P.mid))[2].toArray()),d=g.clone().sub(P.neck).normalize(),c=P.hf.clone().sub(P.neck).normalize();d.copy(c.lerp(d,w)).normalize();const a=f.angleTo(d);if(a>mx)d.copy(f.lerp(d,mx/a)).normalize();P.hf=P.neck.clone().add(d);return P};
const basis=P=>fr(P.sL.clone().sub(P.sR),P.neck.clone().sub(P.mid));
const HK=.60;
// child on the shoulders / on the back of the carrier
const child=(pel,X_,Y,Z,o)=>{const k=HK,P={},at=(a)=>pel.clone().addScaledVector(X_,a[0]).addScaledVector(Y,a[1]).addScaledVector(Z,a[2]);P.pel=pel.clone();const up=Y.clone().multiplyScalar(1).addScaledVector(Z,o.ln||0).addScaledVector(X_,o.lx||0).normalize();P.mid=pel.clone().addScaledVector(up,D.m0*k);P.neck=P.mid.clone().addScaledVector(up,D.m1*k);const[cx,cy,cz]=fr(X_,up);
 for(const q of['L','R']){const s_=q=='L'?1:-1,m=a=>[a[0]*s_,a[1],a[2]];P['h'+q]=pel.clone().addScaledVector(X_,s_*D.hw*k);const a=at(m(o.an));P['k'+q]=ik(P['h'+q],a,D.th*k,D.sh*k,at(m(o.kn)));P['a'+q]=a;P['t'+q]=a.clone().addScaledVector(Z,.10).addScaledVector(Y,-.05);P['s'+q]=P.mid.clone().addScaledVector(cx,s_*D.sw*k).addScaledVector(cy,D.sy*k);const w=at(o['w'+q]);P['e'+q]=ik(P['s'+q],w,D.ua*k,D.fa*k,P['s'+q].clone().addScaledVector(cx,s_*.3).addScaledVector(cz,-.1).addScaledVector(Y,-.1));P['w'+q]=w}
 P.hf=P.neck.clone().add(cz);P.hu=P.neck.clone().add(up);P.so=P.wR.clone();P.sy=P.so.clone().add(Y);P.sx=P.so.clone().add(X_);return P};
// ---- where everybody is
const PZ=V(0,0,9),BX=.75,BZ=-13.1,HX=-.05,HZ=-14.0,WX=0,WZ_=WZ-.86,T_run=24.95,T_wall=32.75;
const spin=t=>PI+.34*Math.sin(t*1.05)+4*PI*(()=>{const u=cl((t-8.5)/4.3);return u<.5?2*u*u*(1.1-.2*u)*1:1-2*(1-u)*(1-u)*(1.1-.2*(1-u))})();
const sRun=t=>{const L=Math.hypot(WX-BX,WZ_-BZ),T0=T_run,T1=T_wall,a=.9,b=.8,v=L/(T1-T0-a/2-b/2),q=cl(t,T0,T1)-T0,TT_=T1-T0;let s;if(q<a)s=v*q*q/2/a;else if(q<TT_-b)s=v*(q-a/2);else{const r_=TT_-q;s=L-v*r_*r_/2/b}return s};
const runPos=s=>{const L=Math.hypot(WX-BX,WZ_-BZ),u=s/L;return V(mix(BX,WX,u),0,mix(BZ,WZ_,u))};
const flo=t=>t<34.8?-9:mix(.03,.30,io(t,35.5,41))+.50*io(t,41,46.5)+.25*io(t,46,48);
const dadP=t=>{let P;
 if(t<14.6){ // festival
  const calm=io(t,12.3,13.2);P=clip('m_dancing_neutral',1.0+t*1.0);P=lp(P,clip('m_dancing_silly',t*1.05),io(t,7.6,8.6)*.0);P=lp(P,stand({l:[.02*Math.sin(t*2),.0]}),calm);xf(P,PZ.x,0,PZ.z,spin(t));return P}
 if(t<T_run+.0){ // on the sea floor: hands on hips, then sees it
  const sc=io(t,20.1,21.0),tr=io(t,22.75,23.15),kn=pulse(t,23.95,24.35,24.65,25.1),br=.008*Math.sin(t*(2.2+2*sc));
  const ry=mix(PI+.25,0,tr),a=stand({p:[.02,.905+br-.30*kn,-.03-.05*kn],l:[0,.03+.06*sc*(1-tr)+.35*kn],wL:[mix(.40,.34,sc),mix(.98,.86,sc)-.1*kn,mix(.06,.16,sc)-.45*kn],wR:[mix(-.40,-.32,sc),mix(.98,.86,sc)-.1*kn,mix(.06,.16,sc)-.45*kn],aL:[.20,.105,mix(.02,.24*tr,tr)],aR:[-.20,.105,-.10*tr],h:[.30*(1-sc)-.06*sc,(-.45*(1-sc))*(1-tr)+.1*tr],tw:0});
  const sh=pulse(t,22.8,23.05,24.0,24.4);if(sh>0){const b=stand({p:[0,.88,0],l:[0,.16],wL:[.62,1.28+.05*Math.sin(t*14),.38],wR:[-.52,1.62+.06*Math.sin(t*13),.22],aL:[.20,.105,.24],aR:[-.20,.105,-.10],h:[-.05,0]});lp(a,b,sh)}
  P=xf(a,BX,hgJ(BX,BZ),BZ,ry);const u=io(t,24.6,T_run);return P}
 if(t<T_wall+.15){const s_=sRun(t),p=runPos(s_),w=io(t,T_run,T_run+.45)*(1-io(t,T_wall-.45,T_wall+.1));const R=run('m_run_neutral_01',s_+.2),st_=stand({p:[0,.89,-.02],l:[0,.14],aL:[.17,.105,.10],aR:[-.17,.105,-.10]});P=lp(st_,R,w);return xf(P,p.x,hgJ(p.x,p.z),p.z,Math.atan2(WX-BX,WZ_-BZ)*(1-io(t,31.5,32.7)))}
 // at the wall
 const up=io(t,33.5,34.25),pu=io(t,40.0,42.6),dn=io(t,44.35,45.6),hit=io(t,46.9,47.5),tr=.012*Math.sin(t*23)*pulse(t,34,35,42.5,43.5)+.01*Math.sin(t*2.4);
 const hy=mix(1.50,2.02,up)+.20*pu,bend=pulse(t,33.05,33.5,33.7,34.15);
 P=stand({p:[0,.905-.16*bend+.03*pu+tr*.5,-.02+.02*pu],l:[0,.05*up+.12*bend-.05*dn],aL:[.23,.105,.14],aR:[-.22,.105,-.16],sh:.06*up*(1-dn),
  wL:[mix(.20,.34,dn),mix(hy+tr,1.02,dn),mix(.34,.12,dn)],wR:[mix(-.20,-.34,dn),mix(hy+tr,.98,dn),mix(.34,.10,dn)],eL:[.75,1.55,.25],eR:[-.75,1.55,.25],h:[-.52*up-.10*pu-.14*dn*(1-hit*.3),0]});
 {const wb=pulse(t,39.9,40.5,42.9,43.35);if(wb>0){P.wL.lerp(V(.52,1.40,.60),wb);P.eL=ik(P.sL,P.wL,D.ua,D.fa,V(.85,1.05,.1))}const rch=pulse(t,43.1,43.7,44.3,44.9);if(rch>0){P.wL.lerp(V(.13,2.24+.10*rch,.30),rch);P.eL=ik(P.sL,P.wL,D.ua,D.fa,V(.8,1.7,.2));P.wR.lerp(V(-.34,1.25,.25),rch);P.eR=ik(P.sR,P.wR,D.ua,D.fa,V(-.8,1.2,-.1))}}
 return xf(P,WX,0,WZ_,0)};
const hanaP=(t,d0)=>{const d=d0||dadP(t);
 const ride=t_=>{const d1=d0&&t_==t?d:dadP(t_),[X_,Y,Z]=basis(d1),U=Y.clone().lerp(V(0,1,0),.55).normalize(),[x2,y2,z2]=fr(X_,U);const dl=dadP(Math.max(0,t_-.07)).mid.sub(d1.mid);const ex=io(t_,8.2,8.8)*(1-io(t_,12.2,12.8)),b=Math.sin(t_*9.2),r=pulse(t_,.2,.7,3.2,4);
  return child(d1.neck.clone().addScaledVector(y2,.155).addScaledVector(z2,-.19),x2,y2,z2,{ln:.10-.12*ex+dl.dot(z2)*2.2,lx:dl.dot(x2)*2.2+.04*Math.sin(t_*3.1),kn:[.27,-.05,.22],an:[.215,-.29,.27],wL:[mix(.20,.34+.05*b,Math.max(ex,r)),mix(.34,.80+.06*b,Math.max(ex,r)),mix(.20,.12,Math.max(ex,r))],wR:[mix(-.20,-.34+.05*b,Math.max(ex,r*.0)),mix(.34,.80-.06*b,Math.max(ex,r*0)),mix(.20,.12,ex)]})};
 const pig=t_=>{const d1=dadP(t_),[X_,Y,Z]=basis(d1),dl=dadP(t_-.05).mid.sub(d1.mid);return child(d1.mid.clone().addScaledVector(Y,-.03).addScaledVector(Z,-.325).addScaledVector(X_,.10).add(V(0,cl(dl.y*.8,-.05,.05),0)),X_,Y.clone().addScaledVector(Z,.0),Z,{ln:.10,lx:.36,kn:[.33,.02,.22],an:[.30,-.20,.30],wL:[.15,.34,.46],wR:[-.20,.36,.44]})};
 if(t<14.6)return ride(t);
 const g0=hgJ(HX,HZ);
 const floor=t_=>{const up=io(t_,18.1,18.75),sc=io(t_,22.5,23.0),dg=.03*Math.sin(t_*11)*(1-up);const q=stand({p:[0,mix(.40,.905,up),mix(-.10,0,up)],l:[0,mix(.62,.02,up)],aL:[.19,.105,mix(.06,.02,up)],aR:[-.19,.105,mix(-.02,-.02,up)],tL:[.06,mix(-.0,-.02,up),.2],tR:[-.06,-.02,.2],wR:[mix(-.10,-.52,up),mix(.13+dg,1.42+.03*Math.sin(t_*5),up)-.40*sc,mix(.48,.34,up)],wL:[mix(.24,.30,up),mix(.30,.80,up)+.02*Math.sin(t_*3),mix(.42,.16,up)],kL:[.42,.5,.8],kR:[-.42,.5,.8],h:[mix(.55,-.34,up)+.2*sc,mix(0,-.62,up*(1-sc))]});return xf(q,HX,g0,HZ,mix(PI,PI-2.2,sc*io(t_,22.9,23.3)),HK)};
 if(t<24.35)return floor(t);
 if(t<25.0){const w=io(t,24.35,24.95),P=lp(floor(24.35),pig(t),w,HK);const h=.16*Math.sin(PI*w),sd=V(-.10*Math.sin(PI*w),h,-.30*Math.sin(PI*w));for(const n of PT)P[n].add(sd);return P}
 if(t<33.1)return pig(t);
 const held=t_=>{const wb=io(t_,39.7,40.5);const d1=dadP(t_),pu=io(t_,40,42.6),m=V(WX,Math.min(d1.wR.y,9),WZ_);if(t_>43)m.y=dadP(43).wR.y;m.z=WZ_+.50+.02*pu;m.y-=.02;const sw=.05*Math.sin(t_*2.6);const P=child(m.clone().add(V(0,-.10,0)),V(-1,0,0),V(0,1,0),V(0,0,-1),{ln:.10,kn:[.14,-.25,.25],an:[.10+.03*sw,-.50,.02-sw*.6],wL:[.17,-.02+.05*wb,.26-.12*wb],wR:[-.17,-.02+.05*wb,.26-.12*wb]});return P};
 const gr=t_=>{const m=V(WX+.05,TH+.52,WZ+.30),b=Math.sin(t_*16)*.02;const o=io(t_,45.0,45.6),P=child(m,V(-1,0,0),V(0,1,0),V(0,0,-1),{ln:.34-.04*o+.05*b,kn:[.16,.02,.30],an:[.13,-.24,.22],wL:[mix(.16,.30,o),mix(.0,.06+b,o),mix(.34,.52,o)],wR:[mix(-.16,-.30,o),mix(.0,.02-b,o),mix(.34,.54,o)]});return P};
 if(t<34.3){ // he carries her round his left side; she turns to face him, as one rigid body
  const w=io(t,33.1,34.22),A=pig(Math.min(t,33.6)),B=held(t),c=d.mid,loc=(P,ry)=>{const o=P.pel.clone(),q={};for(const n of PT)q[n]=P[n].clone().sub(o).applyAxisAngle(V(0,1,0),-ry);return q},a=loc(A,0),b=loc(B,PI),ry=-PI*w;
  const ang=p=>Math.atan2(p.x-c.x,-(p.z-c.z)),rad=p=>Math.hypot(p.x-c.x,p.z-c.z),th=mix(ang(A.pel),PI,w),r=mix(rad(A.pel),rad(B.pel),w)+.46*Math.sin(PI*w)**.8,o=V(c.x+Math.sin(th)*r,mix(A.pel.y,B.pel.y,w*w)+.03*Math.sin(PI*w),c.z-Math.cos(th)*r),P={};
  for(const n of PT)P[n]=a[n].lerp(b[n],w).applyAxisAngle(V(0,1,0),ry).add(o);return fix(P,HK)}
 if(t<43.0)return held(t);
 const w=io(t,43.0,44.9),P=lp(held(t),gr(t),w,HK);const r=pulse(t,43.0,43.6,44.35,44.75);if(r>0){const h=d.wL.clone().add(V(.0,.10,.04));P.wR.lerp(h,r);P.eR=ik(P.sR,P.wR,D.ua*HK,D.fa*HK,P.eR)}return P};
// carrier's hands follow the child
const arms=(t,d,h)=>{const S=(q,g,w)=>{d['w'+q].lerp(g,w);d['e'+q]=ik(d['s'+q],d['w'+q],D.ua,D.fa,d['s'+q].clone().add(V(0,-.35,0)).addScaledVector(basis(d)[0],q=='L'?.55:-.55))};
 if(t<14.6){const b=basis(d);for(const q of['L','R'])S(q,h['a'+q].clone().addScaledVector(b[2],.06).add(V(0,.0,0)),1)}
 else if(t>24.5&&t<33.75){const w=io(t,24.55,24.95)*(1-io(t,33.15,33.7)),b=basis(d);for(const q of['L','R'])S(q,h['k'+q].clone().lerp(h['h'+q],.45).addScaledVector(b[1],-.085).addScaledVector(b[2],.02).addScaledVector(b[0],q=='L'?.02:-.02),w)}
 if(t>33.15&&t<34.3){const b=basis(h),R_=(D.ua+D.fa)*.97,go=(q,g,w)=>{if(w<=0)return;const v=g.sub(d['s'+q]);if(v.length()>R_)v.setLength(R_);S(q,v.add(d['s'+q]),w)};const e=1-io(t,34.0,34.28);go('L',h.mid.clone().addScaledVector(b[0],-.17).addScaledVector(b[1],-.02),io(t,33.2,33.5)*e);go('R',h.mid.clone().addScaledVector(b[0],.17).addScaledVector(b[2],.10),io(t,33.45,33.8)*e)}
 return d};
const heads=(t,d,h)=>{ // who looks at whom
 if(t<14.6){look(h,h.neck.clone().add(V(Math.sin(spin(t)),.0,Math.cos(spin(t)))),.6);const u=io(t,12.7,13.3);look(d,V(1.5,1,-10),u);look(h,V(1.5,1.2,-12),u)}
 else if(t>24.9&&t<33.3){const bk=pulse(t,26.7,27.1,29.5,29.9),tn=pulse(t,29.5,29.85,31.7,32.1);look(h,h.neck.clone().add(V(2.2,.10,-.35)),bk,1.7);look(h,d.neck.clone().add(V(0,.25,.45)),tn*.85,1.4);look(d,h.neck.clone().add(V(0,.10,.1)),tn*.55,.8)}
 else if(t>33.3&&t<T5){look(h,d.neck.clone().add(V(0,mix(.30,.62,pulse(t,36,37,39.4,40.2)),0)),io(t,33.8,34.4),1.3);look(h,V(WX+.55,TH+.95,WZ-2.6),io(t,44.6,45.2)*.85)}};
const solve=t=>{const d=dadP(t),h=hanaP(t,d);arms(t,d,h);heads(t,d,h);return[d,h]};
// ---- people of the island
const RN=[];const mkFolk=()=>{const R=(i,a)=>h3(i,a,7);for(let i=0;i<18;i++)RN.push({i,k:.92+.14*R(i,1),f:i%3==2});
 const ring=[[-2.6,7.0],[2.7,7.3],[-3.3,10.3],[3.2,10.6],[-5.3,15.0],[2.6,13.6],[-4.8,8.2],[4.9,9.4],[-5.2,12.6],[5.1,12.8],[-2.9,4.6],[3.4,4.3]];ring.forEach((p,i)=>{RN[i].h=p;RN[i].c=['m_dancing_silly','f_dancing_silly','m_claphands_01','f_dancing_neutral','m_cheer_01','f_cheer_02'][i%6];RN[i].o=R(i,3)*6});
 RN[12].h=[1.25,-1.5];RN[12].sp=1;RN[12].c='m_cheer_01';RN[12].o=1; // the one who points
 [[13,-.9,6.5,-3.6,-17.2],[14,2.4,5.8,3.6,-18.0],[15,-3.0,3.5,-5.0,-13.2],[16,3.9,2.8,5.3,-14.6],[17,.4,4.4,1.9,-22.5]].forEach(([i,a,b,c,d])=>{RN[i].a=[a,b];RN[i].g=[c,d];RN[i].t0=12.9+.25*R(i,4);RN[i].v=4.3+.7*R(i,5)})};
const LANE=[-2.9,3.2,-4.5,4.7,1.9,-1.9];
const folk=(f,t)=>{const i=f.i;
 if(f.sp&&t<15.9){const p=io(t,13.0,13.3),b=.03*Math.sin(t*9);const P=stand({p:[0,.90+b*.3,0],l:[.05,.02-.05*p],tw:.3*p,wL:[mix(.30,.95,p),mix(.9,1.52+b,p),mix(.1,-.22,p)],wR:[mix(-.30,-.34,p),mix(.9,1.75-b,p),mix(.1,.24,p)],eL:[.6,1.3,-.3],aL:[.2,.105,-.05],aR:[-.2,.105,.06],h:[-.05,0]});return xf(P,1.25,hgJ(0,-1.5),-1.5,mix(PI,-.15,io(t,12.6,13.1)),1)}
 if(f.g&&t>12.5&&t<33.5){ // run out to the sea floor, then run for their lives
  const d=Math.hypot(f.g[0]-f.a[0],f.g[1]-f.a[1]),q=Math.max(0,t-f.t0),s_=Math.min(d,f.v*Math.max(0,q-.25)),ry=Math.atan2(f.g[0]-f.a[0],f.g[1]-f.a[1]);const cp=f.f?'f_run_funny_01':'m_run_neutral_01',cr=f.f?'f_run_fast_01':'m_run_fast_01';
  const tb=23.25+.16*(i-13),L0=LANE[i-13];if(t<tb+.3){const e=io(t,f.t0+.25+d/f.v-.35,f.t0+.25+d/f.v+.15),p=[mix(f.a[0],f.g[0],s_/d),mix(f.a[1],f.g[1],s_/d)];let P=lp(stand({}),run(cp,s_+i*.3),io(t,f.t0,f.t0+.4)*(1-e));P=lp(P,clip(['m_cheer_01','f_cheer_02','m_idle_look_around_01'][i%3],t+i),e);return xf(P,p[0],hgJ(p[0],p[1]),p[1],ry+(t>tb?(PI-ry+0-PI+ (ry>0?0:0))*0:0)-sm((t-tb)/.3)*(ry>0?ry:ry),f.k)}
  const q2=t-tb-.3,v=[5.0,4.75,5.3,5.1,4.6][i-13],s2=v*Math.max(0,q2-.25*(1-Math.exp(-q2*4)));const z=f.g[1]+s2,x=mix(f.g[0],L0,sm(s2/14));return xf(lp(stand({}),run(cr,s2+i*.4),io(q2,0,.3)),x,hgJ(x,z),z,Math.atan2(L0-f.g[0],14)*(1-sm(s2/14)),f.k)}
 if(t>32.0){ // on the terrace
  const S={0:[-.42,.42,0],1:[-1.25,.62,1],2:[-1.5,.9,1],3:[-2.0,1.9,1],4:[-2.5,1.5,1],5:[3.6,2.6,1],6:[-.9,2.0,1],12:[-3.4,1.1,1]}[i];if(!S)return null;if(S[2]){const sh=.02*Math.sin(t*7+i);const P=lp(clip('m_idle_look_around_01',t*.8+i*2),stand({p:[0,.88,0],l:[0,-.06],wL:[.12,1.42+sh,.26],wR:[-.12,1.40-sh,.26],h:[.1,0]}),.9);return xf(P,S[0],TH,WZ+S[1],PI+(i%2?.2:-.2),f.k)}
  const q=i==0?1:-1,gb=io(t,34.0,35.9),pl=io(t,43.1,44.8),b=.03*Math.sin(t*6+i*2)*(1-gb*.7);const H=X.hP,z0=WZ+S[1];const lo=q2=>{const g=H['s'+q2].clone().add(V(0,-.03,.06));return g};
  const P=stand({p:[0,.47+.05*pl,-.05],l:[0,mix(1.15,.55,pl)],aL:[.17,.06,-.50],aR:[-.17,.06,-.50],tL:[0,-.03,-.2],tR:[0,-.03,-.2],kL:[.2,-.3,.3],kR:[-.2,-.3,.3],h:[mix(.5,.2,pl),0]});xf(P,S[0],TH,z0,PI,1);const s_=q>0?'L':'R';
  for(const a of['L','R']){const t2=P['s'+a].clone().add(V(0,-.45+b,-.34)),g=H?(q>0?H.sR:H.sL).clone().add(V((a=='L'?-1:1)*.055*1,(a=='L'?-.04:.04)-.02,.07)):t2;t2.lerp(g,gb);P['w'+a]=t2;P['e'+a]=ik(P['s'+a],t2,D.ua,D.fa,P['s'+a].clone().add(V(a=='L'?-.5:.5,-.1,.25)))}if(H)look(P,H.neck,1,1.3);return P}
 if(!f.h)return null;
 if(t>25.5)return null;
 const ry=Math.atan2(PZ.x-f.h[0],PZ.z-f.h[1]),lk=io(t,12.7+.1*(i%5),13.3+.1*(i%5)),P=lp(clip(f.c,t*1.05+f.o),clip('m_idle_look_around_01',t+f.o),lk);return xf(P,f.h[0],0,f.h[1],mix(ry,Math.abs(ry-PI)<Math.abs(ry+PI)?PI:-PI,lk*.9),f.k)};
// ================= bodies =================
const PBX=(w,h,d,R=.03)=>rb(w,h,d,Math.min(R,.03)),hm_=(p,c,o)=>hairDo(p,c,o);
const waveTex=(a,b)=>{const t=tex(card(256,256,g=>{g.fillStyle=a;g.fillRect(0,0,256,256);g.strokeStyle=b;g.lineWidth=5;for(let y=0;y<5;y++)for(let x=-1;x<5;x++)for(const R of[30,20,10]){g.beginPath();g.arc(x*64+(y%2?32:0),y*56+30,R,PI,0);g.stroke()}}));t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(1.5,1.5);return t};
const mkFolkBody=(sk_,o)=>{const P=mkP(S.kid(sk_),p=>o.hair(p));headOf(P,o.hs||.72);P.f=sk_;const c=cloth(o.c),B=body({cloth:c,sleeve:o.sl||c,pants:cloth(o.pc),k:o.k||1,nograb:1}),p=B.put,skn=std(sk_.skin,{roughness:.6}),co=std(o.co||'#efe6d6'),sa=std(o.sa||'#a8322c'),sh=std(o.sh||'#8a6a44');
 p('hip',PBX(.555,.13,.345),sa,0,.10,0);p('hip',PBX(.545,.20,.34),c,0,-.05,0);for(const d of[-1,1]){p('ch',PBX(.085,.46,.05,.02),co,d*.10,.13,.145,-.06,0,d*.30);p('ch',PBX(.10,.10,.30,.02),co,d*.10,.335,-.01)}p('ch',PBX(.16,.14,.05,.02),skn,0,.31,.128,-.1);p('hd',PBX(.17,.14,.17,.04),skn,0,-.02,0);
 for(const q of['L','R']){p('fa'+q,PBX(.188,.25,.198,.04),skn,0,-.205,0);p('ha'+q,PBX(.145,.16,.15,.045),skn,0,-.08,0);p('ua'+q,PBX(.245,.30,.26,.05),o.sl||c,(q=='L'?1:-1)*.01,-.13,0);p('ll'+q,PBX(.226,.17,.236,.04),skn,0,-.285,0);p('ft'+q,PBX(.19,.09,.32,.035),skn,0,-.035,.06);p('ft'+q,PBX(.21,.045,.37,.015),sh,0,-.085,.065);p('ft'+q,PBX(.20,.035,.05,.01),sa,0,.015,.10)}
 for(const q of['L','R'])for(const m of B.all)0;B.P=P;return B};
const headband=(p,c)=>{const m=std(c);p('head',rb(.735,.095,.735,.02),m,0,1.60,0);p('head',rb(.13,.12,.09,.03),m,0,1.60,-.385)};
const mkPeople=()=>{X.fo=[];const CO=[['#b23a30','#e8dcc8'],['#2f6a5a','#24382f'],['#c8862c','#3a3a44'],['#5a3f86','#3a3248'],['#2a5a90','#24344a'],['#a8406a','#4a3040'],['#3f7a3a','#2c3a28'],['#d8d0c0','#2a4a7a']],HR=['#1a1412','#15100e','#3a2216','#120e0c','#8a8884','#1e1614','#2a1a14','#3a2a1e'];
 X.dad=mkFolkBody(S.DAD,{c:'#ffffff',pc:'#2a3350',hs:.72,co:'#f4efe4',sa:'#f4efe4',sh:'#7a5a38',hair:p=>{hm_(p,'#16110f',{s:5,n:6});headband(p,'#f4efe6')}});{const t=waveTex('#1f3a74','#e8ecf4');for(const m of X.dad.all)if(m.material.color&&m.material.bumpMap&&m.material.color.getHexString()=='ffffff'){m.material.map=t;m.material.needsUpdate=true}}
 X.han=mkFolkBody(S.HANA,{k:HK,c:'#f2b632',pc:'#d8452c',hs:.86*1,co:'#fff6e6',sa:'#d8342c',sh:'#c8342c',hair:p=>{hm_(p,'#1a1312',{s:9,n:8});const h=std('#1a1312',{roughness:.5}),r_=std('#e0342c');for(const d of[-1,1]){p('head',rb(.25,.25,.25,.09),h,d*.27,1.93,-.06);p('head',rb(.28,.07,.28,.03),r_,d*.25,1.82,-.06)}const f=std('#ffe6ee');for(let i=0;i<5;i++)p('head',rb(.07,.07,.03,.015),f,.24+.055*Math.cos(i*1.257),1.70+.055*Math.sin(i*1.257),.325);p('head',rb(.045,.045,.045,.02),std('#ffc030'),.24,1.70,.34)}});
 for(let i=0;i<18;i++){const k=i%8,c=CO[(i*3+1)%8];X.fo.push(mkFolkBody(S.FOLK[k],{k:RN[i].k,c:c[0],pc:c[1],sa:CO[(i*5+2)%8][0],hs:.72,hair:p=>{hm_(p,HR[k],{s:i+2,n:5+i%4});if(i%3==0)headband(p,['#f4efe6','#c83a30','#3a5aa0'][i%4%3]);if(i%3==2){p('head',rb(.26,.24,.24,.09),std(HR[k]),0,1.95,-.14);p('head',rb(.20,.05,.05,.02),std('#e8b040'),.1,2.0,-.02)}}}))}
 X.gr=mkFolkBody(S.GRAN,{k:.94,c:'#5c4a78',pc:'#4a3c62',hs:.74,co:'#f0e8f0',sa:'#c8a8c0',sh:'#5a4a40',hair:p=>{hm_(p,'#dedad4',{s:3,n:6});p('head',rb(.30,.28,.28,.10),std('#dedad4'),0,1.93,-.18);const f=std('#ffe6ee');for(let i=0;i<5;i++)p('head',rb(.07,.07,.03,.015),f,.24+.055*Math.cos(i*1.257),1.70+.055*Math.sin(i*1.257),.335);p('head',rb(.045,.045,.045,.02),std('#ffc030'),.24,1.70,.35);p('head',rb(.26,.04,.04,.015),std('#c83a30'),.08,1.97,-.02)}});headband;
 // old lady's skirt for the kneel
 X.sk=new T.Mesh(rb(.60,.24,.72,.08),cloth('#5c4a78'));X.sk.castShadow=true;add(X.sk);
 X.shH=new T.Mesh(X.shG,X.shM.clone());X.shH.castShadow=true;add(X.shH);
 // ribbons: headband of the father, sash of the girl
 const mk=(n,w,c)=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*6),3));const I=[];for(let i=0;i<n-1;i++)I.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2);g.setIndex(I);const m=new T.Mesh(g,std(c,{side:2}));m.castShadow=true;m.frustumCulled=false;m.w=w;m.n=n;return add(m)};X.rb=[mk(7,.05,'#f4efe6'),mk(7,.05,'#ece6da'),mk(7,.055,'#d8342c'),mk(7,.055,'#c82c26')]};
// ribbons as real cloth strips
const RBH=120,RBN=Math.ceil(T5*RBH)+2;const bakeRb=()=>{const L=[.062,.066,.050,.050],st=4*7*3,o=new Float32Array(RBN*st),x=[],pv=[];for(let n=-60;n<RBN;n++){const t=Math.max(0,n/RBH),[d,h]=solve(t),hb=P=>{const Z=P.hf.clone().sub(P.neck).normalize(),Y=P.hu.clone().sub(P.neck),X_=Y.clone().cross(Z).normalize();return[X_,Z.clone().cross(X_),Z]};const[a,b,c]=hb(d),[e,f,g]=basis(h);const k0=.72,pin=[-1,1].map(s_=>d.neck.clone().addScaledVector(b,(1.585-1.165)*k0).addScaledVector(c,-.39*k0).addScaledVector(a,s_*.02)),p2=[-1,1].map(s_=>h.pel.clone().addScaledVector(f,.10*HK).addScaledVector(g,-.19*HK-.03).addScaledVector(e,s_*.05)),A=[...pin,...p2],out=[c,c,g,g];
  const jump=n>-60&&Math.abs(n/RBH-14.6)<.5/RBH;for(let r_=0;r_<4;r_++)for(let i=0;i<7;i++){const j=r_*7+i;if(n==-60||jump){x[j]=A[r_].clone().addScaledVector(out[r_],-.02*i).add(V((r_%2?.02:-.02)*i,-L[r_]*i*.9,0));pv[j]=x[j].clone()}else if(!i){x[j].copy(A[r_]);pv[j].copy(x[j])}else{const v=x[j].clone().sub(pv[j]).multiplyScalar(.965);pv[j].copy(x[j]);const wd=V(.8*nz(t+i*.1+r_,1,1.7),.5*nz(t+r_,2,2.3),1.4+1.2*nz(t+r_*.4,3,1.9)).multiplyScalar(1+1.6*io(t,30,40));x[j].add(v).addScaledVector(V(0,-7.5,0).add(wd),1/RBH/RBH)}}
  for(let it=0;it<8;it++)for(let r_=0;r_<4;r_++){for(let i=1;i<7;i++){const p=x[r_*7+i-1],q=x[r_*7+i],e_=q.clone().sub(p),l=e_.length()||1e-5;e_.multiplyScalar((l-L[r_])/l);if(i==1)q.sub(e_);else{p.addScaledVector(e_,.5);q.addScaledVector(e_,-.5)}}for(let i=1;i<7;i++){const q=x[r_*7+i];if(r_<2){const hc=d.neck.clone().addScaledVector(b,.25),w=q.clone().sub(hc),z=w.dot(c);if(z>-.285&&Math.abs(w.dot(b))<.24&&Math.abs(w.dot(a))<.25)q.addScaledVector(c,-.285-z);const bk=q.clone().sub(d.mid),z2=bk.dot(basis(d)[2]);if(w.dot(b)<-.24&&z2>-.19)q.addScaledVector(basis(d)[2],(-.19-z2)*.8)}else{const w=q.clone().sub(h.pel),z=w.dot(g);if(z>-.15&&z<.1)q.addScaledVector(g,(-.15-z)*.9)}}}
  if(n>=0)for(let j=0;j<28;j++)o.set([x[j].x,x[j].y,x[j].z],n*st+j*3)}X.rbd=o};
const ribbons=(t,d,h)=>{const st=84,q=cl(t*RBH,0,RBN-1.001),i=Math.floor(q),k=q-i;X.rb.forEach((m,r_)=>{m.visible=t<T5;const p=m.geometry.attributes.position,e=r_<2?fr(d.hu.clone().sub(d.neck).cross(d.hf.clone().sub(d.neck)),V(0,1,0))[0]:basis(h)[0];for(let j=0;j<7;j++){const b=i*st+r_*21+j*3,g=c=>X.rbd[b+c]*(1-k)+X.rbd[b+st+c]*k,w=m.w*(j==6?.55:1)/2;p.setXYZ(j*2,g(0)+e.x*w,g(1)+e.y*w,g(2)+e.z*w);p.setXYZ(j*2+1,g(0)-e.x*w,g(1)-e.y*w,g(2)-e.z*w)}p.needsUpdate=true;m.geometry.computeVertexNormals()})};
