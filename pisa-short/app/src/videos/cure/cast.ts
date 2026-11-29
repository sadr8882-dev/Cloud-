// "30 DAYS TO CURE" cast: Ryan (16, red hoodie), his classmates and teacher, the Helix scientists (Mom, Dr. Kane),
// the guard, and the infected ("Rotters": grey-green, glowing eyes, blood). Detailed 3D blocky rigs placed per shot.
import * as THREE from "three";
import { Pen, bodyFront, Outfit, Expr, FrontOpts, SKINS } from "./toon";
import { OBST, SHOTS, FPS, V3, SC, BUS, HELIX, COR, LAB, CAB, DUCT, SEC, HOME, RYAN_EXT, LINEUP_Z, droneLab, droneUp, ryanRun, SPILL, KANE_LAB, GUARD_DOWN, smooth, clamp01, lin } from "./story";
import * as X from "./fx";
import { NOINK } from "./ink";
import type { RigOpts } from "./blocky";
import { cardShade, blobMaterial, CARD_K } from "./cardshade";

// ---------------- canvas pool ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
const makeEntry = (w: number, h: number): Entry => {
  const cv = document.createElement("canvas");
  cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, tex, w, h };
};
export class Pool {
  private live = new Map<string, Entry>();
  private free: Entry[] = [];
  private reqs: Req[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) {
    const r: Req = { key: `${w}x${h}|${key}`, w, h, k, draw };
    this.reqs.push(r);
    return r;
  }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        e = i >= 0 ? this.free.splice(i, 1)[0] : makeEntry(r.w, r.h);
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h); g.setTransform(r.k, 0, 0, r.k, 0, 0);
        r.draw(new Pen(g));
        e.tex.needsUpdate = true;
        this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

const blank = (() => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); })();
export const SU = 0.00216;
const BODY = (() => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();
const CARD = new THREE.PlaneGeometry(1, 1);

export class Actor {
  mesh: THREE.Mesh; mat: THREE.MeshLambertMaterial; dmat: THREE.MeshDepthMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D, geo: THREE.BufferGeometry = BODY) {
    this.mat = cardShade(new THREE.MeshLambertMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide }));
    this.dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.customDepthMaterial = this.dmat;
    this.mesh.onBeforeRender = (r) => { const rt = r.getRenderTarget(); CARD_K.uPx.value = (rt ? rt.height : r.domElement.height) / 1920; };
    this.mesh.castShadow = false; this.mesh.receiveShadow = true; this.mesh.visible = false;
    this.mesh.rotation.order = "YXZ"; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  bind() { const t = this.r?.tex; if (t) { this.mat.map = t; this.dmat.map = t; } }
}
export class Fx {
  mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; soft: THREE.MeshBasicMaterial; blob: THREE.MeshBasicMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.soft = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.blob = blobMaterial(blank);
    this.mesh = new THREE.Mesh(CARD, this.mat);
    this.mesh.visible = false; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  use(soft: boolean) { this.mesh.material = soft ? this.soft : this.mat; }
  bind() {
    const t = this.r?.tex;
    if (!t) return;
    if (this.r!.key.includes("|blob|")) {
      if (t.generateMipmaps) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; }
      this.blob.map = t; this.mesh.material = this.blob; this.mesh.renderOrder = 0.5;
    } else { this.mat.map = t; this.soft.map = t; this.mesh.renderOrder = 0; }
  }
}

const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const q = (v: number, n = 120) => Math.round(v * n) / n;
const tier = (d: number): [number, number, number] =>
  d < 3.2 ? [1800, 3000, 3.0] : d < 6.5 ? [1080, 1800, 1.8] : d < 16 ? [480, 800, 0.8] : [240, 400, 0.4];
let SUN = new THREE.Vector3(0.5, 0.75, -0.4).normalize();
const tmp = new THREE.Vector3();
const light2D = (cam: CamInfo, mirror: boolean) => {
  const sx = SUN.dot(cam.right) * (mirror ? -1 : 1), sy = -SUN.y;
  return Math.round(Math.atan2(sy, sx) / (Math.PI / 4)) * (Math.PI / 4);
};

// ---------------- blinks, faces ----------------
const LID = [0.5, 1, 1, 0.5];
const lidAt = (t: number, i: number) => {
  const f = Math.round(t * FPS);
  let s = Math.round(-60 * hh(i, 9));
  for (let n = 0; s <= f && n < 400; n++) {
    const k = f - s;
    if (k >= 0 && k < 4) return LID[k];
    s += Math.round(15 + 54 * hh(i * 31 + n, 13));
  }
  return 0;
};
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));
const OUTKEY = new WeakMap<Outfit, string>(); let OK = 0;
const okeyOf = (o: Outfit) => { let k = OUTKEY.get(o); if (!k) { k = "o" + OK++; OUTKEY.set(o, k); } return k; };
const person = (cam: CamInfo, i: number, o: Outfit, x: number, y: number, z: number, fo: FrontOpts, scale = 1): Place => {
  const d = cam.pos.distanceTo(tmp.set(x, y + 1.2 * scale, z)) / scale;
  const [w, h, k] = tier(d);
  const f2: FrontOpts = { ...fo, light: light2D(cam, false), seed: ((i * 5 + 3) % 7) + 1 };
  return { key: `F|${okeyOf(o)}|${fkey(f2)}`, x, y, z, scale, draw: (p) => bodyFront(p, o, f2), size: [w, h, k], rig: { o, front: f2 } };
};
const mood = (t: number, i: number, set: Expr[]): Expr => set[Math.floor((t + hh(i, 7) * 3) / (1.5 + hh(i, 8) * 1.5)) % set.length];
const glance = (t: number, i: number) => { const k = Math.floor((t + hh(i, 9) * 4) / (1.2 + hh(i, 10) * 1.8)); return [0, 0, -1, 0, 1, 0.5, -0.5][(k + i) % 7]; };
type Mood = Expr[] | Expr;

// ---------------- placements ----------------
export type Place = {
  nosep?: boolean; key: string; draw: (p: Pen) => void; x: number; y: number; z: number;
  scale?: number; mirror?: boolean; yaw?: number; roll?: number; size?: [number, number, number]; rig?: RigOpts;
};
export type FxPlace = { key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number; flat?: boolean; face?: boolean; yaw?: number; rot?: number; soft?: boolean };
export type CamInfo = { pos: THREE.Vector3; right: THREE.Vector3; sun: THREE.Vector3 };
export type Stage = { places: Place[]; fx: FxPlace[]; ropes: [V3, V3][]; drone?: { p: V3; yaw: number; pitch?: number; roll?: number } };

// ---------------- helpers ----------------
let TNOW = 0;
let CAM: CamInfo;
let OUT: Stage;
type Extra = Partial<FrontOpts> & { yaw?: number; y?: number; roll?: number };
const put = (i: number, o: Outfit, p: V3, sc: number, ex: Mood, fo: Extra = {}) => {
  const { yaw, y, roll, ...rest } = fo;
  const expr = typeof ex === "string" ? ex : mood(TNOW, i, ex);
  const pl = person(CAM, i, o, p[0], (y ?? p[1]), p[2], { mode: "stand", blink: lidAt(TNOW, i), look: glance(TNOW, i), expr, ...rest }, sc);
  if (yaw !== undefined) pl.yaw = yaw;
  if (roll !== undefined) pl.roll = roll;
  OUT.places.push(pl);
  return pl;
};
const yawTo = (a: V3, b: V3) => Math.atan2(b[0] - a[0], b[2] - a[2]);

// ---------------- outfits ----------------
const SK = ["#f6c99f", "#efb98c", "#d9a074", "#a8704a", "#e8bf9a"]; void SKINS;
const ROT = "#93a58c"; // infected skin: grey-green
/** Ryan, 16: dark swept hair, red hoodie, black jeans, white sneakers with red soles, black backpack, a watch */
const RYAN: Outfit = { jacket: "#c8262a", stripes: "plain", pants: "#23262e", boots: "#f4f4f2", sole: "#e8e8e4", hat: "hair", hairStyle: "swept", hair: "#1e1a18",
  skin: SK[4], handsome: true, teen: true, hood: "#a81e22", backpack: "#24262c", watch: "#101214" };
const RYAN_BIT: Outfit = { ...RYAN, bite: true, backpack: undefined };
const RYAN_HOME: Outfit = { ...RYAN_BIT, blood: 0.25 };
const MOM: Outfit = { jacket: "#3a8a8a", stripes: "plain", pants: "#3b3f52", boots: "#2a2420", hat: "hair", hairStyle: "bun", hair: "#2a201a", skin: SK[4], lashes: true, raincoat: "#f6f8f8", glasses: "#2a2a30" };
const KANE: Outfit = { jacket: "#8ab0d8", stripes: "plain", pants: "#3b3f52", boots: "#2a2420", tie: "#2f5f84", hat: "hair", hairStyle: "bald", hair: "#9a9a9a", skin: SK[0], raincoat: "#f6f8f8", glasses: "#241726", build: "stout" };
const GUARD: Outfit = { jacket: "#2a3a5a", stripes: "plain", pants: "#1e2636", boots: "#141414", hat: "cap", cap: "#1e2636", skin: SK[2], buttons: "#e9c24a", pocket: true, waist: "#141414", build: "stout" };
const TEACH: Outfit = { jacket: "#b8742a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hairStyle: "long", hair: "#6a3a1e", dress: "#b8742a", skin: SK[1], lashes: true, glasses: "#5a3a1e" };
const KIDS: Outfit[] = [
  { jacket: "#3f6fb5", stripes: "plain", pants: "#3d5a8a", boots: "#f4f1ea", hat: "capback", cap: "#f2c94c", skin: SK[2], teen: true, backpack: "#2f8a4f" },
  { jacket: "#e07a9a", pants: "#3b3f52", boots: "#f4f1ea", hat: "hair", hairStyle: "pigtails", hair: "#3a2a1e", dress: "#7a4ab0", skin: SK[0], lashes: true, teen: true },
  { jacket: "#2f8a4f", stripes: "stripe", pants: "#4a4038", boots: "#4a3426", hat: "hair", hairStyle: "curly", hair: "#1a1410", skin: SK[3], teen: true, backpack: "#c8302c" },
  { jacket: "#f2c94c", stripes: "plain", pants: "#3b3f52", boots: "#f4f1ea", hat: "hair", hairStyle: "long", hair: "#c98b3a", dress: "#2f6f8a", skin: SK[1], lashes: true, teen: true },
  { jacket: "#5a6a7a", stripes: "plaid", pants: "#2e3a52", boots: "#2a2420", hat: "hair", hairStyle: "spiky", hair: "#4a2a1a", skin: SK[0], teen: true, glasses: "#241726" },
  { jacket: "#8a4ab0", stripes: "plain", pants: "#23262e", boots: "#f4f1ea", hat: "hair", hairStyle: "side", hair: "#2a201a", skin: SK[2], teen: true, backpack: "#f2c94c" },
];
const rot = (o: Outfit, blood = 0.8): Outfit => ({ ...o, zombie: true, blood, skin: ROT, glasses: undefined, backpack: undefined, lashes: undefined });
const Z_KANE = rot(KANE, 1), Z_GUARD = rot(GUARD, 0.8), Z_KIDS = KIDS.map((k, i) => rot(k, 0.5 + (i % 3) * 0.2));
const DEAD_GUARD: Outfit = { ...GUARD, blood: 1, skin: "#d8b8a0" };

// ---------------- staging ----------------
const ryan = (ex: Mood, fo: Extra, p: V3, o: Outfit = RYAN) => put(1, o, p, SC.hero, ex, fo);
const zomb = (i: number, o: Outfit, p: V3, fo: Extra = {}) => put(200 + i, o, p, 1, "neutral", { blink: 0, look: 0, mode: "lurch", phase: TNOW * 0.9 + i * 0.37, headRoll: 18 * Math.sin(TNOW * 1.3 + i), headTilt: 8, ...fo });

/** keep standing figures from walking through each other */
const separate = (ps: Place[]) => {
  const st = ps.filter((q) => q.rig && !q.nosep && !["lie", "crawl", "sit"].includes(q.rig.front?.mode ?? "stand"));
  for (let it = 0; it < 12; it++) for (let i = 0; i < st.length; i++) for (let j = i + 1; j < st.length; j++) {
    const a = st[i], b2 = st[j], need = 0.64 * ((a.scale ?? 1) + (b2.scale ?? 1)), dx = b2.x - a.x, dz = b2.z - a.z, d = Math.hypot(dx, dz);
    if (d >= need || Math.abs(a.y - b2.y) > 1.2) continue;
    const k = (need - d) / 2 / (d || 1), ux = d ? dx : 1, uz = d ? dz : 0;
    a.x -= ux * k; a.z -= uz * k; b2.x += ux * k; b2.z += uz * k;
  }
  for (const q of st) for (const [ox, oz, r] of OBST) {
    const dx = q.x - ox, dz = q.z - oz, d = Math.hypot(dx, dz), need = r + 0.55 * (q.scale ?? 1);
    if (d < need) { q.x = ox + (dx / (d || 1)) * need; q.z = oz + (dz / (d || 1)) * need; }
  }
};

type TC = (p: V3) => number;
const seated = (ex: Mood, fo: Extra, o: Outfit) => ryan(ex, { mode: "sit", yaw: Math.PI, y: -0.25, blink: lidAt(TNOW, 1), breathe: 2, ...fo }, [HOME[0] - 0.6, -0.25, HOME[2] + 1.15], o).nosep = true;
/** a body on its back, rising stiffly from the floor (pivoting on its heels) once k > 0 */
const riser = (i: number, o: Outfit, p: V3, k: number, yaw: number) => {
  const pl = put(200 + i, o, [p[0], 0.18 * (1 - k), p[2]], 1, "neutral", { mode: k < 1 ? "stand" : "lurch", lean: -88 * (1 - k), yaw, blink: 0, look: 0, headRoll: 25 * Math.sin(TNOW * 2 + i) * k, phase: TNOW * 0.9, prop: k > 0.6 ? "reach" : null, y: 0.18 * (1 - k) });
  pl.nosep = true;
};
const shots = (id: number, t: number, toCam: TC) => {
  switch (id) {
    case 1: { // the class walks from the bus to the Helix doors; Ryan flies his drone over them
      const door: V3 = [HELIX[0], 0, HELIX[2] + 11.5];
      KIDS.forEach((o, i) => { const x0 = BUS[0] - 3 + (i % 3) * 1.4 - Math.floor(i / 3) * 0.6, z = -0.6 - 1.4 * Math.floor(i / 3) - t * 1.1 - (i % 2) * 0.5, x = x0 + (door[0] - x0) * 0.25 * smooth((-z - 1) / 6);
        put(10 + i, o, [x, 0, z], SC.hero, ["smile", "neutral", "grin"], { mode: "walk", phase: t * 1.5 + i * 0.3, yaw: yawTo([x, 0, z], door) }); });
      put(20, TEACH, [BUS[0] - 4.5, 0, -2.4 - t * 1.1], 1, "smile", { mode: "walk", phase: t * 1.5, yaw: yawTo([BUS[0] - 4.5, 0, -2.4], door) });
      const rp: V3 = [BUS[0] - 1.2, 0, -1.4 - t * 0.9];
      ryan("smile", { mode: "walk", phase: t * 1.4, yaw: yawTo(rp, door) + 0.5, prop: "remote", headTilt: -15 }, rp);
      OUT.drone = { p: [rp[0] - 0.6 + 0.5 * Math.sin(t), 3.0 + 0.2 * Math.sin(t * 2), rp[2] - 1.6], yaw: 0.6, pitch: 0.1 };
      put(21, GUARD, [-15, 0, -2.6], 1, "stern", { yaw: toCam([-15, 0, -2.6]) });
      put(22, KANE, [door[0] + 1.6, 0, door[2] - 0.4], 1, "smile", { yaw: toCam(door), wave: 0.5 + 0.5 * Math.sin(t * 6) });
      break;
    }
    case 2: { // Ryan: the drone, the grin
      ryan(t < 0.8 ? "neutral" : "smile", { yaw: toCam(RYAN_EXT) + 0.35, prop: "remote", look: lin([[0, 0.8], [1.0, 0.8], [1.4, 0]], t), headTilt: lin([[0, -12], [1.0, -12], [1.4, 0]], t), breathe: 1 }, RYAN_EXT);
      OUT.drone = { p: [RYAN_EXT[0] + 0.85, 2.1 + 0.06 * Math.sin(t * 3), RYAN_EXT[2] + 0.5], yaw: 0.8 + 0.2 * Math.sin(t), pitch: 0.05 };
      put(12, KIDS[2], [RYAN_EXT[0] - 2.2, 0, RYAN_EXT[2] - 2.6], SC.hero, "grin", { yaw: yawTo([RYAN_EXT[0] - 2.2, 0, RYAN_EXT[2] - 2.6], RYAN_EXT) });
      break;
    }
    case 3: { // the corridor: Mom waves to her son, Dr. Kane with his notes, the guard, the teacher
      const z = LINEUP_Z, cx = COR[0];
      const row = (i: number, o: Outfit, x: number, dz: number, ex: Mood, fo: Extra = {}, sc = 1) => { const p: V3 = [cx + x, 0, z + dz]; put(i, o, p, sc, ex, { yaw: toCam(p), breathe: 1, ...fo }).nosep = true; };
      row(30, TEACH, -0.55, -1.9, "smile"); row(31, GUARD, 0.55, -2.0, "stern");
      row(33, MOM, -1.0, -1.3, "smile", { wave: 0.5 + 0.5 * Math.sin(t * 5) }); row(34, KANE, 1.0, -1.35, "neutral", { prop: "notebook" });
      row(1, RYAN, 0, 0, t < 1.2 ? "nervous" : "smile", { prop: "remote" }, SC.hero);
      break;
    }
    case 4: { // LAB 3: Dr. Kane at the cabinet; the class (backs to us) listens
      put(34, KANE, [CAB[0] - 0.45, 0, CAB[2] + 1.5], 1, t < 3 ? "neutral" : "stern", { yaw: 0.25, prop: t < 2.6 ? "notebook" : "point", look: -0.3 }).nosep = true;
      ([[-1.7, 3.3, 0], [1.9, 3.6, 1], [-0.7, 4.1, 4]] as const).forEach(([dx, dz, k]) => { const p: V3 = [CAB[0] + dx, 0, CAB[2] + dz]; put(12 + k, KIDS[k], p, SC.hero, "neutral", { yaw: yawTo(p, [CAB[0] - 0.5, 0, CAB[2]]) }).nosep = true; });
      ryan("neutral", { yaw: yawTo([CAB[0] + 2.7, 0, CAB[2] + 2.4], [CAB[0], 0, CAB[2]]), prop: "remote" }, [CAB[0] + 2.7, 0, CAB[2] + 2.4]).nosep = true;
      break;
    }
    case 5: { // the drone rises off on its own, into the ceiling vent; Ryan stares up, thumbs on the dead sticks
      const p: V3 = [COR[0] + 0.3, 0, LINEUP_Z + 0.6], d = droneUp(t), d2 = droneUp(t + 0.1);
      ryan(t < 0.7 ? "neutral" : "shock", { yaw: 0.15, prop: "remote", headTilt: -12 - 28 * smooth((t - 0.6) / 2), blink: 0, breathe: 2 }, p);
      OUT.drone = { p: d, yaw: Math.atan2(d2[0] - d[0], d2[2] - d[2]) + t * 0.6, pitch: 0.1, roll: 0.1 * Math.sin(t * 5) };
      put(11, KIDS[1], [COR[0] - 1.0, 0, LINEUP_Z - 1.0], SC.hero, "shock", { yaw: Math.PI * 0.9, headTilt: -30 * smooth((t - 1.2) / 1.5) });
      break;
    }
    case 6: { // in the duct: Ryan crawls towards the light
      const z = DUCT[2] - 3.4 + t * 0.4;
      ryan("nervous", { mode: "crawl", phase: t * 0.9, yaw: 0, headTilt: -78, blink: lidAt(t, 1), y: 0.2 }, [DUCT[0], 0.2, z]).nosep = true;
      break;
    }
    case 7: { // LAB 3: out of the vent, a drift, then the dive into the cabinet; Dr. Kane at the bench, back turned
      const d = droneLab(t), nx = droneLab(t + 0.05);
      OUT.drone = { p: d, yaw: Math.atan2(nx[0] - d[0], nx[2] - d[2]), pitch: 0.18 + 0.5 * smooth((t - 2) / 1.2), roll: 0.15 * Math.sin(t * 3) };
      put(34, KANE, [LAB[0] + 0.5, 0, LAB[2] - 1.6], 1, "think", { yaw: 0.3 + 2.6 * smooth((t - 2.6) / 0.5), headTilt: 22 * (1 - smooth((t - 2.6) / 0.5)), prop: "notebook" });
      break;
    }
    case 8: { // glass, green mist; Dr. Kane soaked, screaming, clawing at his face
      put(34, { ...KANE, blood: 0 }, KANE_LAB, 1, "shout", { yaw: toCam(KANE_LAB), prop: t < 1.6 ? "holdup" : "cover", headTilt: -15 + 10 * Math.sin(t * 7), lean: 6 * Math.sin(t * 5) }).nosep = true;
      OUT.drone = { p: [SPILL[0] - 0.5, 0.06, SPILL[2] + 0.4], yaw: 1.2, pitch: 0.2, roll: 2.4 }; // the wreck on the floor
      break;
    }
    case 9: { // ...and then he stopped screaming: the head drops; it comes back up wrong
      const turned = t > 1.15, up = smooth((t - 1.25) / 0.25);
      if (!turned) put(34, KANE, KANE_LAB, 1, "shout", { yaw: toCam(KANE_LAB), headTilt: -12 + 62 * smooth((t - 0.75) / 0.35), prop: "cover" }).nosep = true;
      else zomb(0, Z_KANE, KANE_LAB, { mode: "stand", yaw: toCam(KANE_LAB), headTilt: 50 - 46 * up, headRoll: 22 * up * Math.sin(t * 9) * (1 - smooth((t - 1.6) / 0.4)) + 12, prop: up > 0.5 ? "reach" : null }).nosep = true;
      break;
    }
    case 10: { // he tears into the guard
      put(40, DEAD_GUARD, [GUARD_DOWN[0], 0.18, GUARD_DOWN[2]], 1, "shock", { mode: "lie", yaw: -1.3, blink: 0, y: 0.18, prop: t < 1.2 ? "holdup" : null }).nosep = true;
      zomb(0, Z_KANE, [GUARD_DOWN[0] + 0.1, 0, GUARD_DOWN[2] + 1.15], { mode: "stand", yaw: Math.PI + 0.15, headTilt: 50 + 10 * Math.sin(t * 11), prop: "reach", lean: 38 + 6 * Math.sin(t * 9) }).nosep = true;
      break;
    }
    case 11: { // the alarms, and everyone he bit gets back up
      riser(1, { ...Z_KIDS[4], blood: 1 }, [COR[0] - 0.6, 0, COR[2] - 11.6], smooth((t - 0.4) / 1.3), 0.2);
      riser(2, { ...Z_GUARD, blood: 1 }, [COR[0] + 0.7, 0, COR[2] - 13.6], smooth((t - 1.3) / 1.3), -0.3);
      zomb(3, Z_KIDS[3], [COR[0] - 0.1, 0, COR[2] - 17 + 0.6 * t], { yaw: 0, prop: "reach" });
      break;
    }
    case 12: { // I ran.
      const r = ryanRun(t);
      ryan("scared", { mode: "run", phase: t * 2.6, yaw: 0, blink: 0 }, r);
      [[-0.9, -2.2], [0.8, -2.8], [0.0, -3.6], [-0.6, -4.6], [1.0, -5.2]].forEach(([dx, dz], i) => { const p: V3 = [COR[0] + dx, 0, r[2] + dz]; zomb(i, i === 1 ? Z_GUARD : Z_KIDS[i % Z_KIDS.length], p, { yaw: 0, mode: "run", phase: t * 2.2 + i * 0.3, prop: "reach", headRoll: 14 * Math.sin(t * 3 + i) }); });
      break;
    }
    case 13: { // one of them got my hand: a face lunging at the lens
      const p: V3 = [COR[0] - 0.1, 0, COR[2] - 10.4 + 1.2 * smooth(t / 0.5)];
      zomb(0, { ...Z_KIDS[0], blood: 1 }, p, { mode: "stand", yaw: toCam(p), prop: "reach", headTilt: -10, headRoll: 20 * Math.sin(t * 8), lean: 18 * smooth(t / 0.4) });
      zomb(1, Z_KIDS[2], [COR[0] + 0.9, 0, COR[2] - 12.5], { yaw: toCam([COR[0] + 0.9, 0, COR[2] - 12.5]), prop: "reach" });
      break;
    }
    case 14: { // the security room: Ryan holds his bitten hand, stares at the monitor wall
      const p: V3 = [SEC[0] - 0.6, 0, SEC[2] - 0.3 + 0.4 * (1 - smooth(t / 1.5))];
      ryan("shock", { yaw: Math.PI + 0.1, prop: "cover", blink: 0, breathe: 3 }, p, RYAN_BIT);
      break;
    }
    case 15: break; // CAM 03, close
    case 16: seated("nervous", { prop: "cover" }, RYAN_HOME); break;
    case 17: seated("shock", { prop: "phone", headTilt: 30 }, RYAN_HOME); break;
    default: seated(t < 2.4 ? "nervous" : "shock", { prop: "phone", headTilt: 24, look: -0.4 }, RYAN_HOME); break;
  }
};

export const stage = (id: number, tg: number, cam: CamInfo): Stage => {
  const t = tg - SHOTS[id - 1].a / FPS; // shot-local time
  const out: Stage = { places: [], fx: [], ropes: [] };
  OUT = out; CAM = cam; TNOW = t;
  SUN = cam.sun.clone().normalize();
  const toCam = (p: V3) => Math.atan2(cam.pos.x - p[0], cam.pos.z - p[2]);
  shots(id, t, toCam);
  separate(out.places);
  void clamp01; void X; void DUCT; void blobMaterial;
  return out;
};
