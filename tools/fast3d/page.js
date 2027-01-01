// Runs in the page before the cartoon's bundle. It rewrites three known shader fragments so that work whose
// result is exactly zero is skipped. The picture stays the same bit for bit. A shader that does not contain a
// fragment word for word is left alone.
(() => {
  const F = window.FAST = Object.assign({ dof: 1, rays: 1, snow: 1 }, window.FAST), on = F.on = {};
  const LOOP = 'for(int i=1;i<=36;i++){float r=sqrt(float(i)/36.);', COC = 'float C(float d){return clamp(ap*abs(1./fd-1./d),0.,1.);}';
  const RAYS = 'if(sp.z>0.){', RAYS_END = '*sp.z*smoothstep(3.,14.,d);}';
  const SNOW = /sK=smoothstep\(\.34,\.52,normalize\(wNs\)\.y\+\.34\*\(fb\(wQs\*1\.7\)-\.5\)\)/;
  const has = (f, ...a) => a.every(x => f.includes(x));

  // Snow on walls: the noise moves the edge by 0.17 at most, so outside 0.169..0.691 the answer is 0 or 1 without it.
  const ss = WebGL2RenderingContext.prototype.shaderSource;
  WebGL2RenderingContext.prototype.shaderSource = function (h, src) {
    if (F.snow && SNOW.test(src)) { on.snow = 1; src = src.replace(SNOW, 'float fsY=normalize(wNs).y;sK=(fsY<.169?0.:fsY>.691?1.:smoothstep(.34,.52,fsY+.34*(fb(wQs*1.7)-.5)))'); }
    return ss.call(this, h, src);
  };

  // Final pass: a 54x96 map of 20 px tiles holds the largest blur circle in each tile.
  const TW = 54, TH = 96, devtools = window.__THREE_DEVTOOLS__ = new EventTarget();
  devtools.addEventListener('observe', e => {
    const r = e.detail; if (!r.isWebGLRenderer) return;
    const render = r.render, setTarget = r.setRenderTarget, seen = new WeakMap(); let Target;
    r.setRenderTarget = function (t, ...a) { if (t && t.isWebGLRenderTarget && !t.isWebGLCubeRenderTarget) Target = t.constructor; return setTarget.call(r, t, ...a); };
    const prepare = m => {
      const u = m.uniforms; let f = m.fragmentShader;
      if (!Target || !u || !u.ap || !u.fd || !u.z || !u.n || !u.f || !has(f, LOOP, COC, '*r*20.*px', 'px=vec2(1./1080.,1./1920.)', 'smoothstep(r-.12,r+.12,cq)')) return null;
      const tile = new Target(TW, TH, { type: 1016, minFilter: 1003, magFilter: 1003, depthBuffer: false });
      const tm = new m.constructor({ depthTest: false, depthWrite: false, uniforms: { z: u.z, n: u.n, f: u.f, fd: u.fd, ap: u.ap },
        vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}',
        fragmentShader: `uniform highp sampler2D z;uniform float n,f,fd,ap;${COC}
void main(){vec2 N=vec2(${TW}.,${TH}.),a=floor(gl_FragCoord.xy);float M=0.;
{ivec2 S=textureSize(z,0);vec2 k=vec2(S)/N;ivec2 p=ivec2(floor(a*k)),q=min(ivec2(ceil((a+1.)*k)),S);for(int y=p.y;y<q.y;y++)for(int x=p.x;x<q.x;x++){float v=texelFetch(z,ivec2(x,y),0).r;M=max(M,C(n*f/(f-v*(f-n))));}}
gl_FragColor=vec4(M+.002);}` });
      u.fastT = { value: tile.texture };
      f = f.replace('void main(){', 'uniform sampler2D fastT;void main(){ivec2 fK=ivec2(u*vec2(' + TW + '.,' + TH + '.));');
      on.dof = 1; f = f.replace(LOOP, `float fM=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)fM=max(fM,texelFetch(fastT,clamp(fK+ivec2(x,y),ivec2(0),ivec2(${TW - 1},${TH - 1})),0).r);` + LOOP + 'if(r-.12>=fM)break;');
      if (F.rays && has(f, RAYS, RAYS_END)) { on.rays = 1; f = f.replace(RAYS, 'if(sp.z>0.&&d>3.){'); }
      m.fragmentShader = f; m.needsUpdate = true;
      return { tile, tm };
    };
    r.render = function (s, c) {
      const m = s.isMesh && s.material;
      if (!m || !m.isShaderMaterial) return render.call(r, s, c);
      if (!seen.has(m)) seen.set(m, F.dof ? prepare(m) : null);
      const q = seen.get(m);
      if (q && m.uniforms.ap.value > .001) { const t = r.getRenderTarget(); s.material = q.tm; r.setRenderTarget(q.tile); render.call(r, s, c); s.material = m; r.setRenderTarget(t); }
      return render.call(r, s, c);
    };
  });
})();
