import * as THREE from 'three';import {makeSet,sky} from './sets.js';import {F,SKIN} from './faces.js';import {prop} from './props.js';import {SHOTS} from './shots.js';import {resolve} from './resolve.js';
const W=1920,H=1080,FPS=24,V3=THREE.Vector3,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>{x=cl(x);return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
const hash=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const Q=new URLSearchParams(location.search);const RS=+(Q.get('rs')||.667);
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H);document.body.appendChild(R.domElement);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;R.autoClear=false;
const w1=Math.round(W*RS),h1=Math.round(H*RS);
const rtS=new THREE.WebGLRenderTarget(w1,h1,{depthTexture:new THREE.DepthTexture(w1,h1,THREE.UnsignedIntType),samples:0});
const mkA=n=>{const r=new THREE.WebGLRenderTarget(W,H,{samples:n,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});r.texture.colorSpace=THREE.NoColorSpace;return r};const rt0=mkA(0),rt4=mkA(4);let rtA=rt0;
rtS.texture.colorSpace=rtA.texture.colorSpace=THREE.NoColorSpace;
const cam=new THREE.PerspectiveCamera(45,W/H,.05,900);const quadCam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const mk=(fs,u)=>{const m=new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false});const s=new THREE.Scene();const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m);q.frustumCulled=false;s.add(q);return {s,u}};
const bgP=mk(`varying vec2 v;uniform sampler2D t,d;uniform vec2 px;uniform float near,far,blur,ink,haze,time;uniform vec3 mul,add;uniform float sat,con,em;
float z(vec2 p){float q=texture2D(d,p).x*2.-1.;return 2.*near*far/(far+near-q*(far-near));}
void main(){vec2 u=v;if(haze>0.){u.x+=sin(v.y*90.+time*9.)*.0012*haze*(1.-v.y);u.y+=sin(v.x*70.+time*7.)*.001*haze;}
vec3 c=vec3(0.);float w=0.;if(blur>.2){for(int i=0;i<16;i++){float a=float(i)*2.39996,r=sqrt((float(i)+.5)/16.)*blur;vec3 s=texture2D(t,u+vec2(cos(a),sin(a))*r*px).rgb;float k=1.+dot(s,vec3(.33))*dot(s,vec3(.33))*3.;c+=s*k;w+=k;}c/=w;}else c=texture2D(t,u).rgb;
if(ink>0.){float o=1.15,z0=z(u),a=z(u+vec2(px.x*o,0.)),b=z(u-vec2(px.x*o,0.)),e=z(u+vec2(0.,px.y*o)),f=z(u-vec2(0.,px.y*o));float l=(max(a+b-2.*z0,0.)+max(e+f-2.*z0,0.))/z0;float k=smoothstep(.018,.06,l)*smoothstep(120.,40.,z0);c=mix(c,vec3(.004,.002,.003),k*ink);}
c=pow(max(c,0.),vec3(.4545));float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,sat);c=(c-.5)*con+.5;float wh=em*smoothstep(.93,.99,min(c.r,min(c.g,c.b)));c=c*mul+add;c=mix(c,vec3(1.,.93,.74),wh);gl_FragColor=vec4(max(c,0.),1.);}`,
{t:{value:rtS.texture},d:{value:rtS.depthTexture},px:{value:new THREE.Vector2(1/w1,1/h1)},near:{value:.05},far:{value:900},blur:{value:0},ink:{value:1},haze:{value:0},time:{value:0},mul:{value:new V3(1,1,1)},add:{value:new V3()},sat:{value:1},con:{value:1},em:{value:0}});
const rtB=new THREE.WebGLRenderTarget(w1,h1,{depthBuffer:false});const cpy=mk('varying vec2 v;uniform sampler2D t;void main(){gl_FragColor=vec4(texture2D(t,v).rgb,1.);}',{t:{value:rtB.texture}});
const cap=document.createElement('canvas');cap.width=1920;cap.height=300;const cg=cap.getContext('2d');const capT=new THREE.CanvasTexture(cap);capT.colorSpace=THREE.NoColorSpace;capT.generateMipmaps=false;capT.minFilter=THREE.LinearFilter;
const fin=mk(`varying vec2 v;uniform sampler2D t,cp;uniform float whip,flash,black,vig,bloom,desat,red,cs,co,time,glow,zoomb;uniform vec2 off;uniform vec3 fc;
void main(){vec2 u=v+off;vec3 c=vec3(0.);if(whip>.002){float ld=clamp(log2(whip*1920./22.)+.3,0.,4.2);for(int i=0;i<22;i++)c+=textureLod(t,vec2(u.x+(float(i)/21.-.5)*whip,u.y),ld).rgb;c/=22.;}
else if(zoomb>.002){for(int i=0;i<10;i++)c+=texture2D(t,mix(u,vec2(.5),float(i)/9.*zoomb)).rgb;c/=10.;}else c=texture2D(t,u).rgb;
vec3 b=textureLod(t,u,3.5).rgb*.5+textureLod(t,u,5.).rgb*.5;c+=max(b-.62,0.)*bloom;c=mix(c,b,glow);
float l=dot(c,vec3(.3,.59,.11));c=mix(c,vec3(l)*vec3(1.06,1.,.9),desat);c=mix(c,vec3(l*1.25,l*.18,l*.14),red);
vec2 q=(v-.5)*vec2(1.05,1.);float r=dot(q,q);c*=1.-vig*smoothstep(.12,.62,r);c+=(fract(sin(dot(v*1000.+time,vec2(12.9898,78.233)))*43758.5453)-.5)*.012;
c=mix(c,fc,flash);c*=1.-black;
float y0=.055,hh=300./1080.;vec2 k=vec2(.5+(v.x-.5)/cs,.5+((v.y-y0-hh*.5)/hh)/cs);if(co>0.&&k.y>0.&&k.y<1.&&k.x>0.&&k.x<1.){vec4 s=texture2D(cp,k);c=mix(c,s.rgb/max(s.a,.001),s.a*co);}
gl_FragColor=vec4(c,1.);}`,
{t:{value:rtA.texture},cp:{value:capT},whip:{value:0},flash:{value:0},fc:{value:new V3(1,1,1)},black:{value:0},vig:{value:.55},bloom:{value:.5},desat:{value:0},red:{value:0},cs:{value:1},co:{value:0},time:{value:0},glow:{value:0},zoomb:{value:0},off:{value:new THREE.Vector2()}});
const enc=m=>{if(m.isShaderMaterial||m.userData.enc)return m;m.userData.enc=1;m.onBeforeCompile=h=>{h.fragmentShader=h.fragmentShader.replace('#include <colorspace_fragment>','gl_FragColor.rgb=pow(max(gl_FragColor.rgb,0.),vec3(.4545));')};return m};
// ---------- cards
const TL=new THREE.TextureLoader(),tex={};const T=async n=>{if(!tex[n]){tex[n]=TL.loadAsync('/ch/'+n+'.png').then(t=>{t.colorSpace=THREE.NoColorSpace;t.anisotropy=4;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;return t})}return tex[n]};
const CV=`varying vec2 v;uniform vec2 sz;uniform float neck,ang,br,lean,gal,gt;void main(){v=uv;vec2 p=vec2(uv.x*sz.x,(1.-uv.y)*sz.y);
p.y-=br*smoothstep(sz.y,neck*.6,p.y);float k=smoothstep(neck*1.12,neck*.78,p.y);float a=ang*k;vec2 o=vec2(sz.x*.5,neck);vec2 q=p-o;p=o+vec2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a));p.x+=lean*(sz.y-p.y);
if(gal>0.){float leg=smoothstep(sz.y*.5,sz.y,p.y);p.x+=leg*sin(gt+p.x*.006)*gal*34.;p.y+=leg*max(0.,cos(gt+p.x*.006))*-gal*26.;}
gl_Position=projectionMatrix*modelViewMatrix*vec4((p.x-sz.x*.5)/1000.,(sz.y-p.y)/1000.,0.,1.);}`;
const CF=`varying vec2 v;uniform sampler2D t;uniform vec2 sz;uniform vec4 e;uniform vec4 m;uniform float er,op,bl,al,tear,flat_;uniform vec3 mul,add,rim;uniform vec2 rd;
void main(){vec4 c=texture2D(t,v);if(c.a<.02)discard;vec2 p=vec2(v.x*sz.x,(1.-v.y)*sz.y);vec3 ink=vec3(.10,.06,.06);
if(m.z>0.&&op>.03){float h=m.z*(.16+op*.72),w=m.z*(1.02-.22*op);vec2 q=(p-vec2(m.x,m.y+h*.42))/vec2(w,h);float r=length(vec2(q.x,q.y>0.?q.y:q.y*1.25));float aw=7./m.z;
 float o=smoothstep(1.+aw*1.1,1.+aw*.5,r);vec3 mc=vec3(.30,.07,.08);mc=mix(mc,vec3(.80,.36,.36),smoothstep(.95,.75,length((q-vec2(0.,1.05))/vec2(.75,.75))));
 mc=mix(mc,vec3(.97,.95,.90),smoothstep(-.28,-.36,q.y+q.x*q.x*.12)*step(.12,op));mc=mix(ink,mc,smoothstep(1.02,.93,r));c.rgb=mix(c.rgb,mc,o);}
if(er>0.&&bl>.02){for(int i=0;i<2;i++){vec2 g=i==0?e.xy:e.zw;vec2 q=(p-g)/vec2(er*1.5,er*1.2);float r=length(q);if(r<1.){vec3 sk=texture2D(t,vec2(g.x/sz.x,1.-(g.y+er*2.1)/sz.y)).rgb;float lid=mix(-1.,.86,bl);float a=smoothstep(1.,.9,r);if(q.y<lid)c.rgb=mix(c.rgb,sk*.96,a);float ln=smoothstep(.17,.08,abs(q.y-lid+q.x*q.x*.25))*step(.3,bl);c.rgb=mix(c.rgb,ink,ln*a);}}}
if(tear>0.){for(int i=0;i<2;i++){vec2 g=i==0?e.xy:e.zw;float f=fract(tear+float(i)*.45);vec2 q=p-vec2(g.x+(i==0?-1.:1.)*er*.35,g.y+er*1.1+f*150.);float r=length(q/vec2(9.,q.y<0.?20.:11.));float a=smoothstep(1.,.75,r)*smoothstep(1.,.8,f);c.rgb=mix(c.rgb,mix(vec3(.55,.78,.95),vec3(1.),smoothstep(.6,.2,length(q-vec2(-2.,2.))/9.)),a);}}
float a2=texture2D(t,v+rd/sz).a;float rr=(1.-a2)*step(.5,c.a);c.rgb+=rim*rr*step(.2,dot(c.rgb,vec3(.33)));
float sh=.90+.10*smoothstep(1.,.1,v.y)*0.+.10*smoothstep(0.,.55,v.y);c.rgb*=mix(sh,1.,flat_);c.rgb=c.rgb*mul+add;gl_FragColor=vec4(c.rgb,c.a*al);}`;
const cards={};async function card(n,slot){const k=n+slot;if(cards[k])return cards[k];const t=await T(n);const w=t.image.width,h=t.image.height,f=F[n];
 const u={t:{value:t},sz:{value:new THREE.Vector2(w,h)},neck:{value:f?Math.min(f[6]+(n[0]=='n'||n[0]=='e'?150:100),h*.6):h*.3},ang:{value:0},br:{value:0},lean:{value:0},gal:{value:0},gt:{value:0},e:{value:new THREE.Vector4(...(f?f.slice(0,4):[0,0,0,0]))},er:{value:f?f[4]:0},m:{value:new THREE.Vector4(...(f?[f[5],f[6],f[7],0]:[0,0,0,0]))},op:{value:0},bl:{value:0},al:{value:1},tear:{value:0},flat_:{value:0},mul:{value:new V3(1,1,1)},add:{value:new V3()},rim:{value:new V3(.2,.17,.1)},rd:{value:new THREE.Vector2(9,7)}};
 const q=new THREE.Mesh(new THREE.PlaneGeometry(1,1,10,20),new THREE.ShaderMaterial({vertexShader:CV,fragmentShader:CF,uniforms:u,transparent:true,depthWrite:false,depthTest:false}));q.frustumCulled=false;const g=new THREE.Group();g.add(q);
 return cards[k]={g,q,u,w,h,f,n}}
// ---------- fx planes
const nz=`float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return ns(p)*.55+ns(p*2.1)*.28+ns(p*4.3)*.17;}`;
const fireM=(s)=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:2,uniforms:{tm:{value:0},s:{value:s}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec2 v;uniform float tm,s;${nz}void main(){vec2 p=v;float n=fb(vec2(p.x*3.+s,p.y*2.4-tm*2.1));p.x+=(n-.5)*.75*p.y;float w=abs(p.x-.5)*2.;float tongues=.62+.38*sin(v.x*17.+s+sin(tm*3.+s)*1.5)*(.5+.5*sin(tm*5.3+s*2.));float d=(1.-pow(w,1.5))*1.05-p.y*(1.35-.5*tongues)-(n-.35)*1.0;if(d<.02)discard;vec3 c=vec3(.75,.03,.01);c=mix(c,vec3(1.3,.17,.01),step(.10,d));c=mix(c,vec3(1.6,.52,.03),step(.26,d));c=mix(c,vec3(1.8,1.15,.35),step(.50,d));gl_FragColor=vec4(c,1.);}`});
const smokeM=new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:false,uniforms:{tm:{value:0},a:{value:1},col:{value:new V3(.16,.13,.14)}},vertexShader:VS,fragmentShader:`varying vec2 v;uniform float tm,a;uniform vec3 col;${nz}void main(){float n=fb(vec2(v.x*3.2+tm*.15,v.y*2.2-tm*.35));float k=smoothstep(.42,.78,n+(v.y-.45)*.5);gl_FragColor=vec4(col,k*a);}`});
const smokeQ=new THREE.Mesh(new THREE.PlaneGeometry(2,2),smokeM);smokeQ.frustumCulled=false;smokeQ.renderOrder=900;
const N=260,partG=new THREE.PlaneGeometry(1,1),part=new THREE.InstancedMesh(partG,new THREE.MeshBasicMaterial({transparent:true,side:2,depthTest:false,depthWrite:false,toneMapped:false}),N);enc(part.material);part.frustumCulled=false;part.renderOrder=950;part.setColorAt(0,new THREE.Color());
const softT=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(.5,'rgba(255,255,255,.55)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
const billT=(()=>{const c=document.createElement('canvas');c.width=256;c.height=112;const g=c.getContext('2d');g.fillStyle='#20301f';g.fillRect(0,0,256,112);g.fillStyle='#b9d3a2';g.fillRect(5,5,246,102);g.strokeStyle='#5c7f52';g.lineWidth=4;g.strokeRect(14,14,228,84);g.fillStyle='#6f9462';g.beginPath();g.ellipse(128,56,30,36,0,0,7);g.fill();g.font='900 30px Mont';g.fillStyle='#48683f';g.fillText('100',20,44);g.fillText('100',178,92);return new THREE.CanvasTexture(c)})();
const PK={dust:{n:60,t:softT,c:['#fff1cc'],f:(i,t,r)=>({x:(r(1)*2.4-1.2+Math.sin(t*.3+i)*.06),y:((r(2)*2.2-1.1+t*.03*(r(3)+.3)+1.1)%2.2)-1.1,s:.006+.012*r(4),o:.35+.3*Math.sin(t+i)})},
 spark:{n:120,t:softT,c:['#ffb23a','#ff7a22','#ffe08a'],f:(i,t,r)=>{const k=(t*(.35+r(1)*.5)+r(2))%1;return{x:r(3)*2.6-1.3+Math.sin(t*2+i)*.06,y:-1.1+k*2.3,s:.008+.012*r(4)*(1-k),o:1-k}}},
 snow:{n:120,t:softT,c:['#dfe8ff'],f:(i,t,r)=>({x:((r(1)*2.6+t*.05)%2.6)-1.3,y:1.1-((t*(.1+r(2)*.12)+r(3))%1)*2.2,s:.006+.014*r(4),o:.75})},
 money:{n:70,t:billT,c:['#ffffff'],a:.44,rot:1,f:(i,t,r)=>({x:r(1)*2.6-1.3+Math.sin(t*2+i)*.1,y:1.3-((t*(.3+r(2)*.25)+r(3))%1)*2.6,s:.13+.12*r(4),o:1})},
 burst:{n:90,t:billT,c:['#ffffff'],a:.44,rot:1,f:(i,t,r)=>{const a=r(1)*6.28,v=.6+r(2)*1.8,k=1-Math.exp(-2.2*t);return{x:Math.cos(a)*v*k,y:Math.sin(a)*v*k*.8+.1-.35*t*t,s:.12+.12*r(4),o:1}}},
 confetti:{n:160,t:null,c:['#ff5a4e','#ffd24a','#4ac2ff','#7ce07a','#ff8ad0'],a:.6,rot:1,f:(i,t,r)=>({x:r(1)*2.6-1.3+Math.sin(t*2+i)*.06,y:1.15-((t*(.22+r(2)*.2)+r(3))%1)*2.4,s:.018+.018*r(4),o:1})},
 dirt:{n:150,t:softT,c:['#c99a68','#a8784a','#e0b98a'],f:(i,t,r)=>{const k=(t*(1.1+r(1))+r(2))%1;return{x:r(3)*2.4-1.2-k*.5,y:-.95+k*(.3+.5*r(4))-k*k*.3,s:.03+.10*k,o:(1-k)*.55}}},
 debris:{n:110,t:null,c:['#5a3a28','#8a5a38','#3a2a24','#b07a4a'],a:.5,rot:1,f:(i,t,r)=>{const a=r(1)*6.28,v=.5+r(2)*2.2;return{x:Math.cos(a)*v*t,y:Math.sin(a)*v*t-1.1*t*t,s:.03+.08*r(4),o:t<1.4?1:0}}}};
function parts(k,t,asp){const P=PK[k];part.material.map=P.t;part.material.needsUpdate=part.userData.k!==k;part.userData.k=k;const o=new THREE.Object3D(),d=2,hh=Math.tan(cam.fov*Math.PI/360)*d,C=new THREE.Color();for(let i=0;i<N;i++){if(i>=P.n){o.scale.setScalar(0);o.updateMatrix();part.setMatrixAt(i,o.matrix);continue}const r=j=>hash(i*7.3+j*31.7);const q=P.f(i,t,r);o.position.set(q.x*hh*1.4,q.y*hh,-d);o.rotation.set(P.rot?t*3*r(5)+i:0,P.rot?t*4*r(6)+i:0,P.rot?i:0);const s=q.s*hh*2;o.scale.set(s,s*(P.a||1),1);if(q.o<=0)o.scale.setScalar(0);o.updateMatrix();part.setMatrixAt(i,o.matrix);C.set(P.c[i%P.c.length]);if(!P.rot)C.multiplyScalar(Math.max(0,q.o));part.setColorAt(i,C)}part.instanceMatrix.needsUpdate=part.instanceColor.needsUpdate=true;part.material.blending=P.rot||k=='dirt'?THREE.NormalBlending:THREE.AdditiveBlending;part.material.opacity=k=='dirt'?.5:1}
// ---------- overlay scene
const ov=new THREE.Scene(),rig=new THREE.Group();ov.add(rig);const hl=new THREE.HemisphereLight(0xffffff,0xb09a88,1.9),dl=new THREE.DirectionalLight(0xfff0d8,2);dl.position.set(-1,1.6,1.8);rig.add(hl,dl,dl.target);
const shT=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:softT,color:0,transparent:true,opacity:.5,depthTest:false,depthWrite:false}));
// ---------- grades: bg mul/add/sat/con + card mul/add/rim
const GR={day:{m:[1,1,1],a:[0,0,0],s:1.08,c:1.06,k:[1,1,1],ka:[0,0,0],r:[.22,.18,.10]},
 warm:{m:[1.08,.97,.80],a:[.02,.005,0],s:1.1,c:1.06,k:[1.02,.95,.84],ka:[.02,.01,0],r:[.35,.24,.10]},
 eve:{m:[.80,.68,.60],a:[.025,.01,.025],s:.88,c:1.1,k:[.94,.85,.76],ka:[.02,.0,.01],r:[.45,.26,.08]},
 night:{m:[.30,.38,.62],a:[.005,.01,.035],s:.8,c:1.1,k:[.60,.66,.88],ka:[0,.005,.03],r:[.15,.22,.42]},
 lamp:{m:[.62,.50,.43],a:[.01,.005,.035],s:.85,c:1.12,k:[.90,.79,.70],ka:[.01,0,.03],r:[.5,.3,.1]},
 cold:{m:[.80,.90,1.02],a:[0,.005,.02],s:.55,c:1.08,k:[.88,.93,1.0],ka:[0,0,.01],r:[.12,.16,.24]},
 dread:{m:[.50,.50,.62],a:[.0,.0,.02],s:.5,c:1.15,k:[.80,.80,.88],ka:[0,0,.01],r:[.3,.1,.08]},
 fire:{m:[.80,.66,.68],a:[.0,.0,.03],s:.95,c:1.2,k:[.98,.78,.64],ka:[.03,.005,0],r:[.65,.30,.06]},
 mem:{m:[1.0,.9,.7],a:[.03,.02,.0],s:.35,c:.98,k:[1,.92,.76],ka:[.02,.01,0],r:[.2,.16,.08]},
 raw:{m:[1,1,1],a:[0,0,0],s:1.05,c:1.03,k:[.92,.92,1],ka:[0,0,.01],r:[.4,.28,.14]}};
// ---------- data
let TLN,CAPS,sets={},cur,nSky;
const A=(o,i)=>o[Math.max(0,Math.min(o.length-1,i))];
const RED=/\b(ruin|burn|fire|bus|stopped|noon|dead|jammed|lost|gone|loser|nothing|smoke)\b/i,YEL=/\d|eighteen|thirty|forty|fifty|thousand|billion|million|twelfth|ninth|fourth|third|saturday|monday|june|march|nine\b|seven\b|eleven|twelve|fourteen|sixty|eight\b/i;
function caps(){const o=[];for(const l of TLN.lines){let g=[];const fl=()=>{if(g.length){o.push({s:g[0][1],e:g.at(-1)[2],w:g.map(x=>x[0]),sp:l.sp});g=[]}};for(const w of l.words){const len=g.map(x=>x[0]).join(' ').length;if(g.length&&(len+w[0].length>17||g.length>=4))fl();g.push(w);if(/[.,!?:]$/.test(w[0])||/\.\.\.$/.test(w[0]))fl()}fl()}
 for(let i=0;i<o.length;i++){const n=o[i+1];if(n&&n.s-o[i].e<.45)o[i].e=n.s;else o[i].e+=.25}return o.filter(c=>/[a-z0-9]/i.test(c.w.join('')))}
let capK=-1;function drawCap(i){if(capK===i)return;capK=i;cg.clearRect(0,0,1920,300);const c=CAPS[i];const s=c.w.join(' ').replace(/[,.]+$/,x=>x.includes('...')?'...':'').toUpperCase();cg.font='900 104px Mont';cg.textAlign='left';cg.textBaseline='middle';cg.lineJoin='round';let W0=cg.measureText(s).width,fs=104;if(W0>1650){fs=104*1650/W0;cg.font=`900 ${fs}px Mont`;W0=cg.measureText(s).width}let x=960-W0/2;const red=RED.test(s);
 const ws=s.split(' ');let X=x;for(const p of[0,1,2]){X=x;for(const w of ws){const y=150;if(p==0){cg.strokeStyle='rgba(0,0,0,.45)';cg.lineWidth=30;cg.strokeText(w,X,y+8)}if(p==1){cg.strokeStyle='#0b0808';cg.lineWidth=22;cg.strokeText(w,X,y)}if(p==2){cg.fillStyle=red?'#ff4a3d':YEL.test(w)?'#ffd83a':'#ffffff';cg.fillText(w,X,y)}X+=cg.measureText(w+' ').width}}capT.needsUpdate=true}
const spMap={J:'j',W:'n',E:'e',V:'v',B:'b',K:'k',D:'d',C:'c',O:'o'};
function openAt(t,ch){for(const l of TLN.lines){if(t>=l.s&&t<l.e){if(spMap[l.sp]!==ch)return 0;const f=(t-l.s)*FPS,i=Math.floor(f);const a=(l.env[i]||0),b=(l.env[i-1]||0);const v=Math.max(a,b*.35);return v<.10?0:cl(.12+v*.95+(hash(i)-.5)*.18)}}return 0}
// fire groups
const fires=[];function addFires(S,arr){const g=new THREE.Group();arr.forEach(([x,y,z,w,h,ry],i)=>{const q=new THREE.Mesh(new THREE.PlaneGeometry(1,1).translate(0,.5,0),fireM(i*3.7));q.position.set(x,y,z);q.scale.set(w,h,1);q.rotation.y=ry||0;g.add(q);fires.push(q.material)});const l=new THREE.PointLight('#ff7a2a',60,40,1.2);l.position.set(arr[0][0],arr[0][1]+1,arr[0][2]+ (arr[0][5]?0:1.5));if(arr[0][5])l.position.x-=2;g.add(l);S.add(g);g.visible=false;g.userData.l=l;return g}
async function getSet(n){if(!sets[n]){sets[n]=(async()=>{const s=await makeSet(n);if(n=='street'){const a=[];for(let i=0;i<6;i++)a.push([18.9,(i%2)*4.2,1.5+i*2.5,3+hash(i)*1.4,3.5+hash(i+9)*2.6,-Math.PI/2]);for(let i=0;i<5;i++)a.push([18.7,4.6,1+i*3.4,4,5+hash(i)*3,-Math.PI/2]);s.fire=addFires(s.S,a);const nk=new THREE.PointLight('#ffb060',0,30);s.nsky=sky('#070b22','#141a3c','#40284a',.08,500);s.nsky.visible=false;s.S.add(s.nsky);s.S.traverse(o=>{if(o.isMesh&&o.material.side===THREE.BackSide&&o!==s.nsky)s.dsky=o})}
 if(n=='garage')s.fire=addFires(s.S,[[-1.8,.2,-1.3,1.8,2.4],[1.2,.6,-1.9,2.2,2.6],[-.4,.1,-1.9,1.5,1.8],[2.4,.1,-1.0,1.4,2.2],[-2.4,1.4,-.2,1.6,1.7],[.4,.05,1.2,1.0,.9]]);return s})()}return sets[n]}
let shots,idx=0;const vA=new V3(),vB=new V3();
export async function boot(){await Promise.all([['Mont','m900.ttf','900'],['Mont','m800.ttf','800'],['Mont','m700.ttf','700'],['Montserrat','m900.ttf','900'],['Montserrat','m800.ttf','800'],['Hand','hand.ttf','700']].map(async([f,u,w])=>{const x=new FontFace(f,`url(/${u})`,{weight:w});await x.load();document.fonts.add(x)}));TLN=await (await fetch('/timeline.json')).json();TLN.dur+=2.6;CAPS=caps();shots=resolve(SHOTS,TLN);return {n:Math.ceil(TLN.dur*FPS),shots:shots.map(s=>[s.t0,s.t1,s.l,s.set])}}
let lastSet,lastShot=-1;
export async function frame(fi){const t=fi/FPS;let s=shots.find(s=>t>=s.t0-1e-4&&t<s.t1-1e-4)||shots.at(-1);const u=cl((t-s.t0)/Math.max(.01,s.t1-s.t0)),lt=t-s.t0,D=s.t1-s.t0;const nx=shots[s.i+1];
 const st=await getSet(s.set);const S=st.S;const g=GR[s.g||'day'];const V=s.cam||st.V[s.v]||Object.values(st.V)[0];
 // state
 if(st.fire){st.fire.visible=!!s.fire;if(s.fire){st.fire.userData.l.intensity=(s.set=='street'?130:22)*(1+.25*Math.sin(t*17)+.2*Math.sin(t*29.3))}}
 for(const m of fires)m.uniforms.tm.value=t;if(st.nsky){const n=s.g=='night'||s.g=='fire';st.nsky.visible=n;st.dsky.visible=!n}
 if(st.S.userData.car){const c=st.S.userData.car;if(!c.userData.p)c.userData.p=c.position.clone(),c.userData.r=c.rotation.y;c.position.copy(c.userData.p);c.rotation.set(0,c.userData.r,0);c.visible=!s.nocar;if(s.shakecar){c.position.y+=Math.sin(t*70)*.012*s.shakecar;c.rotation.z=Math.sin(t*41)*.006*s.shakecar}if(s.car){const k=s.car(lt,u);c.position.set(k[0],k[1],k[2]);c.rotation.y=k[3];if(k[4])c.rotation.x=k[4]}}
 if(S.userData.crowd)for(const q of S.userData.crowd)q.position.y=q.userData.y+Math.abs(Math.sin(t*(s.calm?1.5:7)+q.userData.ph))*(s.calm?.02:.16);
 if(S.userData.cal){const l=s.l,d=l<10||(l>=81&&l<96)?12:l>=100?3:l>=56?10:9;for(const k in S.userData.cal)S.userData.cal[k].visible=k==d}
 if(s.set=='street'){const b=!!s.nocar,D=S.userData;if(st.burnt!==b){st.burnt=b;D.sign.visible=!b;D.gar.traverse(q=>{if(q.isMesh){const m=q.material;m.userData.c0??=m.color.clone();m.color.copy(m.userData.c0);if(b)m.color.lerp(new THREE.Color('#0d0a0a'),.9)}});R.shadowMap.needsUpdate=true}D.bus.visible=!!s.bus;if(s.bus){const k=s.bus(lt);D.bus.position.set(k[0],k[1],k[2]);D.bus.rotation.y=k[3];R.shadowMap.needsUpdate=true}}
 // camera
 cam.fov=V[2]||45;cam.updateProjectionMatrix();const tr=s.tr||0;const P=vA.set(...V[0]).clone(),Tg=vB.set(...V[1]).clone();P.x+=tr*lt+(s.tx||0);Tg.x+=tr*lt+(s.tx||0);
 const base=new THREE.PerspectiveCamera(cam.fov,W/H,.05,900);base.position.copy(P);base.lookAt(Tg);base.updateMatrixWorld();
 cam.position.copy(P);cam.quaternion.copy(base.quaternion);const mv=s.mv||'in',k=(s.k==null?.16:s.k),e=mix(u,sm(u),.4);
 const m={in:[0,0,-k*e],out:[0,0,k*(1-e)*-1],l:[-k*(e-.5)*1.6,0,-k*.3*e],r:[k*(e-.5)*1.6,0,-k*.3*e],u:[0,k*(e-.5)*1.4,-k*.2*e],d:[0,-k*(e-.5)*1.4,-k*.2*e]}[mv]||[0,0,0];
 const punch=s.hit?Math.exp(-lt*7)*-.0:0;const j=new V3(m[0]+Math.sin(t*1.1)*.006,m[1]+Math.sin(t*1.45+1)*.005,m[2]+punch).applyQuaternion(base.quaternion);cam.position.add(j);
 let roll=(s.roll||0)*Math.PI/180*(1-.3*u)+Math.sin(t*.8)*.002;let sk=(s.shake||0)*(s.shk?1:Math.exp(-lt*4.5));if(sk){cam.position.add(new V3((hash(fi)-.5)*.09*sk,(hash(fi+99)-.5)*.09*sk,0).applyQuaternion(base.quaternion));roll+=(hash(fi+7)-.5)*.03*sk}cam.rotateZ(roll);cam.updateMatrixWorld();
 // pass 1
 if(lastSet!==s.set||s.shakecar||s.car||s.i!==lastShot){R.shadowMap.needsUpdate=lastSet!==s.set||!!s.car||!!st.S.userData.car;lastSet=s.set}lastShot=s.i;
 R.setRenderTarget(rtS);R.setClearColor(0x9ab,1);R.clear();R.render(S,cam);
 // pass 2
 const U=bgP.u;U.near.value=cam.near;U.far.value=cam.far;U.blur.value=(s.blur==null?(s.ch&&s.ch.length?3.2:0):s.blur);U.ink.value=U.blur.value>4?.35:.85;U.haze.value=s.fire?1.4:0;U.time.value=t;U.mul.value.set(...g.m).multiplyScalar(s.ex||1);U.add.value.set(...g.a);U.sat.value=g.s;U.con.value=g.c;U.em.value=s.g=='night'&&s.set=='street'?1:0;if(s.fire)U.mul.value.multiplyScalar(1+.05*Math.sin(t*19));
 rtA=s.pr&&s.pr.length?rt4:rt0;fin.u.t.value=rtA.texture;R.setRenderTarget(rtB);R.render(bgP.s,quadCam);R.setRenderTarget(rtA);R.clear();R.render(cpy.s,quadCam);
 // overlay
 while(rig.children.length>3)rig.remove(rig.children[3]);rig.position.copy(base.position);rig.quaternion.copy(base.quaternion);
 hl.intensity=1.9*(g.k[0]+g.k[1]+g.k[2])/3;hl.color.setRGB(...g.k);dl.intensity=2*(g.k[0]);
 const tn=Math.tan(cam.fov*Math.PI/360);let slot=0;
 for(const c0 of (s.ch||[])){const c=c0;slot++;const z=c.z||2.4,q=await card(c.c,slot),wpp=2*z*tn/1080;const sc=(c.s||1)*wpp*1000;const f=q.f;
  const fx=c.fx!=null?c.fx:(f?(f[4]?(f[0]+f[2])/2:f[5]):q.w/2),fy=c.fy!=null?c.fy:(f?(f[4]?(f[1]+f[3])/2:f[6]-130):q.h*.2);
  let X=c.x==null?.5:c.x,Y=c.y==null?.36:c.y;const en=c.in?1-Math.pow(1-cl(lt/.32),3):1;if(c.in=='l')X-=(1-en)*.8;if(c.in=='r')X+=(1-en)*.8;if(c.in=='b')Y+=(1-en)*.9;if(c.vx)X+=c.vx*lt;if(c.vy)Y+=c.vy*lt;
  let bob=0,ang=Math.sin(t*1.3+slot*2)*.012;const op=c.m||s.m?0:openAt(t,c.c[0]);ang+=op*.02*Math.sin(t*9);if(c.walk){bob=Math.abs(Math.sin(t*c.walk))*22;q.u.lean.value=Math.sin(t*c.walk)*.015}else q.u.lean.value=(c.lean||0);
  if(c.shiver)X+=(hash(fi*3)-.5)*.004*c.shiver;
  const px=(X-.5)*1920*wpp,py=(.5-Y)*1080*wpp;const fl=c.flip?-1:1;const gx=(fx-q.w/2)/1000*sc*fl,gy=(q.h-fy)/1000*sc;
  const ho=c.gal?Math.sin(t*15+c.gal*2)*.03:0;q.g.position.set(px-gx,py-gy+bob*wpp*(c.s||1)+(c.gal?Math.abs(Math.sin(t*7.5+c.gal*2))*.05:0),-z);q.g.scale.set(sc*fl,sc,1);q.g.rotation.z=(c.rot||0)*Math.PI/180+ho*.6;
  const Z=q.u;Z.br.value=(Math.sin(t*2.1+slot)*.5+.5)*(q.h>1000?5:0)*(c.br||1);Z.ang.value=(c.tilt||0)*Math.PI/180+ang;Z.op.value=op;
  const bp=2.6+hash(slot*5+c.c.charCodeAt(2))*1.9,bt=(t+slot*1.7)%bp;Z.bl.value=c.sleep?1:c.nob?0:bt<.17?Math.sin(bt/.17*Math.PI):0;Z.tear.value=c.tear?.001+((t*.55)%1):0;Z.gal.value=c.gal?1:0;Z.gt.value=t*15+(c.gal||0)*2;
  const km=c.g?GR[c.g]:g;Z.mul.value.set(...km.k).multiplyScalar((c.dim||1)*(s.fire?1+.05*Math.sin(t*19):1));Z.add.value.set(...km.ka);Z.rim.value.set(...km.r);Z.rd.value.set(c.rl?-10:10,-8);if(c.flip)Z.rd.value.x*=-1;Z.al.value=c.al==null?1:c.al;if(c.sil){Z.mul.value.multiplyScalar(.12)}
  q.q.renderOrder=100-z*10;if(c.sh){const h=shT.clone();h.scale.set(q.w/1000*sc*1.3*(c.shw||1),.10*sc,1);h.position.set(px,q.g.position.y-(bob*wpp)+.015*sc,-z-.001);h.renderOrder=99-z*10;rig.add(h)}
  rig.add(q.g)}
 for(const p of (s.pr||[])){const o=(await prop(p.p));if(!o.userData.enc){o.userData.enc=1;o.traverse(q=>{if(q.isMesh)enc(q.material)})}const z=p.z||2,wpp=2*z*tn/1080;let X=p.x==null?.5:p.x,Y=p.y==null?.5:p.y;const en=p.in?1-Math.pow(1-cl((lt-(p.dl||0))/.3),3):1;if(p.in=='b')Y+=(1-en)*1.1;if(p.in=='t')Y-=(1-en)*1.1;if(p.in=='l')X-=(1-en)*1.1;if(p.in=='r')X+=(1-en)*1.1;let sc=(p.s||.5)*1080*wpp;if(p.in=='pop')sc*=en*(1+.25*Math.sin(en*Math.PI));if(p.vx)X+=p.vx*lt;if(p.vy)Y+=p.vy*lt;
  o.position.set((X-.5)*1920*wpp,(.5-Y)*1080*wpp,-z);o.scale.setScalar(Math.max(.0001,sc));const r=p.r||[0,0,0];o.rotation.set(r[0],r[1]+(p.spin||0)*lt+Math.sin(t*1.2)*.04,r[2]+Math.sin(t*.9)*.015+(p.jit?(hash(fi)-.5)*.05*p.jit:0));
  o.traverse(q=>{if(q.isMesh)q.renderOrder=p.back?20-z:(p.ro||200-z*10)});if(p.lid!=null){o.traverse(q=>{if(q.userData.lid){const k=sm((lt-p.lid)/.5);q.userData.lid.position.set(.5*k,.55*k,-.1*k);q.userData.lid.rotation.z=-1.0*k}})}rig.add(o)}
 for(const b of(s.fx||[])){if(b=='smoke'){smokeM.uniforms.tm.value=t;smokeM.uniforms.a.value=s.sm||.75;smokeM.uniforms.col.value.set(...(s.fire?[.23,.12,.09]:[.35,.33,.36]));rig.add(smokeQ)}else{parts(b,(b=='burst'||b=='debris')?lt:t,1);rig.add(part)}}
 R.clearDepth();R.render(ov,cam);
 // final
 const X=fin.u;let wh=0,ox=0;const wIn=s.whip,wOut=nx&&nx.whip;const dur=.2;if(wIn&&lt<dur){const k=1-lt/dur;wh=.55*k*k;ox=(wIn=='r'?1:-1)*.10*k*k}if(wOut&&s.t1-t<dur*.7){const k=1-(s.t1-t)/(dur*.7);wh=.5*k*k;ox=-(wOut=='r'?1:-1)*.10*k*k}
 X.whip.value=wh;X.off.value.set(ox,0);X.zoomb.value=s.zb?s.zb*Math.exp(-lt*8):0;const fl=s.flash?Math.exp(-lt*(s.flash>1?4:9))*Math.min(1,s.flash):0;X.flash.value=fl*.85;X.fc.value.set(...(s.fc||[1,.98,.92]));
 let bk=0;if(s.fi)bk=Math.max(bk,1-cl(lt/s.fi));if(s.fo)bk=Math.max(bk,cl((lt-(D-s.fo))/(s.fo*.85)));if(s.cutAt&&lt>=s.cutAt)bk=1;X.black.value=bk;X.vig.value=s.vig==null?.6:s.vig;X.bloom.value=s.bloom==null?.55:s.bloom;X.desat.value=s.desat||0;X.red.value=s.red||0;X.time.value=t%10;X.glow.value=s.glow||0;
 let ci=-1;for(let i=0;i<CAPS.length;i++)if(t>=CAPS[i].s-.03&&t<CAPS[i].e-.03){ci=i;break}if(ci>=0&&!Q.get('nocap')&&!s.nocap){drawCap(ci);const a=t-CAPS[ci].s+.03;X.co.value=1;X.cs.value=a<.14?.80+.26*Math.sin(cl(a/.14)*Math.PI*.62)+0:1.0;if(a>=.14)X.cs.value=1;}else X.co.value=0;
 R.setRenderTarget(null);R.clear();R.render(fin.s,quadCam);return s.i}
window.boot=boot;window.frame=async(f,q)=>{await frame(f);return R.domElement.toDataURL('image/jpeg',q||.93)};
