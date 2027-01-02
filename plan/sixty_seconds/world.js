// ================= island, sea, sky, wave =================
const SD=V(-.20,.21,-.955).normalize(),YU={tt:{value:0},dw:{value:0},dk:{value:0},sl:{value:-.85},zf:{value:-900},hh:{value:20},ff:{value:-99},mi:{value:0},mt:MU.mt,mm:MU.mm,sk:{value:1}};
const SG=`uniform float tt,dw,dk,sl,zf,hh,ff,mi,sk;const vec3 SDR=vec3(${SD.x.toFixed(4)},${SD.y.toFixed(4)},${SD.z.toFixed(4)});
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.13+p.y*3.1);}float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float f4(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return s;}
float hg(vec2 p){float d=max(0.,-p.y);return -.12*d/(1.+.012*d)+.10*(f4(p*.35)-.47)*smoothstep(1.,6.,d);}
vec3 sky(vec3 d){float y=max(d.y,0.);vec3 S=mix(SDR,normalize(vec3(.12,.10,-.99)),dw);float c=max(0.,dot(d,S)),a=pow(max(0.,dot(normalize(vec3(d.x,.0,d.z)+1e-4),normalize(vec3(S.x,0.,S.z)))),2.);
 vec3 ze=mix(vec3(.10,.17,.42),vec3(.22,.36,.62),dw),md=mix(vec3(.46,.20,.36),vec3(.62,.52,.66),dw),ho=mix(mix(vec3(.66,.36,.40),vec3(1.02,.40,.13),a),mix(vec3(.80,.62,.66),vec3(1.3,.82,.60),a),dw);
 vec3 k=mix(ho,md,smoothstep(0.,.22,y));k=mix(k,ze,smoothstep(.12,.75,y));if(d.y>.0){vec2 q=d.xz/(y+.12);float n=f4(q*vec2(.55,1.5)+vec2(tt*.01,2.)),e=f4(q*vec2(1.3,3.2)+9.);float m=smoothstep(.46,.72,n*.72+e*.34)*smoothstep(.02,.16,y);k=mix(k,mix(vec3(.34,.20,.36),mix(vec3(1.25,.45,.26),vec3(1.35,.95,.85),dw),.25+.6*a+.3*e),m*.8);}
 k+=vec3(1.3,.50,.15)*(pow(c,12.)*.26+pow(c,120.)*1.1)*sk;k=mix(k,vec3(.10,.13,.19)*(.7+y),dk);return k;}`;
const SKF=SG+'varying vec3 d;void main(){vec3 D=normalize(d);vec3 k=sky(D);vec3 S=mix(SDR,normalize(vec3(.12,.10,-.99)),dw);k+=vec3(9.,5.6,2.6)*smoothstep(.9990,.9994,dot(D,S))*(1.-dk);gl_FragColor=vec4(k,1.);}';
const fogF='float fg=1.-exp(-pow(length(wp-cameraPosition)*FD,1.6));c=mix(c,sky(normalize(vec3(wp.x-cameraPosition.x,2.,wp.z-cameraPosition.z))),fg);';
const mkSky=()=>{const g=new T.SphereGeometry(900,48,32),m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:YU,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:SKF});X.sky=add(new T.Mesh(g,m));X.sky.frustumCulled=false;X.sky.renderOrder=-10;
 const q=new T.Scene();q.add(new T.Mesh(new T.SphereGeometry(50,32,24),m));const pm=new T.PMREMGenerator(r);const mk=(dw,dk)=>{YU.dw.value=dw;YU.dk.value=dk;return pm.fromScene(q,0,.1,100).texture};X.ev=[mk(0,0),mk(0,1),mk(1,0)];YU.dw.value=YU.dk.value=0};
// sea surface (also the flood on the square)
const mkSea=(o)=>{const m=new T.ShaderMaterial({uniforms:YU,transparent:true,vertexShader:'varying vec3 wp;void main(){wp=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}',fragmentShader:SG.replace('FD','')+`varying vec3 wp;uniform sampler2D mt;uniform mat4 mm;
void main(){vec3 v=normalize(cameraPosition-wp);float ds=length(cameraPosition-wp);vec2 p=wp.xz;float am=${o.fl?'1.5':'mix(1.,.34,dw)'}*mix(1.,.25,smoothstep(20.,160.,ds)),e=.06;
 #define HH(q) (f4(q*.55+vec2(tt*.35,tt*.5))*.5+f4(q*1.9-vec2(tt*.5,-tt*.3))*.18+f4(q*5.+vec2(tt*.9))*.05)
 float h0=HH(p);vec3 n=normalize(vec3(-(HH(p+vec2(e,0.))-h0)/e*am*.42,1.,-(HH(p+vec2(0.,e))-h0)/e*am*.42));
 vec3 R=reflect(-v,n);R.y=abs(R.y);float fr=.03+.97*pow(1.-max(0.,dot(n,v)),5.);vec3 deep=mix(vec3(.02,.13,.17),vec3(.03,.12,.18),dw)*mix(1.,.55,dk);
 float dp=${o.fl?'.6':'mix(wp.y-hg(p),3.,dw)'};if(dp<.0)discard;vec3 sh=mix(vec3(.30,.22,.14),deep,1.-exp(-dp*1.6));
 vec3 refl=sky(R);if(mi>.5){vec4 q=mm*vec4(wp,1.);vec2 u=q.xy/q.w+n.xz*.055;refl=min(texture2D(mt,clamp(u,.002,.998)).rgb,vec3(6.));fr=mix(.25,1.,fr);}
 vec3 c=mix(sh,refl,clamp(fr,0.,1.));vec3 S=mix(SDR,normalize(vec3(.12,.10,-.99)),dw);c+=vec3(3.2,1.9,.9)*pow(max(0.,dot(R,S)),260.)*(1.-dk)*(mi>.5?.4:1.);
 float fo=${o.fl?'smoothstep(.50,.72,f4(p*1.3+vec2(0.,-tt*2.2))*.8+f4(p*4.+vec2(0.,-tt*3.))*.35+.20*smoothstep(3.,.0,ff-p.y))':'smoothstep(.45,.0,dp-.12*f4(p*2.+tt*.3))*smoothstep(.35,.55,f4(p*3.+vec2(0.,tt*.6)))*(1.-dw)'};
 c=mix(c,vec3(.85,.80,.78)*mix(1.,.38,dk),fo*.85);${fogF.replace('FD',o.fl?'.0015':'.0032')}
 float al=${o.fl?'.93*smoothstep(0.,.5,ff-p.y+.9*(f4(vec2(p.x*.9,tt))-.5))':'smoothstep(0.,.10,dp)'};if(al<.01)discard;gl_FragColor=vec4(c,al);}`});const g=new T.PlaneGeometry(o.w,o.d,1,1);g.rotateX(-PI/2);const q=add(new T.Mesh(g,m));q.position.set(0,o.y||0,o.z);q.frustumCulled=false;q.renderOrder=o.fl?2:1;return q};
const mkWave=()=>{const nx=260,ny=90,g=new T.PlaneGeometry(1,1,nx,ny);const m=new T.ShaderMaterial({uniforms:YU,side:2,vertexShader:SG+`varying vec3 wp;varying vec2 q;varying float cr;
 vec3 W(vec2 s){float x=(s.x-.5);x=x*(.12+.88*abs(x)*2.)*1500.;float hv=hh*(.90+.26*f4(vec2(x*.035+3.,tt*.10)));float v=s.y,y,z;
  if(v<.5){float a=v/.5;y=hv*(a*.96);z=-.42*hv*sin(a*2.55)*1.0+.10*hv*a*a;}else if(v<.64){float a=(v-.5)/.14;y=hv*(.96+.07*sin(a*3.14159));float k=f4(vec2(x*.10,tt*.35+7.));z=-.135*hv+hv*(.18+.16*k)*sin(a*3.14159*.62)*(1.-a*.1)-hv*.25*a*a;y-=hv*.05*a*(1.-a)*4.*k;}else{float a=(v-.64)/.36;y=hv*.96*(1.-a*a*(3.-2.*a));z=-.22*hv-4.5*hv*a;}
  float nn=f4(vec2(x*.22,v*9.-tt*.9))-.47,n3=f4(vec2(x*.9,v*26.-tt*2.))-.47;z+=(nn*1.5+n3*.35)*smoothstep(0.,.15,v)*hv/18.;y+=(nn*.9)*smoothstep(.3,.6,v)*hv/18.;return vec3(x,y+sl*smoothstep(-20.,-60.,zf)-.3,zf+z-.0004*x*x);}
 void main(){q=uv;wp=W(uv);cr=smoothstep(.30,.52,uv.y)*smoothstep(.72,.60,uv.y);gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,fragmentShader:SG+`varying vec3 wp;varying vec2 q;varying float cr;
 void main(){vec3 v=normalize(cameraPosition-wp),n=normalize(cross(dFdx(wp),dFdy(wp)));if(dot(n,v)<0.)n=-n;vec2 p=vec2(wp.x,q.y*46.);float e=.12;
 float a=f4(vec2(p.x*.8,p.y*.55-tt*2.4)),b=f4(vec2(p.x*.8+e,p.y*.55-tt*2.4)),c2=f4(vec2(p.x*.8,p.y*.55-tt*2.4+e));n=normalize(n+vec3(-(b-a)/e,-(c2-a)/e*.6,0.)*.34);
 vec3 R=reflect(-v,n);float fr=.03+.97*pow(1.-max(0.,dot(n,v)),5.);float th=smoothstep(.10,.60,q.y);vec3 deep=mix(vec3(.010,.055,.075),vec3(.03,.20,.22),th)*mix(1.,.62,dk);
 float sc=pow(max(0.,dot(-v,SDR)),5.)*.9+.10;vec3 c=deep+vec3(.10,.62,.50)*th*th*th*sc*(1.-.55*dk);c=mix(c,sky(vec3(R.x,abs(R.y)*.8+.05,R.z))*.85,clamp(fr,0.,1.)*.8);
 float st=f4(vec2(wp.x*.55,q.y*7.-tt*.55)),s2=f4(vec2(wp.x*2.3,q.y*24.-tt*1.9));float fo=smoothstep(.52,.72,st*.65+s2*.42+cr*.42-.02);float ft=smoothstep(.13,.0,q.y-.07*s2);fo=max(fo*(.18+.82*smoothstep(.20,.52,q.y)),ft*smoothstep(.25,.5,s2+.18));
 fo*=mix(1.,.45,smoothstep(110.,300.,length(wp-cameraPosition)));vec3 wc=mix(vec3(.50,.44,.48),vec3(1.5,.98,.66),smoothstep(.42,.60,q.y)*(1.-.85*dk)+.15)*(.55+.75*s2)*mix(1.,.62,dk);c=mix(c,wc,clamp(fo,0.,1.)*.92);${fogF.replace('FD','.0011')}gl_FragColor=vec4(c,1.);}`});m.extensions={derivatives:true};X.wave=add(new T.Mesh(g,m));X.wave.frustumCulled=false};
const hgJ=(x,z)=>{const d=Math.max(0,-z);return -.12*d/(1+.012*d)};
const mkGround=()=>{const g=new T.PlaneGeometry(240,260,160,200);g.rotateX(-PI/2);g.translate(0,0,-60);const p=g.attributes.position;for(let i=0;i<p.count;i++){let z=p.getZ(i),x=p.getX(i);x=x*(.25+.75*Math.abs(x)/120);p.setX(i,x);p.setY(i,hgJ(x,z)+(z<-1?.10*(nz(x*.3+z*.2,1)+nz(z*.5-x*.17,3))*.4*Math.min(1,(-z-1)/5):0)-.004)}g.computeVertexNormals();
 const m=std('#fff',{roughness:.9});m.onBeforeCompile=q=>{Object.assign(q.uniforms,YU);q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wP;').replace('#include <begin_vertex>','#include <begin_vertex>\nwP=(modelMatrix*vec4(position,1.)).xyz;');
 q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\n'+SG+'varying vec3 wP;float wt;').replace('#include <color_fragment>',`#include <color_fragment>
 vec2 p=wP.xz;float a=f4(p*.7),b=f4(p*5.),e=f4(p*17.);wt=smoothstep(-5.2,-8.0,p.y+1.6*(a-.5));vec3 sand=mix(vec3(.66,.47,.29),vec3(.80,.60,.38),a)*(.72+.5*b*.8+.25*e);vec3 ws=mix(vec3(.17,.125,.095),vec3(.26,.19,.135),b)*(.75+.5*e);ws=mix(ws,vec3(.07,.10,.045),smoothstep(.56,.68,f4(p*.5+4.))*.7);
 vec3 c=mix(sand,ws,wt);float pz=smoothstep(.6,1.6,p.y+.9*(a-.5));{vec2 q=p/vec2(1.25,.85);q.x+=.5*mod(floor(q.y),2.)+.12*sin(floor(q.y)*3.1);vec2 i=floor(q),f=abs(fract(q)-.5);float gr=smoothstep(.5,.455,f.x+.02*(b-.5))*smoothstep(.5,.44,f.y+.03*(b-.5));vec3 st=mix(vec3(.36,.31,.29),vec3(.56,.48,.42),h2(i))*(.65+.5*b+.2*e);c=mix(c,mix(sand*.42,st,gr),pz);}
 diffuseColor.rgb=c;`).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(mix(.95,.62,pz),.30+.35*b,wt);').replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 {float e1=.03;vec2 p1=wP.xz;float s1=mix(2.6,5.,wt);float h0=f4(p1*s1);vec3 nn=vec3(-(f4((p1+vec2(e1,0.))*s1)-h0)/e1,0.,-(f4((p1+vec2(0.,e1))*s1)-h0)/e1)*.055;normal=normalize(normal+(viewMatrix*vec4(nn,0.)).xyz);}`)};X.gnd=add(new T.Mesh(g,m));X.gnd.receiveShadow=true;X.gnd.frustumCulled=false};
const inst=(g,m,L)=>{const q=new T.InstancedMesh(g,m,L.length);L.forEach((l,i)=>{O3.position.set(...l.p);O3.rotation.set(...(l.r||[0,0,0]));const k=l.s;Array.isArray(k)?O3.scale.set(...k):O3.scale.setScalar(k);O3.updateMatrix();q.setMatrixAt(i,O3.matrix)});q.castShadow=q.receiveShadow=true;q.frustumCulled=false;return add(q)};
const TH=2.55,WZ=24;const mkVillage=()=>{X.FS=group(()=>{
 // terrace wall of the lighthouse
 const st=surf('#8a7c70','#5c5048',{sc:1.1,am:.5,c3:'#a8988a'}),L=[];for(let r=0;r<4;r++)for(let i=-8;i<8;i++)L.push({p:[i*1.02+(r%2?.5:0)+.06*h3(i,r),.32+r*.64,WZ+.35+.05*h3(i,r,2)],s:[1.0,.62,.7],r:[0,.03*(h3(i,r,3)-.5),0]});inst(rb(1,1,1,.07),st,L);
 const L2=[];for(const q of[-1,1])for(let r=0;r<4;r++)for(let i=0;i<14;i++)L2.push({p:[q*8.2,.32+r*.64,WZ+.9+i*1.02+(r%2?.5:0)],s:[.7,.62,1.0]});inst(rb(1,1,1,.07),st,L2);box(16,.34,14,surf('#9a8c7e','#75675a',{sc:.9,am:.35}),0,TH-.17,WZ+7.05,.04);
 // broken ladder
 const wd=std('#6a4a30');for(const x of[-.28,.28]){const q=box(.07,x<0?2.2:1.2,.07,wd,-2.7+x,x<0?1.1:.6,WZ-.28,.015);q.rotation.x=.09;q.rotation.z=x<0?0:.16}for(let i=0;i<3;i++){const q=box(.56,.05,.06,wd,-2.7,.35+i*.36,WZ-.30+.03*i,.01);if(i==2){q.rotation.z=-.5;q.position.y-=.1}}
 // lighthouse
 const G=new T.Group(),c=sk(M.light);c.traverse(o=>{if(/Plane001/.test(o.name))o.visible=false;if(o.isMesh){o.castShadow=o.receiveShadow=true;o.material=o.material.clone();o.material.metalness=0;o.material.roughness=.8}});G.add(c);G.scale.setScalar(.024);G.position.set(.3,TH-.9,WZ+8);G.rotation.y=PI;add(G);
 // houses along the square
 for(const[x,z,ry,h]of[[-14.5,10,PI/2,7.2],[14.8,11,-PI/2,7.4],[-20,-.5,PI/2,6.4],[21,0,-PI/2,6.4],[-17,31,.5,7.5],[19,31,-.6,7.5]]){const q=prop('hse',h,x,-.05,z,ry);q.traverse(o=>{if(o.isMesh){o.material.roughness=.9}})}
 // stalls
 for(const[x,z,ry]of[[-7.2,6,1.35],[-7.6,12.5,1.5],[-7.0,19,1.75],[7.3,7.5,-1.4],[7.5,14,-1.6],[6.9,20,-1.8]]){const q=prop('stall',2.75,x,0,z,ry);q.scale.x*=1.15}
 const tk=prop('taiko',2.1,-4.0,0,13.4,2.5);X.tk=tk;const tr=prop('torii',5.6,1.5,-.75,-5.6,PI/2);
 const pn=[];for(const[x,z,h]of[[-11,24,9],[11.5,25,10],[-9.8,30,11],[12,32,12],[-24,10,11],[25,14,12],[-23,24,13],[24,26,13],[-12,-1.5,5.5],[13,-1,6]])prop('pine',h,x,-.1,z,h*3);
 // hills
 const hl=surf('#3c4a30','#56603a',{sc:5,am:.9,c3:'#2c3826',rim:'#5a3018'});const hg_=ico(1,5);hg_.computeVertexNormals();for(const[x,z,a,b]of[[-60,70,46,22],[10,92,60,30],[78,74,50,24],[-95,20,30,16],[105,24,32,15]]){const q=new T.Mesh(hg_,hl);q.scale.set(a,b,a*.7);q.position.set(x,-3,z);add(q)}
 // seabed: rocks, weed, shells, stars, boats
 const rk=surf('#4a4440','#2e2a2a',{sc:1.3,am:.9,ro:.45,c3:'#3c4a2c'}),RL=[];for(let i=0;i<90;i++){const x=(h3(i,1)-.5)*70,z=-9-h3(i,2)*60,k=.18+.7*h3(i,3)**3+(Math.abs(x)>9?.5*h3(i,7):0);if(Math.abs(x)<3.2&&z>-22)continue;RL.push({p:[x,hgJ(x,z)+k*.15,z],s:[k*1.2,k*.75,k],r:[0,h3(i,4)*6,0]})}{const g=ico(1,4),p=g.attributes.position;for(let i=0;i<p.count;i++){const v=V().fromBufferAttribute(p,i),k=.8+.28*nz(v.x*1.7+v.y,1)+.2*nz(v.z*2.1-v.y,2);p.setXYZ(i,v.x*k,v.y*k,v.z*k)}g.computeVertexNormals();inst(g,rk,RL)}
 const one=(n,h,fx)=>{const o=sk(M[n]);o.updateMatrixWorld(true);let m;o.traverse(q=>{if(q.isMesh)m=m||q});const g=m.geometry.clone();g.applyMatrix4(m.matrixWorld);g.computeBoundingBox();const b=g.boundingBox,c=b.getCenter(V()),d=b.getSize(V());g.translate(-c.x,-c.y,-c.z);const k=h/Math.max(d.x,d.y,d.z);g.scale(k,k,k);const mt=m.material.clone();mt.metalness=0;return[g,mt]};X.one=one;
 {const[g,m]=one('shell',.22);X.shG=g;X.shM=m;m.roughness=.35;m.color.set('#ffd0d8');const L=[];for(let i=0;i<46;i++){const x=(h3(i,11)-.5)*12-.2,z=-10.5-h3(i,12)*12;L.push({p:[x,hgJ(x,z)+.03,z],r:[-1.35,h3(i,13)*6,0,'YXZ'],s:.6+.7*h3(i,14)})}inst(g,m,L)}
 {const[g,m]=one('star',.30);const L=[];for(let i=0;i<26;i++){const x=(h3(i,21)-.5)*14,z=-10-h3(i,22)*14;L.push({p:[x,hgJ(x,z)+.035,z],r:[-PI/2,0,h3(i,23)*6],s:.6+.6*h3(i,24)})}inst(g,m,L)}
 X.bt=[[-4.2,-20.5,.5,.28],[6.2,-19,-.7,-.3],[-9.5,-27,1.2,.25],[3.5,-36,.3,.3]].map(([x,z,ry,rl])=>{const c=sk(M.boat);c.updateMatrixWorld(true);c.traverse(o=>{if(!o.isMesh)return;const b=new T.Box3().setFromObject(o),d=b.getSize(V());if(d.x>6)o.visible=false;o.castShadow=o.receiveShadow=true;o.material=o.material.clone();o.material.metalness=0});const g=new T.Group();c.scale.multiplyScalar(1.5);g.add(c);g.position.set(x,hgJ(x,z)+.25,z);g.rotation.set(.05,ry,rl,'YXZ');return add(g)});
 // lantern strings
 const ln_=one('lant',.52);ln_[1].emissive=new T.Color('#ff9a48');ln_[1].emissiveMap=ln_[1].map;ln_[1].emissiveIntensity=1.5;X.LP=[];const ps=[];for(let r=0;r<5;r++){const z=3.2+r*4.2;for(const q of[-1,1]){const p=box(.12,4.9,.12,std('#5a3a26'),q*5.6,2.45,z,.03);ps.push(p)}for(let i=0;i<9;i++){const u=(i+.5)/9*2-1;X.LP.push([u*5.6,4.55-.75*(1-u*u),z,r*9+i])}const pts=[];for(let i=0;i<=24;i++){const u=i/12-1;pts.push(V(u*5.6,4.84-.75*(1-u*u),z))}add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),24,.014,5),std('#2a1c14')))}
 X.lan=new T.InstancedMesh(ln_[0],ln_[1],X.LP.length);X.lan.frustumCulled=false;X.lan.castShadow=true;add(X.lan);X.lnG=ln_;
 X.bc=glow('#ffe0a0',5,1.6);X.bc.position.set(.3,TH+10.2,WZ+7.6);add(X.bc);
 })};
const lanterns=t=>{const w=io(t,30,44);X.LP.forEach(([x,y,z,i],n)=>{const a=.07*nz(t*.6+i*.7,1,1.2)+w*.5*nz(t*1.4+i*.3,2,1.3)+w*.5,b=.07*nz(t*.5+i,3);O3.rotation.set(a,i*1.3,b);O3.position.set(x+.28*Math.sin(b),y-.0-.02,z-.28*Math.sin(a));O3.scale.setScalar(1);O3.updateMatrix();X.lan.setMatrixAt(n,O3.matrix)});X.lan.instanceMatrix.needsUpdate=true};
// wave clock
const WK=[[20,-430],[22,-330],[25,-200],[29,-112],[33,-68],[37,-47],[41,-29],[44.5,-9],[46.6,9],[47.7,20],[48.6,31]];
