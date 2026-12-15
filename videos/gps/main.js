// How GPS works — "Low-Poly Neon 3D": flat-shaded low-poly shapes, glowing neon edges, bloom. Minimal palette.
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';

const W = 1080, H = 1920;
const CYAN = 0x5ef2ff, PINK = 0xff4f8b, DIM = 0x1d3b4a, BGC = 0x05070c;
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
stage.prepend(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(BGC);
scene.fog = new THREE.Fog(BGC, 120, 320);
const camera = new THREE.PerspectiveCamera(34, W / H, 0.5, 1000);
scene.add(new THREE.HemisphereLight(0x6fdcff, 0x05070c, 0.5));
const key = new THREE.DirectionalLight(0xbfefff, 1.4); key.position.set(40, 50, 60); scene.add(key);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 1.1, 0.55, 0.12));
composer.addPass(new OutputPass());

// ---------- helpers ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = (p) => 1 - Math.pow(1 - clamp(p), 3);
const inout = (p) => { p = clamp(p); return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
const rnd = (s) => { const v = Math.sin(s * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
const neon = (color = CYAN, opacity = 0.9) => new THREE.LineBasicMaterial({ color, transparent: true, opacity });
const solid = (color = 0x0b1520) => new THREE.MeshStandardMaterial({ color, flatShading: true, roughness: 0.85, metalness: 0.1 });
function lowpoly(geo, fill = 0x0b1520, edge = CYAN, edgeOpacity = 0.85, threshold = 1) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(geo, solid(fill)));
  g.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, threshold), neon(edge, edgeOpacity)));
  return g;
}
function ring(r, color = CYAN, opacity = 0.5, seg = 96) {
  const pts = []; for (let i = 0; i <= seg; i++) { const a = i / seg * Math.PI * 2; pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r)); }
  return new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), neon(color, opacity));
}
function wireSphere(r, color = CYAN, opacity = 0.35) { return new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(r, 2)), neon(color, opacity)); }
function earth(r = 10) {
  const geo = new THREE.IcosahedronGeometry(r, 3);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i); const n = rnd(Math.round(v.x * 3) * 7.1 + Math.round(v.y * 3) * 3.3 + Math.round(v.z * 3)); v.multiplyScalar(1 + (n - 0.5) * 0.05); p.setXYZ(i, v.x, v.y, v.z); }
  geo.computeVertexNormals();
  return lowpoly(geo, 0x081622, CYAN, 0.35, 1);
}
function satellite(s = 1) {
  const g = new THREE.Group();
  g.add(lowpoly(new THREE.OctahedronGeometry(1.1 * s, 0), 0x0d2030, CYAN, 1));
  for (const sx of [-1, 1]) { const panel = lowpoly(new THREE.BoxGeometry(2.6 * s, 0.08 * s, 1.1 * s), 0x0a1a28, CYAN, 0.9); panel.position.x = sx * 2.4 * s; g.add(panel); }
  return g;
}
function pin(color = PINK) {
  const g = new THREE.Group();
  const cone = lowpoly(new THREE.ConeGeometry(0.6, 1.6, 5), 0x2a0a16, color, 1); cone.rotation.x = Math.PI; cone.position.y = 0.8; g.add(cone);
  const ball = lowpoly(new THREE.IcosahedronGeometry(0.7, 0), 0x2a0a16, color, 1); ball.position.y = 1.9; g.add(ball);
  return g;
}
function line3(a, b, color = CYAN, opacity = 0.8) { return new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]), neon(color, opacity)); }
function setLine(l, a, b) { l.geometry.setFromPoints([a, b]); }
function grid(size, div, color = DIM, opacity = 0.6) { const g = new THREE.GridHelper(size, div, color, color); g.material.transparent = true; g.material.opacity = opacity; return g; }
function group(...c) { const g = new THREE.Group(); c.forEach((o) => g.add(o)); scene.add(g); g.visible = false; return g; }
const onSphere = (r, lat, lon) => new THREE.Vector3(r * Math.cos(lat) * Math.cos(lon), r * Math.sin(lat), r * Math.cos(lat) * Math.sin(lon));

function placePin(p, lat, lon) { const pos = onSphere(10.05, lat, lon); p.position.copy(pos); p.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), pos.clone().normalize()); }
// ---------- scenes ----------
const S = {};
{ // intro: earth + pin
  const e = earth(10), p = pin(); e.add(p); placePin(p, 0.45, Math.PI / 2 + 0.5); const g = group(e);
  S.intro = { g, cam: [0, 2, 82], look: [0, 1, 0], update(u) {
    e.rotation.set(0.3, -0.5 + u * 0.12, 0);
    p.scale.setScalar(ease((u - 1.2) / 0.6) + 0.001);
  } };
}
{ // sats: orbits
  const e = earth(6); const orbits = [], sats = [];
  for (let i = 0; i < 6; i++) { const o = new THREE.Group(); o.add(ring(17, CYAN, 0.18)); o.rotation.set(0.96, i * Math.PI / 3, 0); orbits.push(o);
    for (let k = 0; k < 2; k++) { const s = satellite(0.55); o.add(s); sats.push([s, i, k]); } }
  const g = group(e, ...orbits);
  S.sats = { g, cam: [0, 20, 98], look: [0, 1, 0], update(u) {
    e.rotation.y = u * 0.2;
    sats.forEach(([s, i, k]) => { const a = u * 0.35 + k * Math.PI + i * 0.7; s.position.set(Math.cos(a) * 17, 0, Math.sin(a) * 17); s.rotation.y = -a; });
    orbits.forEach((o, i) => { o.scale.setScalar(ease((u - i * 0.12) / 0.8) + 0.001); });
    g.rotation.y = u * 0.05;
  } };
}
{ // signal: one satellite broadcasting pulses toward the ground
  const sat = satellite(1.1); sat.position.set(0, 13, 0);
  const ground = grid(60, 24, DIM, 0.7); ground.position.y = -6;
  const p = pin(); p.position.set(0, -6, 0); p.scale.setScalar(1.6);
  const pulses = Array.from({ length: 3 }, () => new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(1, 1)), neon(CYAN, 0.4)));
  const g = group(sat, ground, p, ...pulses);
  S.signal = { g, cam: [0, 8, 74], look: [0, 4, 0], update(u) {
    sat.rotation.y = u * 0.6; sat.position.y = 13 + Math.sin(u * 1.5) * 0.4;
    pulses.forEach((ps, i) => { const k = ((u * 0.55 + i / pulses.length) % 1); ps.position.copy(sat.position); ps.scale.setScalar(1 + k * 24); ps.material.opacity = Math.pow(1 - k, 2) * 0.35; ps.rotation.y = u * 0.2; });
  } };
}
{ // distance: signal travels a line, time -> distance
  const sat = satellite(1.0); sat.position.set(-9, 22, 0);
  const ground = grid(60, 24, DIM, 0.7); ground.position.y = -6;
  const p = pin(); p.position.set(7, -6, 0); p.scale.setScalar(1.6);
  const trail = line3(sat.position, sat.position, CYAN, 1);
  const dot = lowpoly(new THREE.IcosahedronGeometry(0.6, 0), 0x0d2030, CYAN, 1);
  const g = group(sat, ground, p, trail, dot);
  S.distance = { g, cam: [0, 6, 66], look: [0, 6, 0], update(u) {
    sat.rotation.y = u * 0.6;
    const k = inout((u - 0.4) / 2.0); const a = sat.position, b = new THREE.Vector3(7, -4, 0);
    const c = a.clone().lerp(b, k); setLine(trail, a, c); dot.position.copy(c); dot.visible = k > 0 && k < 1;
  } };
}
{ // trilateration: spheres around satellites meet at one point
  const sp = [[-14, 16, -4], [14, 18, -6], [0, 22, 10], [4, 14, -16]].map(([x, y, z]) => new THREE.Vector3(x, y, z));
  const target = new THREE.Vector3(0, -2, 0);
  const sats = sp.map((v) => { const s = satellite(0.7); s.position.copy(v); return s; });
  const shells = sp.map((v) => { const w = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(1, 1)), neon(CYAN, 0.16)); w.position.copy(v); return w; });
  const ground = grid(70, 28, DIM, 0.6); ground.position.y = -2;
  const p = pin(); p.position.copy(target); p.scale.setScalar(1.5);
  const g = group(...sats, ...shells, ground, p);
  S.trilat = { g, cam: [0, 12, 110], look: [0, 6, 0], update(u) {
    shells.forEach((w, i) => { const r = sp[i].distanceTo(target); w.scale.setScalar(Math.max(0.01, r * ease((u - i * 0.35) / 1.4))); w.rotation.y = u * 0.15; });
    sats.forEach((s, i) => (s.rotation.y = u * 0.5 + i));
    p.scale.setScalar(1.5 * ease((u - 2.4) / 0.5) + 0.001);
    g.rotation.y = Math.sin(u * 0.4) * 0.3;
  } };
}
{ // einstein: two clocks, the orbiting one runs fast
  function clock(color) {
    const c = new THREE.Group();
    c.add(lowpoly(new THREE.CylinderGeometry(5, 5, 0.6, 12), 0x0a1622, color, 0.9));
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; const t = line3(new THREE.Vector3(Math.cos(a) * 4, 0.4, Math.sin(a) * 4), new THREE.Vector3(Math.cos(a) * 4.6, 0.4, Math.sin(a) * 4.6), color, 0.9); c.add(t); }
    const hand = line3(new THREE.Vector3(0, 0.45, 0), new THREE.Vector3(0, 0.45, -3.8), color, 1); c.add(hand); c.userData.hand = hand;
    c.rotation.x = Math.PI / 2; return c;
  }
  const up = clock(CYAN), down = clock(0x9aa7b0);
  up.position.set(0, 20, 0); down.position.set(0, 2, 0);
  const sat = satellite(0.8); sat.position.set(8.5, 22.5, 0);
  const ground = grid(50, 20, DIM, 0.5); ground.position.y = -5;
  const g = group(up, down, sat, ground);
  S.einstein = { g, cam: [0, 11, 70], look: [0, 11, 0], update(u) {
    up.userData.hand.rotation.y = -u * 1.25; down.userData.hand.rotation.y = -u * 1.0;
    sat.rotation.y = u;
  } };
}
{ // drift: map grid, true point vs drifting estimate
  const map = grid(80, 32, DIM, 0.8);
  const truth = pin(0x9aa7b0); truth.scale.setScalar(1.4);
  const est = pin(PINK); est.scale.setScalar(1.6);
  const trailPts = []; const trail = new THREE.Line(new THREE.BufferGeometry(), neon(PINK, 0.8));
  const g = group(map, truth, est, trail);
  S.drift = { g, cam: [4, 40, 44], look: [5, 0, -2], update(u) {
    const k = ease((u - 0.6) / 3.8);
    const pos = new THREE.Vector3(k * 13, 0, -k * 6 + Math.sin(k * 6) * 1.5);
    est.position.copy(pos);
    trailPts.length = 0; for (let i = 0; i <= 40; i++) { const q = k * i / 40; trailPts.push(new THREE.Vector3(q * 13, 0.1, -q * 6 + Math.sin(q * 6) * 1.5)); }
    trail.geometry.setFromPoints(trailPts);
  } };
}
{ // history: a jet straying off its planned route
  const map = grid(90, 30, DIM, 0.6);
  const plan = line3(new THREE.Vector3(-30, 0.1, 18), new THREE.Vector3(30, 0.1, -18), 0x9aa7b0, 0.6);
  const jet = new THREE.Group();
  const body = lowpoly(new THREE.ConeGeometry(0.9, 6, 6), 0x0d2030, CYAN, 1); body.rotation.z = -Math.PI / 2; jet.add(body);
  const wing = lowpoly(new THREE.BoxGeometry(1.6, 0.15, 7), 0x0d2030, CYAN, 1); wing.position.x = -0.4; jet.add(wing);
  const tail = lowpoly(new THREE.BoxGeometry(1, 0.15, 2.6), 0x0d2030, CYAN, 1); tail.position.x = -2.6; jet.add(tail);
  const pts = []; const path = new THREE.Line(new THREE.BufferGeometry(), neon(CYAN, 0.9));
  const g = group(map, plan, jet, path);
  const route = (q) => { const base = new THREE.Vector3(-30 + 60 * q, 6, 18 - 36 * q); base.z -= Math.pow(q, 2) * 22; return base; };
  S.history = { g, cam: [0, 52, 64], look: [0, 0, 0], update(u) {
    const q = clamp(u / 7.2);
    jet.position.copy(route(q)); const nx = route(Math.min(1, q + 0.01)); jet.lookAt(nx); jet.rotateY(-Math.PI / 2);
    pts.length = 0; for (let i = 0; i <= 60; i++) pts.push(route(q * i / 60).setY(0.15)); path.geometry.setFromPoints(pts);
  } };
}
{ // outro
  const e = earth(10), p = pin(); e.add(p); placePin(p, 0.45, Math.PI / 2 + 0.5); const g = group(e);
  S.outro = { g, cam: [0, -4, 92], look: [0, -4, 0], update(u) {
    e.rotation.set(0.3, -0.35 + u * 0.08, 0);
  } };
}

// ---------- overlay ----------
const $ = (id) => document.getElementById(id);
const LABELS = {
  sats: [[1.0, '~20,200 km  ·  ~31 satellites']], signal: [[1.2, 'radio signal  ·  speed of light']],
  distance: [[2.4, '0.067 s  →  20,200 km']], trilat: [[2.6, '4 satellites  →  1 point']],
  einstein: [[2.4, 'orbit clock: +38 μs / day']], drift: [[2.0, '≈ 10 km / day without correction']],
  history: [[0.6, '1983']],
};
let TL;
window.setup = async (tl) => { TL = tl; await Promise.all(['400', '500'].map((w) => document.fonts.load(`${w} 40px Inter`))); };
window.renderFrame = (t) => {
  let idx = TL.scenes.findIndex((s, i) => t < (TL.scenes[i + 1]?.start ?? Infinity)); if (idx < 0) idx = 0;
  const s = TL.scenes[idx], u = Math.max(0, t - (idx === 0 ? 0 : s.start));
  for (const k in S) S[k].g.visible = k === s.id;
  const sc = S[s.id];
  const drift = Math.sin(t * 0.25) * 2.5;
  camera.position.set(sc.cam[0] + drift, sc.cam[1], sc.cam[2]); camera.lookAt(...sc.look);
  sc.update(u);
  const lab = (LABELS[s.id] || []).filter(([at]) => u >= at).pop();
  const L = $('label'); L.textContent = lab ? lab[1] : ''; L.style.opacity = lab ? clamp((u - lab[0]) / 0.4) : 0;
  const sx = $('subs').getContext('2d'); sx.clearRect(0, 0, W, H);
  if (s.id !== 'outro') window.drawSubs(sx, s, t - s.start, { y: 1600, size: 46, font: 'Inter', color: '#eaf6f8' });
  $('end').style.opacity = s.id === 'outro' ? clamp((u - 0.6) / 0.8) : 0;
  composer.render();
};
