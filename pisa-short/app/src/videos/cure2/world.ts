// "30 DAYS TO CURE" episode 2 world. Exterior: Ryan's suburban street at midnight (asphalt road, kerbs, sidewalks,
// sodium streetlights with light cones, gabled houses with lit and dark windows on both sides, Ryan's house with its
// porch light, lawn, path, mailbox and attached garage, the hedge to Mr. Dale's house, a police car flashing far off,
// a fire glow over the roofs), Mom's car (headlights, crash pose, steam). Interior sets far off the map, each lit by
// two movable point lights + sky fill: the kitchen (counter, the window over the sink with the infected outside, the
// basement door, the radio) and the garage (bare bulb, roller door with light leaking round it, skateboard, bike).
import * as THREE from "three";
import { Batch, boxGeo, V, lam, Kit } from "./build";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { ctex, roofHD } from "./paint";
import { grassReal, barkReal, leavesReal } from "./noonpaint";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, twoTone, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { Blocky, bloodOn } from "./blocky";
import {
  FPS, SHOTS, camAt, ShotDef, V3, SUN_SHOT, CLEAR_SHOTS, INTERIOR, AFTER, smooth, clamp01, kindOf, shotT, carAt, HOUSE_Z, PORCH, MAILBOX, HEDGE_X,
  KITCHEN, GARAGE, RADIO, BASEMENT, GRAB, DALE_DOWN, DALE8, HITS, CRASH_POS,
} from "./story";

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
const crackTex = (k: number) => ctex("crack" + k, 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512); let s = k * 97 + 11; const r = () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
  const cx = 160 + r() * 200, cy = 160 + r() * 200; g.strokeStyle = "rgba(235,245,255,0.9)"; g.lineCap = "round";
  for (let i = 0; i < 11; i++) { let x = cx, y = cy; const a0 = (i / 11) * Math.PI * 2 + r() * 0.4; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 6; j++) { const a = a0 + (r() - 0.5) * 0.6, d = 20 + r() * 50; x += Math.cos(a) * d; y += Math.sin(a) * d; g.lineTo(x, y); } g.stroke(); }
  g.lineWidth = 2; for (let ring = 1; ring < 4; ring++) { g.beginPath(); for (let i = 0; i <= 14; i++) { const a = (i / 14) * Math.PI * 2, d = ring * 34 + r() * 14; g[i ? "lineTo" : "moveTo"](cx + Math.cos(a) * d, cy + Math.sin(a) * d); } g.stroke(); }
  g.fillStyle = "rgba(140,10,12,0.85)"; for (let i = 0; i < 4; i++) { g.save(); g.translate(cx - 60 + i * 34, cy + 10); g.fillRect(-10, -30, 20, 60); g.fillRect(-4, 30, 7, 50 + i * 20); g.restore(); }
});
const nightBack = () => ctex("nightBack", 1024, 512, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, "#060a16"); gr.addColorStop(0.6, "#121c34"); gr.addColorStop(1, "#1c2236"); g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 9; i++) { const x = i * 120 + r() * 40, h = 120 + r() * 120; g.fillStyle = "#070a12"; g.fillRect(x, 512 - h, 100, h); g.beginPath(); g.moveTo(x - 10, 512 - h); g.lineTo(x + 50, 512 - h - 50); g.lineTo(x + 110, 512 - h); g.fill(); if (r() < 0.5) { g.fillStyle = "#e8b060"; g.fillRect(x + 30, 512 - h + 30, 16, 20); } }
  g.fillStyle = "rgba(200,40,40,0.5)"; g.beginPath(); g.ellipse(800, 470, 160, 40, 0, 0, 7); g.fill();
});
const radioFace = () => ctex("radioFace", 128, 256, (g) => {
  g.fillStyle = "#1e2226"; g.fillRect(0, 0, 128, 256); g.fillStyle = "#0a0c0e"; for (let y = 120; y < 236; y += 12) g.fillRect(14, y, 100, 6);
  g.fillStyle = "#3a5a3a"; g.fillRect(14, 20, 100, 70); g.fillStyle = "#9aff9a"; g.font = "700 26px 'DejaVu Sans Mono', monospace"; g.fillText("CH 07", 22, 66);
  g.fillStyle = "#c8302c"; g.fillRect(14, 96, 30, 14);
});
const helixBadge = () => ctex("labBag", 256, 128, (g) => { g.fillStyle = "#2a2e34"; g.fillRect(0, 0, 256, 128); g.fillStyle = "#2ecc71"; g.font = "800 46px 'DejaVu Sans', sans-serif"; g.fillText("HELIX", 40, 80); });

type ShotLook = { hemi: string; hemiI: number; sun: string; sunI: number; a?: [V3, string, number]; b?: [V3, string, number] };
type Lamp = { head: THREE.Mesh; glow: THREE.Sprite; beam: THREE.Mesh; p: V3; flick: number };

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
  private lamps: Lamp[] = [];
  private lampMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(3.2, 1.7, 0.6) }); private lampOff = new THREE.MeshBasicMaterial({ color: "#3a2a1a" });
  private car = new THREE.Group(); private headMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 3, 2.8) }); private headFx = new THREE.Group();
  private steam = new THREE.Group(); private porchBoard = new THREE.Group(); private mailbox = new THREE.Group(); private after = new THREE.Group(); private burst = new THREE.Group();
  private cop: THREE.Sprite[] = []; private winZ = new THREE.Group(); private cracks: THREE.Mesh[] = [];
  private bDoor = new THREE.Group(); private gDoor = new THREE.Group(); private leakMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2, 0.3, 0.3) });
  private bulbMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.3, 0.8) }); private kLampMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 2.0, 1.6) });
  private ledMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.3, 3, 0.4) }); private porchMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.3, 1.2) });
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
    // the moon and a fire glow over the roofs to the east; the police car's lights far down the street
    glow(new THREE.Color(0.7, 0.75, 0.9), 70, [-300, 260, -700], R); glow(new THREE.Color(0.9, 0.95, 1.0), 26, [-300, 260, -700], R);
    glow(new THREE.Color(0.6, 0.18, 0.05), 300, [420, -40, -260], R, 0.45);

    const b = new Batch();
    const uvBox = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, tile = 2) => boxGeo(V(x0, y0, z0), V(x1, y1, z1), tile);
    const quad = (x0: number, x1: number, z0: number, z1: number, u: number, v: number, y = 0) => {
      const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, y, (z0 + z1) / 2);
      const uv = g.attributes.uv as THREE.BufferAttribute; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) * u, uv.getY(k) * v); return g;
    };
    const C = (key: string, col: string) => lam("c" + key, () => ({ color: col }));
    const white = C("White", "#e8eaec"), grey = C("Grey", "#7a8088"), dark = C("Dark", "#2a2e34"), steel = C("Steel", "#9aa2aa"), black = C("Black", "#14161a");
    const wood = C("Wood", "#7a5a3c");
    const plane = (tex: THREE.Texture, w: number, h: number, p: V3, ry = 0, basic = false, grp: THREE.Object3D = R, tint = 1) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), basic ? new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(tint, tint, tint), transparent: true }) : twoTone(new THREE.MeshLambertMaterial({ map: tex, transparent: true, alphaTest: 0.05 })));
      m.position.set(...p); m.rotation.y = ry; m.receiveShadow = !basic; grp.add(m); return m;
    };
    const decal = (kind: "splat" | "smear" | "pool" | "drops", k: number, w: number, p: V3, o: { flat?: boolean; ry?: number; rot?: number } = {}, grp: THREE.Object3D = this.after) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w), twoTone(new THREE.MeshLambertMaterial({ map: splatTex(k, kind), transparent: true, alphaTest: 0.1, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })));
      m.position.set(...p); if (o.flat) m.rotation.set(-Math.PI / 2, 0, o.rot ?? 0); else m.rotation.set(0, o.ry ?? 0, o.rot ?? 0); m.receiveShadow = true; grp.add(m); return m;
    };
    const winLit = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.05, 0.5) }), winDark = C("WinDark", "#141a24"), winBlue = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.25, 0.35, 0.7) });
    const ceiling = (x0: number, z0: number, x1: number, z1: number, y: number, matl: THREE.Material) => { const m = new THREE.Mesh(boxGeo(V(x0, y, z0), V(x1, y + 0.15, z1), 2, true), matl); m.castShadow = false; m.receiveShadow = false; R.add(m); };

    // =============== EXTERIOR: the street ===============
    b.add(quad(-300, 300, -300, 300, 70, 70, -0.02), lam("eGrass", () => ({ map: grassReal(), color: "#6a7a5a" })));
    b.add(quad(-150, 150, -3.5, 3.5, 40, 2, 0.0), lam("eAsph", () => ({ map: asphaltTex() })));
    for (let x = -148; x < 148; x += 5) b.add(quad(x, x + 2.4, -0.08, 0.08, 1, 1, 0.01), C("Line", "#c8b040"));
    const pave = lam("ePave", () => ({ map: tileTex("pave", "#8a8882", "rgba(50,48,44,0.5)", 4) }));
    b.add(quad(-150, 150, -5.5, -3.65, 60, 1, 0.13), pave); b.add(quad(-150, 150, 3.65, 5.5, 60, 1, 0.13), pave);
    b.add(uvBox(-150, 0, -3.7, 150, 0.14, -3.5, 1), grey); b.add(uvBox(-150, 0, 3.5, 150, 0.14, 3.7, 1), grey);
    /** a gabled house; s = +1 on the north side (front faces +z), -1 on the south side (front faces -z) */
    const house = (x: number, zf: number, s: 1 | -1, w: number, d: number, col: string, roofCol: string, lit: number, seed: number) => {
      const z0 = s > 0 ? zf - d : zf, z1 = s > 0 ? zf : zf + d, h = 3.2;
      b.add(uvBox(x - w / 2, 0, z0, x + w / 2, h, z1, 2.5), lam("hS" + col, () => ({ map: sidingTex(col, col) })));
      const rg = new THREE.BufferGeometry(), rh = 2.1, ov = 0.4;
      const P = [x - w / 2 - ov, h, z0 - ov, x + w / 2 + ov, h, z0 - ov, x + w / 2 + ov, h + rh, (z0 + z1) / 2, x - w / 2 - ov, h + rh, (z0 + z1) / 2, x - w / 2 - ov, h, z1 + ov, x + w / 2 + ov, h, z1 + ov];
      rg.setAttribute("position", new THREE.Float32BufferAttribute([...P.slice(0, 3), ...P.slice(6, 9), ...P.slice(3, 6), ...P.slice(0, 3), ...P.slice(9, 12), ...P.slice(6, 9), ...P.slice(12, 15), ...P.slice(15, 18), ...P.slice(6, 9), ...P.slice(12, 15), ...P.slice(6, 9), ...P.slice(9, 12)], 3));
      rg.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 2, 1, 2, 0, 0, 0, 0, 1, 2, 1, 0, 0, 2, 0, 2, 1, 0, 0, 2, 1, 0, 1], 2)); rg.computeVertexNormals();
      b.add(rg, lam("hR" + roofCol, () => ({ map: roofHD(roofCol), side: THREE.DoubleSide })));
      for (const sx of [-1, 1]) { const g = new THREE.BufferGeometry(); const xx = x + sx * w / 2; g.setAttribute("position", new THREE.Float32BufferAttribute([xx, h, z0, xx, h, z1, xx, h + rh, (z0 + z1) / 2], 3)); g.computeVertexNormals(); b.add(g, lam("hG" + col, () => ({ color: col, side: THREE.DoubleSide }))); }
      const fz = zf + s * 0.03;
      b.add(uvBox(x - 0.5, 0, fz - 0.04, x + 0.5, 2.1, fz + 0.04, 1), C("DoorH" + (seed % 3), ["#3a4a6a", "#6a2a2a", "#2a4a3a"][seed % 3]));
      for (const [wx, wy, k] of [[-w / 2 + 1.4, 1.5, 0], [w / 2 - 1.4, 1.5, 1], [-w / 4, 4.0, 2], [w / 4, 4.0, 3]] as const) {
        if (wy > 3.5 && w < 8) continue;
        const on = ((seed * 7 + k * 3) % 10) / 10 < lit, tv = !on && (seed + k) % 5 === 0;
        b.add(uvBox(x + wx - 0.7, wy - 0.6, fz - 0.03, x + wx + 0.7, wy + 0.6, fz + 0.03, 1), white);
        const m = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.0), on ? winLit : tv ? winBlue : winDark); m.position.set(x + wx, wy, fz + s * 0.04); m.rotation.y = s > 0 ? 0 : Math.PI; R.add(m);
        if (on) glow(new THREE.Color(0.5, 0.3, 0.12), 3.2, [x + wx, wy, fz + s * 0.4], R, 0.7);
      }
      b.add(quad(x - 0.45, x + 0.45, s > 0 ? zf : 5.5, s > 0 ? -5.5 : zf, 1, 4, 0.015), C("PathC", "#8a8680"));
    };
    // Ryan's house: blue-grey siding, porch, steps, porch light, the attached garage, the driveway
    house(0, HOUSE_Z, 1, 10, 8, "#7a8a9a", "#3a3a44", 0.55, 2);
    { const { x0, x1, z0, z1, y } = PORCH;
      b.add(uvBox(x0, 0, z0, x1, y, z1, 1), lam("pDeck", () => ({ color: "#8a7a6a" })));
      for (let i = 0; i < 2; i++) b.add(uvBox(-1.0, 0, z1 + i * 0.4, 1.0, y * (2 - i) / 3, z1 + 0.4 + i * 0.4, 1), C("Step", "#9a8a7a"));
      for (const sx of [x0 + 0.1, x1 - 0.1]) b.add(uvBox(sx - 0.08, y, z1 - 0.18, sx + 0.08, 2.9, z1 - 0.02, 1), white);
      b.add(uvBox(x0 - 0.2, 2.9, z0, x1 + 0.2, 3.05, z1 + 0.1, 1), C("PRoof", "#3a3a44"));
      const pl = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.24, 0.1).translate(0.85, 2.15, HOUSE_Z + 0.06), this.porchMat); R.add(pl); glow(new THREE.Color(0.8, 0.55, 0.25), 2.2, [0.85, 2.15, HOUSE_Z + 0.25], R);
      plane(ctex("doorNum", 128, 64, (g) => { g.fillStyle = "#e8e0c8"; g.fillRect(0, 0, 128, 64); g.fillStyle = "#222"; g.font = "800 44px 'DejaVu Sans', sans-serif"; g.fillText("42", 34, 48); }), 0.3, 0.15, [-0.85, 2.15, HOUSE_Z + 0.05]);
      // garage + driveway
      b.add(uvBox(5, 0, -17, 11, 2.9, HOUSE_Z, 2.5), lam("hS#7a8a9a", () => ({ map: sidingTex("#7a8a9a", "#7a8a9a") })));
      b.add(uvBox(5.2, 2.9, -17.2, 11.2, 3.1, HOUSE_Z + 0.2, 1), C("PRoof", "#3a3a44"));
      b.add(uvBox(5.6, 0, HOUSE_Z - 0.02, 10.4, 2.3, HOUSE_Z + 0.04, 1), lam("gDoorX", () => ({ map: tileTex("gdoor", "#d8d8d4", "rgba(80,80,80,0.6)", 4) })));
      b.add(quad(5.4, 10.6, HOUSE_Z, -3.6, 2, 3, 0.012), lam("drive", () => ({ map: tileTex("drive", "#6a6a68", "rgba(40,40,40,0.4)", 2) })));
      for (const x of [-4.2, 4.2]) { b.add(new THREE.IcosahedronGeometry(0.6, 1).scale(1, 0.75, 1).translate(x, 0.45, HOUSE_Z + 0.7), lam("bush", () => ({ map: hedgeTex() }))); }
    }
    { const sk = this.porchBoard; sk.add(new THREE.Mesh(new RoundedBoxGeometry(0.86, 0.035, 0.24, 2, 0.012), twoTone(new THREE.MeshLambertMaterial({ color: "#2a2a30" }))));
      for (const x of [-0.24, 0.24]) for (const z of [-0.12, 0.12]) sk.add(new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.04, 12).rotateX(Math.PI / 2).translate(x, -0.05, z), twoTone(new THREE.MeshLambertMaterial({ color: "#f2c230" }))));
      sk.position.set(0.35, PORCH.y + 0.07, PORCH.z1 - 0.35); sk.rotation.y = 0.4; sk.traverse((o) => { (o as THREE.Mesh).castShadow = true; }); R.add(sk); }
    // the mailbox (knocked over by the car)
    { const mb = this.mailbox, mm = twoTone(new THREE.MeshLambertMaterial({ color: "#2a3a5a" }));
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.0, 0.1).translate(0, 0.5, 0), twoTone(new THREE.MeshLambertMaterial({ color: "#5a4a3a" })));
      const box = new THREE.Mesh(new RoundedBoxGeometry(0.28, 0.26, 0.5, 2, 0.08).translate(0, 1.12, 0), mm);
      const flag = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.18, 0.06).translate(0.15, 1.2, -0.1), twoTone(new THREE.MeshLambertMaterial({ color: "#c8302c" })));
      mb.add(post, box, flag); mb.traverse((o) => { (o as THREE.Mesh).castShadow = true; }); mb.position.set(...MAILBOX); R.add(mb); }
    // the hedge to Mr. Dale's (a gap where he comes through), his house with the door open and a dead porch light
    b.add(uvBox(HEDGE_X - 0.5, 0, -11, HEDGE_X + 0.5, 1.55, -8.9, 1), lam("hedgeM", () => ({ map: hedgeTex() })));
    b.add(uvBox(HEDGE_X - 0.5, 0, -7.9, HEDGE_X + 0.5, 1.55, -5.7, 1), lam("hedgeM", () => ({ map: hedgeTex() })));
    for (let i = 0; i < 5; i++) b.add(new THREE.IcosahedronGeometry(0.35, 0).translate(HEDGE_X + (i % 2 ? 0.25 : -0.25), 0.4 + (i % 3) * 0.35, -8.4 + (i - 2) * 0.12), lam("hedgeM", () => ({ map: hedgeTex() })));
    house(-17, HOUSE_Z + 0.5, 1, 9, 8, "#9a8a6a", "#4a3a2e", 0.0, 5);
    b.add(uvBox(-17.5, 0, HOUSE_Z + 0.48, -16.5, 2.1, HOUSE_Z + 0.56, 1), black); // the open door: a black hole
    decal("smear", 31, 1.0, [-17, 1.1, HOUSE_Z + 0.6], { ry: 0 }, R);
    // the rest of the street
    house(17, HOUSE_Z + 0.5, 1, 9, 8, "#c8b89a", "#5a3a2a", 0.3, 11); house(31, HOUSE_Z, 1, 10, 8, "#8a9a8a", "#3a3a44", 0.2, 13); house(45, HOUSE_Z + 0.5, 1, 9, 8, "#b8a8c8", "#3a2a2a", 0.4, 17);
    house(-31, HOUSE_Z, 1, 10, 8, "#a8b8c8", "#3a3a44", 0.2, 19); house(-45, HOUSE_Z + 0.5, 1, 9, 8, "#c8a88a", "#4a3a2e", 0.5, 23);
    for (const [x, col, rc, sd] of [[-38, "#9aa8b8", "#3a3a44", 29], [-24, "#c8b8a0", "#5a3a2a", 31], [-10, "#8a9a7a", "#3a3a44", 37], [4, "#b89a8a", "#4a3a2e", 41], [18, "#9a9aaa", "#3a3a44", 43], [32, "#c8c0a8", "#5a3a2a", 47], [46, "#8aa0a8", "#3a2a2a", 53]] as const)
      house(x, 11, -1, 10, 8, col, rc, 0.25, sd);
    for (let i = 0; i < 18; i++) { const x = -60 + i * 7.3, z = i % 2 ? -21 : 21; b.add(new THREE.CylinderGeometry(0.18, 0.25, 3, 8).translate(x, 1.5, z), lam("eBark", () => ({ map: barkReal() }))); b.add(new THREE.IcosahedronGeometry(2.2, 1).translate(x, 4.2, z), lam("eLeafN", () => ({ map: leavesReal(1), color: "#3a5a3a" }))); }
    for (const [x, z] of [[-12, -7], [14, -7.5], [-26, 7.5], [24, 7.5]] as const) { b.add(new THREE.CylinderGeometry(0.15, 0.22, 2.6, 8).translate(x, 1.3, z), lam("eBark", () => ({ map: barkReal() }))); b.add(new THREE.IcosahedronGeometry(1.7, 1).translate(x, 3.6, z), lam("eLeafN", () => ({ map: leavesReal(1), color: "#3a5a3a" }))); }
    // streetlights: post, arm, sodium head, glow, light cone
    for (const [x, z, s, fl] of [[-10, -4.3, 1, 1], [12, -4.3, 1, 0], [34, -4.3, 1, 0], [-32, -4.3, 1, 0], [1, 4.3, -1, 0], [23, 4.3, -1, 0], [-21, 4.3, -1, 0], [-54, -4.3, 1, 0]] as const) {
      b.add(new THREE.CylinderGeometry(0.07, 0.1, 5.6, 8).translate(x, 2.8, z), dark); b.add(uvBox(x - 0.05, 5.5, Math.min(z, z + s * 1.6), x + 0.05, 5.6, Math.max(z, z + s * 1.6), 1), dark);
      const hz = z + s * 1.6, head = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.26).translate(x, 5.48, hz), this.lampMat); R.add(head);
      const gl = glow(new THREE.Color(1.0, 0.55, 0.2), 3.4, [x, 5.35, hz], R);
      const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 2.6, 5.4, 24, 1, true).translate(x, 5.4 - 2.7, hz), LAMP_BEAM.clone()); beam.layers.set(NOINK); R.add(beam);
      this.lamps.push({ head, glow: gl, beam, p: [x, 5.3, hz], flick: fl });
    }
    // the police car far down the street, lights going
    { const px = -62, pz = 1.2; b.add(new RoundedBoxGeometry(1.8, 0.75, 4.2, 2, 0.2).translate(px, 0.6, pz), C("Cop", "#e8e8ea")); b.add(new RoundedBoxGeometry(1.6, 0.55, 2.0, 2, 0.15).translate(px, 1.2, pz), C("Cop2", "#14161a"));
      for (const [dx, col] of [[-0.35, new THREE.Color(3, 0.2, 0.2)], [0.35, new THREE.Color(0.2, 0.4, 3)]] as const) this.cop.push(glow(col, 5, [px + dx, 1.6, pz], R)); }

    // =============== Mom's car ===============
    { const cm = twoTone(new THREE.MeshLambertMaterial({ color: "#5a7a9a" })), gm = twoTone(new THREE.MeshLambertMaterial({ color: "#121820" })), tm = twoTone(new THREE.MeshLambertMaterial({ color: "#121214" }));
      const c = this.car;
      c.add(new THREE.Mesh(new RoundedBoxGeometry(1.8, 0.65, 4.3, 3, 0.18).translate(0, 0.62, 0), cm));
      c.add(new THREE.Mesh(new RoundedBoxGeometry(1.62, 0.6, 2.2, 3, 0.2).translate(0, 1.15, -0.25), cm));
      for (const [w, h, d, x, y, z] of [[1.5, 0.42, 0.04, 0, 1.17, 0.87], [1.5, 0.4, 0.04, 0, 1.17, -1.37], [0.04, 0.4, 1.8, 0.82, 1.17, -0.25], [0.04, 0.4, 1.8, -0.82, 1.17, -0.25]] as const) c.add(new THREE.Mesh(new THREE.BoxGeometry(w, h, d).translate(x, y, z), gm));
      for (const x of [-0.92, 0.92]) for (const z of [-1.35, 1.35]) c.add(new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.24, 16).rotateZ(Math.PI / 2).translate(x, 0.34, z), tm));
      for (const x of [-0.62, 0.62]) { c.add(new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.14, 0.04).translate(x, 0.72, 2.16), this.headMat)); c.add(new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.12, 0.04).translate(x, 0.74, -2.16), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 0.15, 0.1) })));
        glow(new THREE.Color(0.8, 0.8, 0.76), 0.9, [x, 0.72, 2.3], this.headFx); const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 1.4, 9, 20, 1, true).rotateX(Math.PI / 2).translate(x, 0.6, 2.2 + 4.5), HEAD_BEAM); cone.layers.set(NOINK); this.headFx.add(cone); }
      c.add(this.headFx);
      c.add(new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.18, 0.12).translate(0, 0.42, 2.18), tm)); c.add(new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.18, 0.12).translate(0, 0.42, -2.18), tm));
      c.traverse((o) => { (o as THREE.Mesh).castShadow = true; }); R.add(c);
      // steam from the crushed bonnet
      for (let i = 0; i < 8; i++) { const sp = glow(new THREE.Color(0.35, 0.36, 0.4), 1, [0, 0, 0], this.steam, 0.35); sp.material.blending = THREE.NormalBlending; sp.userData = { k: i }; }
      R.add(this.steam);
      // the open driver's door, swung out
      const dd = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.95, 1.1).translate(0, 0.85, -0.55), cm); dd.castShadow = true; dd.userData.door = true; c.add(dd); dd.visible = false;
    }
    // after the fight: blood on the path and the steps, a dropped bag; the burst particles for the blows
    decal("pool", 41, 1.6, [DALE_DOWN[0] - 0.2, 0.02, DALE_DOWN[2] + 0.1], { flat: true });
    decal("splat", 42, 1.0, [GRAB[0] + 0.2, 0.021, GRAB[2] - 0.2], { flat: true }); decal("drops", 43, 1.2, [GRAB[0] + 0.5, 0.022, GRAB[2] - 0.6], { flat: true, rot: 1.4 });
    decal("smear", 44, 0.8, [0.9, PORCH.y * 0.67 + 0.01, PORCH.z1 + 0.2], { flat: true }); decal("splat", 45, 0.7, [0.6, PORCH.y + 0.012, PORCH.z1 - 0.3], { flat: true });
    { const bag = new THREE.Mesh(new RoundedBoxGeometry(0.4, 0.28, 0.16, 2, 0.04).translate(2.6, 0.14, -6.2), twoTone(new THREE.MeshLambertMaterial({ color: "#2a2e34" }))); bag.rotation.y = 0.4; this.after.add(bag); }
    { const bm = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.55, 0.02, 0.03) }); for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.035, 0.035), bm); m.userData = { a: (i * 2.399) % (Math.PI * 2), u: 0.6 + ((i * 37) % 10) / 10, k: i }; this.burst.add(m); } R.add(this.burst); }

    // =============== SET: the kitchen ===============
    {
      const [kx, , kz] = KITCHEN, W = 3.5, D = 3, H = 2.7, wall = lam("kWall", () => ({ color: "#8a9a86" }));
      b.add(uvBox(kx - W, -0.1, kz - D, kx + W, 0, kz + D, 1.4), lam("kFloor", () => ({ map: tileTex("kfloor", "#d8d4c8", "rgba(60,60,60,0.4)", 4, "#3a3c40") })));
      b.add(uvBox(kx - W - 0.2, 0, kz - D, kx + W + 0.2, 1.1, kz - D - 0.2, 2), wall); b.add(uvBox(kx - W - 0.2, 2.0, kz - D, kx + W + 0.2, H, kz - D - 0.2, 2), wall);
      b.add(uvBox(kx - W - 0.2, 1.1, kz - D, kx - 0.9, 2.0, kz - D - 0.2, 2), wall); b.add(uvBox(kx + 0.9, 1.1, kz - D, kx + W + 0.2, 2.0, kz - D - 0.2, 2), wall);
      for (const x of [-0.9, 0, 0.9]) b.add(uvBox(kx + x - 0.04, 1.1, kz - D - 0.22, kx + x + 0.04, 2.0, kz - D + 0.02, 1), white);
      b.add(uvBox(kx - 0.9, 1.53, kz - D - 0.22, kx + 0.9, 1.57, kz - D + 0.02, 1), white);
      const glass = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 0.9).translate(kx, 1.55, kz - D - 0.1), new THREE.MeshBasicMaterial({ color: "#a8c0d8", transparent: true, opacity: 0.12, depthWrite: false })); glass.layers.set(NOINK); R.add(glass);
      for (let i = 0; i < 3; i++) { const cr = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.9), new THREE.MeshBasicMaterial({ map: crackTex(i), transparent: true, depthWrite: false, color: new THREE.Color(1.2, 1.2, 1.3) })); cr.position.set(kx - 0.45 + i * 0.45, 1.55, kz - D - 0.08); cr.layers.set(NOINK); cr.visible = false; this.cracks.push(cr); R.add(cr); }
      const back = new THREE.Mesh(new THREE.PlaneGeometry(26, 10).translate(kx, 2.5, kz - D - 9), new THREE.MeshBasicMaterial({ map: nightBack(), fog: false })); back.layers.set(NOINK); R.add(back);
      b.add(quad(kx - 8, kx + 8, kz - D - 9, kz - D - 0.2, 6, 4, -0.01), lam("eGrass", () => ({ map: grassReal(), color: "#6a7a5a" })));
      b.add(uvBox(kx - W - 0.2, 0, kz - D, kx - W, H, kz + 0.8, 2), wall); b.add(uvBox(kx - W - 0.2, 0, kz + 1.8, kx - W, H, kz + D, 2), wall); b.add(uvBox(kx - W - 0.2, 2.1, kz + 0.8, kx - W, H, kz + 1.8, 2), wall);
      b.add(uvBox(kx - W - 0.6, 0, kz + 0.8, kx - W - 0.2, 2.1, kz + 1.8, 1), black); // the dark stairwell
      for (let i = 0; i < 4; i++) b.add(uvBox(kx - W - 0.6, -0.2 * i - 0.2, kz + 0.85, kx - W - 0.2 - 0.0, -0.2 * i, kz + 1.75, 1), C("StairD", "#2a2620"));
      const bd = new THREE.Mesh(new THREE.BoxGeometry(0.05, 2.05, 1.0).translate(0, 1.03, 0.5), twoTone(new THREE.MeshLambertMaterial({ color: "#6a4a32" }))); bd.castShadow = true; this.bDoor.add(bd);
      const kn = new THREE.Mesh(new THREE.SphereGeometry(0.04, 10, 8).translate(0.05, 1.0, 0.88), twoTone(new THREE.MeshLambertMaterial({ color: "#c8a040" }))); this.bDoor.add(kn);
      this.bDoor.position.set(kx - W + 0.02, 0, kz + 0.8); R.add(this.bDoor);
      b.add(uvBox(kx + W, 0, kz - D, kx + W + 0.2, H, kz + D, 2), wall); b.add(uvBox(kx - W - 0.2, 0, kz + D, kx + W + 0.2, H, kz + D + 0.2, 2), wall);
      ceiling(kx - W - 0.2, kz - D - 0.2, kx + W + 0.2, kz + D + 0.2, H, C("CeilK", "#d8d4c8"));
      // counter + sink under the window, upper cabinets, fridge, stove, a knife block, the radio, the bag
      const cab = C("KCab", "#e8e0d0"), top = C("KTop", "#4a4a4e");
      b.add(uvBox(kx - W, 0, kz - D, kx + W, 0.88, kz - D + 0.62, 1), cab); b.add(uvBox(kx - W, 0.88, kz - D, kx + W, 0.94, kz - D + 0.66, 1), top);
      for (let i = 0; i < 9; i++) b.add(uvBox(kx - W + 0.06 + i * 0.75, 0.1, kz - D + 0.62, kx - W + 0.74 + i * 0.75, 0.82, kz - D + 0.63, 1), C("KDoor", "#d8d0c0"));
      b.add(uvBox(kx - 0.45, 0.8, kz - D + 0.1, kx + 0.45, 0.945, kz - D + 0.52, 1), steel); b.add(new THREE.CylinderGeometry(0.02, 0.02, 0.3, 8).translate(kx, 1.08, kz - D + 0.1), steel);
      for (const x0 of [-W, 1.0]) b.add(uvBox(kx + x0, 1.55, kz - D, kx + x0 + 2.5, 2.4, kz - D + 0.35, 1), cab);
      b.add(uvBox(kx + W - 0.9, 0, kz - D + 0.7, kx + W - 0.05, 1.9, kz - D + 1.45, 1), C("Fridge", "#e8eaec"));
      for (let i = 0; i < 4; i++) b.add(new THREE.CylinderGeometry(0.1, 0.1, 0.02, 14).translate(kx - 2.2 + (i % 2) * 0.35, 0.95, kz - D + 0.2 + Math.floor(i / 2) * 0.3), black);
      b.add(uvBox(kx + 1.8, 0.94, kz - D + 0.1, kx + 1.95, 1.14, kz - D + 0.25, 1), wood);
      for (let i = 0; i < 4; i++) b.add(uvBox(kx + 1.82 + i * 0.03, 1.14, kz - D + 0.15, kx + 1.83 + i * 0.03, 1.3, kz - D + 0.2, 1), black);
      { const [rx, ry, rz] = RADIO; b.add(new RoundedBoxGeometry(0.12, 0.24, 0.07, 2, 0.015).translate(rx, ry + 0.12, rz), C("RadioB", "#24282c")); plane(radioFace(), 0.1, 0.2, [rx, ry + 0.12, rz + 0.037], 0, true);
        b.add(new THREE.CylinderGeometry(0.008, 0.008, 0.2, 6).translate(rx + 0.035, ry + 0.34, rz), black); const led = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6).translate(rx - 0.035, ry + 0.25, rz + 0.03), this.ledMat); R.add(led); }
      b.add(new RoundedBoxGeometry(0.45, 0.32, 0.2, 2, 0.05).translate(kx - 0.9, 0.16, kz - 1.6), C("LabBag", "#2a2e34")); plane(helixBadge(), 0.24, 0.12, [kx - 0.9, 0.2, kz - 1.49], 0, true, R, 0.6);
      b.add(new THREE.CylinderGeometry(0.22, 0.22, 0.03, 16).translate(kx, H - 0.05, kz - 0.5), dark);
      const kl = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.02, 16).translate(kx, H - 0.07, kz - 0.5), this.kLampMat); R.add(kl);
      b.add(uvBox(kx - 1.2, 0, kz + 0.6, kx + 0.4, 0.75, kz + 1.4, 1), wood); for (const [x, z] of [[-1.1, 0.7], [0.3, 0.7], [-1.1, 1.3], [0.3, 1.3]] as const) b.add(uvBox(kx + x - 0.03, 0, kz + z - 0.03, kx + x + 0.03, 0.75, kz + z + 0.03, 1), dark);
      b.add(uvBox(kx - 1.25, 0.75, kz + 0.55, kx + 0.45, 0.8, kz + 1.45, 1), C("Table", "#8a6a4a"));
      decal("drops", 51, 1.6, [kx - 0.8, 0.012, kz - 0.4], { flat: true, rot: 0.8 }, R); decal("smear", 52, 0.9, [kx - 1.7, 0.6, kz - D + 0.64], { ry: 0 }, R); decal("pool", 53, 1.0, [kx - 1.55, 0.013, kz - 2.0], { flat: true }, R);
      decal("drops", 54, 1.2, [kx - 2.6, 0.012, kz + 1.0], { flat: true, rot: -0.4 }, R);
      R.add(this.winZ);
    }

    // =============== SET: the garage ===============
    {
      const [gx, , gz] = GARAGE, W = 3, D0 = 3.5, D1 = 3, H = 2.6, wall = lam("gWall", () => ({ map: blockTex() }));
      b.add(uvBox(gx - W, -0.1, gz - D0, gx + W, 0, gz + D1 + 0.5, 1.2), lam("gFloor", () => ({ map: concreteTex() })));
      b.add(uvBox(gx - W - 0.2, 0, gz - D0 - 0.2, gx + W + 0.2, H, gz - D0, 2), wall); b.add(uvBox(gx - W - 0.2, 0, gz - D0, gx - W, H, gz + D1, 2), wall); b.add(uvBox(gx + W, 0, gz - D0, gx + W + 0.2, H, gz + D1, 2), wall);
      b.add(uvBox(gx - W - 0.2, 2.25, gz + D1, gx + W + 0.2, H, gz + D1 + 0.2, 1), wall);
      ceiling(gx - W - 0.2, gz - D0 - 0.2, gx + W + 0.2, gz + D1 + 0.2, H, C("CeilG", "#5a5c5e"));
      // the roller door: horizontal slats; light leaks under it and down its sides
      for (let i = 0; i < 7; i++) { const s = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.31, 0.06).translate(0, 0.17 + i * 0.32, 0), twoTone(new THREE.MeshLambertMaterial({ color: i % 2 ? "#c8c8c4" : "#bcbcb8" }))); s.receiveShadow = true; this.gDoor.add(s); }
      this.gDoor.position.set(gx, 0, gz + D1 - 0.05); R.add(this.gDoor);
      R.add(new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.04, 0.02).translate(gx, 0.03, gz + D1 - 0.01), this.leakMat));
      for (const s of [-1, 1]) R.add(new THREE.Mesh(new THREE.BoxGeometry(0.03, 2.2, 0.02).translate(gx + s * 2.82, 1.1, gz + D1 - 0.01), this.leakMat));
      // bare bulb on a cord
      b.add(new THREE.CylinderGeometry(0.005, 0.005, 0.5, 4).translate(gx, H - 0.25, gz - 1.9), black);
      const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8).translate(gx, H - 0.55, gz - 1.9), this.bulbMat); R.add(bulb); glow(new THREE.Color(0.5, 0.38, 0.22), 0.6, [gx, H - 0.55, gz - 1.9], R);
      // pegboard + tools, shelves with paint cans and boxes, a workbench
      for (const s of [-1, 1]) {
        const x = gx + s * (W - 0.02);
        b.add(uvBox(x - (s > 0 ? 0.03 : 0), 1.0, gz - 1.8, x + (s > 0 ? 0 : 0.03), 2.0, gz + 0.6, 1), C("Peg", "#b8946a"));
        for (let i = 0; i < 6; i++) b.add(uvBox(x - s * 0.06 - 0.015, 1.15 + (i % 2) * 0.35, gz - 1.6 + i * 0.36, x - s * 0.06 + 0.015, 1.5 + (i % 2) * 0.35, gz - 1.55 + i * 0.36, 1), C("Tool" + (i % 3), ["#c8302c", "#2a2e34", "#e8b818"][i % 3]));
        for (let sh = 0; sh < 3; sh++) { const y = 0.3 + sh * 0.6; b.add(uvBox(x - s * 0.45, y, gz + 1.0, x, y + 0.04, gz + 2.6, 1), wood); for (let k = 0; k < 4; k++) b.add(new THREE.CylinderGeometry(0.1, 0.1, 0.2, 12).translate(x - s * 0.22, y + 0.14, gz + 1.2 + k * 0.38), C("Can" + ((k + sh) % 3), ["#9aa4ac", "#c8302c", "#3a6a9a"][(k + sh) % 3])); }
      }
      b.add(uvBox(gx - 2.2, 0, gz - D0, gx + 2.2, 0.9, gz - D0 + 0.7, 1), wood);
      // the skateboard (leaning on a crate, camera-left = +x) and the bike (camera-right = -x)
      b.add(uvBox(gx + 1.1, 0, gz + 0.85, gx + 1.7, 0.5, gz + 1.45, 1), lam("crate", () => ({ map: tileTex("crate", "#9a7a54", "rgba(60,40,20,0.6)", 3) })));
      { const sk = new THREE.Group(); sk.add(new THREE.Mesh(new RoundedBoxGeometry(0.24, 0.86, 0.035, 2, 0.012), twoTone(new THREE.MeshLambertMaterial({ color: "#2a2a30" }))));
        for (const y of [-0.24, 0.24]) { sk.add(new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.04, 0.05).translate(0, y, -0.04), twoTone(new THREE.MeshLambertMaterial({ color: "#9aa4ac" })))); for (const x of [-0.12, 0.12]) sk.add(new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.04, 12).rotateZ(Math.PI / 2).translate(x, y, -0.07), twoTone(new THREE.MeshLambertMaterial({ color: "#f2c230" })))); }
        const st = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.3), new THREE.MeshBasicMaterial({ map: ctex("skStk", 128, 192, (g) => { g.fillStyle = "#c8262a"; g.fillRect(0, 0, 128, 192); g.fillStyle = "#fff"; g.font = "800 40px 'DejaVu Sans', sans-serif"; g.fillText("RY", 34, 110); }) })); st.position.set(0, 0.1, 0.019); sk.add(st);
        sk.position.set(gx + 1.0, 0.45, gz + 0.85); sk.rotation.set(-0.15, Math.PI, 0.18); sk.traverse((o) => { (o as THREE.Mesh).castShadow = true; }); R.add(sk); }
      { const bk = new THREE.Group(), fm = twoTone(new THREE.MeshLambertMaterial({ color: "#2f6f8a" })), tm = twoTone(new THREE.MeshLambertMaterial({ color: "#16181c" }));
        for (const z of [-0.52, 0.52]) { bk.add(new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.035, 8, 28).rotateY(Math.PI / 2).translate(0, 0.35, z), tm)); bk.add(new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.1, 6).rotateZ(Math.PI / 2).translate(0, 0.35, z), steel)); }
        const tube = (a: V3, c: V3, r = 0.025) => { const va = V(...a), vc = V(...c), len = va.distanceTo(vc), g = new THREE.CylinderGeometry(r, r, len, 8); const m = new THREE.Mesh(g, fm); m.position.copy(va).add(vc).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), vc.clone().sub(va).normalize()); bk.add(m); };
        tube([0, 0.35, -0.52], [0, 0.42, -0.02]); tube([0, 0.42, -0.02], [0, 0.82, -0.12]); tube([0, 0.82, -0.12], [0, 0.82, 0.4]); tube([0, 0.42, -0.02], [0, 0.82, 0.4]); tube([0, 0.82, 0.4], [0, 0.35, 0.52]); tube([0, 0.35, -0.52], [0, 0.82, -0.12]);
        tube([0, 0.82, 0.4], [0, 1.02, 0.36], 0.02); bk.add(new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.03, 0.03).translate(0, 1.03, 0.35), tm)); bk.add(new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.05, 0.26, 2, 0.02).translate(0, 0.9, -0.14), tm));
        bk.position.set(gx - 1.1, 0, gz + 0.75); bk.rotation.y = 0.35; bk.traverse((o) => { (o as THREE.Mesh).castShadow = true; }); R.add(bk); }
      decal("drops", 61, 1.0, [gx + 0.3, 0.012, gz - 0.8], { flat: true, rot: 2.2 }, R);
    }
    R.add(this.after);
    b.build(R);
  }

  private shotSun(id: number, s: ShotDef, L: LightPreset) {
    let v = this.sunCache.get(id);
    if (v) return v;
    let fx = 0, fz = 0;
    for (let f = s.a; f < s.b; f += 3) { const c = camAt(id, f), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1; fx += x / n; fz += z / n; }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const inside = INTERIOR.includes(s.id);
    const az = THREE.MathUtils.degToRad(SUN_SHOT[id]?.az ?? (inside ? 160 : 145)), el = THREE.MathUtils.degToRad(SUN_SHOT[id]?.el ?? (inside ? 74 : 38));
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az);
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
    this.sunCache.set(id, v); void L;
    return v;
  }
  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** per-shot light: sky fill, the moon (or overhead fill indoors), two movable point lights */
  private look(id: number, t: number): ShotLook {
    const [kx, , kz] = KITCHEN, [gx, , gz] = GARAGE, moon = { hemi: "#3a4a78", hemiI: 0.55, sun: "#9ab4f0", sunI: 0.9 };
    const flash = Math.sin(t * 9) > 0 ? 1 : 0; // the police lights' red/blue alternation
    switch (id) {
      case 1: return { ...moon, a: [[-10, 5.0, -2.4], "#ff9a40", 26], b: [[0.85, 2.1, HOUSE_Z + 0.6], "#ffc890", 6] };
      case 2: return { ...moon, a: [[0.85, 2.1, HOUSE_Z + 0.7], "#ffc890", 7], b: [[1, 5.0, 2.4], "#ff9a40", 24] };
      case 3: { const c = carAt(3, t); return { ...moon, a: [[1, 5.0, 2.4], "#ff9a40", 26], b: [[c.p[0] - 3.2, 1.0, c.p[2]], "#e8eeff", 22 * c.lights] }; }
      case 4: { const c = carAt(4, t), hx = c.p[0] + 2.8 * Math.sin(c.yaw), hz = c.p[2] + 2.8 * Math.cos(c.yaw); return { ...moon, a: [[1, 5.0, 2.4], "#ff9a40", 24], b: [[hx, 0.9, hz], "#e8eeff", 14 * c.lights] }; }
      case 5: return { ...moon, a: [[0.85, 2.1, HOUSE_Z + 0.7], "#ffc890", 7], b: [[CRASH_POS[0] - 1.6, 0.9, CRASH_POS[2] - 1.8], "#e8eeff", 10] };
      case 6: return { ...moon, a: [[-10, 5.0, -2.4], "#ff9a40", 30], b: [[-5.0, 1.6, -6.6], "#7a90d8", 3] };
      case 7: case 8: case 9: return { ...moon, a: [[0.85, 2.1, HOUSE_Z + 0.7], "#ffc890", 9], b: [[3.0, 2.2, -5.6], "#e8eeff", 6] };
      case 15: return { hemi: "#3a4050", hemiI: 0.4, sun: "#ffffff", sunI: 0.0, a: [[kx - 1.0, 2.0, kz - 4.4], flash ? "#ff2a1a" : "#2a5aff", 22], b: [[kx, 2.4, kz - 0.5], "#ffd8a0", 3.5] };
      case 17: case 18: return { hemi: "#3a3c44", hemiI: 0.45, sun: "#ffffff", sunI: 0.0, a: [[gx, 2.0, gz - 1.9], "#ffc070", id === 18 ? 3.5 : 6], b: [[gx, 1.2, gz + 3.6], flash ? "#ff2a1a" : "#2a5aff", 18] };
      default: return { hemi: "#3a4050", hemiI: 0.45, sun: "#ffffff", sunI: 0.0, a: [[kx, 2.4, kz - 0.5], "#ffd8a0", 6.5], b: [[kx + 0.2, 1.6, kz - 3.7], "#7a9aff", 9] };
    }
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], L = LIGHTS[s.light], st0 = shotT(id, f);
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.05; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const K = LOOK[s.light], sunDir = this.shotSun(id, s, L), inside = INTERIOR.includes(id), Lk = this.look(id, st0);
    this.hemi.color.set(Lk.hemi); this.hemi.groundColor.set(inside ? "#2a2a30" : "#1a2018"); this.hemi.intensity = Lk.hemiI;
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
    ["#0e1424", "#0a1020", "#080c1a", "#060914", "#04060e"].forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((dg) => THREE.MathUtils.degToRad(dg));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position); this.sky.visible = !inside;
    untone("#0a1020", this.fog.color); this.fog.near = 14; this.fog.far = 95;
    scene.fog = inside || CLEAR_SHOTS.includes(id) ? null : this.fog; scene.background = inside ? this.black : null; this.sun.castShadow = Lk.sunI > 0.3;
    // streetlights (one flickers), police lights
    for (const lp of this.lamps) { const on = lp.flick ? (Math.sin(t * 17) * Math.sin(t * 5.3) > 0.45 ? 0.15 : 1) : 1; lp.head.material = on < 1 ? this.lampOff : this.lampMat; lp.glow.material.opacity = on; (lp.beam.material as THREE.MeshBasicMaterial).opacity = 0.08 * on; }
    const fl = Math.sin(t * 9) > 0;
    this.cop[0].material.opacity = fl ? 1 : 0.1; this.cop[1].material.opacity = fl ? 0.1 : 1;
    // the car, its lights, the steam, the mailbox
    const ext = !inside, cr = carAt(id, st0);
    this.car.visible = ext && id >= 3; this.car.position.set(...cr.p); this.car.rotation.set(0, cr.yaw, cr.roll);
    this.headMat.color.setRGB(3 * cr.lights, 3 * cr.lights, 2.8 * cr.lights); this.headFx.visible = cr.lights > 0.3 && id <= 4;
    this.car.children.forEach((o) => { if (o.userData.door) { o.visible = id >= 5; o.position.set(0.9, 0, 0.5); o.rotation.y = 0.9; } });
    const crashed = id > 4 || (id === 4 && st0 > 0.42);
    this.mailbox.rotation.set(crashed ? -1.45 : 0, crashed ? 0.6 : 0, 0); this.mailbox.position.set(MAILBOX[0] - (crashed ? 0.5 : 0), 0, MAILBOX[2] - (crashed ? 0.4 : 0));
    this.steam.visible = ext && crashed;
    if (crashed) { const nx = CRASH_POS[0] + 1.6 * Math.sin(cr.yaw), nz = CRASH_POS[2] + 1.6 * Math.cos(cr.yaw);
      this.steam.children.forEach((sp) => { const k = sp.userData.k as number, ph = (t * 0.35 + k / 8) % 1; sp.position.set(nx + 0.3 * Math.sin(k * 2 + t), 0.9 + ph * 1.8, nz + 0.3 * Math.cos(k)); sp.scale.setScalar(0.5 + ph * 1.6); (sp as THREE.Sprite).material.opacity = 0.32 * (1 - ph); }); }
    this.after.visible = AFTER.includes(id); this.porchBoard.visible = id <= 7;
    // shot 8: blood bursts at each blow
    this.burst.visible = false;
    if (id === 8) { let hit = -1; for (const h of HITS) if (st0 >= h && st0 < h + 0.55) hit = h;
      if (hit >= 0) { const u = st0 - hit, down = hit > HITS[0] ? 0.6 : 1.55; this.burst.visible = true;
        this.burst.children.forEach((m) => { const { a, u: sp, k } = m.userData as { a: number; u: number; k: number }; m.position.set(DALE8[0] + 0.1 * (hit > HITS[0] ? 3 : 0) + Math.cos(a) * sp * u * 2.2, down + Math.sin(k) * 0.1 + sp * u * 2.4 - 4.9 * u * u, DALE8[2] + Math.sin(a) * sp * u * 2.2); m.scale.setScalar(1.4 - u); }); } }
    // kitchen: window cracks, the infected behind the glass, the basement door, the radio LED; garage: the door rattles
    this.cracks.forEach((m, i) => { m.visible = id === 15 && st0 > 0.35 + i * 0.6; });
    this.ledMat.color.setRGB(0.3, (id === 12 || id === 13) && Math.sin(t * 14) > -0.3 ? 3 : 0.4, 0.4);
    this.bDoor.rotation.y = id === 16 ? -1.35 * (1 - smooth((st0 - 2.8) / 1.4)) : id > 16 ? 0 : -1.35;
    const bang = id >= 17 ? Math.max(0, Math.sin(t * 6.3)) ** 8 : 0;
    this.gDoor.position.z = GARAGE[2] + 3 - 0.05 - 0.07 * bang; this.gDoor.rotation.x = -0.02 * bang;
    this.leakMat.color.set(Math.sin(t * 9) > 0 ? new THREE.Color(2.4, 0.25, 0.2) : new THREE.Color(0.25, 0.5, 2.6));
    this.kLampMat.color.setRGB(2.2, 2.0, 1.6).multiplyScalar(Math.sin(t * 21) * Math.sin(t * 3.7) > 0.6 ? 0.3 : 1);
    void this.porchMat; void this.bulbMat; void this.winZ;
    // ---- cast + effects ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right, sun: sunDir });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0, ri = 0;
    for (const q of st.places) {
      const sc2 = q.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(q.x, q.y + 1.1 * sc2, q.z), 3.5 * Math.max(sc2, 0.3)))) continue;
      if (q.rig) {
        while (this.rigs.length <= ri) this.rigs.push(new Blocky(this.root));
        const r = this.rigs[ri++];
        r.set(q.rig, t);
        r.root.position.set(q.x, q.y, q.z);
        const yaw = q.yaw ?? Math.atan2(cam.position.x - q.x, cam.position.z - q.z);
        r.root.rotation.set(0, yaw, q.roll ?? 0);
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
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(q.x, q.y, q.z), Math.max(q.w, q.h)))) continue;
      const e2 = this.fx(fi++);
      e2.r = this.pool.req(q.key, q.cw, q.ch, 1, q.draw);
      e2.use(!!q.soft); e2.mesh.visible = true; e2.mesh.position.set(q.x, q.y, q.z);
      if (q.flat) e2.mesh.rotation.set(-Math.PI / 2, 0, q.rot ?? 0);
      else if (q.face) e2.mesh.rotation.set(0, q.yaw ?? 0, q.rot ?? 0);
      else { e2.mesh.quaternion.copy(cam.quaternion); e2.mesh.rotateZ(q.rot ?? 0); }
      e2.mesh.scale.set(q.w, q.h, 1);
      fused.push(e2);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (let i = 0; i < ai; i++) this.actors[i].bind();
    for (const e2 of fused) e2.bind();
    void smooth; void clamp01; void kindOf; void BASEMENT; void PORCH;
    return focus;
  }
}
export { smooth };
export type { V3 };
