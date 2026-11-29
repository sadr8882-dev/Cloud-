// "30 DAYS TO CURE" episode 2 cast: Ryan (16, red hoodie, the bitten hand), Mom (Helix lab coat, hurt, then bitten),
// Mr. Dale the neighbour (turned: bathrobe, slippers, blood) and the infected at the kitchen window.
import * as THREE from "three";
import { Pen, bodyFront, Outfit, Expr, FrontOpts, SKINS } from "./toon";
import { OBST, SHOTS, FPS, V3, SC, smooth, clamp01, lin, RYAN_STEP, momRun, daleOut, GRAB, RYAN8, DALE8, DALE_DOWN, MOM_FLOOR, RYAN_KIT, BASEMENT, RYAN_GAR, KITCHEN, GARAGE, PORCH, swingAt, HITS, CRASH_POS } from "./story";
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
const RYAN: Outfit = { jacket: "#c8262a", stripes: "plain", pants: "#23262e", boots: "#f4f4f2", sole: "#e8e8e4", hat: "hair", hairStyle: "swept", hair: "#1e1a18",
  skin: SK[4], handsome: true, teen: true, hood: "#a81e22", watch: "#101214", bite: true };
const RYAN_B: Outfit = { ...RYAN, blood: 0.35 };   // after the fight
const MOM: Outfit = { jacket: "#3a8a8a", stripes: "plain", pants: "#3b3f52", boots: "#2a2420", hat: "hair", hairStyle: "bun", hair: "#2a201a", skin: SK[4], lashes: true, raincoat: "#f6f8f8", glasses: "#2a2a30", blood: 0.35 };
const MOM_BIT: Outfit = { ...MOM, blood: 1 };
const rot = (o: Outfit, blood = 0.8): Outfit => ({ ...o, zombie: true, blood, skin: ROT, glasses: undefined, backpack: undefined, lashes: undefined });
/** Mr. Dale, the neighbour: grey hair, glasses gone, a brown plaid bathrobe over a vest, slippers */
const DALE = rot({ jacket: "#7a5a3a", stripes: "plaid", pants: "#5a5e66", boots: "#6a4a3a", hat: "hair", hairStyle: "bald", hair: "#b8b8b0", skin: SK[0], raincoat: "#6a4a32", build: "stout" }, 1);
const DALE_DEAD: Outfit = { ...DALE, blood: 1 };
const WIN_Z: Outfit[] = [
  rot({ jacket: "#3f6fb5", stripes: "plain", pants: "#3d5a8a", boots: "#2a2420", hat: "hair", hairStyle: "spiky", hair: "#3a2a1e", skin: SK[2] }, 0.9),
  rot({ jacket: "#e07a9a", pants: "#3b3f52", boots: "#2a2420", hat: "hair", hairStyle: "long", hair: "#c98b3a", dress: "#7a4ab0", skin: SK[1] }, 0.7),
  rot({ jacket: "#2a3a5a", stripes: "plain", pants: "#1e2636", boots: "#141414", hat: "cap", cap: "#1e2636", skin: SK[3], build: "stout" }, 1),
  rot({ jacket: "#f2c94c", stripes: "stripe", pants: "#4a4038", boots: "#4a3426", hat: "hair", hairStyle: "curly", hair: "#1a1410", skin: SK[0] }, 0.8),
];

// ---------------- staging ----------------
const ryan = (ex: Mood, fo: Extra, p: V3, o: Outfit = RYAN) => put(1, o, p, SC.hero, ex, fo);
const mom = (ex: Mood, fo: Extra, p: V3, o: Outfit = MOM) => put(2, o, p, 1, ex, fo);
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
const [KX, , KZ] = KITCHEN, [GX, , GZ] = GARAGE;
const shots = (id: number, t: number, toCam: TC) => {
  switch (id) {
    case 1: break; // the street, empty
    case 2: { // Ryan on the porch edge, the skateboard beside him, staring down the street
      ryan("nervous", { mode: "sit", yaw: 0.35, y: RYAN_STEP[1], blink: lidAt(TNOW, 1), breathe: 2, look: lin([[0, 0.8], [1.6, 0.8], [2.2, 0]], t), headTilt: 4 }, RYAN_STEP).nosep = true;
      break;
    }
    case 3: case 4: break; // the car
    case 5: { // Mom out of the car, bleeding, running for the door
      const p = momRun(t), q = momRun(t + 0.05);
      mom("shock", { mode: "run", phase: t * 2.4, yaw: yawTo(p, q), blink: 0, lean: 6 }, p).nosep = true;
      break;
    }
    case 6: { // Mr. Dale through the hedge
      const p = daleOut(t);
      zomb(0, DALE, p, { yaw: yawTo(p, [GRAB[0], 0, GRAB[2]]), prop: "reach", phase: t * 1.2, headRoll: 16 * Math.sin(t * 1.7) + 8 });
      break;
    }
    case 7: { // he has her by the hair on the path
      const pull = 0.5 + 0.5 * Math.sin(t * 5);
      mom("shout", { yaw: 2.95, prop: "holdup", lean: -5 - 3 * pull, headTilt: -16 - 5 * pull, blink: 0 }, GRAB).nosep = true;
      zomb(0, DALE, [GRAB[0] + 0.3, 0, GRAB[2] + 0.8], { mode: "stand", yaw: Math.PI - 0.25, prop: "reach", lean: 4 + 2 * pull, headTilt: 18, headRoll: 10 * Math.sin(t * 7) }).nosep = true;
      break;
    }
    case 8: { // the skateboard: three blows; he drops; Mom stumbles to the steps
      const sw = swingAt(t), down = smooth((t - HITS[1] - 0.05) / 0.35);
      const rp: V3 = RYAN8;
      const dp: V3 = [DALE8[0] + (DALE_DOWN[0] - DALE8[0]) * down, 0, DALE8[2] + (DALE_DOWN[2] - DALE8[2]) * down];
      ryan("shout", { yaw: yawTo(rp, dp) + 0.2, prop: ["board", sw], blink: 0, lean: 6 + 10 * down * sw, breathe: 3 }, rp, t > HITS[0] ? RYAN_B : RYAN).nosep = true;
      if (down < 1) zomb(0, DALE, [dp[0], 0.1 * down, dp[2]], { mode: "stand", yaw: yawTo(dp, rp), prop: down > 0 ? null : "reach", lean: -20 * smooth((t - HITS[0]) / 0.2) - 66 * down, headTilt: -30 * smooth((t - HITS[0]) / 0.15), headRoll: 30 * smooth((t - HITS[0]) / 0.2), y: 0.1 * down }).nosep = true;
      else zomb(0, DALE_DEAD, DALE_DOWN, { mode: "lie", yaw: -1.9, prop: null, headRoll: 40, y: 0.18 }).nosep = true;
      const mk = smooth(t / 1.2), mp: V3 = [GRAB[0] + 0.5 * mk, PORCH.y * smooth((t - 0.8) / 0.5) - 0.8 * smooth((t - 1.1) / 0.4), GRAB[2] - 1.15 * mk];
      mom(t < 1.1 ? "shout" : "shock", { mode: t < 1.1 ? "walk" : "sit", phase: t * 2, yaw: t < 1.1 ? 2.6 : 0.1, prop: "clutch", blink: 0, y: mp[1] }, mp, MOM_BIT).nosep = true;
      break;
    }
    case 9: { // too late: Mom on the steps, holding her shoulder; Ryan with the bloody board; Dale on the grass
      mom("shock", { mode: "sit", yaw: 0.25, prop: "clutch", blink: lidAt(TNOW, 2), breathe: 3, y: PORCH.y - 0.82, headTilt: 12, look: 0.6 }, [GRAB[0] + 0.45, PORCH.y - 0.82, PORCH.z1 + 0.15], MOM_BIT).nosep = true;
      ryan("shock", { yaw: 2.6, prop: "boardside", blink: 0, breathe: 3, look: -0.5 }, [-0.6, 0, -7.6], RYAN_B).nosep = true;
      zomb(0, DALE_DEAD, DALE_DOWN, { mode: "lie", yaw: -1.9, prop: null, headRoll: 40, y: 0.18 }).nosep = true;
      break;
    }
    case 10: { // the kitchen floor: the syringe into her own arm
      mom(t < 3.4 ? "pained" : "sad", { mode: "sit", yaw: 0.35, prop: t > 0.6 ? "syringe" : null, blink: lidAt(TNOW, 2), breathe: 3, y: MOM_FLOOR[1], headTilt: 18, look: 0.4 }, MOM_FLOOR, MOM_BIT).nosep = true;
      ryan("nervous", { yaw: yawTo(RYAN_KIT, MOM_FLOOR), blink: lidAt(TNOW, 1), breathe: 2, headTilt: 22 }, RYAN_KIT, RYAN_B).nosep = true;
      break;
    }
    case 11: { // she sees his hand
      mom(t < 1.0 ? "sad" : "shock", { mode: "sit", yaw: 0.45, blink: t < 1 ? lidAt(TNOW, 2) : 0, y: MOM_FLOOR[1], headTilt: -8, look: 0.5 }, MOM_FLOOR, MOM_BIT).nosep = true;
      ryan("sad", { yaw: yawTo(RYAN_KIT, MOM_FLOOR) - 0.3, prop: "show", blink: lidAt(TNOW, 1), headTilt: 20 }, RYAN_KIT, RYAN_B).nosep = true;
      break;
    }
    case 12: break; // the radio, close
    case 13: { // Ryan holds the radio to his ear; Mom on the floor behind
      ryan("nervous", { yaw: toCam(RYAN_KIT) - 0.25, prop: "radio", blink: lidAt(TNOW, 1), breathe: 2, look: -0.6, headTilt: 6 }, RYAN_KIT, RYAN_B).nosep = true;
      mom("sad", { mode: "sit", yaw: 0.45, blink: lidAt(TNOW, 2), y: MOM_FLOOR[1], headTilt: 10, look: 0.6, breathe: 3 }, MOM_FLOOR, MOM_BIT).nosep = true;
      break;
    }
    case 14: ryan("shock", { yaw: toCam(RYAN_KIT) - 0.1, prop: null, blink: lidAt(TNOW, 1), breathe: 3, look: -0.3 }, RYAN_KIT, RYAN_B).nosep = true; break;
    case 15: { // they hit the window over the sink, one after another
      const w: [number, number, number][] = [[-0.25, 0.0, 0], [0.55, 0.5, 1], [-0.95, 0.9, 2], [0.15, 1.5, 3]];
      w.forEach(([dx, t0, i]) => { const k = smooth((t - t0) / 0.3), p: V3 = [KX + dx, 0, KZ - 3.75 - 0.9 * (1 - k)]; if (t < t0 - 0.4) return;
        zomb(10 + i, WIN_Z[i], p, { mode: "stand", yaw: 0, prop: "reach", lean: 14 + 4 * Math.sin(t * 9 + i), headTilt: -6, headRoll: 18 * Math.sin(t * 2 + i) }).nosep = true; });
      break;
    }
    case 16: { // Mom in the basement doorway: go
      mom(t < 2.2 ? "stern" : "sad", { yaw: Math.PI / 2 - 0.35, blink: lidAt(TNOW, 2), prop: t > 2.6 ? "pull" : "clutch", breathe: 2 }, [BASEMENT[0] + 0.2, 0, BASEMENT[2]], MOM_BIT).nosep = true;
      ryan("sad", { yaw: -Math.PI / 2 - 0.9, blink: lidAt(TNOW, 1) }, [KX - 1.6, 0, KZ - 0.4], RYAN_B).nosep = true;
      break;
    }
    case 17: { // the garage: skateboard or bike
      ryan("nervous", { yaw: Math.PI, blink: lidAt(TNOW, 1), breathe: 2, look: lin([[0, -1], [1.4, -1], [2.0, 1], [3.4, 1], [4.0, 0]], t), headYaw: lin([[0, -35], [1.4, -35], [2.0, 35], [3.4, 35], [4.0, 0]], t) }, RYAN_GAR, RYAN_B).nosep = true;
      break;
    }
    default: ryan(t < 1.4 ? "nervous" : "shock", { yaw: Math.PI, blink: lidAt(TNOW, 1), breathe: 3, look: 0, headTilt: -6 * smooth((t - 1.2) / 0.4) }, RYAN_GAR, RYAN_B).nosep = true; break;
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
  void clamp01; void X; void blobMaterial; void GX; void GZ; void CRASH_POS;
  return out;
};
