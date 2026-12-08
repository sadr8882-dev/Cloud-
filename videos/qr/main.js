// QR code explainer — "HD Pixel Sprite 3D" style: pixel-art sprites extruded into lit voxels.
import * as THREE from 'three';
import QRCode from 'qrcode';

const W = 1080, H = 1920;
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
stage.prepend(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, W / H, 1, 1000);
scene.add(new THREE.HemisphereLight(0xfff4e0, 0x3a2a55, 1.25));
const sun = new THREE.DirectionalLight(0xffffff, 2.4);
sun.position.set(30, 60, 50);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 200 });
sun.shadow.bias = -0.0008;
scene.add(sun);
const rim = new THREE.DirectionalLight(0x9fd8ff, 0.9);
rim.position.set(-40, 20, -30);
scene.add(rim);

const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ opacity: 0.28 }));
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

// ---------- helpers ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = (p) => 1 - Math.pow(1 - clamp(p), 3);
const back = (p) => { p = clamp(p); const s = 1.8; return 1 + (s + 1) * Math.pow(p - 1, 3) + s * Math.pow(p - 1, 2); };
const rnd = (s) => { const v = Math.sin(s * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
const boxGeo = new THREE.BoxGeometry(0.94, 0.94, 0.94);
const mat = new THREE.MeshStandardMaterial({ roughness: 0.55, metalness: 0.05 });
const glowMat = new THREE.MeshStandardMaterial({ roughness: 0.4, emissive: 0xffd23f, emissiveIntensity: 0.9, color: 0xffd23f });
const dummy = new THREE.Object3D();
const col = new THREE.Color();

// A voxel sprite from a list of cells {x,y,z,c}. anim(i, cell, out) may tweak position/scale/rotation per cube.
function voxels(cells, material = mat) {
  const mesh = new THREE.InstancedMesh(boxGeo, material, cells.length);
  mesh.castShadow = true; mesh.receiveShadow = true;
  cells.forEach((cl, i) => { mesh.setColorAt(i, col.set(cl.c)); });
  mesh.userData.cells = cells;
  mesh.userData.update = (anim) => {
    cells.forEach((cl, i) => {
      dummy.position.set(cl.x, cl.y, cl.z); dummy.scale.setScalar(1); dummy.rotation.set(0, 0, 0);
      if (anim) anim(i, cl, dummy);
      dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
  mesh.userData.update();
  return mesh;
}
// pixel map rows (top -> bottom) + palette -> centered cells, extruded `depth` voxels
function sprite(rows, pal, depth = 2) {
  const h = rows.length, w = Math.max(...rows.map((r) => r.length)), cells = [];
  rows.forEach((r, yi) => [...r].forEach((ch, xi) => {
    if (ch === '.' || ch === ' ' || !pal[ch]) return;
    for (let z = 0; z < depth; z++) cells.push({ x: xi - (w - 1) / 2, y: (h - 1 - yi), z: z - (depth - 1) / 2, c: pal[ch], ch });
  }));
  return cells;
}
function group(...children) { const g = new THREE.Group(); children.forEach((c) => g.add(c)); scene.add(g); g.visible = false; return g; }

// ---------- the QR (real, scannable: opens the donation site) ----------
const qr = QRCode.create('https://sadr8882-dev.github.io/Cloud-/', { errorCorrectionLevel: 'M' });
const N = qr.modules.size;
const qrBits = (x, y) => qr.modules.get(y, x);           // true = dark
function qrRows(quiet = 1) {
  const rows = [];
  for (let y = -quiet; y < N + quiet; y++) { let r = ''; for (let x = -quiet; x < N + quiet; x++) r += (x >= 0 && y >= 0 && x < N && y < N && qrBits(x, y)) ? 'k' : 'w'; rows.push(r); }
  return rows;
}
const isFinder = (x, y) => (x < 7 && y < 7) || (x >= N - 7 && y < 7) || (x < 7 && y >= N - 7);

// ---------- sprites ----------
const P = { k: '#1b1730', w: '#f7f3ea', g: '#5b5f73', s: '#8fd3ff', r: '#e84855', y: '#ffd23f', o: '#ff8c42', b: '#3d7dd8', t: '#2a9d8f', n: '#8a5a3b', d: '#c99a63', l: '#a7e06b', p: '#ff6fae', c: '#6b4226' };
const PHONE = [
  '.gggggggggggg.', 'gkkkkkkkkkkkkg', 'gkkkkggkkkkkkg', 'gksssssssssskg', 'gkswwwwwwwwwskg'.slice(0, 14), 'gkswkkkwkkkwskg'.slice(0, 14),
  'gkswkwkwwwkwsk'.slice(0, 14), 'gkswkkkwkwkwsk'.slice(0, 14), 'gkswwwwwwkwwsk'.slice(0, 14), 'gkswkwkkwwkksk'.slice(0, 14),
  'gkswwkwkwkwwsk'.slice(0, 14), 'gkswkkkwkwkwsk'.slice(0, 14), 'gkswkwkwkkwwsk'.slice(0, 14), 'gkswkkkwwkkwsk'.slice(0, 14),
  'gkswwwwwwwwwsk'.slice(0, 14), 'gksssssssssskg', 'gksssssssssskg', 'gksssssssssskg', 'gkkkkkkkkkkkkg', 'gkkkkkggkkkkkg', '.gggggggggggg.',
].map((r) => r.padEnd(14, 'g'));
const QMARK = ['.yyyy.', 'yy..yy', '....yy', '...yy.', '..yy..', '..yy..', '......', '..yy..', '..yy..'];
const CAR = [
  '......rrrrrrr.........', '.....rssssrssr........', '....rssssrrsssr.......', 'rrrrrrrrrrrrrrrrrrrrr.',
  'rrrrrrrrrrrrrrrrrrrrrr', 'rrryrrrrrrrrrrrrrryrrr', 'rrrkkkrrrrrrrrrrkkkrrr', '...kgk..........kgk...', '....k............k....',
];
const GEAR = ['...ggg...', '.gggggg..', '.gg...gg.', 'ggg.k.ggg', 'gg.kkk.gg', 'ggg.k.ggg', '.gg...gg.', '..gggggg.', '...ggg...'];
const CRATE = ['dddddd', 'dnddnd', 'ddnndd', 'ddnndd', 'dnddnd', 'dddddd'];
const FLAG = ['wwwwwwwwwwww', 'wwwwwwwwwwww', 'wwwwwrrwwwww', 'wwwwrrrrwwww', 'wwwwrrrrwwww', 'wwwwwrrwwwww', 'wwwwwwwwwwww', 'wwwwwwwwwwww'];
const BARCODE = ['kwkkwkwwkkwkwkkwkwwkwk', 'kwkkwkwwkkwkwkkwkwwkwk', 'kwkkwkwwkkwkwkkwkwwkwk', 'kwkkwkwwkkwkwkkwkwwkwk', 'kwkkwkwwkkwkwkkwkwwkwk', 'kwkkwkwwkkwkwkkwkwwkwk', 'kwkkwkwwkkwkwkkwkwwkwk', 'kwkkwkwwkkwkwkkwkwwkwk'];
const BANANA = [
  '..........cc..', '.........cyy..', '........yyyy..', '.......yyyyy..', '......yyyyy...', '.....yyyyyy...', '...yyyyyyy....',
  '.yyyyyyyy.....', 'yyyyyyyy......', 'cyyyyy........', '.cc...........',
];

// ---------- scenes ----------
const S = {};
{ // intro: phone with QR + question mark
  const phone = voxels(sprite(PHONE, P, 3)); const q = voxels(sprite(QMARK, P, 2));
  const g = group(phone, q);
  S.intro = { g, cam: [0, 16, 82], look: [0, 9, 0], bg: 'linear-gradient(#7b5cff,#ff8fb1)', update(u) {
    phone.position.set(-3, 1 + Math.sin(u * 2) * 0.4, 0); phone.rotation.y = Math.sin(u * 1.2) * 0.35;
    const s = back((u - 1.2) / 0.5); q.scale.setScalar(Math.max(0.001, s)); q.position.set(8, 12 + Math.sin(u * 3) * 0.6, 3); q.rotation.y = u * 1.5;
  } };
}
{ // factory: car on conveyor, crates, gears, Japan flag
  const car = voxels(sprite(CAR, P, 6));
  const belt = voxels(Array.from({ length: 40 * 6 }, (_, i) => ({ x: (i % 40) - 19.5, y: 0, z: Math.floor(i / 40) - 2.5, c: (i % 40) % 4 < 2 ? '#3a3a4a' : '#4c4c60' })));
  const crates = [0, 1, 2].map(() => voxels(sprite(CRATE, P, 6)));
  const gears = [0, 1].map(() => voxels(sprite(GEAR, P, 2)));
  const flag = voxels(sprite(FLAG, P, 1)); const pole = voxels(Array.from({ length: 16 }, (_, i) => ({ x: 0, y: i, z: 0, c: '#5b5f73' })));
  const g = group(car, belt, ...crates, ...gears, flag, pole);
  S.factory = { g, cam: [0, 34, 105], look: [0, 4, 0], bg: 'linear-gradient(#ffd166,#ff9f68)', update(u) {
    belt.userData.update((i, cl, d) => { d.position.x = ((cl.x + 20 + u * 3) % 40) - 20; });
    car.position.set(-6 + Math.sin(u * 0.8) * 1.5, 1, 0);
    crates.forEach((c, i) => { c.position.set(((i * 13 + u * 3) % 40) - 20, 1, 6); c.scale.setScalar(0.8); });
    gears.forEach((gr, i) => { gr.position.set(i ? 5 : 10, i ? 16 : 21, -6); gr.rotation.z = (i ? 1 : -1) * u * 1.5; gr.scale.setScalar(i ? 1.3 : 1); });
    flag.position.set(-13, 18, -6); pole.position.set(-19, 4, -6);
    flag.userData.update((i, cl, d) => { d.position.z = Math.sin(cl.x * 0.6 - u * 5) * 0.8; });
    g.rotation.y = -0.25 + Math.sin(u * 0.4) * 0.08;
  } };
}
{ // barcode vs QR
  const bar = voxels(sprite(BARCODE, P, 2));
  const big = voxels(sprite(qrRows(1), P, 2));
  const g = group(bar, big);
  S.barcode = { g, cam: [0, 22, 128], look: [0, 15, 0], bg: 'linear-gradient(#3dd6d0,#2a7de1)', update(u) {
    bar.position.set(0, 30, 0); bar.scale.setScalar(0.9);
    const s = back((u - 4.0) / 0.8);
    big.position.set(0, 1, 0); big.scale.setScalar(Math.max(0.001, s * 0.8));
    big.rotation.y = Math.sin(u * 0.8) * 0.25;
  } };
}
{ // Go board with stones dropping
  const board = voxels(Array.from({ length: 19 * 19 }, (_, i) => { const x = i % 19, z = Math.floor(i / 19); return { x: x - 9, y: 0, z: z - 9, c: (x % 2 === 0 || z % 2 === 0) ? '#a8743f' : '#d9a066' }; }));
  const stones = []; for (let i = 0; i < 26; i++) { const x = Math.floor(rnd(i * 3.1) * 9), z = Math.floor(rnd(i * 7.7) * 9); stones.push({ x: x * 2 - 8, y: 1, z: z * 2 - 8, c: i % 2 ? '#f7f3ea' : '#1b1730', i }); }
  const st = voxels(stones);
  const g = group(board, st);
  S.go = { g, cam: [0, 52, 50], look: [0, -2, 3], bg: 'linear-gradient(#2d6a4f,#95d5b2)', update(u) {
    st.userData.update((i, cl, d) => { const tt = u - i * 0.12; const fall = clamp(tt / 0.35); d.position.y = 1 + (1 - ease(fall)) * 25; d.scale.setScalar(tt < 0 ? 0.001 : 1.6); d.scale.y = tt < 0 ? 0.001 : 0.9; });
    g.rotation.y = u * 0.25;
  } };
}
{ // bits: QR assembling, dark squares rise
  const cells = []; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) cells.push({ x: x - (N - 1) / 2, y: 0, z: y - (N - 1) / 2, c: qrBits(x, y) ? '#1b1730' : '#f7f3ea', dark: qrBits(x, y), gx: x, gy: y });
  const m = voxels(cells);
  const g = group(m);
  S.bits = { g, cam: [0, 92, 62], look: [0, -2, 6], bg: 'linear-gradient(#ff6fae,#7b5cff)', update(u) {
    m.userData.update((i, cl, d) => {
      const delay = (cl.gy + cl.gx * 0.3) * 0.045; const tt = clamp((u - delay) / 0.5);
      d.position.y = (1 - ease(tt)) * 30 + (cl.dark ? ease(clamp((u - 3.2) / 0.6)) * 1.2 : 0);
      d.scale.setScalar(tt <= 0 ? 0.001 : 1); if (cl.dark) d.scale.y = 1 + ease(clamp((u - 3.2) / 0.6)) * 1.4;
    });
    g.rotation.y = Math.sin(u * 0.5) * 0.3;
  } };
}
{ // finder squares glow, code flips upside down, scanner
  const cells = []; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) cells.push({ x: x - (N - 1) / 2, y: (N - 1) / 2 - y, z: 0, c: qrBits(x, y) ? '#1b1730' : '#f7f3ea', f: isFinder(x, y) && qrBits(x, y) });
  const base = voxels(cells.filter((c) => !c.f)); const fin = voxels(cells.filter((c) => c.f).map((c) => ({ ...c, c: '#ffd23f' })), glowMat);
  const g = group(base, fin);
  S.finder = { g, cam: [0, 18, 122], look: [0, 13, 0], bg: 'linear-gradient(#1b1730,#3d2c8d)', update(u) {
    g.position.set(0, 17, 0);
    const pulse = u > 0.6 ? 0.6 + Math.sin(u * 8) * 0.4 : 0; glowMat.emissiveIntensity = pulse;
    fin.userData.update((i, cl, d) => { d.position.z = u > 0.6 ? 0.8 + Math.sin(u * 8) * 0.3 : 0; });
    g.rotation.z = Math.PI * ease(clamp((u - 2.2) / 1.2));
    g.rotation.y = Math.sin(u * 0.9) * 0.2;
  } };
}
{ // damage: 30% of cubes fall away
  const cells = []; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const dx = x - N * 0.72, dy = y - N * 0.7; cells.push({ x: x - (N - 1) / 2, y: (N - 1) / 2 - y, z: 0, c: qrBits(x, y) ? '#1b1730' : '#f7f3ea', hit: !isFinder(x, y) && (dx * dx + dy * dy < 75 || rnd(x * 31 + y) < 0.06), r: rnd(x * 13 + y * 7) }); }
  const m = voxels(cells);
  const g = group(m);
  S.damage = { g, cam: [0, 18, 122], look: [0, 13, 0], bg: 'linear-gradient(#e84855,#ff9f68)', update(u) {
    g.position.set(0, 17, 0); g.rotation.y = Math.sin(u) * 0.2;
    m.userData.update((i, cl, d) => { if (!cl.hit) return; const tt = Math.max(0, u - 0.4 - cl.r * 0.6); d.position.y -= 18 * tt * tt; d.position.z += tt * 6 * (cl.r - 0.3); d.rotation.set(tt * 4 * cl.r, tt * 3, 0); if (d.position.y < -30) d.scale.setScalar(0.001); });
  } };
}
{ // free: QR codes everywhere
  const items = [];
  const small = sprite(qrRows(1), P, 1);
  const holders = [['#ff6fae', -13, 25], ['#3dd6d0', 11, 31], ['#ffd23f', -9, 6], ['#a7e06b', 13, 10], ['#ff8c42', 0, 18]];
  holders.forEach(([c, hx, hy], k) => {
    const card = voxels(Array.from({ length: 13 * 15 }, (_, i) => ({ x: (i % 13) - 6, y: Math.floor(i / 13) - 7, z: -0.6, c })));
    const code = voxels(small.map((s) => ({ ...s, x: s.x * 0.33, y: s.y * 0.33 - 5, z: 0.2 })));
    code.userData.update((i, cl, d) => { d.scale.setScalar(0.33); });
    const gg = new THREE.Group(); gg.add(card, code); gg.userData.home = [hx, hy, k]; items.push(gg);
  });
  const g = group(...items);
  S.free = { g, cam: [0, 20, 132], look: [0, 14, 0], bg: 'linear-gradient(#ffd166,#7b5cff)', update(u) {
    items.forEach((it) => { const [hx, hy, k] = it.userData.home; const s = back((u - k * 0.35) / 0.5); it.position.set(hx, hy + Math.sin(u * 2 + k) * 0.7, 0); it.scale.setScalar(Math.max(0.001, s * 0.9)); it.rotation.set(0, Math.sin(u * 1.4 + k) * 0.5, Math.sin(k * 2) * 0.12); });
  } };
}
{ // outro: banana
  const b = voxels(sprite(BANANA, P, 3));
  const g = group(b);
  S.outro = { g, cam: [0, 12, 72], look: [0, 6, 0], bg: 'linear-gradient(#ffe66d,#ffb347)', update(u) {
    b.position.set(0, 3 + Math.sin(u * 4) * 0.8, 0); b.rotation.y = Math.sin(u * 2.4) * 0.6; b.rotation.z = Math.sin(u * 4) * 0.08; b.scale.setScalar(Math.max(0.001, back(u / 0.5) * 1.05));
  } };
}

// ---------- overlay (header, captions, labels) ----------
const $ = (id) => document.getElementById(id);
const LABELS = {
  intro: [], factory: [[1.0, '🇯🇵 Japan · 1994'], [3.5, 'Denso Wave']],
  barcode: [[0.3, 'barcode ≈ 20 characters'], [4.2, 'QR: up to 7,000 digits']], go: [[0.4, 'the game Go']],
  bits: [[2.0, '⬛ = 1   ⬜ = 0']], finder: [[0.7, '3 corner squares = “I’m here!”'], [2.6, 'upside down? still works']],
  damage: [[1.2, '✓ still readable']], free: [[1.8, 'free for everyone']], outro: [],
};
let TL;
window.setup = async (tl) => { TL = tl; await Promise.all(['700', '900'].map((w) => document.fonts.load(`${w} 50px Rubik`))); };
window.renderFrame = (t) => {
  let idx = TL.scenes.findIndex((s, i) => t < (TL.scenes[i + 1]?.start ?? Infinity)); if (idx < 0) idx = 0;
  const s = TL.scenes[idx], u = Math.max(0, t - (idx === 0 ? 0 : s.start));
  for (const k in S) S[k].g.visible = k === s.id;
  const sc = S[s.id];
  const drift = Math.sin(t * 0.3) * 2;
  camera.position.set(sc.cam[0] + drift, sc.cam[1], sc.cam[2]); camera.lookAt(...sc.look);
  sc.update(u);
  stage.style.background = sc.bg;
  // labels
  const lab = (LABELS[s.id] || []).filter(([at]) => u >= at).pop();
  const L = $('label'); L.textContent = lab ? lab[1] : ''; L.style.opacity = lab ? 1 : 0;
  L.style.transform = lab ? `translateX(-50%) scale(${back((u - lab[0]) / 0.35)})` : 'translateX(-50%)';
  // captions with word reveal
  const cap = $('cap');
  if (s.id === 'outro') { cap.style.display = 'none'; $('end').style.display = 'flex'; }
  else {
    cap.style.display = 'block'; $('end').style.display = 'none';
    const words = s.text.split(' '), shown = Math.ceil(clamp((t - s.start) / (s.dur * 0.92)) * words.length);
    cap.innerHTML = words.map((w, i) => `<span style="opacity:${i < shown ? 1 : 0.28}">${w}</span>`).join(' ');
  }
  // cut flash
  $('flash').style.opacity = idx > 0 && t - s.start < 0.12 ? 1 - (t - s.start) / 0.12 : 0;
  renderer.render(scene, camera);
};
