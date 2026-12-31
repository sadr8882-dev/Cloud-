const E=window.EP;const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>{x=cl(x);return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k,mv=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k)),io=(t,a,b)=>sm((t-a)/(b-a)),back=x=>{x=cl(x);return 1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2)};
const V3=T.Vector3,SETS={},cap=(n,f)=>{const a=new Set(s.children);const q=f();SETS[n]=s.children.filter(o=>!a.has(o));return q};const show=(n,v)=>SETS[n].forEach(o=>o.visible=v);
let N,P,TB,MUG,CAR={},RD,LEFT,SG,MOON,SUN,HL,UG,LPS=[],SMK=[],FLM=[],FLR=[],SNOW,q9=[],CLK,CURT=[],IN1,K1,K2,CAP=[],BLOW=[],WIN,PER=26;const fcs={};
const setFace=(m,mo,lx)=>{const k=m+mo+lx;return fcs[k]||(fcs[k]=tex(S.face(S.nora,m,mo,lx)))};
const mesh=(g,m,x,y,z)=>{const q=new T.Mesh(g,m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;return q};
const soft=()=>tex(card(128,128,g=>{const q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,128,128)}));
const spr=(m,c,add2,op=1)=>new T.Sprite(new T.SpriteMaterial({map:m,color:c,transparent:true,opacity:op,depthWrite:false,blending:add2?T.AdditiveBlending:T.NormalBlending,fog:false}));
window.prep=async()=>{await Promise.all(['b1','gh4','ct2','bear','lantern','h_cup2','h_pl1','bucket','n_gold10','c1','g1','h1','h2','l1','pines','k1'].map(load));const sf=soft();
 cap('room',()=>{room();const ct=prop('ct2',2.9,0,0,.05,0,{by:'x'});ct.scale.y*=.78;TB=new T.Box3().setFromObject(ct,true).max.y;MUG=prop('h_cup2',.23,-.98,TB,.24,0);prop('lantern',.42,.55,TB,.05);K1=spot('#ffe4c4',27,-.9,3.5,2.2,-.1,.7,-.4,.75);K2=spot('#b4c6ff',26,2.7,3,3.4,.5,.9,.4,.8);pl('#ff5a40',1.6,2.4,.1,2.7,-.7);pl('#ffc27a',4,5,-1.2,2.5,-1.1);pl('#ffcf90',3,6,.4,3.0,2.8)});
 N=Nora();{const m=new T.Mesh(new T.PlaneGeometry(.5,.5),std('#dcdcdc',{roughness:.8}));m.position.set(0,1.44,.2525);m.receiveShadow=true;N.g.add(m);m.updateMatrixWorld(true);N.B.head.attach(m);N.F=m;
  for(const[w,h,d,x,y,z]of[[.50,.09,.46,0,1.84,-.02],[.34,.07,.32,.03,1.90,-.03]]){const q=mesh(rb(w,h,d,.04),std('#f4f8ff'),x,y,z);N.g.add(q);q.updateMatrixWorld(true);N.B.head.attach(q);CAP.push(q)}for(const d of[-1,1]){const q=mesh(rb(.20,.07,.24,.03),std('#f4f8ff'),d*.36,1.13,0);N.g.add(q);q.updateMatrixWorld(true);N.B.torso.attach(q);CAP.push(q)}}
 P=Pip(0,0,0,.34);P.S=P.g.scale.x;
 SG=prop('g1',.30,0,0,0,0,{by:'x',mid:1,flat:'#14121c'});SG.traverse(q=>{if(q.isMesh){q.material.roughness=.15;q.material.side=T.DoubleSide}});
 cap('street',()=>{add(new T.HemisphereLight('#7f97e0','#4a5480',1.5));SUN=new T.DirectionalLight('#b9caff',1.5);SUN.position.set(5,10,6);SUN.castShadow=true;SUN.shadow.mapSize.set(2048,2048);Object.assign(SUN.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:1,far:30});SUN.shadow.bias=-.0006;SUN.shadow.normalBias=.05;add(SUN);add(SUN.target);
  RD=new T.Group();LEFT=new T.Group();RD.add(LEFT);const keep=(o,l)=>{(l?LEFT:RD).add(o);return o};
  const road=std('#fff',{roughness:.75,map:(()=>{const t=tex(card(512,1024,(g,w,h)=>{g.fillStyle='#39405a';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){g.fillStyle=i%2?'rgba(255,255,255,.05)':'rgba(0,0,0,.08)';g.fillRect(rnd(i)*w,rnd(i+7)*h,3+rnd(i*3)*5,3)}for(const x of[150,205,310,365]){g.fillStyle='rgba(20,24,40,.35)';g.fillRect(x-14,0,28,h)}g.fillStyle='#ffd65a';for(let i=0;i<4;i++)g.fillRect(249,i*256+40,14,130);for(let i=0;i<40;i++){const l=i%2,x=l?w:0;g.fillStyle='#dfe8ff';g.beginPath();g.ellipse(x,i*h/40,18+rnd(i)*30,26,0,0,7);g.fill()}}));t.wrapT=T.RepeatWrapping;t.repeat.set(1,12);return t})()});
  const rm=mesh(new T.PlaneGeometry(8.4,156),road,0,0,0);rm.rotation.x=-1.5708;keep(rm);
  const sn=std('#dfe8ff'),sw=std('#b9c4e4');for(const d of[-1,1]){keep(mesh(new T.BoxGeometry(2.2,.16,156),sw,d*5.3,.06,0),d<0);keep(mesh(new T.BoxGeometry(.22,.24,156),std('#8d99bd'),d*4.2,.06,0),d<0);keep(mesh(new T.BoxGeometry(24,.24,156),sn,d*18.4,.05,0),d<0)}
  for(let i=-2;i<=2;i++)for(const d of[-1,1]){const z=i*PER,L=d<0,ry=L?1.5708:-1.5708;
   const H1=keep(prop('h2',7.6,d*13.6,.1,z+(L?0:12),ry),L),H2=keep(prop('h1',5.6,d*12.5,.1,z+(L?13:-1),ry),L);
   for(const h of[H1,H2])h.traverse(q=>{if(q.isMesh){q.castShadow=false;const c=q.material;if(/Curtain/i.test(q.name)||c.name=='Mat.7'){c.emissive=new T.Color('#ffb85a');c.emissiveIntensity=1.5}if(/roof/i.test(q.name)||c.name=='Mat.1')c.color.set('#dfe8ff')}});
   keep(prop('l1',4.6,d*4.75,.1,z+6,L?1.57:-1.57),L);keep(prop('l1',4.6,d*4.75,.1,z+19,L?1.57:-1.57),L);
   for(const zz of[6,19]){const f=spr(sf,'#ffd48a',1,.8);f.scale.setScalar(2.6);f.position.set(d*3.75,3.95,z+zz);keep(f,L);const pool=mesh(new T.PlaneGeometry(5.5,5.5),new T.MeshBasicMaterial({map:sf,color:'#ffb45a',transparent:true,opacity:.35,blending:T.AdditiveBlending,depthWrite:false}),d*3.7,.20,z+zz);pool.rotation.x=-1.5708;pool.castShadow=false;keep(pool,L)}
   keep(prop('pines',4.8,d*8.2,.1,z+(L?6.4:5.6),i+d),L);keep(prop('bucket',.6,d*6.0,.14,z+(L?9:16)),L);
   // snowman and mailbox
   for(const[r,y]of[[.42,.45],[.31,1.05],[.22,1.48]])keep(mesh(new T.SphereGeometry(r,24,18),std('#f4f8ff'),d*7.3,y,z+(L?3.6:2.6)),L);keep(mesh(new T.ConeGeometry(.05,.28,10).rotateZ(d>0?1.57:-1.57),std('#ff8a3a'),d*7.3-d*.3,1.48,z+(L?3.6:2.6)),L);
   keep(mesh(new T.BoxGeometry(.09,1,.09),std('#7a5140'),d*5.9,.6,z+(L?-4:9)),L);keep(mesh(rb(.5,.28,.26,.08),std(L?'#c2453f':'#4c79b8'),d*5.9,1.2,z+(L?-4:9)),L)}
  add(RD);for(const[x,z]of[[-3.6,4],[3.6,-3]]){const l=pl('#ffc27a',14,11,x,3.6,z);LPS.push(l)}
  MOON=add(new T.Group());{const m=new T.Mesh(new T.CircleGeometry(2.6,40),new T.MeshBasicMaterial({color:'#fff3cf',fog:false}));const g=spr(sf,'#9fb8ff',1,.32);g.scale.setScalar(13);MOON.add(g,m)}
  const st=new T.BufferGeometry(),a=[];for(let i=0;i<260;i++){const th=rnd(i)*6.28,h=6+rnd(i+300)*34;a.push(Math.cos(th)*48,h,Math.sin(th)*48)}st.setAttribute('position',new T.Float32BufferAttribute(a,3));add(new T.Points(st,new T.PointsMaterial({color:'#fff',size:.22,fog:false})));
  const sg=new T.BufferGeometry();sg.setAttribute('position',new T.BufferAttribute(new Float32Array(700*3),3));SNOW=add(new T.Points(sg,new T.PointsMaterial({map:sf,color:'#fff',size:.085,transparent:true,opacity:.95,depthWrite:false})));SNOW.frustumCulled=false});
 cap('car',()=>{const g=prop('c1',1,0,0,0);g.scale.setScalar(1);const names={};g.traverse(o=>{if(o.isMesh){names[o.name]=o;const m=o.material;if(/SHADOW/.test(m.name))o.visible=false;if(/PAINT/.test(m.name)){m.color.set('#eef3ff');m.roughness=.25;m.emissive=new T.Color('#7fa8ff');m.emissiveIntensity=.10}if(/GLASS/.test(m.name)){m.color.set('#0c1020');m.opacity=.93;m.transparent=true}if(/emissive/.test(o.name)){CAR.lamp=m;m.emissive=new T.Color('#e8f4ff')}}});const w=[];g.traverse(o=>{if(/^(tyre|rim)_..(_|$)/.test(o.name)&&!w.some(q=>{let p=o;while(p=p.parent)if(p==q)return true;return false}))w.push(o)});CAR.w=w.map(o=>({o,q:o.quaternion.clone()}));CAR.g=add(new T.Group());CAR.b=new T.Group();CAR.g.add(CAR.b);CAR.b.add(g);g.updateMatrixWorld(true);CAR.box=new T.Box3().setFromObject(names[Object.keys(names).find(k=>/PAINT/.test(k))],true);window.CB=[CAR.box.min.toArray(),CAR.box.max.toArray(),w.map(o=>o.name)];
  // ghost face: eyes on the windscreen, mouth on the nose, licence plate
  CAR.eyes=[];for(const d of[-1,1]){const e=new T.Group(),bs=o=>new T.MeshBasicMaterial({color:o});const a=mesh(new T.CircleGeometry(.27,40),bs('#ffffff'),0,0,0),p=mesh(new T.CircleGeometry(.155,32),bs('#15131f'),0,-.03,.012),h=mesh(new T.CircleGeometry(.05,20),bs('#fff'),.05,.05,.02);a.scale.y=1.2;p.scale.y=1.25;e.add(a,p,h);e.position.set(d*.40,1.50,.90);e.rotation.x=-.72;CAR.b.add(e);CAR.eyes.push(e)}
  {const m=mesh(new T.CircleGeometry(.24,36,Math.PI,Math.PI),new T.MeshBasicMaterial({color:'#4a1026'}),0,.90,2.31),k=mesh(new T.PlaneGeometry(.44,.05),new T.MeshBasicMaterial({color:'#fff'}),0,.878,2.335);m.scale.set(1.25,.85,1);m.rotation.x=k.rotation.x=-.45;CAR.mouth=[m,k];CAR.b.add(m,k)}
  const pt=label('BOO 3AM','#fdf6e3','#20243a',0.74,0,.95,-2.41,Math.PI,900,330,145);CAR.b.add(pt);CAR.pt=pt;
  HL=new T.SpotLight('#eaf3ff',0,26,.5,.7,1.1);HL.position.set(0,.8,2.2);HL.target.position.set(0,0,12);CAR.b.add(HL,HL.target);UG=new T.PointLight('#5aa8ff',0,5,1.4);UG.position.set(0,.25,0);CAR.b.add(UG);
  for(const d of[-1,1]){const q=spr(sf,'#ff3a4a',1,.9);q.scale.setScalar(.75);q.position.set(d*.93,1.10,-2.42);CAR.b.add(q);q9.push(q);const f=spr(sf,'#dff0ff',1,.9);f.position.set(d*.94,.98,1.95);f.material.depthTest=false;CAR.b.add(f);FLR.push(f);for(let i=0;i<5;i++){const q=spr(sf,i<2?'#e6fbff':'#4aa0ff',1,.9);q.userData={d,i};CAR.b.add(q);FLM.push(q)}}
  for(let i=0;i<44;i++){const q=spr(sf,i%3?'#e9efff':'#b9cdf5',0,.5);SMK.push(add(q))}});
 cap('bed',()=>{const wp=std('#fff',{map:(()=>{const t=tex(card(512,512,(g,w,h)=>{g.fillStyle='#54507e';g.fillRect(0,0,w,h);for(let i=0;i<8;i++){g.fillStyle='rgba(255,255,255,.05)';g.fillRect(i*64,0,32,h);for(let j=0;j<8;j++){g.fillStyle='rgba(255,220,150,.35)';g.beginPath();g.arc(i*64+48,j*64+(i%2)*32+16,5,0,7);g.fill()}}}));t.wrapS=t.wrapT=T.RepeatWrapping;return t})()}),X=-7.2;const wb=std('#f1ead8');
  box(.14,1.15,5,wp,X,.575,0);box(.14,1.6,5,wp,X,3.35,0);box(.14,1.5,2,wp,X,1.85,-1.62);box(.14,1.5,2,wp,X,1.85,1.62);box(.20,.09,1.46,wb,X,2.56,0);for(const d of[-1,1])box(.20,1.5,.09,wb,X,1.85,d*.64);WIN=[box(.07,1.42,.045,wb,X,1.85,0),box(.07,.045,1.24,wb,X,1.98,0)];box(.52,.07,1.6,wb,X-.20,1.12,0);
  CLK=add(new T.Group());{const c=prop('k1',.27,0,0,0,0);CLK.add(c);const m=label('3:00','#0a0f14','#6effc0',.405,0,.133,.079,0,640,300,215,1);CLK.add(m);const am=label('AM','#0a0f14','#6effc0',.07,.155,.205,.081,0,200,110,90,1);CLK.add(am)}CLK.position.set(X-.26,1.155,-.17);CLK.rotation.y=-1.5708;
  prop('bear',.34,X-.24,1.155,.34,-1.5);
  for(const d of[-1,1]){const g=new T.PlaneGeometry(.5,1.75,24,8),a=g.attributes.position;for(let i=0;i<a.count;i++)a.setZ(i,Math.sin(a.getX(i)*38)*.035);g.computeVertexNormals();const c=mesh(g,std('#c9566b',{side:T.DoubleSide}),X-.17,1.85,d*.74);c.rotation.y=-1.5708;CURT.push(add(c))}
  box(.05,.05,2.3,std('#7a5140'),X-.17,2.74,0,.02);
  // string lights
  for(let i=0;i<13;i++){const z=-.66+i*.11,q=mesh(new T.SphereGeometry(.022,12,10),new T.MeshBasicMaterial({color:['#ff6a5a','#ffd65a','#6effa8','#6ab8ff'][i%4]}),X-.14,2.47-.09*Math.sin(i/12*Math.PI*3)**2,z);add(q)}
  IN1=pl('#ffbf80',2.4,4,X-1.7,2.5,.8)});
 for(let i=0;i<34;i++)BLOW.push(add(spr(sf,'#f4f8ff',0,.9)));
 document.title='ok'};
// [start,set,name,camA,lookA,fovA,camB,lookB,fovB]
const SH=[
 [0,'room','n1',[-.28,1.52,2.35],[-.55,1.36,-.7],37,[-.34,1.52,1.75],[-.57,1.38,-.7],35],
 [1.02,'room','boo',[-.80,1.20,1.75],[-.92,1.22,.2],38,[-.82,1.20,1.5],[-.92,1.24,.2],36],
 [1.72,'room','n2',[-.36,1.5,1.55],[-.60,1.40,-.7],35,[-.40,1.5,1.35],[-.60,1.41,-.7],34],
 [2.95,'room','n3',[-.45,1.5,1.45],[-.55,1.40,-.6],35,[-.46,1.5,1.0],[-.54,1.43,-.6],33],
 [5.18,'bed','win',[-10.3,1.74,.10],[-7.2,1.96,0],42,[-9.85,1.74,.02],[-7.2,1.95,-.03],41],
 [7.38,'bed','clk',[-9.05,1.42,-.06],[-7.4,1.30,-.12],38,[-8.75,1.38,-.10],[-7.4,1.29,-.14],36],
 [8.30,'street','ign',[.35,.95,6.8],[0,.95,0],36,[.10,.80,5.4],[0,.98,0],35],
 [9.38,'street','dr1',[2.3,.55,7.0],[0,1.15,.2],45,[-1.7,.50,5.7],[0,1.25,.2],47],
 [10.22,'street','pp',[.9,2.05,4.3],[0,1.90,-.2],41,[.35,2.05,3.7],[0,1.96,-.2],39],
 [10.95,'street','dr2',[-2.6,.65,-6.6],[0,1.15,0],47,[1.6,.50,-6.1],[0,1.2,0],48],
 [11.72,'street','end',[.7,1.35,.35],[-4.9,1.22,0],33,[-.5,1.42,.15],[-4.9,1.28,0],32]];
const WHIP=new Set([5.18,8.30,9.38,10.95,11.72]);const ov=document.createElement('canvas');ov.width=W;ov.height=H;const og=ov.getContext('2d');
window.frame=n=>{const t=n/30+.0001;let i=0;while(i+1<SH.length&&SH[i+1][0]<=t+.0002)i++;const S0=SH[i],st=S0[1],nm=S0[2],a0=S0[0],a1=SH[i+1]?SH[i+1][0]:E.D,k=cl((t-a0)/(a1-a0)),u=t-a0;
 let kk=k;if(nm=='end')kk=io(u,.2,1.6);let C=mv(S0[3],S0[6],sm(kk)*.5+kk*.5),L=mv(S0[4],S0[7],kk),fov=mix(S0[5],S0[8],kk),ex=1.12,sh=0,roll=0;
 const rm=st=='room',str=!rm,bed=st=='bed',drv=nm=='dr1'||nm=='pp'||nm=='dr2';show('room',rm);show('street',str);show('bed',bed);LEFT.visible=!bed;s.background.set(rm?'#151728':'#16204a');s.fog=rm?null:(s.F||(s.F=new T.Fog('#24326a',16,60)));
 const mth=w=>E.mouth[w][n]||0;
 // car
 const car=nm=='ign'||drv||nm=='end'&&u<.75;show('car',car);let yaw=0,cx=0,cz=0,on=1,rev=0;
 if(car){if(nm=='ign'){on=t>8.62?(t<8.74&&n%3==1?.15:1):0;rev=t>8.62?1:.0;cz=-.0;CAR.b.rotation.x=-.022*Math.exp(-Math.pow((t-8.85)*6,2))-.03*Math.exp(-Math.pow((t-9.2)*7,2));sh+=.010*rev}else CAR.b.rotation.x=0;
  if(nm=='dr1'){yaw=mix(-.95,.62,io(u,0,.84));cx=mix(.9,-.4,k)}if(nm=='pp'){yaw=mix(.10,-.10,k)+Math.sin(t*9)*.03}if(nm=='dr2'){yaw=mix(.75,-.70,io(u,.05,.75));cx=mix(-.6,.5,k)}
  if(nm=='end'){cz=mix(-13,20,u/.75);cx=-2.35;yaw=0}if(bed){cx=1.2;cz=mix(-3.2,-3.2,k);yaw=0}
  CAR.g.position.set(cx,Math.abs(Math.sin(t*31))*.014*(drv||rev?1:0),cz);CAR.g.rotation.set(0,yaw,drv?-yaw*.05:0);
  CAR.w.forEach(({o,q})=>{o.quaternion.copy(q);if(drv||nm=='end')o.rotateX(t*37)});
  CAR.lamp.emissiveIntensity=on*3;HL.intensity=on*(nm=='ign'?16:22);UG.intensity=on*3.5;FLR.forEach(f=>{f.visible=on>.05&&(nm=='ign'||nm=='dr1');q9.forEach(q=>{q.visible=nm=='dr2'});f.scale.setScalar((nm=='ign'?.95+1.5*Math.exp(-Math.abs(t-8.68)*7):.85)*on+.01);f.material.opacity=.8*on});
  const op=nm=='ign'?back((t-8.72)/.18)*(t>8.72?1:0):1,wd=drv||nm=='end'?1.08:1;CAR.eyes.forEach(e=>{e.scale.set(wd,Math.max(.03,op*wd),1);e.visible=op>.02});{const o=nm=='ign'?1.2+.14*Math.sin(t*22)*rev:1.3+.25*Math.sin(t*26);CAR.mouth[0].scale.set(1.25,.85*o,1)}
  FLM.forEach(q=>{const{d,i:j}=q.userData,p=rnd(n*7+j*13+(d>0?50:0)),v=on&&(nm!='ign'||t>8.62);q.visible=!!v;q.position.set(d*.62,.50+p*.05,-2.25-j*.19-p*.08);q.scale.setScalar((.52-j*.065)*(.7+p*.7)*(j<2?.75:1.15))});
 }
 SMK.forEach((q,j)=>{const v=drv||nm=='ign'&&rev;q.visible=v;if(v){const life=(rnd(j)+t*(nm=='ign'?.7:1.5))%1,d=j%2?1:-1,rx=d*.95,rz=-1.35,c=Math.cos(yaw),z=Math.sin(yaw);let x=cx+rx*c+rz*z,zz=cz-rx*z+rz*c;q.position.set(x+(rnd(j+3)-.5)*.7*life*2+d*life*.5,.2+life*.75+rnd(j+8)*.2,zz-life*(nm=='ign'?1.2:4.2));q.scale.setScalar(.35+life*1.9);q.material.opacity=(nm=='pp'?.12:.30)*(1-life)*cl(life*6)}});
 const dist=drv?t*21:0;RD.position.z=-(dist%PER);LPS.forEach((l,j)=>{l.intensity=bed?6:nm=='end'?16:14;const b=j?-3.6:3.6;l.position.set(nm=='end'?-3.4:b,nm=='end'?3.4:3.7,nm=='end'?(j?3:-3):((( (j?6:19)-dist)%PER+PER+8)%PER)-8)});
 SUN.intensity=nm=='ign'?.9:1.6;if(nm=='end'){SUN.position.set(5,8,3);SUN.target.position.set(-4,0,0)}else{SUN.position.set(nm=='dr2'?-4:4,9,nm=='dr2'?-6:6);SUN.target.position.set(0,0,0)}
 // snow
 if(str){const a=SNOW.geometry.attributes.position,mz=C[2],mx=C[0],D0=bed?10:12,ox=bed?-1.4:mx+(nm=='end'?-3.5:0);for(let j=0;j<700;j++){const y=6-((rnd(j)*6+t*(.9+rnd(j+5)*.6))%6),x=(rnd(j+70)-.5)*D0+Math.sin(t+j)*.2,z=((rnd(j+170)*24-dist*.7+t*.3)%24+24)%24-12;a.setXYZ(j,ox+x,y,z+(bed||nm=='end'?0:0))}a.needsUpdate=true;
  const dir=new V3(L[0]-C[0],0,L[2]-C[2]).normalize(),sd=new V3(-dir.z,0,dir.x);MOON.position.set(C[0]+dir.x*50+sd.x*(bed?5:-7),bed?14:19,C[2]+dir.z*50+sd.z*(bed?5:-7));MOON.lookAt(...C);MOON.children[0].position.z=-.5}
 // Nora
 let nb='bored',lx=0;if(nm=='n3')nb=u>.7&&u<1.0?'smile':'bored';if((n+20)%76<4&&nm!='end')nb='blink';if(nm=='end'){if(t>12.05&&t<12.32||t>13.1&&t<13.2)nb='blink';if(t>14.35)lx=-3}
 N.g.visible=rm&&nm!='boo'||rm||nm=='end';CAP.forEach((q,j)=>{q.visible=nm=='end'&&t>12.02;const g=cl((t-12.02)*6);q.scale.setScalar(Math.max(.01,g))});
 if(rm){N.g.position.set(-.55,.12+Math.sin(t*2.2)*.004,-.72);N.g.rotation.set(0,nm=='boo'?-.2:.08,0);N.seq([[-1,'talk',.8],[2.9,'talk',.6]],t);if(nm=='n1'){N.rot('arm-right',[1,0,0],-1.0*back((t-.1)/.3));N.rot('arm-right',[0,0,1],-.35)}if(nm=='n2'){for(const[b,d]of[['arm-left',1],['arm-right',-1]]){const q=back(u/.28);N.rot(b,[1,0,0],-.75*q);N.rot(b,[0,0,1],d*.75*q)}}if(nm=='n3'){N.rot('arm-right',[1,0,0],-2.0);N.rot('arm-right',[0,0,1],.30);N.rot('head',[0,0,1],-.07*io(u,.1,.5))}}
 if(nm=='end'){N.g.position.set(-4.95,.14,0);N.g.rotation.set(0,1.5708,0);N.seq([[-1,'idle',.7]],t);const w=Math.exp(-Math.max(0,t-12.0)*4)*(t>11.95?1:0);N.rot('torso',[1,0,0],-.16*w);N.rot('head',[0,0,1],Math.sin(t*2)*.02);if(t>12.4)N.rot('head',[1,0,0],.05)}
 N.F.material.map=setFace(nb,mth('N'),lx);
 // Pip
 {let v=true,x=-.98,y=TB-.045,z=.24,sc=.74,nx=.78,ry=.35,an='Idle',sq=0,sg=0,pp=1;const tk=mth('P');
  if(rm){if(nm=='boo'){const q=back(u/.16);sc=mix(.74,.95,q);nx=mix(.55,.80,q);y=TB+mix(-.05,.05,q);sq=Math.exp(-u*7)*Math.sin(u*28)*.35;ry=.05}else if(nm=='n2'||nm=='n3'){y=TB+.0;nx=.9;ry=.5}}
  else if(bed||nm=='ign')v=false;
  else if(nm=='end'){sg=1;if(u<.75){sc=2.7;nx=1;x=cx;y=1.5;z=cz-.05;ry=0}else if(t>14.12){const q=back((t-14.12)/.22);x=-3.95;z=.17;y=mix(-.5,.60,q);sc=1.7;nx=1;ry=1.45;sq=Math.exp(-(t-14.2)*6)*Math.sin((t-14.2)*24)*.22}else v=false}
  else{sg=1;sc=2.7;nx=1;const c=Math.cos(yaw),q=Math.sin(yaw);const lz=-.12;x=cx+lz*q;z=cz+lz*c;y=1.55+Math.sin(t*17)*.03;ry=yaw+(nm=='dr2'?Math.PI*.0+.0:0);sq=Math.sin(t*19)*.05;if(nm=='pp')ry+=.12}
  if(str)an='Idle';P.g.visible=v;P.g.position.set(x,y-(rm?(nm=='boo'?.175:.10):.27*sc),z);P.g.rotation.set(0,ry,drv?-yaw*.22+Math.sin(t*13)*.05:0);P.g.scale.set(P.S*sc*nx*(1+sq-tk*.03),P.S*sc*(1-sq+tk*.06),P.S*sc*nx);P.pose(an,t*1.3);
  SG.visible=v&&!!sg;if(SG.visible){const h=.34*sc*(1-sq+tk*.06),o=new V3(0,h*.73,.34*sc*window.GZ).applyEuler(P.g.rotation);SG.position.set(x+o.x,y+o.y,z+o.z);SG.rotation.copy(P.g.rotation);SG.scale.setScalar(SG.S*sc*window.GS)}}
 // blown snow in the final shot
 BLOW.forEach((q,j)=>{const v=nm=='end'&&t>11.95&&t<12.9;q.visible=v;if(v){const e=(t-11.95)/.95,b=1-Math.pow(1-cl(e*1.3),3);q.position.set(mix(-2.6,-5.2,b)+(rnd(j)-.5)*.6,.2+b*(rnd(j+4)*2.1)-e*e*.6,(rnd(j+9)-.5)*2.6+b*(rnd(j+2)-.3)*1.2);q.scale.setScalar(.2+rnd(j+6)*.8*b+.1);q.material.opacity=.85*(1-e)}});
 // bedroom life
 if(bed){const rb2=io(t,5.9,7.2);const j=.006*rb2;WIN.forEach((w,q)=>w.position.z=Math.sin(t*90+q)*j*.7);CLK.position.y=1.155+Math.abs(Math.sin(t*44))*j*1.6;CLK.rotation.z=Math.sin(t*61)*j*2;CURT.forEach((c,q)=>{c.rotation.z=Math.sin(t*1.6+q)*.02+Math.sin(t*50+q)*j});IN1.intensity=2.6;LPS[0].position.set(-4.5,2.4,mix(-7,5,cl((t-6.3)/1.6)));LPS[0].intensity=26*io(t,6.2,6.8);LPS[0].color.set('#dfeaff');sh+=j*.7}else LPS[0].color.set('#ffc27a');
 if(rm){K1.intensity=27;K2.intensity=26}
 if(nm=='boo')fov-=3*Math.exp(-u*10)*Math.cos(u*30),sh+=.012*Math.exp(-u*9);if(drv)sh+=nm=='pp'?.010:.022;if(nm=='end'&&u<1.1)sh+=.03*Math.exp(-Math.pow((u-.33)*4,2));if(nm=='dr1')roll=mix(-.09,.07,k);if(nm=='dr2')roll=mix(.08,-.07,k);if(nm=='ign')fov-=2.5*Math.exp(-Math.pow((t-8.7)*8,2));if(nm=='end'&&t>14.1)sh+=.012*Math.exp(-(t-14.2)*8);
 C=C.map((v,j)=>v+Math.sin(t*.9+j*2)*.008+(sh?(rnd(n*3+j)-.5)*2*sh:0));
 let wh=0;const nx=SH[i+1];if(nx&&WHIP.has(nx[0])&&nx[0]-t<.1)wh=(1-(nx[0]-t)/.1)*.03;if(WHIP.has(a0)&&u<.12)wh=(1-u/.12)*.034;if(nm=='dr1'||nm=='dr2')wh=Math.max(wh,.0011);fin.uniforms.wh.value=wh>.0012?wh:0;
 draw(C,L,fov,ex,roll+Math.sin(t*.7)*.006);
 og.drawImage(r.domElement,0,0);
 if(drv){og.save();og.globalAlpha=.30;og.strokeStyle='#dff0ff';for(let j=0;j<26;j++){const a=rnd(n*3+j)*6.28,r0=760+rnd(n+j*5)*320,l=120+rnd(j+n)*260;og.lineWidth=2+rnd(j*7+n)*5;og.beginPath();og.moveTo(W/2+Math.cos(a)*r0*.8,H/2+Math.sin(a)*r0*1.25);og.lineTo(W/2+Math.cos(a)*(r0+l)*.8,H/2+Math.sin(a)*(r0+l)*1.25);og.stroke()}og.restore()}
 const sb=E.subs.find(q=>t>=q.a&&t<q.b);if(sb){const q=cl((t-sb.a)/.12);let f=(sb.big?150:104)*(.75+.25*back(q));og.save();og.translate(W/2-10+(sb.big&&drv?(rnd(n)-.5)*14:0),1400+(sb.big&&drv?(rnd(n+9)-.5)*14:0));og.textAlign='center';og.textBaseline='middle';og.lineJoin='round';og.font=`800 ${f}px DejaVu Sans`;const w=og.measureText(sb.t).width;if(w>800)f*=800/w,og.font=`800 ${f}px DejaVu Sans`;og.lineWidth=f*.24;og.strokeStyle='#120e1a';og.strokeText(sb.t,0,0);og.fillStyle=sb.big?(sb.k=='P'?'#a8e6ff':'#ffd84a'):'#fff';og.fillText(sb.t,0,0);og.restore()}
 return ov.toDataURL('image/jpeg',.95)};
window.GZ=.40;window.GS=1;const pr=window.prep;window.prep=async()=>{await pr();SG.S=SG.scale.x;console.error(JSON.stringify(window.CB))};
