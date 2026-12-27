// ---------- acting
const hide=P=>{P.g.visible=false};
const BL=(t,o)=>((t+o)%2.9)<.12;
const actors=(t,E,B)=>{
 for(const P of[sam,big,mom,old,...pax,...peds])hide(P);for(const D of[dog,wd,pup])D.g.visible=false;SC.visible=JK.visible=bagM.visible=hat.visible=false;dog.jac.visible=false;dog.sc.visible=true;
 // pedestrians on the far pavement
 if(t<57||t>73)peds.forEach((p,i)=>{const d=i%2?-1:1,L=44,x=(((i*15+t*1.25*d)%L)+L)%L-L/2;poseM(p,t,{x,z:9.6+.5*i,ry:d*PI/2,s:.98,clip:'walk',ct:t+i})});
 // ===== 1. goodbye
 if(t<13.9){
  const up=io(t,5.0,5.6),wk=walk(sam,t,[[5.9,.56,1.85],[8.3,3.9,3.0],[8.9,3.9,4.6]]),go=t>5.9;
  const kn=1-up;const hug=1-io(t,3.3,3.7),sg=pulse(t,3.6,4.0,4.75,5.0);
  if(t<8.75){const cry=t<9?'SAMT':'SAM';const lookb=go?pulse(t,6.2,6.5,7.9,8.2):0;
   let a=[.10,.80,.50],b=[-.10,.70,.50];a=mv(a,[.12,1.02,.52],sg);b=mv(b,[-.12,1.02,.52],sg);if(up>0){a=mv(a,[.40,.55,.1],up);b=mv(b,[-.40,.55,.1],up)}if(go){a=mv([.40,.55,.1],[.55,1.5,.05+.25*Math.sin(t*9)],lookb);b=[-.40,.8,.3]}
   const sway=Math.sin(t*40)*.004*hug;poseM(sam,t,{x:(go?wk.x:.56)+sway,z:go?wk.z:1.85,ry:go?angm(-1.2,wk.ry,io(t,5.9,6.2)):-1.05,s:.70,hs:1.12,kn,clip:go&&wk.mo?'walk':'idle',ct:t*1.25,h:[.20*kn-.05*up,.10*Math.sin(t*1.6)*kn,lookb*-1.5+(t<5?.12:0)],a:go&&!lookb?null:a,b:go?null:b,ln:.05*kn});
   const m=LV(t);setF(sam,cry,BL(t,.3)&&!m?'blink':'sad',m,t<5?-.4:-1,t<5?.6:0,.6)}
  // mom at the bus
  if(t<9){const q=walk(mom,t,[[7.4,2.0,2.5],[8.2,3.8,3.2],[8.7,3.8,4.6]]),g=t>7.4;const rc=pulse(t,.1,.4,4.6,5.2)+pulse(t,5.6,5.9,7.2,7.5);if(t<8.6)poseM(mom,t,{x:g?q.x:2.0,z:g?q.z:2.5,ry:g?q.ry:-1.75,s:.98,clip:g?'walk':'idle',ct:t,h:[.18,0,0],a:g?null:mv([.40,.6,.1],[.25,1.0,.62],rc),b:g?null:[-.40,.6,.1]});setF(mom,'MOM',BL(t,1)?'blink':'sad',t>5.6&&t<6.6?1+(Math.sin(t*16)>0):0,-.4,.6,0)}
  // scarf hand-over
  const gv=io(t,4.0,4.55);sam.sc.visible=sam.sc2.visible=t<3.75;dog.sc.visible=t>4.5;if(t>=3.75&&t<=4.5){SC.visible=true;const p0=sam.g.localToWorld(V(0,1.08,.45)),p1=V(.02,.50,1.93);SC.position.copy(p0).lerp(p1,gv);SC.position.y+=.14*Math.sin(gv*PI);SC.rotation.set(0,.4,0);SC.scale.setScalar(.85)}
  // puppy
  let d;const s0=.50;if(t<8.9){const j=t<3.3?0:0;d={x:-.16*(1-io(t,8.0,8.9))-.02,z:1.96,ry:mix(.95,.95,0),sit:1-0*up,hp:.22*hug+.12+.05*Math.sin(t*3),hy:mix(.0,.25,up)+.18*Math.sin(t*1.1)*(t<5?0:1),hr:.22*pulse(t,1.8,2.1,3.0,3.4)+.18*pulse(t,6.2,6.5,7.4,7.7),wag:.7*(1-io(t,6.6,7.4)),wf:17,ear:mix(.05,.7,io(t,6.6,7.6)),y:.10*Math.max(0,Math.sin((t-4.5)*PI/.35))*(t>4.5&&t<4.85?1:0)}}
  else if(t<10.75){const u=(t-8.9),x=-.02-1.62*Math.pow(cl(u/1.85),1.25)*1.0,fall=io(t,10.45,10.75);d={x,z:mix(1.93,2.35,io(t,8.9,9.6)),ry:angm(.95,-PI/2,io(t,8.9,9.15)),ph:t*21,amp:1-fall,hp:.25-.5*fall,ear:.3,lie:fall,roll:.5*fall}}
  else{const g=io(t,11.3,11.7),bk=io(t,12.3,13.7);d={x:mix(-1.64-.12*io(t,10.7,10.95),0,bk),z:mix(2.35,1.93,bk),ry:angm(-PI/2,angm(.9,.5,io(t,13.3,13.8)),io(t,12.1,12.5)),lie:1-g,roll:.5*(1-io(t,10.9,11.3)),sit:pulse(t,11.5,11.9,12.1,12.4),ph:t*9,amp:.6*pulse(t,12.2,12.4,13.4,13.7),hp:t<12?.22:-.30,hr:.15*pulse(t,11.5,11.8,12,12.3),ear:.9}}
  poseDog(dog,t,{s:s0,hs:1.20,...d,sk:1.08});
 }
 // ===== 2. autumn
 else if(t<25.3){const h=io(t,16.9,17.2),sd=io(t,22.2,23.0),st=pulse(t,17.0,17.3,22.6,23.2),jp=t>17.1&&t<19.4?Math.abs(Math.sin((t-17.1)*7))*.10*(1-io(t,18.8,19.4)):0;
  const lk=t<19.4?.75:t<22.4?.65+.35*Math.sin((t-19.4)*2.2):mix(.9,-.1,io(t,22.4,23.4));
  poseDog(dog,t,{s:.80,hs:1.08,x:0,z:1.93,ry:.42+.25*st,sit:1-st,y:jp,hy:lk*h,hp:.12*h+.10*pulse(t,19.4,19.8,22,22.5)-.42*sd,wag:h*(1-sd)*mix(1,.35,io(t,20.8,22.2)),wf:18,ear:mix(.35,0,h)+.95*sd,hr:.22*pulse(t,20.2,20.5,21.2,21.5)});
  [[19.3,[[19.3,3.9,4.6],[20.0,3.4,2.3],[22.6,-1.9,.55],[24.4,-5.5,.4]]],[20.1,[[20.1,4.1,4.6],[20.8,4.2,2.4],[24.6,9.5,2.0]]],[20.9,[[20.9,2.9,4.6],[21.6,2.6,2.5],[22.3,1.6,.9],[26,-5,-1.9]]]].forEach(([a,p],i)=>{const e=p[p.length-1][0];if(t<a+.12||t>e||i==2)return;const q=walk(pax[i],t,p);poseM(pax[i],t,{...q,s:.98,ct:t*1.15,h:[i==0?.25*pulse(t,20.3,20.6,21.2,21.6):0,0,0]});setF(pax[i],pax[i].k,BL(t,i)?'blink':'calm',0,i==0&&t<21.4?.8:0,i==0&&t<21.4?.8:0,0)})}
 // ===== 3. winter
 else if(t<36.4){dog.snow.value=.9*(1-io(t,32.6,33.2));const on=t>33.1;dog.jac.visible=on;dog.jac.scale.setScalar(1);const lu=pulse(t,29.6,30.1,34.6,35.2),no=pulse(t,31.0,31.2,31.9,32.1);
  poseDog(dog,t,{s:.95,x:0,z:1.93,ry:.45,sit:1,hy:mix(.25*Math.sin(t*.8),.80,lu)+no*Math.sin(t*11)*.32,hp:mix(-.22,.20,lu),ear:mix(.85,.45,lu)-.25*io(t,33.2,33.8),wag:.28*io(t,33.4,33.9),wf:9,eye:.22*(1-lu)});
  const p=walk(old,t,[[27.2,5.8,.9],[29.7,1.05,2.05],[29.8,1.05,2.05]]),mv1=t<29.7;const bek=pulse(t,30.0,30.3,31.9,32.1),off=io(t,32.0,32.45),pt=io(t,32.55,33.1),pat=io(t,33.4,33.7);
  let a=[.40,.55,.12],b=[-.40,.55,.12];a=mv(a,[.62,1.15,.25+.18*Math.sin(t*9)],bek);a=mv(a,[.18,1.0,.55],off);b=mv(b,[-.18,1.0,.55],off);a=mv(a,[.12,.55,.62],pt);b=mv(b,[-.12,.55,.62],pt);a=mv(a,[.12,.62+.05*Math.sin(t*8),.62],pat);b=mv(b,[-.36,.5,.2],pat);
  poseM(old,t,{x:p.x,z:p.z,ry:mv1?p.ry:angm(p.ry,-1.55,io(t,29.7,30.0)),s:.98,clip:mv1?'walk':'idle',ct:t*.95,ln:.24*pt,h:[.22+.1*pt,.06*Math.sin(t*1.7),0],a:mv1?null:a,b:mv1?null:b});
  old.jk.forEach(q=>q.visible=t<32.35);setF(old,'OLD',BL(t,.7)?'blink':t<33.5?'sad':'smile',t>30.2&&t<31.6?1+(Math.sin(t*15)>.1?1:0):0,-.3,.8,.5);
  if(t>=32.35&&t<33.1){JK.visible=true;const h=old.g.localToWorld(V(0,mix(1.0,.62,pt),.60)),e=dog.g.position.clone().add(V(-.0,.42,-.05));JK.position.copy(h).lerp(e,sm(pt*1.05));JK.rotation.set(0,mix(-1.55,.45,pt),0);JK.scale.setScalar(.95)}}
 // ===== 4. spring
 else if(t<46.0){dog.snow.value=0;if(t<37.3){dog.jac.visible=true;dog.jac.scale.setScalar(1-io(t,36.5,37.3)*.98)}if(t<38.1){poseM(old,t,{...walk(old,t,[[36.4,1.05,2.05],[38.8,6.2,1.5]]),s:.98,ct:t*.95});old.jk.forEach(q=>q.visible=false)}const ws=[[38.2,5.2,2.5],[41.0,.96,2.02],[41.1,.96,2.02]],q=walk(wd,t,ws),ar=io(t,40.9,41.3),nose=pulse(t,41.0,41.4,42.0,42.4),hd=pulse(t,42.3,42.7,43.4,44.0),bs=t>42.3?mix(.85,-.85,io(t,42.9,44.0))*(1-io(t,44.4,45.0)):0;
  poseDog(dog,t,{s:.95,x:0,z:1.93,ry:.45,sit:1-pulse(t,38.8,39.1,41.6,42.0)*.0,hy:t<42.3?mix(.1,.95,io(t,38.8,39.3)):bs,hp:.05-.10*nose+.10*hd,hr:.25*pulse(t,39.4,39.7,40.6,40.9),ear:mix(.6,0,io(t,38.7,39.1)),wag:.75*pulse(t,40.2,40.6,45,46),wf:13,grey:.05});
  if(t>38.2)poseDog(wd,t,{s:.88,x:q.x,z:q.z,ry:angm(q.ry,.10,ar),ph:t*13,amp:q.mo?.8:0,sit:ar,hy:t<42.3?-1.0*io(t,40.6,41.0):bs*.8,hp:.05-.08*nose,hr:-.2*pulse(t,41.0,41.3,42,42.3),wag:.7*pulse(t,40.4,40.8,45,46),wf:14,ear:0})}
 // ===== 5. years fly
 else if(t<58.6){const g=io(t,46.5,57.5),li=io(t,51.4,53.0),bz=B?mix(.9,-.9,cl((30-B.x)/60)):.2;dog.snow.value=wd.snow.value=.7*E.snow;
  poseDog(dog,t,{s:.95,x:0,z:1.93,ry:mix(.42,-.32,li),sit:1-li,lie:li,hy:B?bz*.9:.15*(1-io(t,57,58.6)),hp:mix(.02,.05,li)-.18*g*(1-(B?1:0)),ear:mix(.1,.75,g)-(B?.3:0),wag:B?mix(.8,.35,g):0,wf:mix(14,8,g),grey:g,eye:.28*g});
  poseDog(wd,t,{s:.88,x:.96,z:2.02,ry:.10,sit:1-io(t,54,55.2),lie:io(t,54,55.2),hy:B?bz*.7:-.35,hp:0,ear:.35*g,wag:B?.4:.0,wf:11})}
 // ===== 6. the last night
 else if(t<69.0){dog.wet.value=.35*io(t,58.6,59.6);const hr=io(t,61.7,62.6),dn=io(t,65.6,66.7),up=hr*(1-dn),cls=io(t,66.5,67.0);const lk=mix(0,mix(.75,-.35,io(t,63.9,65.6)),up);
  poseDog(dog,t,{s:.95,x:0,z:1.93,ry:-.32,lie:1,hy:lk,hp:mix(-.24,.24,up),ear:mix(.95,.25,up),wag:.55*pulse(t,62.7,63.1,65.0,65.8),wf:7,grey:1,sk:1.22,eye:cls>.5?1:mix(.42,.12,up),br:mix(.8,.45,dn)});
  wd.wet.value=0;poseDog(wd,t,{s:.88,x:.96,z:2.02,ry:.10,lie:1,hy:0,hp:-.05+.1*up,ear:.5,eye:.3})}
 // ===== 7. home
 else{dog.g.visible=false;dog.wet.value=0;
  const BX=.0,BY=.62,BZ=-1.77;const S1=[[73.1,3.95,4.6],[74.0,3.5,2.8],[75.0,1.6,2.35],[75.1,1.6,2.35]],S2=[[77.2,.32,1.9],[78.7,.10,-.72],[78.75,.10,-.72]];
  // old man
  const hf=io(t,76.5,77.2);poseM(old,t,{x:2.02,z:.50,ry:-.25-.45*io(t,75.8,76.4),s:.95,h:[.12+.30*hf,0,0],a:[.40,.55,.12],b:mv(mv([-.40,.55,.12],[-.25,1.75,.25],io(t,76.1,76.5)),[-.10,.90,.52],hf),ln:.04});old.jk.forEach(q=>q.visible=true);old.top.visible=true;setF(old,'OLD',BL(t,.7)?'blink':t>84.5?'smile':'sad',0,-.5,.7,.4);
  // big Sam
  if(t>73.2){const w=t<75.1?walk(big,t,S1):t<77.2?walk(big,t,[[75.1,1.6,2.35],[76.0,.32,1.9],[76.1,.32,1.9]]):walk(big,t,S2);const run=t>75.1&&t<76.0;const tk=pulse(t,78.7,79.0,79.2,79.5),tn=io(t,79.5,80.1),kn=io(t,80.1,80.7),fc=io(t,81.6,82.0)*(1-io(t,83.3,83.8)),hg=io(t,85.0,85.7);
   const x=mix(w.x,.0,tn),z=mix(w.z,1.02,tn);let ry=w.mo?w.ry:t<75.1?-2.0:t<77.5?angm(-1.0,-2.95,io(t,76.95,77.3)):PI;ry=angm(ry,-.28,tn);const look=pulse(t,76.0,76.2,76.8,77.0);
   let a=null,b=null;const rest=[.40,.55,.12],r2=[-.40,.55,.12];if(t>78.6){a=mv(rest,[.14,.62,.62],pulse(t,78.6,78.95,79.0,79.4));b=mv(r2,[-.14,.62,.62],pulse(t,78.6,78.95,79.0,79.4));const hd=io(t,79.0,79.4);a=mv(a,[.13,.98,.50],hd);b=mv(b,[-.13,.98,.50],hd);a=mv(a,[.12,1.17,.40],fc);b=mv(b,[-.12,1.17,.40],fc);a=mv(a,[.10,.86,.52],hg);b=mv(b,[-.14,.80,.52],hg)}
   const sob=fc*Math.sin(t*13)*.012;poseM(big,t,{x,y:sob,z,ry,s:.97,hs:1.03,kn,clip:w.mo?(run?'run':'walk'):'idle',ct:t*(run?1.0:1.1),a,b,ln:.26*pulse(t,78.6,78.95,79.05,79.4)+.10*fc+.03*hg,h:[.42*fc+.12*kn*(1-fc)+.10*hg,.16*hg,look*.6*Math.sin((t-76)*7)+.42*pulse(t,83.5,83.8,84.9,85.3)]});
   const m=LV(t),te=t>79.5;let mo=t<76?'calm':'sad',lx=0,ly=0;if(t>73&&t<75.4)mo='smile';if(fc>.5)mo='blink';if(t>83.6&&t<84.5){mo='wide';lx=.6;ly=.9}if(t>=84.5&&t<85.5){mo='smile';lx=.4;ly=.9}if(t>=85.5)mo='joy';setF(big,te?'BIGT':'BIG',BL(t,.2)&&!m&&mo!='joy'?'blink':mo,m||(mo=='smile'&&t>84.6?1:mo=='joy'?1:0),lx,ly,.35);
   // scarf
   SC.visible=true;const got=t>78.95;if(!got){SC.position.set(BX,BY,BZ);SC.rotation.set(0,.15,0);SC.scale.setScalar(1);SCt.rotation.set(0,0,.05)}else{const h=big.HL.getWorldPosition(V()).add(big.HR.getWorldPosition(V())).multiplyScalar(.5);const f=big.g.getWorldDirection(V());SC.position.copy(h).addScaledVector(f,.05);SC.rotation.set(0,big.g.rotation.y,0);const tug=pulse(t,82.6,82.9,84.6,85.0);SCt.rotation.set(.15*Math.sin(t*2)-.25*tug+Math.sin(t*24)*.06*tug,0,.55*tug+.05);SCt.scale.y=1+.55*tug;if(hg>0){SC.position.y-=.10*hg}}}
  else{SC.visible=true;SC.position.set(BX,BY,BZ);SC.rotation.set(0,.15,0);SC.scale.setScalar(1);SCt.rotation.set(0,0,.05);SCt.scale.y=1}
  // puppy tugs the scarf, white dog behind
  if(t>81.4){const p=walk(pup,t,[[81.4,1.9,-.2],[82.5,.50,1.42],[82.6,.50,1.42]]),hg=io(t,85.0,85.7),tg=pulse(t,82.6,82.8,84.4,84.8);const h=V(.0,.40,1.42);const x=mix(p.x+.05*tg*Math.sin(t*24)*.3+.05*tg,h.x,hg),z=mix(p.z,h.z,hg);poseDog(pup,t,{s:.50,hs:1.24,x,z,y:.30*hg+.05*Math.abs(Math.sin(t*9))*pulse(t,84.5,84.7,85,85.2),ry:angm(p.mo?p.ry:-1.35,.15,hg),ph:t*22,amp:p.mo?.9:0,sit:.75*io(t,82.5,82.8)*(1-hg)+.6*hg,hp:.28*tg+.15*hg,hy:.25*hg*Math.sin(t*1.7),hr:.1*Math.sin(t*20)*tg+.15*hg,wag:1,wf:21,ear:0})}
  if(t>70)poseDog(wd,t,{s:.88,x:-.86,z:.55,ry:.35,sit:io(t,75.4,76.2),lie:1-io(t,75.4,76.2),hy:t<76?.5:.35,hp:.05,ear:.25,wag:.5*pulse(t,84.4,84.8,90,91),wf:9,eye:.15});
 }
 // hat follows the old man's head or hand
 if(old.g.visible){hat.visible=true;const on=t<76.5;if(on){hat.position.copy(old.HD.getWorldPosition(V()));old.HD.getWorldQuaternion(hat.quaternion);hat.scale.setScalar(old.g.scale.x)}else{hat.position.copy(old.HR.getWorldPosition(V())).addScaledVector(old.g.getWorldDirection(V()),.08);hat.quaternion.copy(old.g.quaternion);hat.scale.setScalar(old.g.scale.x)}}
 // exhaust and dust
 for(let i=0;i<60;i++){let k=1e-5,p=V(0,-5,0);if(B&&!B.p&&t>B.c&&t<B.c+3){const u=((t-B.c)*1.2+i/60*1)%1;k=.10+.35*u;p=V(B.x+bus[B.k].len/2+.3+u*1.5,.15+u*.6+.2*hsh(i,2),Z_B+.7*(hsh(i,3)-.5));k*=(1-u)}O3.position.copy(p);O3.rotation.set(i,t+i,0);O3.scale.setScalar(k);O3.updateMatrix();puffs.setMatrixAt(i,O3.matrix)}puffs.instanceMatrix.needsUpdate=true};
