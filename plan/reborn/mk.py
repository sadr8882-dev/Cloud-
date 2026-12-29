S=open('scene.js').read().split('\nconst LOOK=[')[0]
def r(a,b,n=1):
    global S
    assert S.count(a)==n,(S.count(a),a[:80]);S=S.replace(a,b)
r("'bp1','ha2'].map(load)","'bp1','ct1','sw1'].map(load)")
# taped shoe can fly off
r("const f=put=>{hairDo(put,'#4a3020',{wet,s:3,sh:.055});","const SH=[];const f=put0=>{const put=(...a)=>{const q=put0(...a);if(a[0]=='leg-left'&&a[4]*1&&a[4]<.2)SH.push(q);return q};hairDo(put,'#4a3020',{wet,s:3,sh:.055});")
r("P.B['arm-left'].position.x+=0;return P}","P.SH=SH;return P}")
# different hair styles
r("const kidP=i=>{const f=put=>{hairDo(put,['#1c1614','#17100e','#b8863a','#2b1d1a','#6a3a20','#241c22'][i],{s:i+11});","""const HC=['#1c1614','#17100e','#b8863a','#2b1d1a','#6a3a20','#241c22','#5a3418'];
const hairK=(put,i)=>{const c=HC[i],h=std(c,{roughness:.6}),h2=std(new T.Color(c).multiplyScalar(.72),{roughness:.6}),back=(H=.4)=>{put('head',rb(.61,H,.14,.05),h2,0,1.7-H/2,-.26);for(const d of[-1,1])put('head',rb(.08,.2,.42,.035),h,d*.295,1.63,-.08)};
 if(i==0){put('head',rb(.61,.10,.61,.045),h,0,1.72,0);put('head',rb(.59,.2,.1,.04),h2,0,1.63,-.27);for(let k=0;k<16;k++)put('head',rb(.15,.22,.15,.05),k%2?h:h2,(k%4-1.5)*.15,1.80+.04*h3(k,2),(Math.floor(k/4)-1.5)*.15,(h3(k,3)-.5)*.6,h3(k,4),(h3(k,5)-.5)*.6)}
 else if(i==1){for(let k=0;k<46;k++){const a=k*2.4,q=Math.sqrt(k/46)*.30;put('head',rb(.17,.17,.17,.075),k%2?h:h2,Math.cos(a)*q,1.86-q*q*1.5,Math.sin(a)*q-.02,k,k*2,0)}for(let k=0;k<14;k++)put('head',rb(.17,.17,.17,.075),h2,(k%5-2)*.14,1.62-.14*Math.floor(k/5),-.29,k,k,0)}
 else if(i==2){put('head',rb(.63,.16,.63,.07),h,0,1.72,0);back(.74);for(const d of[-1,1])put('head',rb(.1,.6,.2,.045),h2,d*.305,1.42,.04);put('head',rb(.36,.12,.1,.04),h,-.13,1.65,.29,0,0,.22);put('head',rb(.28,.12,.1,.04),h2,.17,1.66,.29,0,0,-.3)}
 else if(i==3){put('head',rb(.64,.15,.64,.06),std('#b8402e',{roughness:.9}),0,1.73,0);put('head',rb(.56,.035,.30,.015),std('#9a3022'),0,1.67,.42,.12);back(.3)}
 else if(i==4){put('head',rb(.63,.17,.63,.07),h,0,1.72,0);back(.42);for(const d of[-1,1])put('head',rb(.24,.24,.24,.1),h2,d*.30,1.90,-.06);for(let k=0;k<4;k++)put('head',rb(.17,.15,.09,.035),k%2?h:h2,(k-1.5)*.155,1.64,.285)}
 else if(i==5){put('head',rb(.60,.10,.60,.045),h,0,1.73,0);back(.24);for(let k=0;k<5;k++)put('head',rb(.52,.10,.13,.045),k%2?h:h2,.02,1.80+.025*k,.24-k*.12,-.35)}
 else{put('head',rb(.62,.2,.62,.085),h,0,1.73,0);back(.5);for(let k=0;k<5;k++)put('head',rb(.14,.17,.09,.04),k%2?h:h2,(k-2)*.125,1.62,.285)}};
const kidP=i=>{const f=put=>{hairK(put,i);""")
r("'#7a5a8a','#c8c8cc'][i]);put","'#7a5a8a','#c8c8cc','#d8923a'][i]);put");r("['joy','joy','calm','joy','calm','joy'][i],[2,3,0,2,0,3][i]","['joy','joy','calm','joy','calm','joy','sad'][i],[2,3,0,2,0,3,0][i]")
# broken phone
r("const phone=()=>{","const phone=(br)=>{");r("g.beginPath();g.roundRect(i%2?46:10,18+i*40,76,28,12);g.fill()}","g.beginPath();g.roundRect(i%2?46:10,18+i*40,76,28,12);g.fill()}if(br){g.fillStyle='rgba(6,8,16,.82)';g.fillRect(0,0,132,270);g.strokeStyle='#e8f2ff';for(let k=0;k<16;k++){const a=k*.393+h3(k,1)*.2;let x=52,y=88;g.lineWidth=2.4;g.beginPath();g.moveTo(x,y);for(let q=0;q<6;q++){x+=Math.cos(a+(h3(k,q)-.5)*.9)*38;y+=Math.sin(a+(h3(k,q)-.5)*.9)*38;g.lineTo(x,y)}g.stroke()}for(let q=1;q<4;q++){g.beginPath();for(let k=0;k<=12;k++){const a=k*.5236,R=q*24*(.8+.4*h3(k%12,q));g.lineTo(52+Math.cos(a)*R,88+Math.sin(a)*R)}g.stroke()}}")
# reborn Noah: plain white tunic and trousers, bare feet
r("const lily=()=>{","""const noahR=()=>{const f=put=>{hairDo(put,'#4a3020',{s:3,sh:.055});const w=std('#f4efe6',{roughness:.95}),w2=std('#e4dccf',{roughness:.95});
  put('torso',rb(.70,.50,.46,.12),w,0,.86,.02);put('torso',rb(.76,.26,.52,.10),w,0,.60,.02);for(let i=0;i<6;i++)put('torso',rb(.05,.46,.04,.018),w2,(i-2.5)*.105,.74,.245,0,0,(i-2.5)*.05);put('torso',rb(.20,.05,.03,.012),w2,-.06,1.09,.225,0,0,-.5);put('torso',rb(.20,.05,.03,.012),w2,.06,1.09,.225,0,0,.5);
  for(const d of[-1,1]){put('arm-'+(d>0?'left':'right'),rb(.32,.40,.32,.07),w,d*.375,1.0,0);const L='leg-'+(d>0?'left':'right');put(L,rb(.30,.42,.34,.06),w,d*.14,.38,0);put(L,rb(.24,.10,.36,.045),std('#e6b18c'),d*.135,.065,.05);for(let i=0;i<4;i++)put(L,rb(.05,.05,.06,.022),std('#e0a883'),d*.135+(i-1.5)*.055,.045,.235)}
  put('head',rb(.42,.12,.34,.055),std('#e6b18c'),0,1.145,.03)};f.kind='linen';return mkP(S.kid(S.REB),f)};
const lily=()=>{""")
r("X.kids=[0,1,2,3,4,5].map(kidP)","X.kids=[0,1,2,3,4,5,6].map(kidP);X.noR=noahR();X.pb=phone(1);X.sw=prop('sw1',.34,0,0,0,0,{by:'z',mid:1});X.shoe=new T.Group();for(const[w,h,d,y,z,c]of[[.25,.12,.38,.0,0,'#9a9284'],[.255,.04,.40,-.057,0,'#d8d2c4'],[.262,.05,.392,.015,0,'#b9bcc0']]){const q=new T.Mesh(rb(w,h,d,.02),std(c));q.position.set(0,y,z);q.castShadow=true;X.shoe.add(q)}add(X.shoe);X.eye=[-1,1].map(()=>add(glow('#ffd070',.5,3)))")
r("{tint:'#6a5a48'})","{flat:'#5a4a3a'})")
# canteen
r(" // ======== heaven\n",""" // ======== canteen
 X.cant=group(()=>{const wall=std('#b9b4a6',{roughness:.9}),tl=std('#5f7f80',{roughness:.5});const fl=new T.Mesh(new T.PlaneGeometry(16,24).rotateX(-PI/2),X.floorM);fl.receiveShadow=true;add(fl);box(16,.1,24,std('#d8ccb8'),0,3.6,0);
  box(.2,3.6,24,wall,-7.6,1.8,0);box(.22,1.1,24,tl,-7.58,.55,0);box(16,3.6,.2,wall,0,1.8,-8);box(16,1.1,.22,tl,0,.55,-7.98);box(16,3.6,.2,wall,0,1.8,9.5);
  // serving counter with trays on the far left wall
  box(1.1,1.0,7,std('#8a9094',{metalness:.5,roughness:.35}),-6.6,.5,-1.5,.03);box(1.2,.06,7.1,std('#c8ccd0',{metalness:.7,roughness:.25}),-6.6,1.03,-1.5,.02);for(let i=0;i<6;i++){box(.6,.08,.8,std('#a8acb0',{metalness:.6,roughness:.3}),-6.6,1.1,-4.3+i*1.1,.02);for(let k=0;k<6;k++)box(.2,.1,.2,std(['#c8682a','#7a9a3a','#e8c86a'][i%3]),-6.6+(k%2-.5)*.26,1.15,-4.3+i*1.1+(Math.floor(k/2)-1)*.23,.06)}
  const mn=add(new T.Mesh(new T.PlaneGeometry(3.6,1.0),new T.MeshBasicMaterial({map:tex(card(720,200,g=>{g.fillStyle='#22302c';g.fillRect(0,0,720,200);g.fillStyle='#f4ecd8';g.font='bold 74px Caladea,serif';g.textAlign='center';g.fillText('LUNCH',360,86);g.font='36px Caladea,serif';g.fillText('soup   ·   pasta   ·   fruit',360,150)})),color:new T.Color(1.1,1.05,.95)})));mn.rotation.y=PI/2;mn.position.set(-7.46,2.5,-1.5);
  // windows on +z.. right wall
  box(.25,.95,24,tl,7.55,.47,0);box(.25,.5,24,wall,7.55,3.35,0);for(let i=0;i<9;i++)box(.25,2.2,.4,wall,7.55,2.0,-9+i*2.4);const sk=new T.Mesh(new T.PlaneGeometry(40,9),bas('#ffe2b4',1.25));sk.rotation.y=-PI/2;sk.position.set(10,3,0);add(sk);
  for(let i=0;i<6;i++){box(.3,.06,2,std('#eee'),(i%2-.5)*6,3.5,-5+Math.floor(i/2)*4.4);const q=add(new T.Mesh(rb(.2,.04,1.9,.015),bas('#fff1dc',2.2)));q.position.set((i%2-.5)*6,3.45,-5+Math.floor(i/2)*4.4)}
  X.tb=[];for(const[x,z]of[[0,0],[-3.9,-1.0],[-.6,-4.0],[-4.6,-4.8],[-4.2,2.9]]){const t=prop('ct1',.80,x,0,z);t.scale.z*=1.22;for(let k=0;k<3;k++)if(x||z){box(.42,.03,.30,std(['#b8543a','#4a7a8a','#c8a04a'][k]),x-1.2+k*1.1,.82,z+(k%2-.5)*.3,.012);box(.14,.07,.14,std('#e8d8b0'),x-1.25+k*1.1,.86,z+(k%2-.5)*.3,.05)}}
  box(.46,.03,.32,std('#5a7a8a'),1.35,.82,.27,.012)});
 // ======== heaven
""")
r("const fl=new T.Mesh(new T.PlaneGeometry(5.2,60).rotateX(-PI/2),wet(","const fl=new T.Mesh(new T.PlaneGeometry(5.2,60).rotateX(-PI/2),X.floorM=wet(")
# cloud seat
r("  X.pf=puffs(240);","  X.seat=group(()=>{const G=[];for(let i=0;i<34;i++){const a=i*2.4,q=Math.sqrt(i/34)*1.25,R=.34+.16*h3(i,2)-q*.10;const g=ico(R,4);g.scale(1.15,.8,1.15);g.translate(Math.cos(a)*q,-.22-q*q*.30,Math.sin(a)*q);G.push(g)}const g=MG(G);g.computeVertexNormals();const m=new T.Mesh(g,new T.MeshStandardMaterial({color:'#fff6ea',roughness:1,emissive:'#8a6a78',emissiveIntensity:.35}));m.receiveShadow=true;add(m)});\n  X.pf=puffs(240);")
r("const src=M.ci2,C=V(34,-3,0);","const src=M.ci2,C=V(34,-3,0);{const PT={'shop4':[[36,108,216,122,'#2d5a50','MARKET',40]],'shop1a':[[20,22,470,114,'#ded6c4','DELI',86]],'shop6':[[70,250,130,115,'#5a5a60','',0],[232,308,100,80,'#6a4a1c','',0]]},done={};src.traverse(m=>{if(!m.isMesh||!m.material.map)return;const q=m.material.name.replace(/[._]/g,''),k=/^shop401/.test(q)?'shop4':/^shop1007|^shop3glass002/.test(q)?'shop1a':/^shop6/.test(q)?'shop6':0;if(!k)return;const o=m.material.map;if(!done[k]){const im=o.image,c=card(im.width,im.height,g=>{g.drawImage(im,0,0);for(const[x,y,w,h,f,t,z]of PT[k]){g.fillStyle=f;g.fillRect(x,y,w,h);if(t){g.fillStyle='#f6eeda';g.font='bold '+z+'px Caladea,serif';g.textAlign='center';g.textBaseline='middle';g.fillText(t,x+w/2,y+h/2)}}});const t=tf(c);t.wrapS=o.wrapS;t.wrapT=o.wrapT;done[k]=t}m.material.map=done[k];if(m.material.emissiveMap)m.material.emissiveMap=done[k]});X.pt=Object.keys(done)}")
# calmer reflections on the school floor
r("k0:'.7',k1:'.75',mx:1,key:'floor'","k0:'.5',k1:'.55',mx:.7,key:'floor'")
r("mix(vec3(.50,.43,.33),vec3(.30,.27,.23),ck)*(.75+.4*n2)","mix(vec3(.36,.31,.25),vec3(.21,.19,.17),ck)*(.75+.4*n2)")
open('base.js','w').write(S)
k=open('skins.js').read()
if "'smile'" not in k:
    def q(a,b,n=1):
        global k
        assert k.count(a)==n,(k.count(a),a[:70]);k=k.replace(a,b)
    q("if(mood=='blink'||mood=='joy'){","if(mood=='glow'){el(g,x,y,15,17,'#ffb84a');el(g,x,y,11,13,'#fff6d8');continue}if(mood=='blink'||mood=='joy'||mood=='rest'){")
    q("t=mad?-2.1:mood=='sad'||mood=='shy'?1:0;","t=mad?-2.1:mood=='sad'||mood=='shy'||mood=='cry'?1:mood=='smile'||mood=='rest'?.7:mood=='glow'?-1.2:0;")
    q("[[52,97],[64,103],[76,97]]:[[54,100]","[[52,97],[64,103],[76,97]]:mood=='smile'||mood=='rest'?[[49,96],[56,102],[64,104],[72,102],[79,96]]:mood=='cry'?[[53,103],[64,98],[75,103]]:[[54,100]")
    q("const O=(w,h,y)=>{","if(mood=='cry'||mood=='tear')for(const[x,y,q]of mood=='tear'?[[34,84,4.5]]:[[34,84,6],[31,104,7],[94,84,6],[97,106,7]]){el(g,x,y,q*.75,q,'#9adcff');el(g,x-1.4,y-1.6,1.4,1.6,'#fff')}const O=(w,h,y)=>{")
    q("mood=='smile'||mood=='rest'?.7","mood=='smile'||mood=='tear'||mood=='rest'?.7");q("mood=='smile'||mood=='rest'?[[49","mood=='smile'||mood=='tear'||mood=='rest'?[[49")
    k+="""export const REB=base({nb:1,skin:'#e6b18c',hair:'#4a3222',brow:'#3a2618',top:'#f4efe6',leg:'#f4efe6',shoe:'#e6b18c',long:1,btn:'#0000'},TEE('#f4efe6'));
KID.push(base({nb:1,skin:'#f0c8a4',hair:'#5a3418',brow:'#4a2a14',top:'#d8923a',leg:'#3a4a6a',shoe:'#e8e4dc',long:1,btn:'#0000'},TEE('#d8923a')));
"""
    open('skins.js','w').write(k)
S=open('base.js').read()
r("vec3(${o.mx||6}.)","vec3(float(${o.mx||6}))")
assert S.count("vec3(1.9,1.8,1.65)")==2
r("r0:'.4',r1:'.18'","r0:'.75',r1:'.5'")
S=S.replace("vec3(1.9,1.8,1.65)","vec3(1.45,1.36,1.24)").replace("vec3(.62,.66,1.0)","vec3(.48,.52,.86)").replace("vec3(.80,.82,1.10)","vec3(.60,.63,.95)")
open('base.js','w').write(S)
