// "30 DAYS TO CURE", episode 1 ("Day 1: Helix"). Brightwater: the Helix Labs campus on a city street (school bus,
// glass entrance, the green helix sign), and interior sets far off the map: the white lab corridor, LAB 3 with the
// vial cabinet (Z-30), the air duct, the security room with the CCTV wall, Ryan's living room with the TV news.
// Timeline: 18 shots cut on the narration lines (cure-series/ep1/voice/lines.json), then the vote card.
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
export const linR = (pts: [number, number][], x: number) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const [x0, y0] = pts[i - 1], [x1, y1] = pts[i]; return y0 + (y1 - y0) * (x - x0) / (x1 - x0); }
  return pts[pts.length - 1][1];
};

// ---------------- places ----------------
export const HELIX: V3 = [0, 0, -18];          // the main building (front face at z -10)
export const BUS: V3 = [7, 0, 2];              // the school bus at the kerb (along x)
export const COR: V3 = [300, 0, 0];            // corridor set: runs from z +2 to z -28, 3.4 wide
export const COR_W = 1.7, COR_H = 3.1, COR_L = 30;
export const LAB: V3 = [360, 0, 0];            // LAB 3: 12 x 10 room, cabinet on the back (-z) wall
export const CAB: V3 = [LAB[0] - 1.5, 0, LAB[2] - 4.4];   // the vial cabinet
export const VENT_IN: V3 = [LAB[0] + 4.2, 2.55, LAB[2] - 4.95]; // the vent grate high on the back wall
export const DUCT: V3 = [420, 0, 0];           // the air duct: 0.95 square, along -z
export const SEC: V3 = [480, 0, 0];            // the security room (monitor wall on -z)
export const HOME: V3 = [540, 0, 0];           // Ryan's living room (TV on the -z wall)
export const SC = { hero: 0.95, adult: 1.0, kid: 0.72 };
/** round obstacles [x, z, radius] figures are kept out of */
export const OBST: [number, number, number][] = [];

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night";
export type ShotDef = { id: number; a: number; b: number; light: Light; party: boolean };
export type Kind = "ext" | "cor" | "lab" | "duct" | "labG" | "labA" | "corA" | "sec" | "home";
const F = (x: number) => Math.round(x * FPS);
/** cut on each narration line (cure-series/ep1/voice/lines.json); the last shot holds under the vote card */
const CUTS = [0, 5.0, 9.3, 12.65, 19.05, 23.15, 26.65, 29.95, 33.5, 35.55, 38.05, 41.4, 42.5, 44.5, 48.2, 51.25, 53.8, 58.05];
export const KIND: Kind[] = ["ext", "ext", "cor", "lab", "cor", "duct", "lab", "labG", "labG", "labA", "corA", "corA", "corA", "sec", "sec", "home", "home", "home"];
export const DURS = { 1: 2105, 2: 2105 } as const; // 70.2 s: voice 63.6 + the vote card
export const TOTAL = DURS[PART];
export const SHOTS: ShotDef[] = CUTS.map((c, i) => ({ id: i + 1, a: F(c), b: i + 1 < CUTS.length ? F(CUTS[i + 1]) : TOTAL, light: KIND[i] === "ext" ? "day" : "night", party: false }));
export const FLASH_AT = F(29.95); // the vial bursts
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => [{ id: shotAt(f).id, alpha: 1 }];
export const kindOf = (id: number) => KIND[id - 1];
/** interior shots: no fog, no sky, ceiling lights */
export const INTERIOR = SHOTS.filter((s) => KIND[s.id - 1] !== "ext").map((s) => s.id);
/** red emergency light, sirens */
export const ALARM = SHOTS.filter((s) => ["labA", "corA"].includes(KIND[s.id - 1])).map((s) => s.id);
/** after the vial broke: green spill, broken glass, blood */
export const AFTER = SHOTS.filter((s) => s.id >= 8).map((s) => s.id);

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
const orb = (look: V3, d: number, el: number, az: number, fov = 40): Cam => {
  const e = (el * Math.PI) / 180, a = (az * Math.PI) / 180;
  return { pos: [look[0] + d * Math.sin(a) * Math.cos(e), look[1] + d * Math.sin(e), look[2] + d * Math.cos(a) * Math.cos(e)], look, fov, roll: 0 };
};
export const RYAN_EXT: V3 = [2.4, 0, -6.2];
export const LINEUP_Z = COR[2] - 6;
export const COR_VENT: V3 = [COR[0] + 0.3, COR_H, LINEUP_Z - 2.4]; // the ceiling vent the drone escapes into
export const shake = (f: number, a: number) => a * 0.03 * (Math.sin(f * 0.9) * 0.6 + Math.sin(f * 2.3 + 1.3) * 0.3 + Math.sin(f * 5.1 + 0.4) * 0.1);
/** shot 5: the drone rises off Ryan's hands and up into the ceiling vent */
export const droneUp = (t: number): V3 => { const k = smooth((t - 0.6) / 2.6); return [COR[0] + 0.55 - 0.25 * k + 0.06 * Math.sin(t * 9), 1.75 + (COR_H - 0.05 - 1.75) * k, LINEUP_Z + 0.4 + (COR_VENT[2] - LINEUP_Z - 0.4) * k]; };
/** shot 7: out of the lab vent, a slow drift, then a dive into the cabinet (impact at t 3.25) */
export const droneLab = (t: number): V3 => { const k = clamp01(t / 3.25), e = k * k * k; const a: V3 = [VENT_IN[0], VENT_IN[1] - 0.3, VENT_IN[2] + 0.6], b: V3 = [CAB[0] + 0.1, 1.82, CAB[2] + 0.12];
  return [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e + 0.05 * Math.sin(t * 7) * (1 - k), a[2] + (b[2] - a[2]) * e + 0.5 * Math.sin(k * Math.PI)]; };
/** shot 12: Ryan running down the corridor towards the lens */
export const ryanRun = (t: number): V3 => [COR[0] + 0.2, 0, COR[2] - 15 + 4.4 * t];
export const SPILL: V3 = [CAB[0] + 0.2, 0, CAB[2] + 0.9];
export const KANE_LAB: V3 = [CAB[0] + 0.9, 0, CAB[2] + 1.9];
export const GUARD_DOWN: V3 = [LAB[0] + 0.6, 0, LAB[2] - 1.4];
const camP = (id: number, k: number, f: number, t: number): Cam => {
  switch (id) {
    case 1: return { pos: [-3.2 + k * 0.8, 2.3 + k * 0.3, 3.4 - k * 0.6], look: [5, 1.9, -5.5], fov: 56, roll: 0 };
    case 2: return orb([RYAN_EXT[0] + 0.2, 1.45, RYAN_EXT[2]], 3.8 - k * 0.8, 5, 22 - k * 12, 38);
    case 3: return { pos: [COR[0] + 0.1, 2.2, LINEUP_Z + 6.0 - k * 0.8], look: [COR[0] + 0.1, 1.1, LINEUP_Z - 1.2], fov: 52, roll: 0 };
    case 4: { const z = k < 0.55 ? 0 : smooth((k - 0.55) / 0.45); return { pos: [CAB[0] + 0.6 - 0.4 * z, 1.75 - 0.05 * z, CAB[2] + 5.2 - 3.6 * z], look: [CAB[0] + 0.1 * z, 1.45 + 0.35 * z, CAB[2]], fov: 50 - 14 * z, roll: 0 }; }
    case 5: { const d = droneUp(t); return { pos: [COR[0] - 0.5, 0.55, LINEUP_Z + 4.6], look: [COR[0] + 0.2, 1.4 + 0.5 * smooth(t / 3), LINEUP_Z - 0.6], fov: 58, roll: 0 }; void d; }
    case 6: return { pos: [DUCT[0] + 0.05, 4.0, DUCT[2] - 3.9 + k * 0.45], look: [DUCT[0], 0.1, DUCT[2] - 2.0 + k * 0.45], fov: 40, roll: 0 };
    case 7: { const d = droneLab(Math.max(0, t - 0.15)); return { pos: [d[0] + 1.3, d[1] + 0.15, d[2] + 2.0], look: [d[0] - 0.3, d[1] - 0.15, d[2] - 0.8], fov: 50, roll: 0 }; }
    case 8: { const j = shake(f, 1.6 * (1 - smooth(t / 1.2))); return { pos: [CAB[0] + 2.4 + j, 1.6 + j, CAB[2] + 5.0 - k * 0.6], look: [CAB[0] + 0.5, 1.25, CAB[2] + 1.2], fov: 50, roll: j * 0.03 }; }
    case 9: return orb([KANE_LAB[0], 1.5, KANE_LAB[2]], 3.3 - k * 0.6, 4, 25, 40);
    case 10: { const j = shake(f, 0.8); return { pos: [GUARD_DOWN[0] + 3.0 + j, 1.25, GUARD_DOWN[2] + 1.3], look: [GUARD_DOWN[0], 0.6, GUARD_DOWN[2] + 0.2], fov: 50, roll: j * 0.02 }; }
    case 11: return { pos: [COR[0] + 1.1, 0.45, COR[2] - 7.5 - k * 0.4], look: [COR[0] - 0.3, 0.9, COR[2] - 13], fov: 54, roll: 0.03 };
    case 12: { const r = ryanRun(t), j = shake(f, 1); return { pos: [COR[0] + 0.9 + j, 1.75 + j * 0.5, r[2] + 3.6], look: [COR[0] - 0.3, 1.2, r[2] - 6], fov: 52, roll: j * 0.02 }; }
    case 13: { const j = shake(f, 1.8); return { pos: [COR[0] + 0.25 + j, 1.55 + j, COR[2] - 6.6 + j], look: [COR[0] - 0.1, 1.4, COR[2] - 10], fov: 50, roll: j * 0.05 }; }
    case 14: return { pos: [SEC[0] + 1.5, 1.85, SEC[2] + 2.6 - k * 0.7], look: [SEC[0] - 0.3, 1.45, SEC[2] - 1.8], fov: 54, roll: 0 };
    case 15: return { pos: [SEC[0] + 0.12, 2.22, SEC[2] - 2.6 + 1.7 - k * 0.6], look: [SEC[0] + 0.12, 2.22, SEC[2] - 2.6], fov: 46, roll: 0 };
    case 16: return { pos: [HOME[0] + 0.7 - k * 0.2, 1.35, HOME[2] - 1.5 + k * 0.3], look: [HOME[0] - 0.6, 1.0, HOME[2] + 1.2], fov: 50, roll: 0 };
    case 17: return { pos: [PHONE[0] + 0.05, PHONE[1] + 0.32, PHONE[2] - 0.12 + 0.06 * (1 - k)], look: [PHONE[0], PHONE[1], PHONE[2] + 0.02], fov: 38, roll: 0 };
    default: return { pos: [HOME[0] - 0.65, 1.3, HOME[2] - 1.0 + k * 0.3], look: [HOME[0] - 0.8, 1.0, HOME[2] + 1.0], fov: 48, roll: 0 };
  }
};
/** the phone in Ryan's hand (shot 17): screen up, held over his lap */
export const PHONE: V3 = [HOME[0] - 0.62, 0.72, HOME[2] + 0.75];
export const camAt = (id: number, f: number): Cam => {
  const s = SHOTS[id - 1], k = clamp01((f - s.a) / Math.max(1, s.b - s.a)), t = (f - s.a) / FPS;
  return camP(id, k, f, t);
};
export const SUN_SHOT: Record<number, { az?: number; el?: number }> = { 2: { az: 140, el: 35 } };
export const CLEAR_SHOTS: number[] = [];
export const NO_FOGCARDS: number[] = [];
export const dofAt = (_f: number) => ({ cInf: 0, focus: undefined as undefined | ((f: number) => V3) });
export const D0 = 0;
