// "30 DAYS TO CURE", episode 2 ("Day 2: Home"; the vote chose A: wait for Mom at home). Ryan's street at midnight:
// a suburban road with sodium streetlights, his house (porch, lawn, mailbox, attached garage), Mr. Dale's house
// behind a hedge, more houses down both sides, a police car flashing far off. Interior sets off the map: the
// kitchen (counter and the window over the sink, the basement door) and the garage (the skateboard and the bike).
// Timeline: 18 shots cut on the narration lines (cure-series/ep2/voice/lines.json), then the vote card.
import { getInputProps } from "remotion";
export const FPS = 30;
export const PART: 1 | 2 = (getInputProps() as { part?: number }).part === 2 ? 2 : 1;
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const lin = (pts: [number, number][], x: number) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const [x0, y0] = pts[i - 1], [x1, y1] = pts[i]; return y0 + (y1 - y0) * smooth((x - x0) / (x1 - x0)); }
  return pts[pts.length - 1][1];
};

// ---------------- places ----------------
export const HOUSE_Z = -11;                    // front face of Ryan's house (x -5..5); porch deck in front of it
export const PORCH = { x0: -2.2, x1: 2.2, z0: -11, z1: -9.4, y: 0.45 };
export const MAILBOX: V3 = [2.2, 0, -5.0];
export const HEDGE_X = -7.2;                   // the hedge between Ryan's lawn and Mr. Dale's
export const KITCHEN: V3 = [300, 0, 0];        // 7 x 6 room, counter + window on the -z wall, basement door on -x
export const GARAGE: V3 = [360, 0, 0];         // 6 x 6.5, the roller door on +z
export const SC = { hero: 0.95, adult: 1.0, kid: 0.72 };
export const OBST: [number, number, number][] = [];

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night";
export type ShotDef = { id: number; a: number; b: number; light: Light; party: boolean };
export type Kind = "ext" | "kit" | "kitW" | "gar";
const F = (x: number) => Math.round(x * FPS);
/** cut on each narration line (cure-series/ep2/voice/lines.json); the last shot holds under the vote card */
const CUTS = [0, 4.55, 7.75, 11.85, 14.25, 16.85, 20.3, 23.0, 28.05, 30.55, 36.6, 39.9, 41.5, 48.3, 50.0, 53.35, 58.25, 62.95];
export const KIND: Kind[] = ["ext", "ext", "ext", "ext", "ext", "ext", "ext", "ext", "ext", "kit", "kit", "kit", "kit", "kit", "kitW", "kit", "gar", "gar"];
export const DURS = { 1: 2130, 2: 2130 } as const; // 71 s: voice 64.2 + the vote card
export const TOTAL = DURS[PART];
export const SHOTS: ShotDef[] = CUTS.map((c, i) => ({ id: i + 1, a: F(c), b: i + 1 < CUTS.length ? F(CUTS[i + 1]) : TOTAL, light: "night", party: false }));
export const CRASH_AT = F(11.85 + 0.42); // the car hits the mailbox
export const FLASH_AT = -100;
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => [{ id: shotAt(f).id, alpha: 1 }];
export const kindOf = (id: number) => KIND[id - 1];
export const INTERIOR = SHOTS.filter((s) => KIND[s.id - 1] !== "ext").map((s) => s.id);
/** after the fight: blood on the path, Mr. Dale on the grass */
export const AFTER = SHOTS.filter((s) => s.id >= 9).map((s) => s.id);
export const shotT = (id: number, f: number) => (f - SHOTS[id - 1].a) / FPS;

// ---------------- the car ----------------
/** Mom's car: centre and heading (rotation.y; local +z is the nose). Crash pose: nose in the mailbox, over the kerb. */
export const CRASH_YAW = Math.atan2(-1, -0.6);
export const CRASH_POS: V3 = [MAILBOX[0] - 2.25 * Math.sin(CRASH_YAW), 0, MAILBOX[2] - 2.25 * Math.cos(CRASH_YAW)];
export const carAt = (id: number, t: number): { p: V3; yaw: number; roll: number; lights: number } => {
  if (id === 3) { const x = 46 - 8.8 * t, z = -1.4 + 0.7 * Math.sin(t * 2.3); return { p: [x, 0, z], yaw: -Math.PI / 2 + 0.22 * Math.cos(t * 2.3), roll: 0.03 * Math.sin(t * 2.3), lights: 1 }; }
  if (id === 4) {
    const k = clamp01(t / 0.42), e = 1 - (1 - k) * (1 - k), a: V3 = [9.4, 0, -1.6];
    const p: V3 = [a[0] + (CRASH_POS[0] - a[0]) * e, 0, a[2] + (CRASH_POS[2] - a[2]) * e];
    const yaw = -Math.PI / 2 + (CRASH_YAW + Math.PI / 2) * e;
    const flick = t > 0.42 ? (Math.sin(t * 40) > 0.2 || t > 1.2 ? 1 : 0.15) : 1;
    return { p, yaw, roll: t > 0.42 ? 0.04 * Math.exp(-(t - 0.42) * 5) * Math.sin(t * 30) : 0, lights: flick };
  }
  return { p: CRASH_POS, yaw: CRASH_YAW, roll: 0, lights: 0.9 };
};

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const shake = (f: number, a: number) => a * 0.03 * (Math.sin(f * 0.9) * 0.6 + Math.sin(f * 2.3 + 1.3) * 0.3 + Math.sin(f * 5.1 + 0.4) * 0.1);
export const RYAN_STEP: V3 = [-0.55, PORCH.y - 0.8, PORCH.z1 + 0.05]; // sitting on the porch edge (shot 2)
/** shot 5: Mom runs from the car to the porch */
export const momRun = (t: number): V3 => { const k = clamp01(t / 2.6); return [3.1 + (0.6 - 3.1) * k, 0, -5.3 + (-7.6 + 5.3) * k]; };
/** shot 6: Mr. Dale comes through the hedge */
export const daleOut = (t: number): V3 => { const k = smooth(t / 3.4); return [HEDGE_X - 0.6 + 2.6 * k, 0, -8.4 + 0.5 * k]; };
export const GRAB: V3 = [0.45, 0, -8.15];       // shots 7-8: where Dale catches Mom (on the path, before the steps)
export const RYAN8: V3 = [-1.05, 0, -7.25], DALE8: V3 = [0.05, 0, -7.35]; // shot 8: Ryan swings at Dale
export const DALE_DOWN: V3 = [0.55, 0.18, -7.15]; // where he ends up
const [KX, , KZ] = KITCHEN, [GX, , GZ] = GARAGE;
export const MOM_FLOOR: V3 = [KX - 1.7, -0.5, KZ - 2.25];  // sitting on the floor against the cabinets
export const RYAN_KIT: V3 = [KX + 0.3, 0, KZ - 1.5];
export const RADIO: V3 = [KX + 1.1, 0.96, KZ - 2.55];
export const BASEMENT: V3 = [KX - 3.5, 0, KZ + 1.3];         // the basement doorway in the -x wall
export const RYAN_GAR: V3 = [GX, 0, GZ + 0.4];
const camP = (id: number, k: number, f: number, t: number): Cam => {
  switch (id) {
    case 1: return { pos: [-15 + k * 2.5, 5.2 - k * 2.4, 7.5 - k * 1.2], look: [1, 1.6 - k * 0.2, -8], fov: 50, roll: 0 };
    case 2: return { pos: [2.4 - k * 0.6, 1.5, -5.0 - k * 0.7], look: [-0.3, 1.05, -9.6], fov: 46, roll: 0 };
    case 3: { const c = carAt(3, t); return { pos: [-3.5, 0.85, 1.4], look: [c.p[0] * 0.6 + 4, 0.9, -1.2], fov: 46, roll: 0 }; }
    case 4: { const j = shake(f, t > 0.42 ? 2.2 * Math.exp(-(t - 0.42) * 2.5) : 0); return { pos: [6.8 + j, 1.5 + j, -8.2], look: [2.4, 0.7, -4.4], fov: 52, roll: j * 0.04 }; }
    case 5: return { pos: [-1.0, 2.0, -10.6], look: [1.7, 1.2, -6.3 - k * 0.5], fov: 52, roll: 0 };
    case 6: return { pos: [-3.0 - k * 0.3, 0.75, -5.4], look: [-6.6, 1.35, -8.2], fov: 48, roll: 0 };
    case 7: { const j = shake(f, 0.9); return { pos: [0.9 + j, 1.9, -10.3], look: [0.5, 1.45, -7.9], fov: 50, roll: j * 0.02 }; }
    case 8: { const j = shake(f, 0.7); return { pos: [0.1 + j, 1.6, -3.2 - k * 0.4], look: [0.0, 1.1, -7.6], fov: 56, roll: j * 0.02 }; }
    case 9: return { pos: [3.0, 1.7, -4.4 - k * 0.3], look: [0.1, 0.95, -8.4], fov: 50, roll: 0 };
    case 10: return { pos: [KX + 0.3, 1.85, KZ + 2.4 - k * 0.4], look: [KX - 0.55, 0.95, KZ - 1.8], fov: 58, roll: 0 };
    case 11: return { pos: [KX - 0.2, 1.5, KZ + 1.6 - k * 0.3], look: [KX - 0.6, 1.0, KZ - 1.9], fov: 52, roll: 0 };
    case 12: return { pos: [RADIO[0] + 0.35, RADIO[1] + 0.22, RADIO[2] + 0.55 - k * 0.12], look: [RADIO[0], RADIO[1] + 0.08, RADIO[2]], fov: 40, roll: 0 };
    case 13: return { pos: [KX + 0.1, 1.75, KZ + 1.2 - k * 0.5], look: [KX + 0.2, 1.45, KZ - 1.8], fov: 50, roll: 0 };
    case 14: return { pos: [KX + 0.35, 1.78, KZ - 0.05], look: [KX + 0.6, 1.7, KZ - 1.5], fov: 44, roll: 0 };
    case 15: { const j = shake(f, t > 0.3 ? 0.6 : 0); return { pos: [KX + 0.3 + j, 1.55, KZ + 0.9 - k * 0.6], look: [KX, 1.5, KZ - 3.0], fov: 52, roll: j * 0.02 }; }
    case 16: return { pos: [KX + 1.0, 1.75, KZ + 2.5], look: [KX - 3.2, 1.4, KZ + 1.25], fov: 50, roll: 0 };
    case 17: { const j = shake(f, 0.35); return { pos: [GX + j, 1.75, GZ - 3.2 + k * 0.4], look: [GX, 1.15, GZ + 1.2], fov: 60, roll: 0 }; }
    default: { const j = shake(f, 0.3), kk = clamp01(t / 2.2); return { pos: [GX + 0.15 + j, 1.8, GZ - 1.6 + 0.3 * smooth(kk)], look: [GX, 1.62, GZ + 0.4], fov: 46, roll: 0 }; }
  }
};
export const camAt = (id: number, f: number): Cam => {
  const s = SHOTS[id - 1], k = clamp01((f - s.a) / Math.max(1, s.b - s.a)), t = (f - s.a) / FPS;
  return camP(id, k, f, t);
};
export const SUN_SHOT: Record<number, { az?: number; el?: number }> = {};
export const CLEAR_SHOTS: number[] = [];
export const NO_FOGCARDS: number[] = [];
export const dofAt = (_f: number) => ({ cInf: 0, focus: undefined as undefined | ((f: number) => V3) });
export const D0 = 0;
/** shot 8: the skateboard swing 0 (raised) .. 1 (struck), three blows */
export const HITS = [0.55, 1.45, 2.35];
export const swingAt = (t: number) => { for (const h of HITS) { if (t < h - 0.35) return 0; if (t < h) return smooth((t - (h - 0.35)) / 0.35); if (t < h + 0.2) return 1; if (t < h + 0.55) return 1 - smooth((t - h - 0.2) / 0.35); } return 1; };
