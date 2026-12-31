const E=window.EP,LT={},TBL={};const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>{x=cl(x);return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k,mv=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k)),io=(t,a,b)=>sm((t-a)/(b-a)),back=x=>{x=cl(x);return 1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2)};
const V3=T.Vector3;let N,D,P,TB,U,SC,JK,MUG,FORM,PEN,HAND,STAMP,LIST,DISP,DL,DR,BX,ZM,zmx,K1,K2,LB,FOG=[],PT,FX=[],LAMP;
const faces={};const setFace=(who,fn,m,mo,lx)=>{const k=who+m+mo+lx;if(!faces[k]){const t=tex(S.face(fn,m,mo,lx));faces[k]=t}return faces[k]};
const facePlane=p=>{const m=new T.Mesh(new T.PlaneGeometry(.5,.5),std('#fff',{roughness:.8}));m.position.set(0,1.44,.2525);m.receiveShadow=true;p.g.add(m);m.updateMatrixWorld(true);p.B.head.attach(m);p.F=m};
const ctx=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const t=tex(c);return{c,g:c.getContext('2d'),t}};
const grp=(...o)=>{const g=new T.Group();o.forEach(x=>g.add(x));return add(g)};
const bx=(w,h,d,c,x,y,z,R=.02)=>{const q=box(w,h,d,typeof c=='string'?std(c):c,x,y,z,R);return q};
const poster=(w,h,x,y,z,ry,lines,bg)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),std('#fff',{map:tex(card(500,500*h/w,(g,W,H)=>{g.fillStyle=bg;g.fillRect(0,0,W,H);g.lineWidth=14;g.strokeStyle='#1c1622';g.strokeRect(7,7,W-14,H-14);g.fillStyle='#1c1622';g.textAlign='center';lines.forEach(([t,s,yy])=>{g.font=`800 ${s}px DejaVu Sans`;g.fillText(t,W/2,yy*H)})}))}));m.position.set(x,y,z);m.rotation.y=ry;add(m)};
window.prep=async()=>{await document.fonts.load('700 40px Caveat');await Promise.all(['b1','gh4','ct2','scy2','umb2','bear','lantern','h_cup2','h_pl1','bucket','n_gold10','zom','bench'].map(load));room();
 const ct=prop('ct2',2.9,0,0,.05,0,{by:'x'});ct.scale.y*=.78;TB=new T.Box3().setFromObject(ct,true).max.y;
 N=Nora();facePlane(N);D=Death();facePlane(D);D.F.material.color.setScalar(.62);N.F.material.color.setScalar(.86);D.g.scale.setScalar(1.2);P=Pip(0,0,0,.34);
 // display
 bx(.86,.40,.12,'#1c1a26',.10,2.88,-1.0,.03);DISP={};for(const n of['666','667']){DISP[n]=label(n,'#1a0808','#ff4a3a',.76,.10,2.88,-.935,0,700,310,250,1)}for(const x of[-.2,.4])bx(.02,.7,.02,'#1c1a26',x,3.4,-1.0);
 // umbrella, scythe
 U=prop('umb2',1.28,0,0,0,0,{flat:'#ff86b8'});U.traverse(q=>{if(q.isMesh){q.castShadow=false;q.material.emissive=new T.Color('#ff5a9a');q.material.emissiveIntensity=.07;q.material.side=T.DoubleSide}});
 SC=prop('scy2',1.75,-1.30,0,-1.62,.3);
 // jacket
 {const r='#c2453f',w='#f2efe6',d='#8e2f2c';JK=grp(bx(.44,.50,.20,r,0,0,0,.05),bx(.02,.46,.02,w,0,-.01,.105,.005),bx(.46,.06,.22,d,0,-.24,0,.02),bx(.30,.14,.24,d,0,.28,-.03,.05),bx(.15,.46,.17,r,-.29,-.02,0,.05),bx(.15,.46,.17,r,.29,-.02,0,.05),bx(.155,.05,.175,w,-.29,-.12,0,.01),bx(.155,.05,.175,w,.29,-.12,0,.01),bx(.155,.05,.175,w,-.29,-.19,0,.01),bx(.155,.05,.175,w,.29,-.19,0,.01))}
 MUG=prop('h_cup2',.23,-.92,TB,.22,0);
 // form
 {const q=ctx(840,1120);const m=new T.Mesh(new T.PlaneGeometry(.45,.60),std('#b4b0a8',{map:q.t}));m.rotation.x=-1.5708;m.position.set(-.05,TB+.006,.12);m.receiveShadow=true;add(m);FORM={m,...q,last:''}}
 PEN=grp(bx(.016,.16,.016,'#ff86b8',0,.08,0,.004),bx(.02,.03,.02,'#fff',0,.165,0,.008));
 {const o=[bx(.17,.10,.20,'#efe9da',0,.09,.06,.025),bx(.26,.17,.34,'#2b263a',0,.10,.32,.04)];for(let i=0;i<4;i++)o.push(bx(.035,.05,.13,'#efe9da',-.06+i*.04,.06,-.06,.015));HAND=grp(...o)}
 {STAMP=grp(bx(.20,.05,.13,'#5a3b2e',0,.025,0,.012),bx(.05,.13,.05,'#a5302a',0,.11,0,.02),bx(.09,.06,.09,'#a5302a',0,.19,0,.03),bx(.16,.11,.17,'#f0c3a2',0,.17,-.03,.03),bx(.17,.14,.30,'#2c2f45',0,.19,-.25,.03))}
 {const q=ctx(700,900),g=q.g;g.fillStyle='#f3e6c4';g.fillRect(0,0,700,900);g.strokeStyle='#cdb98c';g.lineWidth=3;for(let i=0;i<7;i++){g.beginPath();g.moveTo(40,235+i*105);g.lineTo(660,235+i*105);g.stroke()}g.fillStyle='#3a2c3c';g.font='800 62px DejaVu Sans';g.textAlign='center';g.fillText('THIS WEEK',350,110);g.textAlign='left';g.font='700 92px Caveat';g.fillText('Mon  Steve',55,320);g.strokeStyle='#a5302a';g.lineWidth=9;g.beginPath();g.moveTo(210,298);g.lineTo(440,288);g.stroke();g.fillStyle='#a5302a';g.fillText('Tue  Nora',55,530);g.fillStyle='#3a2c3c';g.fillText('Wed  Dentist',55,740);g.strokeStyle='#a5302a';g.lineWidth=8;g.beginPath();g.ellipse(330,503,310,74,-.03,0,6.5);g.stroke();
  g.save();g.translate(545,500);g.fillStyle='#ff9ec4';g.fillRect(-42,-8,84,34);g.fillStyle='#fff';g.fillRect(-42,-16,84,13);g.strokeStyle='#3a2c3c';g.lineWidth=4;g.strokeRect(-42,-16,84,42);for(const x of[-22,0,22]){g.fillStyle='#4c79b8';g.fillRect(x-3,-38,6,22);g.fillStyle='#ffb52e';g.beginPath();g.ellipse(x,-45,5,8,0,0,7);g.fill()}g.restore();
  const pg=new T.Mesh(new T.PlaneGeometry(.56,.72),std('#fff',{map:q.t}));LIST=grp(pg,bx(.60,.76,.03,'#5a3b2e',0,0,-.022,.02),bx(.18,.05,.05,'#9aa0b5',0,.37,.01,.01));for(const d of[-1,1])for(let i=0;i<3;i++)LIST.add(bx(.12,.045,.05,'#efe9da',d*.29,-.02-i*.055,.02,.015))}
 // box number one: separate shaker overlay
 BX=[];s.traverse(o=>{if(o.isMesh&&Math.abs(o.position.y-2.17)<.03&&Math.abs(o.position.x)<.25&&o.position.z>-2.3&&o.position.z<-1.9)BX.push([o,o.position.clone()])});
 // hall: back wall with doors
 {const w='#35595a';bx(2.2,4.4,.1,w,-2.05,2.2,5.6);bx(2.2,4.4,.1,w,2.05,2.2,5.6);bx(2,1.3,.1,w,0,3.2,5.6);for(const d of[-1,1])bx(2.1,.9,.14,'#5a3b2e',d*2.02,.45,5.55);for(const d of[-1,1])bx(.12,2.62,.2,'#7a5140',d*1.0,1.3,5.55);bx(2.12,.12,.2,'#7a5140',0,2.62,5.55);
  const dr=d=>{const g=grp(bx(.94,2.52,.07,'#6d3f34',-d*.47,1.27,0,.015),bx(.70,.80,.09,'#58302a',-d*.47,.62,0,.02),bx(.70,.90,.09,'#58302a',-d*.47,1.75,0,.02),bx(.07,.07,.16,'#e0b050',-d*.83,1.18,-.03,.02));g.position.set(d*.95,0,5.5);return g};DL=dr(1);DR=dr(-1);
  label('EXIT','#0d2b1c','#54ff9a',.5,0,2.95,5.53,Math.PI,500,220,150,1);
  poster(.62,.84,-1.42,1.85,5.53,Math.PI,[['LOST',96,.2],['1 HEAD',80,.45],['still talks',44,.66],['please return',44,.8]],'#f3e6c4');poster(.62,.84,1.42,1.85,5.53,Math.PI,[['FOUND',88,.2],['1 SHADOW',66,.45],['very shy',44,.66],['desk 13',44,.8]],'#cfe3d8');
  const sky=new T.Mesh(new T.PlaneGeometry(9,6),new T.MeshBasicMaterial({map:tex(card(900,600,(g,W,H)=>{const q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,'#1a2a6a');q.addColorStop(.7,'#5a7fd6');q.addColorStop(1,'#a9c6ff');g.fillStyle=q;g.fillRect(0,0,W,H);for(let i=0;i<60;i++){g.fillStyle='rgba(255,255,255,.8)';g.fillRect(rnd(i)*W,rnd(i+99)*H*.6,2.4,2.4)}g.fillStyle='#fff6d8';g.beginPath();g.arc(500,255,52,0,7);g.fill();g.fillStyle='#10183a';for(let i=0;i<26;i++){const h=60+rnd(i*3)*110;g.beginPath();g.moveTo(i*36-10,H);g.lineTo(i*36+18,H-110-h);g.lineTo(i*36+46,H);g.fill()}}))}));sky.position.set(0,1.9,9.6);sky.rotation.y=Math.PI;add(sky);
  const gd=new T.Mesh(new T.PlaneGeometry(9,5),std('#5a6a9a'));gd.rotation.x=-1.57;gd.position.set(0,-.02,8);add(gd);prop('bench',.75,-1.75,0,3.6,1.57);prop('lantern',.6,1.75,0,5.0);prop('bucket',.42,1.35,0,5.15);prop('lantern',.6,-1.8,.0,4.95)}
 ZM=prop('zom',1.50,1.15,0,4.1,-1.25);zmx=new T.AnimationMixer(ZM.children[0]);{const a=zmx.clipAction(M.zom.A.find(a=>a.name=='idle'));a.play()}
 // soft sprites: fog and particles
 const soft=tex(card(128,128,g=>{const q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,128,128)}));for(let i=0;i<16;i++){const m=new T.Sprite(new T.SpriteMaterial({map:soft,color:'#a9c4ff',transparent:true,opacity:.2,depthWrite:false}));m.scale.setScalar(1.5);FOG.push(add(m))}
 const heart=tex(card(128,128,g=>{g.fillStyle='#ff6fa8';g.beginPath();g.moveTo(64,112);g.bezierCurveTo(-20,50,24,0,64,36);g.bezierCurveTo(104,0,148,50,64,112);g.fill()}));for(let i=0;i<22;i++){const m=new T.Sprite(new T.SpriteMaterial({map:i<14?heart:soft,color:i<14?'#fff':'#ffe08a',transparent:true,depthWrite:false}));FX.push(add(m))}
 {const n=90,a=new Float32Array(n*3);const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(a,3));PT=add(new T.Points(g,new T.PointsMaterial({map:soft,color:'#ffe9c0',size:.022,transparent:true,opacity:.55,depthWrite:false,blending:T.AdditiveBlending})));PT.frustumCulled=false}
 K1=spot('#ffe4c4',34,-.9,3.5,2.2,-.1,.7,-.4,.75);K2=spot('#9db8ff',24,2.7,3,3.4,.5,.9,.4,.8);LAMP=pl('#ff5a40',1.6,2.4,.1,2.7,-.7);LB=pl('#ffc27a',4,5,-1.2,2.5,-1.1);LT.h=pl('#ffcf90',5,6,.4,3.0,2.8);
};
// ---- shots: [start, name, camA, lookA, fovA, camB, lookB, fovB]
const SH=[
 [0,'disp',[.0,2.55,.9],[.10,2.86,-1],30,[.03,2.62,.55],[.10,2.87,-1],28],
 [1.0,'nora',[-.30,1.50,1.75],[-.52,1.36,-.7],38,[-.38,1.50,1.35],[-.53,1.38,-.7],36],
 [2.45,'door',[-.25,1.30,-.6],[.10,1.35,5.6],50,[-.15,1.25,.7],[.10,1.42,5.6],48],
 [4.05,'pip',[-.62,1.22,1.75],[-.72,1.13,.2],35,[-.70,1.2,1.65],[-.76,1.12,.2],35],
 [5.4,'nora',[-.95,1.45,1.5],[-.48,1.33,-.6],40,[-.85,1.45,1.35],[-.50,1.35,-.6],38],
 [7.05,'glide',[-.45,.85,1.6],[0,1.30,5],48,[-.40,1.05,.85],[.27,1.45,3.0],50],
 [8.35,'two',[-.05,1.62,4.75],[.02,1.36,-.2],44,[-.02,1.60,4.25],[.04,1.40,-.2],43],
 [10.0,'death',[.10,1.55,2.75],[.55,1.62,.7],38,[.15,1.55,2.55],[.55,1.64,.7],37],
 [11.65,'nora',[-.35,1.5,1.2],[-.55,1.43,-.6],34,[-.36,1.5,1.1],[-.55,1.44,-.6],33],
 [12.32,'death',[.35,1.6,2.35],[.56,1.66,.7],36,[.37,1.6,2.25],[.56,1.67,.7],35],
 [13.15,'nora',[-.42,1.5,.95],[-.55,1.46,-.6],32,[-.43,1.5,.75],[-.55,1.47,-.6],31],
 [14.08,'death',[.42,1.62,2.5],[.52,1.70,.7],35,[.46,1.64,2.25],[.52,1.72,.7],34],
 [16.1,'over',[.10,1.95,2.9],[-.28,1.30,-.5],44,[.05,1.92,2.7],[-.30,1.32,-.5],42],
 [17.05,'form',[-.05,2.05,.60],[-.05,.94,.22],46,[-.05,1.96,.52],[-.05,.94,.21],45],
 [19.35,'hero',[-.10,1.12,2.3],[.52,1.62,.7],46,[.0,1.10,2.0],[.54,1.68,.7],44],
 [21.2,'nora',[-.62,1.42,1.2],[-.55,1.40,-.6],36,[-.60,1.44,.95],[-.55,1.43,-.6],34],
 [22.4,'umb',[.15,1.55,3.7],[.60,1.66,.7],44,[.20,1.55,3.35],[.60,1.70,.7],43],
 [24.25,'pip',[-.80,1.12,1.25],[-.92,1.10,.2],30,[-.82,1.12,1.1],[-.92,1.12,.2],29],
 [25.85,'umb',[.36,1.62,2.95],[.54,1.72,.7],38,[.38,1.62,2.8],[.54,1.74,.7],37],
 [27.2,'gaze',[.25,1.66,2.6],[.50,1.68,.7],38,[.28,1.68,2.15],[.43,1.72,.7],36],
 [28.55,'scythe',[-.85,1.50,1.5],[-1.15,1.28,-1.6],44,[-.95,1.45,.95],[-1.18,1.30,-1.6],43],
 [30.1,'nora',[-.75,1.5,1.35],[-.60,1.36,-.6],38,[-.70,1.5,1.2],[-.58,1.38,-.6],37],
 [31.45,'jack',[-.66,1.42,2.75],[-.84,1.20,.2],37,[-.70,1.38,2.5],[-.88,1.17,.2],36],
 [32.7,'hug',[.25,1.45,3.4],[.56,1.55,.7],43,[.40,1.5,2.9],[.56,1.62,.7],41],
 [35.85,'stamp',[-.05,2.05,.60],[-.05,.94,.19],46,[-.05,1.96,.50],[-.05,.94,.18],45],
 [37.0,'bye',[.02,1.60,4.0],[.18,1.42,.1],44,[.05,1.58,3.7],[.22,1.45,.1],43],
 [38.35,'list',[.0,1.46,3.15],[.0,1.40,1.6],38,[.0,1.45,2.95],[.0,1.40,1.6],37],
 [39.65,'leave',[.05,1.45,-.3],[.0,1.30,5.6],38,[.05,1.42,.1],[.0,1.35,5.6],37],
 [41.05,'nora',[-.55,1.48,1.7],[-.55,1.36,-.6],38,[-.55,1.52,.75],[-.55,1.46,-.6],32],
 [43.1,'box',[.10,2.0,-.35],[0,2.18,-2.2],36,[.05,2.1,-.85],[0,2.2,-2.2],34],
 [44.2,'pip',[-.80,1.30,1.45],[-.90,1.20,.2],31,[-.82,1.28,1.25],[-.90,1.20,.2],30],
 [46.2,'disp',[.0,2.6,.75],[.10,2.86,-1],29,[.03,2.62,.6],[.10,2.87,-1],28],
 [46.95,'nora',[-.30,1.50,1.75],[-.52,1.36,-.7],38,[-.40,1.50,1.2],[-.53,1.40,-.7],35]];
const WHIP=new Set([1.0,2.45,5.4,8.35,19.35,28.55,32.7,37.0,39.65,46.95]);
const drawForm=(t)=>{const f=[['NAME','Death',12.5],['FIRST NAME','just Death',14.3],['LOST ITEM','scythe',17.15],['COLOR','black (scary)',18.0]],w=f.map(([a,b,s],i)=>b.slice(0,Math.max(0,i<2?(t>s?99:0):Math.floor((t-s)/(i==2?.85:1.0)*b.length)))),st=t>=36.3,k=w.join('|')+st;if(k==FORM.last)return;FORM.last=k;const g=FORM.g;g.fillStyle='#fdfaf0';g.fillRect(0,0,840,1120);g.fillStyle='#a5302a';g.fillRect(0,0,840,130);g.fillStyle='#fff';g.font='800 62px DejaVu Sans';g.textAlign='center';g.fillText('LOST ITEM FORM',420,88);g.textAlign='left';f.forEach(([a],i)=>{const y=215+i*205;g.fillStyle='#777';g.font='700 38px DejaVu Sans';g.fillText(a,60,y);g.strokeStyle='#999';g.lineWidth=4;g.beginPath();g.moveTo(60,y+118);g.lineTo(780,y+118);g.stroke();g.fillStyle='#2b2a6a';g.font='700 112px Caveat';g.fillText(w[i],72,y+102)});g.fillStyle='#999';g.font='600 28px DejaVu Sans';g.fillText('We are not responsible for curses.',60,1060);if(st){g.save();g.translate(430,640);g.rotate(-.22);g.strokeStyle=g.fillStyle='rgba(30,140,70,.88)';g.lineWidth=16;g.strokeRect(-270,-95,540,190);g.font='800 136px DejaVu Sans';g.textAlign='center';g.fillText('FOUND',0,50);g.restore()}FORM.t.needsUpdate=true};
const ov=document.createElement('canvas');ov.width=W;ov.height=1920;const og=ov.getContext('2d');
window.frame=n=>{const t=n/30+.0001;let i=0;while(i+1<SH.length&&SH[i+1][0]<=t+.0002)i++;const S0=SH[i],nm=S0[1],a0=S0[0],a1=SH[i+1]?SH[i+1][0]:E.D,k=cl((t-a0)/(a1-a0)),u=t-a0;
 let C=mv(S0[2],S0[5],sm(k)*.6+k*.4),L=mv(S0[3],S0[6],k),fov=mix(S0[4],S0[7],k),ex=1.12,roll=0,sh=0;{const z={nora:1.36,death:1.4,gaze:1.3,hero:1.3,pip:1.3,disp:1.45,hug:1.12}[nm];if(z)C=C.map((v,j)=>L[j]+(v-L[j])*z)}
 const mth=w=>E.mouth[w][n]||0;const bl=(o,p)=>((n+o)%p)<4;
 // ---- Nora
 let nm0='bored',lx=t>5&&t<41?2.5:0;if(t>=30.1&&t<31.45)nm0='smile';if(t>=42.0&&t<44.2)nm0='wide';if(t>=41.05&&t<42)lx=0;if(nm0!='wide'&&t<48.4&&bl(20,88))nm0='blink';
 N.g.position.set(-.55,.12+Math.sin(t*2.2)*.004,-.72);N.g.rotation.y=nm=='over'?.5:i<2||t>40.9?.06:.22;
 N.seq([[-1,'idle',.8],[1.0,'talk',.8],[2.4,'idle',.8],[5.6,'talk',.9],[6.9,'idle',.8],[21.3,'talk',.9],[22.4,'idle',.8],[30.1,'emote-no',.7],[31.4,'idle',.8],[41.4,'idle',.5],[46.95,'talk',.8]],t);
 if(t>1&&t<2.5||t>46.9){const q=t>46.9?back((t-47)/.3):back((t-1.05)/.3);N.rot('arm-right',[1,0,0],-2.5*q);N.rot('arm-right',[0,0,1],-.25*q)}
 if(nm=='nora'&&t>30&&t<31.5)for(const[b,d]of[['arm-left',1],['arm-right',-1]]){const q=back(u/.3);N.rot(b,[1,0,0],-.7*q);N.rot(b,[0,0,1],d*.75*q)}
 if(t>5.4&&t<7.1){N.rot('arm-left',[1,0,0],-1.25*io(t,5.5,5.9))}
 if(t>42.0&&t<44)N.rot('head',[1,0,0],-.10*io(t,42,42.2));else if(t<42&&t>39.6)N.rot('head',[1,0,0],.16);
 N.F.material.map=setFace('N',S.nora,nm0,mth('N'),lx);
 N.g.visible=nm!='scythe';
 // ---- Death
 let dm='shy',dl=t<27.2?-2.5:0;if(nm=='gaze'||nm=='scythe')dm=u<.35&&nm=='gaze'?'shy':'dot';if(t>=32.7)dm='happy';if(nm=='hero')dm='dot',dl=0;if(t>=20.4&&t<21.2)dm='shy';if(nm=='umb')dl=t<25?3:-3;if(dm=='shy'&&bl(50,76))dm='blink';
 let dp=[.56,.03,.70],dr=-.32;if(nm=='two'||nm=='bye')dr=-.42;if(t<8.35){const z=t<4.05?mix(7.2,6.3,io(t,2.9,4.0)):mix(5.2,2.75,cl((t-7.0)/1.4));dp=[mix(0,.45,io(t,7.4,8.4)),.05,z];dr=Math.PI}if(nm=='over'){dr=Math.PI+.55;dp=[.55,.03,1.2]}if(nm=='scythe'){dp=[.9,0,3]}if(nm=='leave'){dp=[.1,.05,mix(3.5,7.2,Math.pow(k,1.1))];dr=u>.55&&u<1.05?Math.PI:0;dr=mix(0,Math.PI,io(u,.35,.55)-io(u,.95,1.15))}if(t>41.05)dp=[0,0,30];if(nm=='hug')dr=-.2+Math.sin(u*5)*.35;if(nm=='gaze')dr=mix(-.32,-.62,io(u,.2,.45));
 D.g.position.set(dp[0],dp[1]+Math.sin(t*3)*.025+(nm=='hug'?Math.abs(Math.sin(u*6))*.07:0)+(nm=='gaze'?Math.max(0,.10-Math.pow((u-.45)*3,2)*.10):0),dp[2]);D.g.rotation.y=dr;D.g.rotation.z=Math.sin(t*1.7)*.018;
 const sc=nm=='form'||nm=='stamp'||nm=='list';D.g.visible=!sc&&nm!='scythe';
 D.seq([[-1,'idle',.7],[8.35,'wave',1],[9.6,'talk',.9],[11.5,'idle',.8],[14.1,'talk',.7],[15.9,'idle',.8],[19.35,'talk',1],[21,'idle',.8],[37.0,'wave',1.2],[38.3,'idle',1],[39.65,'wave',1.3]],t);
 const UM=t>=22.4&&t<28.5||nm=='leave',SY=t>=32.7&&t<38.3||nm=='leave';
 if(nm=='hero'){const q=io(u,.1,.5)*(1-io(u,1.1,1.5));for(const[b,d]of[['arm-left',1],['arm-right',-1]]){D.rot(b,[0,0,1],d*1.35*q);D.rot(b,[1,0,0],-.7*q)}}
 if(t>=11.6&&t<17){for(const[b,d]of[['arm-left',1],['arm-right',-1]]){D.rot(b,[1,0,0],-1.05);D.rot(b,[0,0,1],-d*.55+Math.sin(t*7+d)*.05)}}
 let up=0;if(UM){up=nm=='leave'?1:back((t-22.5)/.25);D.rot('arm-left',[1,0,0],-1.25);D.rot('arm-left',[0,0,1],-.15);if(t<28.5&&t>24)D.rot('arm-right',[1,0,0],-.9),D.rot('arm-right',[0,0,1],.5)}
 if(nm=='hug'){for(const[b,d]of[['arm-left',1],['arm-right',-1]]){D.rot(b,[1,0,0],-1.30);D.rot(b,[0,1,0],d>0?.10:1.02)}D.rot('head',[0,0,1],-.16+Math.sin(u*5)*.05)}
 if(nm=='bye')D.rot('arm-left',[1,0,0],-1.2);
 D.F.material.map=setFace('D',S.death,dm,mth('D'),dl);
 const hp=(p,h)=>p[h].getWorldPosition(new V3());
 U.visible=UM&&D.g.visible;if(U.visible){const h=hp(D,'HL');U.position.set(h.x+.03,h.y+.03,h.z+(nm=='leave'?0:.02));U.rotation.set(-.08+Math.sin(t*2)*.02,t*.0+dr+.4,nm=='leave'?.05:.10);const o=Math.max(.02,up);U.scale.set(U.S*(.15+.85*o),U.S*(.8+.2*o),U.S*(.15+.85*o))}
 // scythe
 if(SY){const c=D.g.position,h=nm=='hug'?null:hp(D,nm=='leave'?'HR':'HL');if(h)SC.position.set(h.x+(nm=='leave'?0:.50),h.y-.55,h.z+.02);else{const f=new V3(.0,0,.50).applyAxisAngle(new V3(0,1,0),dr);SC.position.set(c.x+f.x+.50,c.y+.66,c.z+f.z)}SC.rotation.set(0,nm=='leave'||nm=='hug'?0:Math.PI+dr*.4,nm=='hug'?-.14+Math.sin(u*5)*.08:-.04);SC.visible=D.g.visible}else{SC.position.set(-1.22,.0,-1.62);SC.rotation.set(0,.3,.08);SC.visible=t<31.45}
 // jacket
 JK.visible=true;JK.scale.setScalar(1);if(t<31.45){JK.position.set(-1.22,1.12,-1.45);JK.rotation.set(0,.25,.06);}else{const q=cl((t-31.55)/.5),e=q;JK.position.set(mix(-1.9,-.92,e),mix(1.7,TB+.285,e)+Math.sin(e*3.14)*.35,mix(-1.0,.24,e));JK.rotation.set(mix(-3,0,e),mix(4,.12,e),mix(2,0,e));JK.scale.set(1.12,1.0,mix(1,2.3,e));if(t>=32.05&&t<32.75){const w=Math.exp(-(t-32.05)*4)*Math.sin((t-32.05)*26);JK.scale.set(1.12*(1+w*.2),1-w*.2,2.3);JK.position.y=TB+.285*(1-w*.2);JK.rotation.set(0,.10+Math.sin(t*34)*.05,Math.sin(t*41)*.05)}else if(t>=32.75){JK.scale.set(.8,.8,.7);JK.position.set(-1.38,TB+.06,.12);JK.rotation.set(-1.5708,0,.35)}}
 JK.visible=!(nm=='stamp'||nm=='form');MUG.visible=!(t>=31.95&&t<32.75||nm=='scythe'||nm=='stamp'||nm=='form'||nm=='list');
 // ---- Pip
 {let y=TB-.02,x=-.92,z=.22,sc=1,nx=1,an='Idle',sp=1,sq=0;if(t<2.45){}else if(t<8.4){an='Scared';sp=1.6;x+=Math.sin(t*55)*.006;if(t>5.0){}}
  if(t<5.05){z=t<2.46?.42:.30;x=t<2.46?-.95:-.56+Math.sin(t*55)*.006;if(t>4.75){const q=(t-4.75)/.3;y+=Math.sin(q*3.14)*.15;z=mix(.30,.22,q);x=mix(-.56,-.92,q)}}else if(t<31.45){sc=.74;nx=mix(.78,1,io(t,24.3,24.5));if(t>30)nx=.78,y-=0;y=TB-.045+(io(t,24.3,24.5)-io(t,29,29.5))*.07;an=t<24?'Scared':'Idle';sq=Math.exp(-(t-5.05)*6)*Math.sin((t-5.05)*25)*.3}else if(t<44.0){sc=.74;nx=.78;y=TB-.03}else{sc=.76;nx=mix(.78,1,io(t,44.3,44.5));y=TB+mix(-.05,.035,back((t-44.3)/.25));an='Scared';x+=Math.sin(t*50)*.004}
  const tk=mth('P');P.g.position.set(x,y-.10+Math.sin(t*4)*.008,z);P.g.scale.set(P.S*sc*nx*(1+sq-tk*.025),P.S*sc*(1-sq+tk*.05),P.S*sc*nx);P.g.rotation.y=nm=='pip'?.12:t<9?.5:.55;P.pose(an,t*sp);P.g.visible=!(t>=31.95&&t<32.75||sc&&(nm=='scythe'||nm=='stamp'||nm=='form'||nm=='list'))}
 // form, pen, hand, stamp
 drawForm(t);FORM.m.visible=t>5.9;const inF=nm=='form';HAND.visible=PEN.visible=inF;if(inF){const row=t<18.0?2:3,s0=row==2?17.15:18.0,du=row==2?.85:1.0,q=cl((t-s0)/du),px=-.05-.225+(.05+q*(row==2?.21:.36))*1,pz=.12-.30+(215+row*205+75)/1120*.60;const jz=Math.sin(t*38)*.008;PEN.position.set(px,TB+.01,pz+jz);PEN.rotation.set(.5,0,-.5);HAND.position.set(px+.09,TB+.03,pz+.06+jz);HAND.rotation.set(0,.25,0)}
 STAMP.visible=nm=='stamp';if(STAMP.visible){const q=t<36.3?Math.pow(cl((t-35.95)/.35),3):1-io(t,36.45,36.8);STAMP.position.set(-.04,TB+.01+(1-q)*.55,.10-(1-q)*.12);STAMP.rotation.set(-(1-q)*.3,.2,0);if(t>=36.3)sh=.03*Math.exp(-(t-36.3)*9)}
 LIST.visible=nm=='list';if(LIST.visible){LIST.position.set(0,1.50+Math.sin(t*3)*.006-(1-back(u/.25))*.3,1.6);LIST.rotation.set(-.06,Math.sin(t*2)*.04,.02)}
 // doors, zombies
 const op=t<8.4?back((t-2.55)/.55)*1.5:nm=='leave'?1.5*(1-io(t,40.65,40.9)):0;DL.rotation.y=-op;DR.rotation.y=op;const rev=nm=='door'||nm=='glide'||nm=='leave';ZM.visible=rev;if(rev){zmx.setTime(t*(nm=='door'?2.5:1));ZM.rotation.y=-1.15;ZM.position.x=nm=='door'?1.15:1.75}
 // box
 {const kn=[43.15,43.45,43.75,46.05];let q=0;for(const x of kn)if(t>=x)q+=Math.exp(-(t-x)*14);for(const[o,p]of BX){o.position.set(p.x+Math.sin(t*90)*.018*q,p.y+Math.abs(Math.sin(t*70))*.03*q,p.z+.03*q)}sh+=nm=='box'?.012*q:0;LT.bx=q}
 DISP['666'].visible=t<46.4;DISP['667'].visible=t>=46.4;
 // lights
 const fl=(t>2.5&&t<3.3||t>43&&t<44.1)?(rnd(Math.floor(t*17))>.45?1:.35):1;ex*=mix(.55,1,fl);if(nm=='disp'&&t<1)ex*=rnd(Math.floor(t*20))>.2?1:.6;
 K1.position.set(-.9,3.5,2.2);K1.target.position.set(-.1,.7,-.4);if(rev){K1.position.set(-.5,2.3,.2);K1.target.position.set(.05,1.25,4.5);K1.intensity=nm=='door'?7:17;K2.position.set(0,2.6,8.6);K2.target.position.set(0,.6,1.5);K2.color.set('#9fc0ff');K2.intensity=70;LT.h.intensity=nm=='door'?3.5:6}else if(nm=='list'){K1.intensity=12;K2.position.set(1.5,2.6,4);K2.target.position.set(0,1.4,1.6);K2.color.set('#ffe9cc');K2.intensity=10;LT.h.intensity=2}else{K1.intensity=nm=='form'||nm=='stamp'?15:27;K2.position.set(2.7,3,3.4);K2.target.position.set(.5,.9,.4);K2.color.set('#b4c6ff');K2.intensity=nm=='umb'||nm=='hug'||nm=='death'||nm=='gaze'||nm=='hero'?34:26;LT.h.intensity=3}
 if(nm=='scythe'){K1.intensity=20;LAMP.position.set(-1.1,1.9,-.9);LAMP.color.set('#ffe08a');LAMP.intensity=3.5*io(u,.1,.4)}else{LAMP.position.set(.1,2.7,-.7);LAMP.color.set('#ff5a40');LAMP.intensity=1.6}
 // fog, particles
 FOG.forEach((m,j)=>{const on=rev;m.visible=on;if(on){const q=(rnd(j)+t*.12)%1;m.position.set((rnd(j+9)-.5)*2.4,.15+rnd(j+5)*.35,mix(6.6,2.6,q));m.material.opacity=.20*Math.sin(q*3.14)*cl((t-2.6)*2);m.scale.setScalar(1.1+q*1.4)}});
 FX.forEach((m,j)=>{m.visible=false;if(nm=='hug'){const q=(rnd(j*3)+u*.55)%1;m.visible=u>q*.5;m.position.set(.56+(rnd(j+2)-.5)*1.3,1.0+q*1.3+rnd(j)*.3,.9+rnd(j+7)*.4);m.scale.setScalar((j<14?.13:.05)*Math.sin(q*3.14));m.material.opacity=1}else if(nm=='scythe'&&j>=14||nm=='stamp'&&j>=14&&t>36.3){const s=nm=='scythe',q=s?(rnd(j)+u*.9)%1:cl((t-36.3)*3);m.visible=true;const an=j*2.4;s?m.position.set(-1.2+Math.cos(an)*.5,1.2+Math.sin(an)*.7,-1.2):m.position.set(-.05+Math.cos(an)*(.1+q*.25),TB+.06,.12+Math.sin(an)*(.1+q*.2));m.scale.setScalar((s?.10:.05)*Math.sin(q*3.14));m.material.opacity=1}});
 {const a=PT.geometry.attributes.position;for(let j=0;j<90;j++)a.setXYZ(j,(rnd(j)-.5)*4+Math.sin(t*.4+j)*.1,.3+((rnd(j+50)*3+t*.05)%3),mix(-2,3.4,rnd(j+20))+Math.cos(t*.3+j)*.1);a.needsUpdate=true}
 // camera extras
 if(nm=='gaze'&&u>.3)sh+=.006;if(nm=='jack'&&t>32.05)sh+=.02*Math.exp(-(t-32.05)*9);if(nm=='glide')sh+=.018*Math.exp(-((u*2.2)%1)*7);if(nm=='door')sh+=.012*Math.exp(-Math.abs(u-.5)*5);if(nm=='scythe'&&u<.3)fov+=10*(1-u/.3);if(nm=='disp')fov+=t<1?6*(1-sm(u/.3)):0;if(nm=='umb'&&t<24){fov+=4*Math.exp(-Math.pow((t-22.6)*7,2));sh+=.012*Math.exp(-Math.abs(t-22.55)*9)}
 C=C.map((v,j)=>v+Math.sin(t*.9+j*2)*.008+(sh?(rnd(n*3+j)-.5)*2*sh:0));
 let wh=0;const nx=SH[i+1];if(nx&&WHIP.has(nx[0])&&nx[0]-t<.1){const q=1-(nx[0]-t)/.1;wh=q*.03;L[0]+=q*.5}if(WHIP.has(a0)&&u<.13){const q=1-u/.13;wh=q*.034;L[0]-=q*.45}fin.uniforms.wh.value=wh;
 draw(C,L,fov,ex,roll+Math.sin(t*.7)*.006);
 // overlay
 og.drawImage(r.domElement,0,0);const sb=E.subs.find(q=>t>=q.a&&t<q.b);if(sb){const q=cl((t-sb.a)/.12),z=(sb.big?150:96)*(.75+.25*back(q)),col={N:'#ffd84a',D:'#d9c2ff',P:'#a8e6ff'}[sb.k];og.save();og.translate(W/2-20,1400);og.textAlign='center';og.textBaseline='middle';og.lineJoin='round';let f=z;og.font=`800 ${f}px DejaVu Sans`;const w=og.measureText(sb.t).width;if(w>760)f*=760/w,og.font=`800 ${f}px DejaVu Sans`;og.lineWidth=f*.24;og.strokeStyle='#120e1a';og.strokeText(sb.t,0,0);og.fillStyle=sb.k=='N'&&!sb.big?'#fff':col;og.fillText(sb.t,0,0);og.restore()}
 return ov.toDataURL('image/jpeg',.95)};
const pr=window.prep;window.prep=async()=>{await pr();U.S=U.scale.x;P.S=P.g.scale.x;SC.off=0};
