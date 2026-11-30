// "Leo Alone" world. Exterior: a snowy street on the edge of town (snow on lawns and roofs, falling snow, warm windows,
// streetlights, Leo's house with Christmas lights along the porch and the eaves, the family SUV, the burglars' van,
// a police car). Interior: the living room set off the map (front door and window on +z, the stairs and landing on -x,
// the kitchen counter with the pizza on -z, the sofa, the Christmas tree with presents, the trap props).
import * as THREE from "three";
import { Batch, boxGeo, V, lam, Kit } from "./build";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ctex, roofHD } from "./paint";
import { grassReal, barkReal, leavesReal } from "./noonpaint";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, twoTone, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { Blocky } from "./blocky";
import { FPS, SHOTS, camAt, ShotDef, V3, SUN_SHOT, CLEAR_SHOTS, INTERIOR, smooth, kindOf, shotT, HOUSE_Z, PORCH, MAILBOX, ROOM, DOOR, suvAt, vanAt, STAIR_TOP } from "./story";
/** flat 2D cartoon characters (ink-outlined cards) instead of the blocky rigs */
const CARD2D = false;
const bloodOn = (_g: CanvasRenderingContext2D, _a: number, _s: number) => undefined;
export const loadKit = async (): Promise<Kit> => ({});

const softTex = () => ctex("softDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const beamTex = () => ctex("beamGrad", 64, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.5, "rgba(255,255,255,0.35)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 64, 256);
});
const LAMP_BEAM = new THREE.MeshBasicMaterial({ map: beamTex(), color: new THREE.Color(1.0, 0.55, 0.2), transparent: true, opacity: 0.08, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });
const HEAD_BEAM = new THREE.MeshBasicMaterial({ map: beamTex(), color: new THREE.Color(0.9, 0.92, 1.0), transparent: true, opacity: 0.1, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });
const glow = (col: THREE.Color, s: number, p: V3, grp: THREE.Object3D, op = 1) => { const g = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: col, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); g.position.set(...p); g.scale.setScalar(s); g.layers.set(NOINK); grp.add(g); return g; };
const asphaltTex = () => ctex("asphalt", 512, 512, (g, r) => {
  g.fillStyle = "#34363a"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) { const c = 36 + Math.floor(r() * 46); g.fillStyle = `rgba(${c},${c},${c + 4},0.6)`; g.fillRect(r() * 512, r() * 512, 2, 2); }
  for (let i = 0; i < 10; i++) { g.strokeStyle = "rgba(16,16,18,0.55)"; g.lineWidth = 2; g.beginPath(); const x = r() * 512, y = r() * 512; g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 140, y + (r() - 0.5) * 60); g.stroke(); }
});
const tileTex = (k: string, base: string, line: string, n: number, checker?: string) => ctex("tile" + k, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  const s = 512 / n;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { if (checker && (x + y) % 2) { g.fillStyle = checker; g.fillRect(x * s, y * s, s, s); } const v = (r() - 0.5) * 14; g.fillStyle = `rgba(${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${Math.abs(v) / 120})`; g.fillRect(x * s, y * s, s, s); }
  g.strokeStyle = line; g.lineWidth = 3; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, 512); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(512, i * s); g.stroke(); }
  for (let i = 0; i < 1500; i++) { g.fillStyle = "rgba(0,0,0,0.04)"; g.fillRect(r() * 512, r() * 512, 2, 2); }
});
/** clapboard siding */
const sidingTex = (k: string, base: string) => ctex("siding" + k, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 32) { g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(0, y + 28, 512, 4); g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(0, y, 512, 3); }
  for (let i = 0; i < 2000; i++) { g.fillStyle = "rgba(0,0,0,0.04)"; g.fillRect(r() * 512, r() * 512, 2, 2); }
});
const blockTex = () => ctex("cinder", 512, 512, (g, r) => {
  g.fillStyle = "#8a8c8e"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 64) for (let x = (y / 64) % 2 ? -64 : 0; x < 512; x += 128) { const v = (r() - 0.5) * 20; g.fillStyle = `rgba(${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${Math.abs(v) / 140})`; g.fillRect(x + 3, y + 3, 122, 58); }
  g.strokeStyle = "rgba(50,50,52,0.6)"; g.lineWidth = 4; for (let y = 0; y < 512; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); for (let x = (y / 64) % 2 ? 64 : 0; x < 512; x += 128) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 64); g.stroke(); } }
  for (let i = 0; i < 3000; i++) { g.fillStyle = "rgba(0,0,0,0.06)"; g.fillRect(r() * 512, r() * 512, 2, 2); }
});
const concreteTex = () => ctex("concrete", 512, 512, (g, r) => {
  g.fillStyle = "#7a7c7e"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 6000; i++) { const c = 100 + Math.floor(r() * 40); g.fillStyle = `rgba(${c},${c},${c},0.25)`; g.fillRect(r() * 512, r() * 512, 3, 3); }
  for (let i = 0; i < 5; i++) { g.fillStyle = "rgba(30,26,22,0.18)"; g.beginPath(); g.ellipse(r() * 512, r() * 512, 40 + r() * 80, 20 + r() * 40, r() * 3, 0, 7); g.fill(); }
  g.strokeStyle = "rgba(40,40,42,0.5)"; g.lineWidth = 3; g.beginPath(); g.moveTo(256, 0); g.lineTo(256, 512); g.moveTo(0, 256); g.lineTo(512, 256); g.stroke();
});
const hedgeTex = () => ctex("hedge", 512, 512, (g, r) => {
  g.fillStyle = "#1e3a1e"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) { const c = r(); g.fillStyle = c < 0.4 ? "#2a4e26" : c < 0.75 ? "#355e2e" : "#16301a"; g.beginPath(); g.ellipse(r() * 512, r() * 512, 6 + r() * 8, 4 + r() * 5, r() * 3, 0, 7); g.fill(); }
});
const splatTex = (k: number, kind: "splat" | "smear" | "pool" | "drops") => ctex("blood" + kind + k, 256, 256, (g) => {
  g.clearRect(0, 0, 256, 256);
  if (kind === "smear") { g.fillStyle = "rgba(120,8,10,0.9)"; for (let i = 0; i < 5; i++) { g.save(); g.translate(30, 70 + i * 26); g.rotate(-0.12 + i * 0.03); g.fillRect(0, 0, 190 - i * 18, 16); g.restore(); } for (let i = 0; i < 6; i++) g.fillRect(60 + i * 24, 120, 8, 60 + (i * 37) % 70); return; }
  if (kind === "pool") { g.fillStyle = "rgba(92,6,8,0.95)"; g.beginPath(); for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2, r = 90 + 22 * Math.sin(i * 2.7 + k); g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r * 0.8); } g.closePath(); g.fill(); g.fillStyle = "rgba(255,255,255,0.12)"; g.beginPath(); g.ellipse(100, 100, 40, 16, -0.3, 0, 7); g.fill(); return; }
  if (kind === "drops") { g.fillStyle = "rgba(120,8,10,0.92)"; for (let i = 0; i < 16; i++) { g.beginPath(); g.arc(20 + i * 14, 128 + 20 * Math.sin(i * 1.7 + k), 4 + (i % 3) * 2, 0, 7); g.fill(); } return; }
  bloodOn(g, 1, k * 17 + 3);
});

const plankTex = (k: string, base: string) => ctex("plank" + k, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 64) { g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(x, 0, 3, 512); for (let k2 = 0; k2 < 30; k2++) { g.fillStyle = `rgba(0,0,0,${0.05 + r() * 0.08})`; g.fillRect(x + 6 + r() * 54, r() * 512, 1 + r() * 2, 20 + r() * 80); } }
});
const snowTex = () => ctex("snowG", 512, 512, (g, r) => {
  g.fillStyle = "#e8eef6"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) { const c = 215 + Math.floor(r() * 40); g.fillStyle = `rgba(${c},${c + 4},${Math.min(255, c + 12)},0.5)`; g.beginPath(); g.arc(r() * 512, r() * 512, 1 + r() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < 30; i++) { g.fillStyle = "rgba(150,170,200,0.12)"; g.beginPath(); g.ellipse(r() * 512, r() * 512, 30 + r() * 60, 10 + r() * 20, r() * 3, 0, 7); g.fill(); }
});
const nightWin = () => ctex("nightWin", 512, 256, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#0c1430"); gr.addColorStop(1, "#2a3458"); g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
  g.fillStyle = "#e8eef6"; g.fillRect(0, 200, 512, 56); for (let i = 0; i < 3; i++) { g.fillStyle = "#141a30"; g.fillRect(40 + i * 170, 120, 110, 80); g.fillStyle = "#e8eef6"; g.beginPath(); g.moveTo(30 + i * 170, 120); g.lineTo(95 + i * 170, 80); g.lineTo(160 + i * 170, 120); g.fill(); g.fillStyle = "#f6c870"; g.fillRect(80 + i * 170, 140, 20, 24); }
  g.fillStyle = "#ffffff"; for (let i = 0; i < 160; i++) { g.beginPath(); g.arc(r() * 512, r() * 256, 1 + r() * 2, 0, 7); g.fill(); }
});
const noteTex = () => ctex("note", 256, 192, (g) => { g.fillStyle = "#fbf6e0"; g.fillRect(0, 0, 256, 192); g.fillStyle = "#c8302c"; g.font = "700 28px 'DejaVu Sans', sans-serif"; g.fillText("Next time,", 20, 60); g.fillText("take me", 20, 100); g.fillText("with you!", 20, 140); g.fillText("- Leo", 150, 180); });
const pizzaTex = () => ctex("pizza", 256, 256, (g, r) => { g.fillStyle = "#d8a050"; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = "#e8b838"; g.beginPath(); g.arc(128, 128, 108, 0, 7); g.fill(); g.fillStyle = "#c8302c"; for (let i = 0; i < 16; i++) { const a = r() * 7, d = r() * 90; g.beginPath(); g.arc(128 + Math.cos(a) * d, 128 + Math.sin(a) * d, 12, 0, 7); g.fill(); } g.strokeStyle = "rgba(120,70,20,0.6)"; g.lineWidth = 3; for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(128 + Math.cos(k * 0.785) * 120, 128 + Math.sin(k * 0.785) * 120); g.lineTo(128 - Math.cos(k * 0.785) * 120, 128 - Math.sin(k * 0.785) * 120); g.stroke(); } });
const wallpaper = () => ctex("wallpaper", 512, 512, (g, r) => { g.fillStyle = "#c8a878"; g.fillRect(0, 0, 512, 512); g.fillStyle = "rgba(120,60,40,0.18)"; for (let x = 0; x < 512; x += 64) g.fillRect(x, 0, 18, 512); g.fillStyle = "rgba(255,255,255,0.08)"; for (let i = 0; i < 80; i++) { g.beginPath(); g.arc(r() * 512, r() * 512, 6, 0, 7); g.fill(); } g.fillStyle = "#7a4a2a"; g.fillRect(0, 440, 512, 72); });
const paintSplat = (col: string) => ctex("paint" + col, 256, 256, (g) => { g.fillStyle = col; g.beginPath(); for (let i = 0; i < 20; i++) { const a = (i / 20) * Math.PI * 2, r = 80 + 30 * Math.sin(i * 3.1); g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); } g.closePath(); g.fill(); for (let i = 0; i < 10; i++) { g.beginPath(); g.arc(128 + Math.cos(i) * 115, 128 + Math.sin(i * 1.7) * 115, 8, 0, 7); g.fill(); } });
const XMAS = [new THREE.Color(3, 0.3, 0.3), new THREE.Color(0.3, 2.6, 0.4), new THREE.Color(0.4, 0.6, 3), new THREE.Color(3, 2.4, 0.4)];

type ShotLook = { hemi: string; hemiI: number; sun: string; sunI: number; a?: [V3, string, number]; b?: [V3, string, number] };

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private pA = new THREE.PointLight("#ffffff", 0, 0, 2); private pB = new THREE.PointLight("#ffffff", 0, 0, 2);
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#0a1020", 12, 90);
  private sunCache = new Map<number, THREE.Vector3>();
  private rigs: Blocky[] = [];
  private black = new THREE.Color(0, 0, 0);
  private suv = new THREE.Group(); private van = new THREE.Group(); private cop = new THREE.Group(); private copL: THREE.Sprite[] = [];
  private snow = new THREE.Group(); private winLit: THREE.MeshBasicMaterial; private xmas: THREE.Sprite[] = [];
  private ice!: THREE.Mesh; private bucket = new THREE.Group(); private can = new THREE.Group(); private rope!: THREE.Mesh;
  private ornaments = new THREE.Group(); private paintB = new THREE.Group(); private paintY = new THREE.Group(); private pizza = new THREE.Group(); private frontDoor = new THREE.Group();
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();

  constructor(kit: Kit, shadowSize = 2048) {
    void kit;
    const R = this.root;
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ vec3 n = normalize(vP); float el = asin(clamp(n.y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(shadowSize, shadowSize);
    R.add(this.hemi, this.sun, this.sun.target, this.pA, this.pB);
    this.winLit = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.05, 0.5) });

    const b = new Batch();
    const uvBox = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, tile = 2) => boxGeo(V(x0, y0, z0), V(x1, y1, z1), tile);
    const quad = (x0: number, x1: number, z0: number, z1: number, u: number, v: number, y = 0) => {
      const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, y, (z0 + z1) / 2);
      const uv = g.attributes.uv as THREE.BufferAttribute; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) * u, uv.getY(k) * v); return g;
    };
    const C = (key: string, col: string) => lam("c" + key, () => ({ color: col }));
    const white = C("White", "#e8eaec"), grey = C("Grey", "#7a8088"), dark = C("Dark", "#2a2e34"), steel = C("Steel", "#9aa2aa"), black = C("Black", "#14161a");
    const wood = C("Wood", "#8a5a3c"), snow = lam("snowM", () => ({ map: snowTex() }));
    const plane = (tex: THREE.Texture, w: number, h: number, p: V3, ry = 0, basic = false, grp: THREE.Object3D = R) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), basic ? new THREE.MeshBasicMaterial({ map: tex, transparent: true }) : twoTone(new THREE.MeshLambertMaterial({ map: tex, transparent: true, alphaTest: 0.05 })));
      m.position.set(...p); m.rotation.y = ry; m.receiveShadow = !basic; grp.add(m); return m;
    };
    const glow = (col: THREE.Color, s: number, p: V3, grp: THREE.Object3D = R, op = 1) => { const g = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: col, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); g.position.set(...p); g.scale.setScalar(s); g.layers.set(NOINK); grp.add(g); return g; };
    const ceiling = (x0: number, z0: number, x1: number, z1: number, y: number, matl: THREE.Material) => { const m = new THREE.Mesh(boxGeo(V(x0, y, z0), V(x1, y + 0.15, z1), 2, true), matl); m.castShadow = false; m.receiveShadow = false; R.add(m); };
    const car = (g: THREE.Group, col: string, tall = 0) => {
      const cm = twoTone(new THREE.MeshLambertMaterial({ color: col })), gm = twoTone(new THREE.MeshLambertMaterial({ color: "#1a2430" })), tm = twoTone(new THREE.MeshLambertMaterial({ color: "#121214" }));
      g.add(new THREE.Mesh(new RoundedBoxGeometry(1.9, 0.75 + tall * 0.4, 4.5, 3, 0.18).translate(0, 0.7 + tall * 0.2, 0), cm));
      g.add(new THREE.Mesh(new RoundedBoxGeometry(1.75, 0.7 + tall * 0.5, tall ? 3.4 : 2.6, 3, 0.2).translate(0, 1.35 + tall * 0.45, tall ? -0.3 : -0.3), cm));
      for (const [w, h, d, x, y, z] of [[1.6, 0.45, 0.04, 0, 1.4 + tall * 0.45, tall ? 1.42 : 1.02], [0.04, 0.42, 2.0, 0.89, 1.4 + tall * 0.45, -0.3], [0.04, 0.42, 2.0, -0.89, 1.4 + tall * 0.45, -0.3]] as const) { if (tall && Math.abs(x) > 0.1) continue; g.add(new THREE.Mesh(new THREE.BoxGeometry(w, h, d).translate(x, y, z), gm)); }
      for (const x of [-0.95, 0.95]) for (const z of [-1.45, 1.45]) g.add(new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.26, 16).rotateZ(Math.PI / 2).translate(x, 0.36, z), tm));
      for (const x of [-0.65, 0.65]) { g.add(new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.14, 0.04).translate(x, 0.8, 2.26), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.4, 2.2) }))); g.add(new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.12, 0.04).translate(x, 0.82, -2.26), new THREE.MeshBasicMaterial({ color: new THREE.Color(2, 0.15, 0.1) }))); }
      g.add(new THREE.Mesh(new RoundedBoxGeometry(1.7, 0.08, tall ? 3.2 : 2.4, 2, 0.04).translate(0, (tall ? 2.25 : 1.72), -0.3), snow));
      g.traverse((o) => { (o as THREE.Mesh).castShadow = true; }); R.add(g);
    };

    // =============== EXTERIOR: the snowy street ===============
    b.add(quad(-300, 300, -300, 300, 70, 70, -0.02), snow);
    b.add(quad(-150, 150, -3.5, 3.5, 40, 2, 0.0), lam("eAsph", () => ({ map: asphaltTex(), color: "#c8ccd4" })));
    const pave = lam("ePave", () => ({ map: tileTex("pave", "#c8ccd0", "rgba(80,80,90,0.4)", 4) }));
    b.add(quad(-150, 150, -5.5, -3.65, 60, 1, 0.13), pave); b.add(quad(-150, 150, 3.65, 5.5, 60, 1, 0.13), pave);
    b.add(uvBox(-150, 0, -3.7, 150, 0.14, -3.5, 1), grey); b.add(uvBox(-150, 0, 3.5, 150, 0.14, 3.7, 1), grey);
    for (let i = 0; i < 40; i++) b.add(new THREE.IcosahedronGeometry(0.5 + (i % 3) * 0.2, 1).scale(1.6, 0.4, 1).translate(-60 + i * 3.1, 0.1, i % 2 ? -3.9 : 3.9), snow); // ploughed snow at the kerbs
    const house = (x: number, zf: number, s: 1 | -1, w: number, d: number, col: string, lit: number, seed: number) => {
      const z0 = s > 0 ? zf - d : zf, z1 = s > 0 ? zf : zf + d, h = 3.2;
      b.add(uvBox(x - w / 2, 0, z0, x + w / 2, h, z1, 2.5), lam("hS" + col, () => ({ map: sidingTex(col, col) })));
      const rg = new THREE.BufferGeometry(), rh = 2.1, ov = 0.4;
      const P = [x - w / 2 - ov, h, z0 - ov, x + w / 2 + ov, h, z0 - ov, x + w / 2 + ov, h + rh, (z0 + z1) / 2, x - w / 2 - ov, h + rh, (z0 + z1) / 2, x - w / 2 - ov, h, z1 + ov, x + w / 2 + ov, h, z1 + ov];
      rg.setAttribute("position", new THREE.Float32BufferAttribute([...P.slice(0, 3), ...P.slice(6, 9), ...P.slice(3, 6), ...P.slice(0, 3), ...P.slice(9, 12), ...P.slice(6, 9), ...P.slice(12, 15), ...P.slice(15, 18), ...P.slice(6, 9), ...P.slice(12, 15), ...P.slice(6, 9), ...P.slice(9, 12)], 3));
      rg.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 2, 1, 2, 0, 0, 0, 0, 1, 2, 1, 0, 0, 2, 0, 2, 1, 0, 0, 2, 1, 0, 1], 2)); rg.computeVertexNormals();
      b.add(rg, lam("snowRoof", () => ({ map: snowTex(), side: THREE.DoubleSide })));
      for (const sx of [-1, 1]) { const g = new THREE.BufferGeometry(); const xx = x + sx * w / 2; g.setAttribute("position", new THREE.Float32BufferAttribute([xx, h, z0, xx, h, z1, xx, h + rh, (z0 + z1) / 2], 3)); g.computeVertexNormals(); b.add(g, lam("hG" + col, () => ({ color: col, side: THREE.DoubleSide }))); }
      b.add(uvBox(x + w * 0.25 - 0.3, h + 0.6, (z0 + z1) / 2 - 0.3, x + w * 0.25 + 0.3, h + 2.4, (z0 + z1) / 2 + 0.3, 1), C("Chim", "#8a4a3a"));
      const fz = zf + s * 0.03;
      b.add(uvBox(x - 0.5, 0, fz - 0.04, x + 0.5, 2.1, fz + 0.04, 1), C("DoorH" + (seed % 3), ["#2a5a3a", "#8a2a2a", "#2a3a6a"][seed % 3]));
      b.add(new THREE.TorusGeometry(0.22, 0.07, 8, 16).translate(x, 1.6, fz + s * 0.08), C("Wreath", "#2a6a3a"));
      for (const [wx, wy, k] of [[-w / 2 + 1.4, 1.5, 0], [w / 2 - 1.4, 1.5, 1], [-w / 4, 4.0, 2], [w / 4, 4.0, 3]] as const) {
        if (wy > 3.5 && w < 8) continue;
        const on = ((seed * 7 + k * 3) % 10) / 10 < lit;
        b.add(uvBox(x + wx - 0.7, wy - 0.6, fz - 0.03, x + wx + 0.7, wy + 0.6, fz + 0.03, 1), white);
        const m = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.0), on ? this.winLit : C("WinDark", "#2a3448")); m.position.set(x + wx, wy, fz + s * 0.04); m.rotation.y = s > 0 ? 0 : Math.PI; R.add(m);
      }
      b.add(quad(x - 0.45, x + 0.45, s > 0 ? zf : 5.5, s > 0 ? -5.5 : zf, 1, 4, 0.015), C("PathC", "#9a9690"));
    };
    house(0, HOUSE_Z, 1, 10, 8, "#c84a3a", 0.8, 2); // Leo's: red siding
    { const { x0, x1, z0, z1, y } = PORCH;
      b.add(uvBox(x0, 0, z0, x1, y, z1, 1), lam("pDeck", () => ({ color: "#8a6a4a" })));
      for (let i = 0; i < 2; i++) b.add(uvBox(-1.0, 0, z1 + i * 0.4, 1.0, y * (2 - i) / 3, z1 + 0.4 + i * 0.4, 1), C("Step", "#9a8a7a"));
      this.ice = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 0.85).rotateX(-Math.PI / 2 + 0.5).translate(0, y * 0.5 + 0.02, z1 + 0.4), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.7, 0.9, 1.3), transparent: true, opacity: 0.55, depthWrite: false })); this.ice.layers.set(NOINK); R.add(this.ice);
      for (const sx of [x0 + 0.1, x1 - 0.1]) b.add(uvBox(sx - 0.08, y, z1 - 0.18, sx + 0.08, 2.9, z1 - 0.02, 1), white);
      b.add(uvBox(x0 - 0.2, 2.9, z0, x1 + 0.2, 3.05, z1 + 0.1, 1), C("PRoof", "#3a3a44")); b.add(uvBox(x0 - 0.2, 3.05, z0, x1 + 0.2, 3.15, z1 + 0.1, 1), snow);
      glow(new THREE.Color(0.8, 0.55, 0.25), 2.2, [0.85, 2.15, HOUSE_Z + 0.25]);
      // Christmas lights along the porch roof and the eaves
      for (let i = 0; i < 18; i++) this.xmas.push(glow(XMAS[i % 4], 0.45, [x0 - 0.15 + i * (x1 - x0 + 0.3) / 17, 2.88, z1 + 0.12]));
      for (let i = 0; i < 30; i++) this.xmas.push(glow(XMAS[(i + 2) % 4], 0.5, [-5.3 + i * 10.6 / 29, 3.15, HOUSE_Z + 0.45]));
      b.add(uvBox(5, 0, -17, 11, 2.9, HOUSE_Z, 2.5), lam("hS#c84a3a", () => ({ map: sidingTex("#c84a3a", "#c84a3a") })));
      b.add(uvBox(5.2, 2.9, -17.2, 11.2, 3.1, HOUSE_Z + 0.2, 1), snow);
      b.add(uvBox(5.6, 0, HOUSE_Z - 0.02, 10.4, 2.3, HOUSE_Z + 0.04, 1), lam("gDoorX", () => ({ map: tileTex("gdoor", "#e8e8e4", "rgba(80,80,80,0.6)", 4) })));
      b.add(quad(5.4, 10.6, HOUSE_Z, -3.6, 2, 3, 0.012), lam("drive", () => ({ map: tileTex("drive", "#9a9a98", "rgba(40,40,40,0.4)", 2) })));
      // a snowman on the lawn
      for (const [r, y2] of [[0.55, 0.5], [0.4, 1.2], [0.28, 1.72]] as const) b.add(new THREE.SphereGeometry(r, 18, 14).translate(-3.4, y2, -7.2), snow);
      b.add(new THREE.ConeGeometry(0.06, 0.25, 8).rotateX(Math.PI / 2).translate(-3.4, 1.74, -6.85), C("Carrot", "#f07a1a"));
      b.add(uvBox(-3.62, 1.95, -7.42, -3.18, 2.25, -6.98, 1), black);
    }
    { const post = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.0, 0.1).translate(MAILBOX[0], 0.5, MAILBOX[2]), twoTone(new THREE.MeshLambertMaterial({ color: "#5a4a3a" }))); R.add(post);
      R.add(new THREE.Mesh(new RoundedBoxGeometry(0.28, 0.26, 0.5, 2, 0.08).translate(MAILBOX[0], 1.12, MAILBOX[2]), twoTone(new THREE.MeshLambertMaterial({ color: "#2a3a5a" })))); }
    house(-16, HOUSE_Z + 0.5, 1, 9, 8, "#e8d8b8", 0.5, 5); house(16, HOUSE_Z + 0.5, 1, 9, 8, "#8aa0c8", 0.6, 11); house(30, HOUSE_Z, 1, 10, 8, "#a8c8a8", 0.4, 13); house(-30, HOUSE_Z, 1, 10, 8, "#d8b8c8", 0.5, 19);
    for (const [x, col, sd] of [[-24, "#c8b8a0", 31], [-10, "#8ab0c8", 37], [4, "#e8c8a0", 41], [18, "#b8a8d8", 43], [32, "#c8a888", 47]] as const) house(x, 11, -1, 10, 8, col, 0.6, sd);
    for (let i = 0; i < 18; i++) { const x = -60 + i * 7.3, z = i % 2 ? -21 : 21; b.add(new THREE.CylinderGeometry(0.18, 0.25, 3, 8).translate(x, 1.5, z), lam("eBark", () => ({ map: barkReal() }))); b.add(new THREE.ConeGeometry(1.8, 4.5, 10).translate(x, 4.6, z), C("Pine", "#2a5a3a")); b.add(new THREE.ConeGeometry(1.2, 1.6, 10).translate(x, 6.2, z), snow); }
    for (const [x, z, s] of [[-10, -4.3, 1], [12, -4.3, 1], [1, 4.3, -1], [23, 4.3, -1], [-21, 4.3, -1]] as const) {
      b.add(new THREE.CylinderGeometry(0.07, 0.1, 5.6, 8).translate(x, 2.8, z), dark); b.add(uvBox(x - 0.05, 5.5, Math.min(z, z + s * 1.6), x + 0.05, 5.6, Math.max(z, z + s * 1.6), 1), dark);
      R.add(new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.26).translate(x, 5.48, z + s * 1.6), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.2, 1.2) }))); glow(new THREE.Color(0.9, 0.65, 0.35), 3, [x, 5.35, z + s * 1.6]);
    }
    car(this.suv, "#2a5a8a", 0); car(this.van, "#6a6a5a", 1); car(this.cop, "#e8e8ea", 0);
    plane(ctex("vanTxt", 512, 128, (g) => { g.fillStyle = "#6a6a5a"; g.fillRect(0, 0, 512, 128); g.fillStyle = "#e8e0c8"; g.font = "800 54px 'DejaVu Sans', sans-serif"; g.fillText("PLUMBING", 90, 84); }), 2.6, 0.6, [0.97, 1.4, -0.2], Math.PI / 2, false, this.van);
    for (const [dx, col] of [[-0.35, new THREE.Color(3, 0.2, 0.2)], [0.35, new THREE.Color(0.2, 0.4, 3)]] as const) this.copL.push(glow(col, 2.2, [dx, 1.85, -0.3], this.cop));
    this.cop.position.set(-2.5, 0, -1.8); this.cop.rotation.y = Math.PI / 2;
    // falling snow (exteriors): sprites recycled round the camera
    for (let i = 0; i < 260; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: new THREE.Color(1.2, 1.2, 1.3), transparent: true, opacity: 0.85, depthWrite: false })); s.userData = { x: Math.sin(i * 12.9898) * 43758.5 % 1, y: Math.sin(i * 78.233) * 12345.6 % 1, z: Math.sin(i * 39.425) * 24634.6 % 1 }; s.layers.set(NOINK); this.snow.add(s); }
    R.add(this.snow);

    // =============== SET: the living room ===============
    {
      const [rx, , rz] = ROOM, W = 4, D = 3.5, H = 3.2, wall = lam("rWall", () => ({ map: wallpaper() }));
      b.add(uvBox(rx - W, -0.1, rz - D, rx + W, 0, rz + D, 1.2), lam("rFloor", () => ({ map: plankTex("r", "#9a6a44") })));
      b.add(uvBox(rx - W - 0.2, 0, rz - D - 0.2, rx + W + 0.2, H, rz - D, 2), wall); b.add(uvBox(rx - W - 0.2, 0, rz - D, rx - W, H, rz + D, 2), wall); b.add(uvBox(rx + W, 0, rz - D, rx + W + 0.2, H, rz + D, 2), wall);
      // front wall: the window (x -1.8..-0.2, y 0.9..2.1) and the door opening (x 1.0..2.0, y 0..2.2)
      const fz = rz + D;
      b.add(uvBox(rx - W - 0.2, 0, fz, rx - 1.8, H, fz + 0.2, 2), wall); b.add(uvBox(rx - 1.8, 0, fz, rx - 0.2, 0.9, fz + 0.2, 2), wall); b.add(uvBox(rx - 1.8, 2.1, fz, rx - 0.2, H, fz + 0.2, 2), wall);
      b.add(uvBox(rx - 0.2, 0, fz, rx + 1.0, H, fz + 0.2, 2), wall); b.add(uvBox(rx + 1.0, 2.2, fz, rx + 2.0, H, fz + 0.2, 2), wall); b.add(uvBox(rx + 2.0, 0, fz, rx + W + 0.2, H, fz + 0.2, 2), wall);
      for (const x of [-1.8, -1.0, -0.2]) b.add(uvBox(rx + x - 0.04, 0.9, fz - 0.02, rx + x + 0.04, 2.1, fz + 0.22, 1), white);
      b.add(uvBox(rx - 1.85, 0.86, fz - 0.1, rx - 0.15, 0.92, fz + 0.22, 1), white);
      const back = new THREE.Mesh(new THREE.PlaneGeometry(16, 7).rotateY(Math.PI), new THREE.MeshBasicMaterial({ map: nightWin(), fog: false })); back.position.set(rx, 2.0, fz + 6); back.layers.set(NOINK); R.add(back);
      b.add(quad(rx - 8, rx + 8, fz + 0.2, fz + 6, 6, 4, -0.01), snow);
      const dm = twoTone(new THREE.MeshLambertMaterial({ color: "#8a2a2a" })); this.frontDoor.add(new THREE.Mesh(new THREE.BoxGeometry(1.0, 2.2, 0.06).translate(0.5, 1.1, 0), dm)); this.frontDoor.add(new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8).translate(0.88, 1.05, -0.06), twoTone(new THREE.MeshLambertMaterial({ color: "#d8b040" }))));
      this.frontDoor.position.set(rx + 1.0, 0, fz + 0.1); R.add(this.frontDoor);
      ceiling(rx - W - 0.2, rz - D - 0.2, rx + W + 0.2, rz + D + 0.2, H, C("CeilR", "#e8e0d0"));
      // stairs up along the -x wall to the landing
      for (let i = 0; i < 7; i++) b.add(uvBox(rx - W, 0, rz + 1.5 - (i + 1) * 0.44, rx - 2.6, 0.25 * (i + 1), rz + 1.5 - i * 0.44, 1), C("StairR", "#7a4a2a"));
      b.add(uvBox(rx - W, 0, rz - D, rx - 2.2, 1.75, rz - 1.58, 1), C("StairR", "#7a4a2a"));
      for (let i = 0; i < 9; i++) b.add(uvBox(rx - 2.62, 0.25 * Math.min(7, i) + 0.0, rz + 1.5 - i * 0.44 - 0.02, rx - 2.58, 0.25 * Math.min(7, i) + 0.9, rz + 1.5 - i * 0.44 + 0.02, 1), white);
      { const g = new THREE.BoxGeometry(0.08, 0.08, 3.6), m = new THREE.Mesh(g, twoTone(new THREE.MeshLambertMaterial({ color: "#5a3a1a" }))); m.position.set(rx - 2.6, 1.85, rz - 0.05); m.rotation.x = Math.atan2(1.75, 3.08); R.add(m); }
      b.add(uvBox(rx - 2.24, 1.75, rz - D, rx - 2.2, 2.65, rz - 1.58, 1), white);
      // the kitchen counter on the back wall with the pizza
      b.add(uvBox(rx - 1.5, 0, rz - D, rx + 3.6, 0.9, rz - D + 0.65, 1), C("KCab", "#e8e0d0")); b.add(uvBox(rx - 1.5, 0.9, rz - D, rx + 3.6, 0.96, rz - D + 0.7, 1), C("KTop", "#5a5a5e"));
      b.add(uvBox(rx - 1.5, 1.6, rz - D, rx + 3.6, 2.4, rz - D + 0.35, 1), C("KCab", "#e8e0d0")); b.add(uvBox(rx + 2.6, 0, rz - D + 0.7, rx + 3.6, 2.0, rz - D + 1.5, 1), C("Fridge", "#f0f2f4"));
      { const p = this.pizza; p.add(new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.05, 0.62), twoTone(new THREE.MeshLambertMaterial({ color: "#d8b888" })))); const top = new THREE.Mesh(new THREE.CircleGeometry(0.28, 24).rotateX(-Math.PI / 2).translate(0, 0.03, 0), twoTone(new THREE.MeshLambertMaterial({ map: pizzaTex() }))); p.add(top);
        const lid = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.62, 0.02).translate(0, 0.31, 0), twoTone(new THREE.MeshLambertMaterial({ color: "#d8b888" }))); lid.position.set(0, 0.02, -0.31); lid.rotation.x = -0.3; p.add(lid);
        p.position.set(rx + 0.4, 0.98, rz - D + 0.4); R.add(p); }
      for (let i = 0; i < 3; i++) b.add(new THREE.CylinderGeometry(0.04, 0.04, 0.18, 10).translate(rx + 1.2 + i * 0.12, 1.05, rz - D + 0.3), C("Soda" + i, ["#c8302c", "#2a8a3a", "#e8b818"][i]));
      // the sofa, the rug, a lamp, the Christmas tree with presents, a garland, pictures
      const sofa = C("Sofa", "#4a6a3a");
      b.add(new RoundedBoxGeometry(2.6, 0.45, 0.95, 3, 0.08).translate(rx - 0.6, 0.3, rz + 0.35), sofa); b.add(new RoundedBoxGeometry(2.6, 0.75, 0.25, 3, 0.08).translate(rx - 0.6, 0.75, rz - 0.05), sofa);
      for (const s of [-1, 1]) b.add(new RoundedBoxGeometry(0.25, 0.6, 0.95, 3, 0.08).translate(rx - 0.6 + s * 1.38, 0.45, rz + 0.35), sofa);
      b.add(uvBox(rx - 2.0, 0, rz - 0.6, rx + 2.4, 0.012, rz + 2.6, 1), lam("rRug", () => ({ map: tileTex("rug2", "#a83a2a", "rgba(240,210,160,0.5)", 6) })));
      { const tx = rx + 3.1, tz = rz + 2.5; b.add(new THREE.CylinderGeometry(0.1, 0.12, 0.4, 8).translate(tx, 0.2, tz), wood);
        for (let i = 0; i < 4; i++) b.add(new THREE.ConeGeometry(0.85 - i * 0.18, 0.9, 12).translate(tx, 0.75 + i * 0.5, tz), C("Tree", "#2a6a3a"));
        b.add(new THREE.OctahedronGeometry(0.16).translate(tx, 2.75, tz), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.6, 0.6) }) as unknown as THREE.Material);
        for (let i = 0; i < 26; i++) { const h = 0.5 + (i / 26) * 1.9, a = i * 2.4, r = 0.82 * (1 - (h - 0.4) / 2.4); this.xmas.push(glow(XMAS[i % 4], 0.3, [tx + Math.cos(a) * r, h, tz + Math.sin(a) * r])); }
        for (let i = 0; i < 5; i++) { const s = 0.25 + (i % 3) * 0.08; b.add(uvBox(tx - 0.9 + i * 0.35 - s / 2, 0, tz - 0.6 - (i % 2) * 0.3 - s / 2, tx - 0.9 + i * 0.35 + s / 2, s, tz - 0.6 - (i % 2) * 0.3 + s / 2, 1), C("Gift" + (i % 4), ["#c8302c", "#2a6aa8", "#e8b818", "#8a3ab0"][i % 4])); } }
      b.add(new THREE.CylinderGeometry(0.15, 0.2, 0.06, 14).translate(rx + 1.4, 0.03, rz - 0.2), dark); b.add(new THREE.CylinderGeometry(0.02, 0.02, 1.5, 6).translate(rx + 1.4, 0.8, rz - 0.2), dark);
      b.add(new THREE.CylinderGeometry(0.18, 0.26, 0.32, 16, 1, true).translate(rx + 1.4, 1.62, rz - 0.2), lam("hShade", () => ({ color: "#f4e2b8", side: THREE.DoubleSide })));
      for (let i = 0; i < 3; i++) b.add(uvBox(rx + W - 0.03, 1.5, rz - 2 + i * 1.2, rx + W, 2.1, rz - 1.3 + i * 1.2, 1), C("Pic" + i, ["#3a6a9a", "#c8a040", "#8a4a3a"][i]));
      // the side table with the note (shot 16)
      b.add(uvBox(rx - 0.75, 0, rz + 1.7, rx - 0.15, 0.7, rz + 2.2, 1), wood); plane(noteTex(), 0.3, 0.22, [rx - 0.45, 0.715, rz + 1.95], 0, false).rotation.set(-Math.PI / 2, 0, 0.2);
      // the traps: ornaments on the floor inside the door, the paint bucket (over the door, falling, on his head), the paint can on a rope
      for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), new THREE.MeshBasicMaterial({ color: XMAS[i % 4].clone().multiplyScalar(0.5) })); m.position.set(DOOR[0] - 0.6 + (i * 0.37) % 1.2, 0.06, DOOR[2] - 1.4 + ((i * 0.53) % 0.9)); this.ornaments.add(m); }
      R.add(this.ornaments);
      { const bm = twoTone(new THREE.MeshLambertMaterial({ color: "#b8c0c8" })); this.bucket.add(new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.32, 16, 1, true), bm)); this.bucket.add(new THREE.Mesh(new THREE.CircleGeometry(0.16, 16).rotateX(Math.PI / 2).translate(0, -0.16, 0), bm)); this.bucket.add(new THREE.Mesh(new THREE.CircleGeometry(0.19, 16).rotateX(-Math.PI / 2).translate(0, 0.1, 0), new THREE.MeshBasicMaterial({ color: "#3a7ad8" }))); R.add(this.bucket); }
      { const cm = twoTone(new THREE.MeshLambertMaterial({ color: "#f2c230" })); this.can.add(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.26, 16), cm)); R.add(this.can);
        this.rope = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 1, 6), twoTone(new THREE.MeshLambertMaterial({ color: "#c8b080" }))); R.add(this.rope); }
      plane(paintSplat("#3a7ad8"), 1.2, 1.2, [DOOR[0], 0.012, DOOR[2] - 0.7], 0, false, this.paintB).rotation.set(-Math.PI / 2, 0, 0.4);
      plane(paintSplat("#f2c230"), 1.4, 1.4, [rx + 0.6, 0.013, rz + 0.6], 0, false, this.paintY).rotation.set(-Math.PI / 2, 0, 1.2);
      plane(paintSplat("#3a7ad8"), 1.0, 1.0, [rx - 3.0, 1.0, rz + 0.1], 0, false, this.paintY).rotation.set(-Math.PI / 2 + 0.52, 0, 0);
      R.add(this.paintB, this.paintY);
    }
    b.build(R);
    void steel; void grassReal; void leavesReal; void roofHD; void STAIR_TOP;
  }

  private shotSun(id: number, s: ShotDef, L: LightPreset) {
    let v = this.sunCache.get(id);
    if (v) return v;
    let fx = 0, fz = 0;
    for (let f = s.a; f < s.b; f += 3) { const c = camAt(id, f), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1; fx += x / n; fz += z / n; }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const inside = INTERIOR.includes(s.id);
    const az = THREE.MathUtils.degToRad(SUN_SHOT[id]?.az ?? (inside ? 160 : 140)), el = THREE.MathUtils.degToRad(SUN_SHOT[id]?.el ?? (inside ? 74 : 40));
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az);
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
    this.sunCache.set(id, v); void L;
    return v;
  }
  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  private look(id: number, t: number): ShotLook {
    const [rx, , rz] = ROOM, k = kindOf(id);
    if (k === "extD") return { hemi: "#c8d8f0", hemiI: 1.5, sun: "#fff4e0", sunI: 2.2 };
    if (k === "extN") { const cop = id === 14 ? (Math.sin(t * 9) > 0 ? "#ff3a2a" : "#3a6aff") : "#ffc890"; return { hemi: "#5a6a9a", hemiI: 0.9, sun: "#a8c0f0", sunI: 1.1, a: [[0.85, 2.3, HOUSE_Z + 1.2], "#ffc890", 12], b: id === 14 ? [[-2.5, 2.2, -2.4], cop, 30] : [[0, 2.6, -6.5], "#ffd8a8", 6] }; }
    return { hemi: "#8a7a6a", hemiI: 0.75, sun: "#fff0d8", sunI: 0.0, a: [[rx + 0.4, 2.6, rz + 0.2], "#ffd8a0", 16], b: [[rx + 3.1, 1.6, rz + 2.0], "#ff8a5a", 7] };
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], L = LIGHTS[s.light], st0 = shotT(id, f);
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.05; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const K = LOOK[s.light], sunDir = this.shotSun(id, s, L), inside = INTERIOR.includes(id), Lk = this.look(id, st0), day = kindOf(id) === "extD";
    this.hemi.color.set(Lk.hemi); this.hemi.groundColor.set(inside ? "#4a3a30" : "#c8d0e0"); this.hemi.intensity = Lk.hemiI;
    this.sun.color.set(Lk.sun); this.sun.intensity = Lk.sunI; this.sun.shadow.radius = 4; this.sun.shadow.blurSamples = 12;
    for (const [pl, q] of [[this.pA, Lk.a], [this.pB, Lk.b]] as const) { if (!q) { pl.intensity = 0; continue; } pl.position.set(...q[0]); pl.color.set(q[1]); pl.intensity = q[2]; }
    let Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 12, 95);
    if (dist > 30) Rr = Math.max(Rr, 70);
    this.sun.position.copy(focus).addScaledVector(sunDir, 260); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 560; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    (day ? ["#e8eef4", "#d8e2ee", "#c0d0e4", "#a8bcd8", "#90a8cc"] : ["#2a3458", "#1e2848", "#141c38", "#0e1430", "#0a0e24"]).forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((dg) => THREE.MathUtils.degToRad(dg));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position); this.sky.visible = !inside;
    untone(day ? "#dde6f0" : "#1e2848", this.fog.color); this.fog.near = day ? 30 : 16; this.fog.far = day ? 160 : 110;
    scene.fog = inside || CLEAR_SHOTS.includes(id) ? null : this.fog; scene.background = inside ? this.black : null; this.sun.castShadow = Lk.sunI > 0.3;
    this.winLit.color.setRGB(day ? 0.9 : 1.6, day ? 0.8 : 1.05, day ? 0.6 : 0.5);
    this.xmas.forEach((g, i) => { g.material.opacity = (day ? 0.35 : 1) * (0.6 + 0.4 * (Math.sin(t * 3 + i * 1.7) > 0 ? 1 : 0)); });
    // vehicles
    const sv = suvAt(id, st0), vn = vanAt(id, st0);
    this.suv.visible = !inside && !!sv; if (sv) { this.suv.position.set(...sv.p); this.suv.rotation.y = sv.yaw; }
    this.van.visible = !inside && !!vn; if (vn) { this.van.position.set(...vn.p); this.van.rotation.y = vn.yaw; }
    this.cop.visible = id === 14; const fl = Math.sin(t * 9) > 0; this.copL[0].material.opacity = fl ? 1 : 0.1; this.copL[1].material.opacity = fl ? 0.1 : 1;
    // falling snow round the camera (exteriors)
    this.snow.visible = !inside;
    if (!inside) this.snow.children.forEach((sp) => { const u = sp.userData as { x: number; y: number; z: number }; const box = 14;
      const x = cam.position.x + (((u.x * box + 0.3 * Math.sin(t + u.z * 9)) % box) + box) % box - box / 2, z = cam.position.z + ((u.z * box % box) + box) % box - box / 2, y = ((((u.y * 8 - t * 0.9) % 8) + 8) % 8) - 0.5;
      sp.position.set(x, y, z); sp.scale.setScalar(0.07); });
    // traps
    this.ice.visible = id >= 8 && id <= 9;
    this.ornaments.visible = id === 7 || id === 10 || id === 11 || id === 13;
    this.paintB.visible = id >= 10 && id <= 13; this.paintY.visible = id === 13;
    this.frontDoor.rotation.y = id === 10 ? -1.2 * smooth(st0 / 0.8) : id === 11 ? -1.2 : 0;
    this.bucket.visible = id === 7 || id === 10 || id === 13; this.bucket.rotation.set(0, 0, 0);
    if (id === 7 || (id === 10 && st0 < 1.0)) this.bucket.position.set(DOOR[0] - 0.4, 2.42, DOOR[2] - 0.1);
    else if (id === 10) { const k = smooth((st0 - 1.0) / 0.3); const head = 2.35 * 1.1 - 0.35; this.bucket.position.set(DOOR[0] - 0.4 * (1 - k), 2.42 + (head - 2.42) * k, DOOR[2] - 0.1 - 0.7 * k); this.bucket.rotation.x = Math.PI * k; }
    else { this.bucket.position.set(ROOM[0] + 1.3, 0.18, ROOM[2] + 1.2); this.bucket.rotation.z = 1.4; }
    const can = id === 12 || id === 17; this.can.visible = this.rope.visible = can;
    if (can) { const piv = V(ROOM[0] - 2.4, 3.15, ROOM[2] - 0.2), a = -1.2 + 1.8 * smooth(((id === 17 ? st0 + 1.6 : st0) - 0.6) / 1.3), len = 1.6; const p = V(piv.x, piv.y - len * Math.cos(a), piv.z + len * Math.sin(a)) ; this.can.position.copy(p);
      this.rope.position.copy(piv).add(p).multiplyScalar(0.5); this.rope.scale.set(1, len, 1); this.rope.quaternion.setFromUnitVectors(V(0, 1, 0), piv.clone().sub(p).normalize()); }
    this.pizza.visible = id <= 4;
    // ---- cast ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right, sun: sunDir });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0, ri = 0;
    for (const q of st.places) {
      const sc2 = q.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(q.x, q.y + 1.1 * sc2, q.z), 3.5 * Math.max(sc2, 0.3)))) continue;
      if (q.rig && !CARD2D) {
        while (this.rigs.length <= ri) this.rigs.push(new Blocky(this.root));
        const r = this.rigs[ri++];
        r.set(q.rig, t);
        r.root.position.set(q.x, q.y, q.z);
        r.root.rotation.set(0, q.yaw ?? Math.atan2(cam.position.x - q.x, cam.position.z - q.z), q.roll ?? 0);
        r.root.scale.setScalar(sc2);
        continue;
      }
      const a = this.actor(ai++);
      const [w, h, k] = q.size ?? [300, 500, 0.5];
      a.r = this.pool.req(q.key, w, h, k, q.draw);
      a.mesh.visible = true; a.mesh.position.set(q.x, q.y, q.z);
      a.mesh.rotation.set(0, q.yaw ?? Math.atan2(cam.position.x - q.x, cam.position.z - q.z), q.roll ?? 0);
      a.mesh.scale.set(q.mirror ? -sc2 : sc2, sc2, sc2);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    for (let i = ri; i < this.rigs.length; i++) this.rigs[i].hide();
    let fi = 0;
    const fused: Fx[] = [];
    for (const q of st.fx) {
      const e2 = this.fx(fi++);
      e2.r = this.pool.req(q.key, q.cw, q.ch, 1, q.draw);
      e2.use(!!q.soft); e2.mesh.visible = true; e2.mesh.position.set(q.x, q.y, q.z);
      e2.mesh.quaternion.copy(cam.quaternion); e2.mesh.scale.set(q.w, q.h, 1);
      fused.push(e2);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (let i = 0; i < ai; i++) this.actors[i].bind();
    for (const e2 of fused) e2.bind();
    void PORCH;
    return focus;
  }
}
export { smooth };
export type { V3 };
