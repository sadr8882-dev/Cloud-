import * as THREE from 'three';
const W=1920,H=1080,FPS=24,V3=THREE.Vector3;export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>{x=cl(x);return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
export const hash=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const mk=(fs,u)=>{const m=new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false});const s=new THREE.Scene();const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m);q.frustumCulled=false;s.add(q);return {s,u}};
const quadCam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H);R.autoClear=false;document.body.appendChild(R.domElement);
const rtA=new THREE.WebGLRenderTarget(W,H,{generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,depthBuffer:false});rtA.texture.colorSpace=THREE.NoColorSpace;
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
const CF=`varying vec2 v;uniform sampler2D t;uniform vec2 sz;uniform vec4 e;uniform vec4 m;uniform float er,op,bl,al,tear,flat_;uniform vec3 mul,add,rim;uniform vec2 rd;uniform vec4 sil;uniform float bias;
void main(){vec4 c=texture2D(t,v,bias);if(c.a<.01)discard;if(sil.a>0.){gl_FragColor=vec4(sil.rgb,c.a*sil.a*al);return;}vec2 p=vec2(v.x*sz.x,(1.-v.y)*sz.y);vec3 ink=vec3(.10,.06,.06);
if(m.z>0.&&op>.03){float h=m.z*(.16+op*.72),w=m.z*(1.02-.22*op);vec2 q=(p-vec2(m.x,m.y+h*.42))/vec2(w,h);float r=length(vec2(q.x,q.y>0.?q.y:q.y*1.25));float aw=7./m.z;
 float o=smoothstep(1.+aw*1.1,1.+aw*.5,r);vec3 mc=vec3(.30,.07,.08);mc=mix(mc,vec3(.80,.36,.36),smoothstep(.95,.75,length((q-vec2(0.,1.05))/vec2(.75,.75))));
 mc=mix(mc,vec3(.97,.95,.90),smoothstep(-.28,-.36,q.y+q.x*q.x*.12)*step(.12,op));mc=mix(ink,mc,smoothstep(1.02,.93,r));c.rgb=mix(c.rgb,mc,o);}
if(er>0.&&bl>.02){for(int i=0;i<2;i++){vec2 g=i==0?e.xy:e.zw;vec2 q=(p-g)/vec2(er*1.5,er*1.2);float r=length(q);if(r<1.){vec3 sk=texture2D(t,vec2(g.x/sz.x,1.-(g.y+er*2.1)/sz.y)).rgb;float lid=mix(-1.,.86,bl);float a=smoothstep(1.,.9,r);if(q.y<lid)c.rgb=mix(c.rgb,sk*.96,a);float ln=smoothstep(.17,.08,abs(q.y-lid+q.x*q.x*.25))*step(.3,bl);c.rgb=mix(c.rgb,ink,ln*a);}}}
if(tear>0.){for(int i=0;i<2;i++){vec2 g=i==0?e.xy:e.zw;float f=fract(tear+float(i)*.45);vec2 q=p-vec2(g.x+(i==0?-1.:1.)*er*.35,g.y+er*1.1+f*150.);float r=length(q/vec2(9.,q.y<0.?20.:11.));float a=smoothstep(1.,.75,r)*smoothstep(1.,.8,f);c.rgb=mix(c.rgb,mix(vec3(.55,.78,.95),vec3(1.),smoothstep(.6,.2,length(q-vec2(-2.,2.))/9.)),a);}}
float a2=texture2D(t,v+rd/sz).a;float rr=(1.-a2)*step(.5,c.a);c.rgb+=rim*rr*step(.2,dot(c.rgb,vec3(.33)));
float sh=.90+.10*smoothstep(1.,.1,v.y)*0.+.10*smoothstep(0.,.55,v.y);c.rgb*=mix(sh,1.,flat_);c.rgb=c.rgb*mul+add;gl_FragColor=vec4(c.rgb,c.a*al);}`;
const RED=/\b(ruin|burn|fire|bus|stopped|noon|dead|jammed|lost|gone|loser|nothing|smoke)\b/i,YEL=/\d|eighteen|thirty|forty|fifty|thousand|billion|million|twelfth|ninth|fourth|third|saturday|monday|june|march|nine\b|seven\b|eleven|twelve|fourteen|sixty|eight\b/i;
let CAPS,TLN;function caps(){const o=[];for(const l of TLN.lines){let g=[];const fl=()=>{if(g.length){o.push({s:g[0][1],e:g.at(-1)[2],w:g.map(x=>x[0]),sp:l.sp});g=[]}};for(const w of l.words){const len=g.map(x=>x[0]).join(' ').length;if(g.length&&(len+w[0].length>17||g.length>=4))fl();g.push(w);if(/[.,!?:]$/.test(w[0])||/\.\.\.$/.test(w[0]))fl()}fl()}
 for(let i=0;i<o.length;i++){const n=o[i+1];if(n&&n.s-o[i].e<.45)o[i].e=n.s;else o[i].e+=.25}return o.filter(c=>/[a-z0-9]/i.test(c.w.join('')))}
let capK=-1;function drawCap(i){if(capK===i)return;capK=i;cg.clearRect(0,0,1920,300);const c=CAPS[i];const s=c.w.join(' ').replace(/[,.]+$/,x=>x.includes('...')?'...':'').toUpperCase();cg.font='900 104px Mont';cg.textAlign='left';cg.textBaseline='middle';cg.lineJoin='round';let W0=cg.measureText(s).width,fs=104;if(W0>1650){fs=104*1650/W0;cg.font=`900 ${fs}px Mont`;W0=cg.measureText(s).width}let x=960-W0/2;const red=RED.test(s);
 const ws=s.split(' ');let X=x;for(const p of[0,1,2]){X=x;for(const w of ws){const y=150;if(p==0){cg.strokeStyle='rgba(0,0,0,.45)';cg.lineWidth=30;cg.strokeText(w,X,y+8)}if(p==1){cg.strokeStyle='#0b0808';cg.lineWidth=22;cg.strokeText(w,X,y)}if(p==2){cg.fillStyle=red?'#ff4a3d':YEL.test(w)?'#ffd83a':'#ffffff';cg.fillText(w,X,y)}X+=cg.measureText(w+' ').width}}capT.needsUpdate=true}
