// "Leo Alone" cast: Leo (10, orange hoodie), the burglars Tall and Shorty, Mom, Dad, his sister, a police officer.
import * as THREE from "three";
import { Pen, bodyFront, Outfit, Expr, FrontOpts, SKINS } from "./toon";
import { OBST, SHOTS, FPS, V3, smooth, clamp01, lin, ROOM, DOOR, PORCH, LEO_WIN, STAIR_TOP } from "./story";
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
const LEO: Outfit = { jacket: "#b8202a", stripes: "plain", pants: "#3d5a8a", boots: "#f4f4f2", sole: "#e8e8e4", hat: "hair", hairStyle: "side", hair: "#e8c070", skin: SK[0], handsome: true, collar: "#f4f1ea" };
const LEO_PJ: Outfit = { ...LEO, jacket: "#3a7a4a", stripes: "plaid", pants: "#3a7a4a", collar: undefined, boots: "#e8e0d0", sole: "#e8e0d0" };
const TALL: Outfit = { jacket: "#8a6a4a", stripes: "plain", pants: "#4a4038", boots: "#3a2a1e", hat: "hair", hairStyle: "mop", hair: "#5a3a22", skin: SK[0], raincoat: "#b8925a", collar: "#e8dcc0" };
const TALL_P: Outfit = { ...TALL, jacket: "#3a7ad8", raincoat: "#3a7ad8", hair: "#2a5aaa", skin: "#86b4f2", pants: "#3a7ad8", collar: "#3a7ad8" };
const SHORTY: Outfit = { jacket: "#2a3040", stripes: "plain", pants: "#3a3a44", boots: "#1e1a18", hat: "cap", cap: "#1e1e24", skin: SK[1], build: "stout", moustache: "#2a1e18", raincoat: "#3a3e4a" };
const SHORTY_P: Outfit = { ...SHORTY, jacket: "#f2c230", raincoat: "#f2c230", pants: "#f2c230", cap: "#f2c230", skin: "#f6dc7a" };
const THIRD: Outfit = { jacket: "#1a1a1e", stripes: "plain", pants: "#1a1a1e", boots: "#16181c", hat: "cap", cap: "#c8302c", skin: SK[3], moustache: "#1a1410" };
const MOM: Outfit = { jacket: "#7a3a8a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hairStyle: "long", hair: "#6a3a1e", dress: "#7a3a8a", skin: SK[0], lashes: true, raincoat: "#c8a070" };
const DAD: Outfit = { jacket: "#2a6a4a", stripes: "plaid", pants: "#2e3a52", boots: "#2a2420", hat: "hair", hairStyle: "side", hair: "#4a2a1a", skin: SK[0], glasses: "#241726", raincoat: "#3a3a44" };
const SIS: Outfit = { jacket: "#e07a9a", pants: "#3b3f52", boots: "#f4f1ea", hat: "hair", hairStyle: "pigtails", hair: "#6a3a1e", dress: "#c8302c", skin: SK[0], lashes: true };
const COP: Outfit = { jacket: "#1e2a4a", stripes: "plain", pants: "#1e2636", boots: "#141414", hat: "cap", cap: "#1e2a4a", skin: SK[3], buttons: "#e9c24a", pocket: true, waist: "#141414" };
const KS = 0.74, TS = 1.16, SS = 0.84;

// ---------------- staging ----------------
const leo = (ex: Mood, fo: Extra, p: V3, o: Outfit = LEO) => put(1, o, p, KS, ex, fo);
const tall = (ex: Mood, fo: Extra, p: V3, o: Outfit = TALL) => put(2, o, p, TS, ex, fo);
const shorty = (ex: Mood, fo: Extra, p: V3, o: Outfit = SHORTY) => put(3, o, p, SS, ex, fo);

const separate = (ps: Place[]) => {
  const st = ps.filter((q) => q.rig && !q.nosep && !["lie", "crawl", "sit"].includes(q.rig.front?.mode ?? "stand"));
  for (let it = 0; it < 12; it++) for (let i = 0; i < st.length; i++) for (let j = i + 1; j < st.length; j++) {
    const a = st[i], b2 = st[j], need = 0.64 * ((a.scale ?? 1) + (b2.scale ?? 1)), dx = b2.x - a.x, dz = b2.z - a.z, d = Math.hypot(dx, dz);
    if (d >= need || Math.abs(a.y - b2.y) > 1.2) continue;
    const k = (need - d) / 2 / (d || 1), ux = d ? dx : 1, uz = d ? dz : 0;
    a.x -= ux * k; a.z -= uz * k; b2.x += ux * k; b2.z += uz * k;
  }
  void OBST;
};

type TC = (p: V3) => number;
const [RX, , RZ] = ROOM;
const shots = (id: number, t: number, toCam: TC) => {
  switch (id) {
    case 1: break; // the SUV drives off
    case 2: leo(t < 1.2 ? "dazed" : "shock", { yaw: toCam(STAIR_TOP), prop: t < 1.2 ? "up" : null, blink: t < 1.2 ? 1 : 0, y: STAIR_TOP[1], look: lin([[1.4, -1], [2.4, 1], [3.4, 0]], t) }, STAIR_TOP, LEO_PJ).nosep = true; break;
    case 3: { const p: V3 = [RX + 0.4, 0, RZ - 2.15]; leo("grin", { yaw: toCam(p), prop: "carry", blink: 0 }, p, LEO_PJ).nosep = true; break; }
    case 4: { const b = Math.abs(Math.sin(t * 4.2)), p: V3 = [RX - 0.6, 0.45 + 0.6 * b, RZ + 0.35]; leo("laugh", { yaw: toCam(p), prop: "up", y: p[1], mode: b > 0.3 ? "fall" : "stand", tilt: 6 * Math.sin(t * 4.2) }, p, LEO_PJ).nosep = true; break; }
    case 5: { if (t > 2.4) { const k = smooth((t - 2.4) / 1.4); tall("grin", { mode: "walk", phase: t * 1.4, yaw: Math.PI }, [-4.6, 0, -3.6 - 1.4 * k]); shorty("smile", { mode: "walk", phase: t * 1.6, yaw: Math.PI }, [-3.4, 0, -3.6 - 1.2 * k]); } break; }
    case 6: leo(t < 1.6 ? "neutral" : "shock", { yaw: t < 1.6 ? 0 : toCam(LEO_WIN), blink: 0, headTilt: 4 }, LEO_WIN).nosep = true; break;
    case 7: { const p: V3 = [DOOR[0] - 0.9, 0, DOOR[2] - 1.4]; leo("grin", { yaw: toCam(p) - 0.6, prop: "carry", blink: 0 }, p).nosep = true; break; }
    case 8: { const p: V3 = [0.3, PORCH.y, PORCH.z1 - 0.35]; leo("grin", { yaw: 0.2, prop: "carry", y: PORCH.y }, p).nosep = true; break; }
    case 9: { // Shorty up the path, onto the ice: feet out, flat on his back; Tall behind, wincing
      const k = clamp01(t / 1.0), p: V3 = [0.1, 0, -6.6 - 2.2 * k];
      if (t < 1.0) shorty("smile", { mode: "walk", phase: t * 1.8, yaw: Math.PI }, p).nosep = true;
      else shorty("shock", { yaw: Math.PI, y: 0.3, blink: 0, roll: -1.45 * smooth((t - 1.0) / 0.25), prop: "holdup" }, [0.7, 0.3, -8.4]).nosep = true;
      tall(t < 1.1 ? "grin" : "shock", { yaw: Math.PI + 0.3, mode: t < 1 ? "walk" : "stand", phase: t * 1.4 }, [-1.4, 0, -6.6 - 0.6 * k]).nosep = true;
      break;
    }
    case 10: { const p: V3 = [DOOR[0], 0, DOOR[2] - 0.5 - 0.3 * smooth(t / 1.0)]; tall(t < 1.25 ? "grin" : "shock", { yaw: toCam(p), blink: t > 1.25 ? 0 : undefined, prop: t > 1.4 ? "holdup" : null }, p, t < 1.25 ? TALL : TALL_P).nosep = true; break; }
    case 11: { const p: V3 = [DOOR[0] - 0.3, 0, DOOR[2] - 1.0], hop = t > 0.6 ? Math.abs(Math.sin(t * 6)) * 0.35 : 0; shorty(t < 0.6 ? "smile" : "shout", { yaw: toCam(p), prop: t > 0.6 ? "holdup" : null, y: hop, mode: hop > 0.15 ? "fall" : "stand", tilt: 15 * Math.sin(t * 6) }, [p[0], hop, p[2]]).nosep = true; break; }
    case 12: { leo("grin", { yaw: Math.PI * 0.9, prop: "pull", y: STAIR_TOP[1] }, STAIR_TOP).nosep = true;
      const hit = t > 1.9, p: V3 = [RX - 2.3, 0, RZ + 0.9]; tall(hit ? "shock" : "stern", { yaw: Math.PI + 0.5, mode: hit ? "fall" : "walk", phase: t, y: 0, tilt: hit ? -25 : 0 }, p, TALL_P).nosep = true; break; }
    case 17: { // the hook: the paint can swings down the stairs into Tall
      const tt = t + 1.6, hit = tt > 1.9, p: V3 = [RX - 2.3, 0, RZ + 0.9];
      tall(hit ? "shock" : "stern", { yaw: toCam(p) - 0.5, mode: hit ? "fall" : "walk", phase: tt, tilt: hit ? -25 : 0 }, p, TALL_P).nosep = true; break;
    }
    case 13: { // the heap on the floor
      tall("dazed", { mode: "sit", y: -0.9, blink: 0.5, tilt: 12, yaw: toCam([RX + 1.0, 0, RZ + 1.4]) }, [RX + 1.0, -0.9, RZ + 1.4], TALL_P).nosep = true;
      shorty("dazed", { mode: "sit", y: -0.62, blink: 0.5, tilt: -10, yaw: toCam([RX + 1.8, 0, RZ + 1.7]) }, [RX + 1.8, -0.62, RZ + 1.7], SHORTY_P).nosep = true;
      leo("grin", { yaw: toCam([RX + 0.3, 0, RZ + 0.3]), prop: "clap" }, [RX + 0.3, 0, RZ + 0.3]).nosep = true; break;
    }
    case 14: { const k = smooth(t / 3.5);
      put(4, COP, [1.6, 0, -6.2 + 2.2 * k], 1, "stern", { mode: "walk", phase: t * 1.3, yaw: 0 }).nosep = true;
      tall("sad", { mode: "walk", phase: t * 1.3, yaw: 0, prop: "holdup" }, [0.6, 0, -6.6 + 2.2 * k], TALL_P).nosep = true;
      shorty("sad", { mode: "walk", phase: t * 1.5, yaw: 0, prop: "holdup" }, [-0.3, 0, -6.9 + 2.2 * k], SHORTY_P).nosep = true;
      leo("laugh", { yaw: toCam([0.4, PORCH.y, PORCH.z1 - 0.3]), wave: 0.5 + 0.5 * Math.sin(t * 7), y: PORCH.y }, [0.4, PORCH.y, PORCH.z1 - 0.3]).nosep = true; break;
    }
    case 15: { const p: V3 = [0.6, 0, -8.3];
      leo("relief", { yaw: 0.4, prop: "hug" }, p).nosep = true;
      put(5, MOM, [1.0, 0, -7.75], 1, "teary", { yaw: Math.PI + 0.6, prop: "hug" }).nosep = true;
      put(6, DAD, [2.3, 0, -7.2], 1, "nervous", { yaw: toCam([2.3, 0, -7.2]) - 0.6 }).nosep = true;
      put(7, SIS, [-0.6, 0, -7.6], KS, "smile", { yaw: toCam([-0.6, 0, -7.6]) + 0.4, wave: 0.5 + 0.5 * Math.sin(t * 6) }).nosep = true; break;
    }
    default: { // the note; a third burglar at the window behind him
      leo(t < 2 ? "smile" : "shock", { yaw: Math.PI - 0.2, prop: "notebook", blink: 0 }, [RX - 1.3, 0, RZ + 1.7]).nosep = true;
      put(8, THIRD, [RX - 0.8, 0, RZ + 4.1], 1, "grin", { yaw: Math.PI, blink: 0, look: -0.4, headTilt: 8 * smooth((t - 2) / 0.5) }).nosep = true; break;
    }
  }
};

export const stage = (id: number, tg: number, cam: CamInfo): Stage => {
  const t = tg - SHOTS[id - 1].a / FPS;
  const out: Stage = { places: [], fx: [], ropes: [] };
  OUT = out; CAM = cam; TNOW = t;
  SUN = cam.sun.clone().normalize();
  const toCam = (p: V3) => Math.atan2(cam.pos.x - p[0], cam.pos.z - p[2]);
  shots(id, t, toCam);
  separate(out.places);
  void clamp01; void X; void blobMaterial; void DOOR;
  return out;
};
