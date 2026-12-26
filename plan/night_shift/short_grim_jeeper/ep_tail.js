const E=window.EP;const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>{x=cl(x);return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k,mv=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k)),io=(t,a,b)=>sm((t-a)/(b-a)),back=x=>{x=cl(x);return 1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2)};
const V3=T.Vector3,SETS={},cap=(n,f)=>{const a=new Set(s.children);const q=f();SETS[n]=s.children.filter(o=>!a.has(o));return q};const show=(n,v)=>SETS[n].forEach(o=>o.visible=v);
let N,D,P,TB,MUG,TN,JP,JB,SG,SC,HL=[],FLR=[],GLOW,SMK=[],LPS=[],K1,K2,FILL,KEY,DUST,WH;const PER=12,fcs={};
const setFace=(fn,m,mo,lx)=>{const k=(fn==S.nora?'N':'D')+m+mo+lx;return fcs[k]||(fcs[k]=tex(S.face(fn,m,mo,lx)))};
const mesh=(g,m,x,y,z)=>{const q=new T.Mesh(g,m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;return q};
const spr=(m,c,add2,op=1)=>new T.Sprite(new T.SpriteMaterial({map:m,color:c,transparent:true,opacity:op,depthWrite:false,blending:add2?T.AdditiveBlending:T.NormalBlending,fog:false}));
const plane=(p,c)=>{const m=new T.Mesh(new T.PlaneGeometry(.5,.5),std(c,{roughness:.8}));m.position.set(0,1.44,.2525);m.receiveShadow=true;p.g.add(m);m.updateMatrixWorld(true);p.B.head.attach(m);p.F=m};
window.prep=async()=>{await Promise.all(['b1','gh4','ct2','bear','lantern','h_cup2','h_pl1','bucket','n_gold10','j3','g1','scy2'].map(load));
 const sf=tex(card(128,128,g=>{const q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,128,128)}));
 cap('room',()=>{room();const ct=prop('ct2',2.9,0,0,.05,0,{by:'x'});ct.scale.y*=.78;TB=new T.Box3().setFromObject(ct,true).max.y;MUG=prop('h_cup2',.23,-.98,TB,.24,0);prop('lantern',.42,.55,TB,.05);K1=spot('#ffe4c4',27,-.9,3.5,2.2,-.1,.7,-.4,.75);K2=spot('#b4c6ff',26,2.7,3,3.4,.5,.9,.4,.8);pl('#ff5a40',1.6,2.4,.1,2.7,-.7);pl('#ffc27a',4,5,-1.2,2.5,-1.1);pl('#ffcf90',3,6,.4,3.0,2.8)});
 N=Nora();plane(N,'#dcdcdc');D=Death();plane(D,'#b4b4b4');P=Pip(0,0,0,.34);P.S=P.g.scale.x;
 SG=prop('g1',.30,0,0,0,0,{by:'x',mid:1,flat:'#14121c'});SG.S=SG.scale.x;SG.traverse(q=>{if(q.isMesh){q.material.roughness=.15;q.material.side=T.DoubleSide}});
 cap('tun',()=>{add(new T.HemisphereLight('#7d86c8','#4a3f5a',.9));TN=new T.Group();const R=3.7,len=108;
  const br=tex(card(1024,512,(g,w,h)=>{g.fillStyle='#4e4a66';g.fillRect(0,0,w,h);for(let j=0;j<16;j++)for(let i=0;i<17;i++){const q=rnd(i*31+j*7);g.fillStyle=`hsl(${250+q*14},${14+q*8}%,${36+q*12}%)`;g.fillRect(i*64-(j%2)*32+2,j*32+2,60,28)}for(let i=0;i<9;i++){g.fillStyle='rgba(20,18,40,.22)';g.beginPath();g.ellipse(rnd(i)*w,rnd(i+4)*h,30+rnd(i+8)*80,60,0,0,7);g.fill()}}));br.wrapS=br.wrapT=T.RepeatWrapping;br.repeat.set(3,18);br.rotation=0;
  const g=new T.CylinderGeometry(R,R,len,40,1,true,-Math.PI/2,Math.PI);const tm=mesh(g,std('#fff',{map:br,side:T.BackSide}),0,1.1,0);tm.rotation.x=-1.5708;tm.castShadow=false;TN.add(tm);
  for(const d of[-1,1]){const w=mesh(new T.BoxGeometry(.2,1.4,len),std('#5a5674'),d*3.72,.45,0);w.castShadow=false;TN.add(w);TN.add(mesh(new T.BoxGeometry(.95,.22,len),std('#8a86a2'),d*3.2,.08,0));TN.add(mesh(new T.CylinderGeometry(.09,.09,len,12).rotateX(1.5708),std(d>0?'#c2574a':'#4c8a9a'),d*3.42,2.35,0));TN.add(mesh(new T.CylinderGeometry(.05,.05,len,10).rotateX(1.5708),std('#d8a53e'),d*3.33,2.62,0));TN.add(mesh(new T.BoxGeometry(.03,.16,len),std('#e8b93e'),d*3.6,1.05,0))}
  const rt2=tex(card(512,1024,(g,w,h)=>{g.fillStyle='#3a3a52';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){g.fillStyle=i%2?'rgba(255,255,255,.05)':'rgba(0,0,0,.09)';g.fillRect(rnd(i)*w,rnd(i+7)*h,3+rnd(i*3)*5,3)}g.fillStyle='#ffe08a';for(let i=0;i<4;i++)g.fillRect(246,i*256+50,20,120);g.fillStyle='rgba(255,255,255,.6)';g.fillRect(16,0,10,h);g.fillRect(w-26,0,10,h);for(let i=0;i<5;i++){g.fillStyle='rgba(120,150,220,.25)';g.beginPath();g.ellipse(60+rnd(i)*400,rnd(i+3)*h,40+rnd(i)*40,26,0,0,7);g.fill()}}));rt2.wrapT=T.RepeatWrapping;rt2.repeat.set(1,9);const rd=mesh(new T.PlaneGeometry(5.6,len),std('#fff',{roughness:.55,map:rt2}),0,0,0);rd.rotation.x=-1.5708;TN.add(rd);
  for(let i=-4;i<=4;i++){const z=i*PER;const rb1=mesh(new T.TorusGeometry(R-.06,.13,8,30,Math.PI),std('#6d6888'),0,1.1,z);TN.add(rb1);
   for(const d of[-1,1]){const zz=z+(d>0?3:9);TN.add(mesh(rb(.16,.22,.5,.05),std('#2a2738'),d*3.18,3.0,zz));TN.add(mesh(rb(.12,.14,.40,.05),new T.MeshBasicMaterial({color:'#ffd08a'}),d*3.10,2.95,zz));const f=spr(sf,'#ffb060',1,.55);f.scale.setScalar(1.7);f.position.set(d*2.95,2.95,zz);TN.add(f)}
   TN.add(prop('bucket',.42,3.15,.19,z+5.2));TN.add(prop('lantern',.55,-3.15,.19,z+4.1));if(i%2)TN.add(prop('bear',.5,3.15,.19,z+7.6,-1.4));
   for(const[x,q]of[[-2.95,6.7],[2.95,1.2]]){TN.add(mesh(new T.ConeGeometry(.17,.55,18),std('#ff7a35'),x,.46,z+q));TN.add(mesh(new T.CylinderGeometry(.10,.125,.12,18),std('#fff'),x,.50,z+q));TN.add(mesh(rb(.42,.05,.42,.01),std('#ff7a35'),x,.21,z+q))}
   const s1=label(i%2?'NO EXIT':'KEEP LEFT','#f3e6c4',i%2?'#a5302a':'#27566b',1.15,3.28,1.75,z+8.2,-1.5708,900,330,150),s2=label(i%2?'MIND THE GHOST':'EXIT  →','#1d6b46','#eafff2',1.2,-3.28,1.75,z+1.6,1.5708,900,330,i%2?84:170);TN.add(s1,s2)}
  add(TN);for(const x of[-1,1]){LPS.push(pl('#ffab5a',12,9,x*2.4,2.9,0))}
  KEY=new T.SpotLight('#fff3d8',60,40,.62,.7,1.0);KEY.castShadow=true;KEY.shadow.mapSize.set(2048,2048);KEY.shadow.bias=-.0006;KEY.shadow.normalBias=.05;add(KEY);add(KEY.target);FILL=pl('#b9a6ff',8,9,0,2.5,5);
  GLOW=[];for(let i=0;i<4;i++){const q=spr(sf,i<2?'#fff8e4':'#ffd890',1,1);GLOW.push(add(q))}
  const dg=new T.BufferGeometry();dg.setAttribute('position',new T.BufferAttribute(new Float32Array(240*3),3));DUST=add(new T.Points(dg,new T.PointsMaterial({map:sf,color:'#ffe9c0',size:.05,transparent:true,opacity:.6,depthWrite:false,blending:T.AdditiveBlending})));DUST.frustumCulled=false});
 cap('jeep',()=>{JP=add(new T.Group());JB=new T.Group();JP.add(JB);const g=prop('j3',1,0,0,0);g.scale.setScalar(1.35);g.traverse(q=>{if(!q.isMesh)return;if(/Estrella/.test(q.name))q.visible=false;if(/Ventana/.test(q.name))q.visible=false;const m=q.material;m.color.set('#b9a0ff').multiplyScalar(1.5);m.emissive=new T.Color('#3a2a6a');m.emissiveIntensity=.35});JB.add(g);
  const hc=mesh(new T.PlaneGeometry(1.15,1.05),std('#fff',{transparent:true,polygonOffset:true,polygonOffsetFactor:-4,map:tex(card(512,470,g=>{g.fillStyle='#f4efe0';g.beginPath();g.arc(256,205,150,0,7);g.fill();g.beginPath();g.roundRect(176,300,160,100,26);g.fill();g.fillStyle='#231c3a';for(const x of[196,316]){g.beginPath();g.ellipse(x,215,46,52,0,0,7);g.fill()}g.beginPath();g.moveTo(256,262);g.lineTo(236,300);g.lineTo(276,300);g.fill();for(const x of[216,256,296])g.fillRect(x-5,342,10,58);g.fillStyle='#ff86b8';g.beginPath();g.ellipse(140,268,30,16,0,0,7);g.ellipse(372,268,30,16,0,0,7);g.fill()}))}),0,1.455,1.33);hc.rotation.x=-1.5708;hc.castShadow=false;JB.add(hc);window.HC=hc;
  const pt=label('RIP 666','#fdf6e3','#231c3a',.62,0,.78,2.27,0,900,280,170);JB.add(pt);window.PL=pt;
  for(const d of[-1,1]){const l=mesh(new T.CircleGeometry(.13,28),new T.MeshBasicMaterial({color:'#fffbe8'}),d*.50,1.17,2.0);JB.add(l);HL.push(l);const f=spr(sf,'#fff0c4',1,.85);f.position.set(d*.50,1.17,2.12);f.material.depthTest=false;JB.add(f);FLR.push(f)}
  SC=prop('scy2',2.3,0,0,0,0);JB.add(SC);SC.position.set(-.75,.75,-1.6);SC.rotation.set(-.10,0,.10);
  // bunting of tiny pink flags, dice
  for(let i=0;i<30;i++)SMK.push(add(spr(sf,i%3?'#cfc6e8':'#fff',0,.4)))});
};
const SH=[
 [0,'room','n1',[-.28,1.52,2.35],[-.55,1.36,-.7],37,[-.34,1.52,1.7],[-.57,1.38,-.7],35],
 [1.15,'tun','far',[.0,1.55,9.5],[0,1.75,0],46,[0,1.55,7.6],[0,1.8,0],44],
 [3.95,'room','n3',[-.45,1.5,1.45],[-.55,1.40,-.6],35,[-.46,1.5,.95],[-.54,1.43,-.6],33],
 [5.9,'tun','near',[.3,1.3,9.5],[0,1.75,0],44,[.1,1.25,8.0],[0,1.8,0],42],
 [7.0,'tun','duo',[.45,1.45,1.0],[.17,1.36,6],40,[.35,1.5,2.3],[.12,1.42,6],38],
 [9.4,'tun','rev',[.0,1.35,8.6],[0,1.75,0],42,[0,1.30,7.4],[0,1.7,0],42],
 [10.62,'tun','dr1',[2.3,.75,6.2],[.05,1.55,.2],46,[-1.6,.65,5.2],[.1,1.65,.2],48],
 [11.45,'tun','dc',[.05,2.15,3.9],[.42,1.98,-.4],38,[.50,2.20,3.1],[.42,2.06,-.4],36],
 [12.1,'tun','stop',[.7,1.6,11.2],[.40,1.42,3],40,[.5,1.62,10.4],[.36,1.46,3],39],
 [13.95,'tun','wk',[.20,1.5,9.9],[.02,1.40,4.0],37,[.15,1.52,9.3],[-.04,1.45,4.0],37],
 [15.05,'tun','fol',[.35,1.35,11.2],[.12,1.42,3.5],40,[.25,1.35,11.4],[.06,1.46,3.5],40]];
const WHIP=new Set([1.15,3.95,5.9,9.4,10.62,12.1]);const ov=document.createElement('canvas');ov.width=W;ov.height=H;const og=ov.getContext('2d');
window.frame=n=>{const t=n/30+.0001;let i=0;while(i+1<SH.length&&SH[i+1][0]<=t+.0002)i++;const S0=SH[i],nm=S0[2],a0=S0[0],a1=SH[i+1]?SH[i+1][0]:E.D,k=cl((t-a0)/(a1-a0)),u=t-a0;
 let C=mv(S0[3],S0[6],sm(k)*.5+k*.5),L=mv(S0[4],S0[7],k),fov=mix(S0[5],S0[8],k),ex=1.12,sh=0,roll=0;const rm=S0[1]=='room',drv=nm=='dr1'||nm=='dc',jeep=!rm&&(drv||nm=='rev'||nm=='stop'||nm=='wk'||nm=='fol'),end=nm=='stop'||nm=='wk'||nm=='fol';
 show('room',rm);show('tun',!rm);show('jeep',jeep);s.background.set(rm?'#151728':'#0c0b18');s.fog=rm?null:(s.F||(s.F=new T.Fog('#1a1730',9,46)));const mth=w=>E.mouth[w][n]||0;
 // jeep position
 let jz=0,yaw=0,jx=0,sp=0;if(nm=='rev'){jz=mix(-34,.6,Math.pow(k,.62));sp=1}if(nm=='dr1'){yaw=mix(-.5,.42,io(u,0,.83));jx=mix(.5,-.3,k);sp=1}if(nm=='dc'){yaw=Math.sin(t*6)*.05;sp=1}if(nm=='stop'){jz=mix(-9,.9,1-Math.pow(1-cl(u/.55),2.2));jx=.75;yaw=-.0;sp=u<.5?1:0}if(nm=='wk'){jz=.9;jx=.75}if(nm=='fol'){jz=mix(.6,1.6,k);jx=.75}
 if(jeep){const br=nm=='stop'?Math.exp(-Math.max(0,u-.5)*5)*Math.sin(Math.max(0,u-.5)*16)*.07:0;JP.position.set(jx,Math.abs(Math.sin(t*27))*.02*(sp?1:0)+(nm=='fol'?Math.abs(Math.sin(t*9))*.015:0),jz);JP.rotation.set(0,yaw,0);JB.rotation.set(br+(drv?Math.sin(t*15)*.012:0),0,drv?-yaw*.07:0);FLR.forEach(f=>f.scale.setScalar(nm=='rev'?1.7:end?.7:.95+.1*Math.sin(t*30)))}
 const jp=(x,y,z)=>new V3(x,y,z).applyMatrix4(JB.matrixWorld);if(jeep)JP.updateMatrixWorld(true);
 const dist=drv?t*19:nm=='fol'||nm=='wk'?0:0;TN.position.z=-(dist%PER);
 // light in the distance
 GLOW.forEach(q=>q.visible=false);let li=0;if(nm=='far'||nm=='near'||nm=='duo'){li=nm=='far'?mix(.55,.8,k):nm=='near'?mix(1.0,1.5,k):0;if(li){const q=GLOW[0],h=GLOW[2],y=1.8;q.visible=h.visible=true;q.position.set(0,y,-26);h.position.set(0,y,-25.8);q.scale.setScalar(3.4*li*(1+.04*Math.sin(t*9)));h.scale.setScalar(12*li);h.material.opacity=.55}}
 if(nm=='rev'){for(const d of[0,1]){const q=GLOW[d],p=jp(d?.5:-.5,1.17,2.2);q.visible=true;q.position.copy(p);q.scale.setScalar(mix(3.8,1.6,k));q.material.opacity=.9}}else GLOW[0].material.opacity=1;
 // lights
 LPS.forEach((l,j)=>{l.intensity=nm=='duo'?7:13;const b=((( (j?9:3)-dist)%PER)+PER)%PER;l.position.set(j?-2.4:2.4,2.8,b-(drv?4:nm=='far'||nm=='near'||nm=='rev'?4:4))});
 if(!rm){if(nm=='far'||nm=='near'){KEY.position.set(0,1.8,-20);KEY.target.position.set(0,1.2,8);KEY.color.set('#ffedc4');KEY.intensity=70*li;FILL.intensity=3;FILL.position.set(0,2.5,6)}else if(nm=='duo'){KEY.position.set(.3,1.7,-3);KEY.target.position.set(0,1.3,6);KEY.color.set('#fff0cc');KEY.intensity=mix(14,58,Math.pow(k,1.6));FILL.position.set(1.5,2.6,7.5);FILL.intensity=5}
  else if(nm=='rev'){const p=jp(0,1.3,2.4);KEY.position.set(0,1.4,p.z);KEY.target.position.set(0,.8,p.z+10);KEY.intensity=60;FILL.position.set(0,2.5,2);FILL.intensity=mix(2,16,k)}
  else{KEY.color.set('#ffe9cf');KEY.position.set(end?2.6:2.2,3.4,end?8.2:6);KEY.target.position.set(0,1.3,end?2.6:0);KEY.intensity=end?42:46;FILL.color.set('#b9a6ff');FILL.position.set(-2,2.4,end?5:3);FILL.intensity=end?9:11}}else{K1.intensity=27;K2.intensity=26}
 // Nora
 let nb='bored',lx=0;const nin=nm=='duo'||end;N.g.visible=rm||nin;if((n+20)%76<4)nb='blink';if(nm=='n3'&&u>.65&&u<1.0)nb='smile';if(nm=='duo'){lx=0;if(t>8.9)nb='wide'}if(nm=='stop')lx=t>12.7?3:0,nb=t<12.6?'wide':nb;
 if(rm){N.g.position.set(-.55,.12+Math.sin(t*2.2)*.004,-.72);N.g.rotation.set(0,.08,0);N.seq([[-1,'talk',.8],[3.9,'talk',.6]],t);if(nm=='n1'){N.rot('arm-right',[1,0,0],-1.0*back((t-.1)/.3));N.rot('arm-right',[0,0,1],-.35)}else{N.rot('arm-right',[1,0,0],-2.0);N.rot('arm-right',[0,0,1],.30);N.rot('head',[0,0,1],-.07*io(u,.1,.5))}}
 else if(nm=='duo'){N.g.position.set(-.30,0,6);N.g.rotation.set(0,Math.PI,0);N.seq([[-1,'idle',.7]],t);const q=back((t-8.6)/.3)*(t>8.6?1:0);N.rot('arm-right',[1,0,0],-2.25*q);N.rot('arm-right',[0,0,1],.35*q)}
 else if(end){const w=nm=='fol',z=w?mix(4.6,5.9,k):4.0;N.g.position.set(-.62,0,z);N.g.rotation.set(0,nm=='stop'?mix(Math.PI*.98,.55,io(u,.35,.75)):.08,0);N.seq(w?[[-1,'walk',1]]:[[-1,'idle',.7]],t);if(nm=='stop')N.rot('head',[0,1,0],.0)}
 N.F.material.map=setFace(S.nora,nb,mth('N'),lx);
 // Death at the wheel
 D.g.visible=jeep;if(jeep){let dm='happy',dl=0;if(nm=='stop'&&t>12.7)dm=(n%70)<4?'blink':'shy',dl=-2.5;if(nm=='wk')dm=t>14.7?'dot':'shy';if(nm=='fol')dm=(n%60)<4?'blink':'shy';const p=jp(.42,.34+(drv?Math.sin(t*15+1)*.02:0),-.42);D.g.scale.setScalar(1.12);D.g.position.copy(p);D.g.rotation.set(0,yaw+(nm=='stop'&&t>12.5?-.30:0),drv?Math.sin(t*8)*.04:0);D.seq([[-1,'idle',.8]],t);for(const[b,d]of[['arm-left',1],['arm-right',-1]]){D.rot(b,[1,0,0],-1.25);D.rot(b,[0,0,1],-d*.22+Math.sin(t*9)*.05*(sp?1:0))}
  if(nm=='dc'||nm=='dr1')D.rot('arm-left',[1,0,0],-1.3*back((t-10.9)/.3)*(t>10.9?1:0));if(nm=='stop'&&t>12.8){D.rot('arm-right',[1,0,0],-1.1*back((t-12.8)/.3))}if(nm=='wk'||nm=='fol')D.rot('head',[1,0,0],.10*io(t,14.8,15.1));D.F.material.map=setFace(S.death,dm,mth('D'),dl)}
 // Pip
 {let v=true,x=-.98,y=TB-.125,z=.24,sc=.74,nx=.80,ry=.35,an='Idle',sq=0,sg=false;if(rm){y=TB-.10;ry=.5}else if(nm=='duo'){x=.62;z=5.8;y=mix(.75,.70,k)-.27*1.7+Math.sin(t*3)*.03;sc=1.7;nx=1;ry=Math.PI;an='Scared';if(t>7.6)x+=Math.sin(t*50)*.012;if(t>8.9)x-=.30*back((t-8.9)/.2),z+=.25*cl((t-8.9)*5)}
  else if(end){const q=jp(-.44,1.38,-.35),h=nm=='stop'?back((t-12.95)/.3)*(t>12.95?1:0):1;if(nm=='stop'&&t<12.95){x=.35;z=4.4;y=.78-.27*1.7+Math.sin(t*3)*.03;sc=1.7;nx=1;ry=2.6}else{x=mix(.35,q.x,cl(h));z=mix(4.4,q.z,cl(h));y=mix(.78,q.y,cl(h))-.27*2.0+(nm=='stop'?Math.sin(cl((t-12.95)/.3)*3.14)*.8:0);sc=2.0;nx=1;ry=0;sg=true;sq=Math.exp(-Math.max(0,t-13.25)*6)*Math.sin(Math.max(0,t-13.25)*24)*.2}}else v=false;
  P.g.visible=v;P.g.position.set(x,y,z);P.g.rotation.set(0,ry,0);P.g.scale.set(P.S*sc*nx*(1+sq),P.S*sc*(1-sq),P.S*sc*nx);P.pose(an,t*1.4);SG.visible=v&&sg;if(SG.visible){const h=.34*sc*(1-sq);SG.position.set(x,y+.27*sc+h*.73,z+.34*sc*.40);SG.rotation.set(0,ry,0);SG.scale.setScalar(SG.S*sc)}}
 // dust and smoke
 if(!rm){const a=DUST.geometry.attributes.position;for(let j=0;j<240;j++)a.setXYZ(j,(rnd(j)-.5)*6+Math.sin(t+j)*.1,rnd(j+50)*3.8,((rnd(j+90)*16-dist+t*.2)%16+16)%16-4);a.needsUpdate=true}
 SMK.forEach((q,j)=>{const v=jeep&&(drv||nm=='stop'&&u<1.4);q.visible=v;if(v){const life=(rnd(j)+t*1.4)%1,d=j%2?1:-1,p=jp(d*.85,.2,-1.6);q.position.set(p.x+(rnd(j+3)-.5)*.6+d*life*.4,.2+life*.7,p.z-life*(drv?3.6:.8));q.scale.setScalar(.3+life*1.6);q.material.opacity=.30*(1-life)*cl(life*6)*(nm=='stop'?cl(1.4-u):1)}});
 if(drv)sh+=nm=='dc'?.010:.022;if(nm=='dr1')roll=mix(-.08,.06,k);if(nm=='rev')sh+=.012*k;if(nm=='stop')sh+=.03*Math.exp(-Math.pow((u-.5)*6,2));if(nm=='duo')sh+=.005*k;
 C=C.map((v,j)=>v+Math.sin(t*.9+j*2)*.008+(sh?(rnd(n*3+j)-.5)*2*sh:0));let wh=0;const nx=SH[i+1];if(nx&&WHIP.has(nx[0])&&nx[0]-t<.1)wh=(1-(nx[0]-t)/.1)*.03;if(WHIP.has(a0)&&u<.12)wh=(1-u/.12)*.034;fin.uniforms.wh.value=wh;
 draw(C,L,fov,ex,roll+Math.sin(t*.7)*.006);og.drawImage(r.domElement,0,0);
 if(drv){og.save();og.globalAlpha=.28;og.strokeStyle='#ffe9c0';for(let j=0;j<24;j++){const a=rnd(n*3+j)*6.28,r0=760+rnd(n+j*5)*320,l=120+rnd(j+n)*260;og.lineWidth=2+rnd(j*7+n)*5;og.beginPath();og.moveTo(W/2+Math.cos(a)*r0*.8,H/2+Math.sin(a)*r0*1.25);og.lineTo(W/2+Math.cos(a)*(r0+l)*.8,H/2+Math.sin(a)*(r0+l)*1.25);og.stroke()}og.restore()}
 const sb=E.subs.find(q=>t>=q.a&&t<q.b);if(sb){const q=cl((t-sb.a)/.12);let f=(sb.big?150:104)*(.75+.25*back(q));const jt=sb.big&&drv?12:0;og.save();og.translate(W/2-10+(rnd(n)-.5)*jt,1400+(rnd(n+9)-.5)*jt);og.textAlign='center';og.textBaseline='middle';og.lineJoin='round';og.font=`800 ${f}px DejaVu Sans`;const w=og.measureText(sb.t).width;if(w>800)f*=800/w,og.font=`800 ${f}px DejaVu Sans`;og.lineWidth=f*.24;og.strokeStyle='#120e1a';og.strokeText(sb.t,0,0);og.fillStyle=sb.k=='D'?'#d9c2ff':sb.big?'#ffd84a':'#fff';og.fillText(sb.t,0,0);og.restore()}
 return ov.toDataURL('image/jpeg',.95)};
