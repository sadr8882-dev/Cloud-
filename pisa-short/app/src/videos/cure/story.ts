// "30 DAYS TO CURE", episode 1 ("Day 1: Helix"). Brightwater: the Helix Labs campus on a city street (school bus,
// glass entrance, the green helix sign), and interior sets far off the map: the white lab corridor, LAB 3 with the
// vial cabinet (Z-30), the air duct, the security room with the CCTV wall, Ryan's living room with the TV news.
// PREVIEW timeline: key shots (60 frames each) to show the look before the episode is timed to the voice.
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
const SHOT_F = 60;
const LS: Light[] = ["day", "day", "day", "day", "day", "night", "night", "night", "night", "golden"];
export const DURS = { 1: LS.length * SHOT_F, 2: LS.length * SHOT_F } as const;
export const TOTAL = DURS[PART];
export const SHOTS: ShotDef[] = LS.map((l, i) => ({ id: i + 1, a: i * SHOT_F, b: (i + 1) * SHOT_F, light: l, party: false }));
export const FLASH_AT = -100;
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => [{ id: shotAt(f).id, alpha: 1 }];
/** interior shots: no fog, no sky, ceiling lights */
export const INTERIOR = [3, 4, 5, 6, 7, 8, 9, 10];
/** red emergency light, sirens */
export const ALARM = [6, 7, 8];
/** the lab after the vial broke: green spill, broken glass, blood */
export const AFTER = [6, 7, 8, 9];

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
const orb = (look: V3, d: number, el: number, az: number, fov = 40): Cam => {
  const e = (el * Math.PI) / 180, a = (az * Math.PI) / 180;
  return { pos: [look[0] + d * Math.sin(a) * Math.cos(e), look[1] + d * Math.sin(e), look[2] + d * Math.cos(a) * Math.cos(e)], look, fov, roll: 0 };
};
export const RYAN_EXT: V3 = [2.4, 0, -6.2];
export const LINEUP_Z = COR[2] - 6;
export const shake = (f: number, a: number) => a * 0.03 * (Math.sin(f * 0.9) * 0.6 + Math.sin(f * 2.3 + 1.3) * 0.3 + Math.sin(f * 5.1 + 0.4) * 0.1);
/** the drone's flight in LAB 3 (shot 4): from the vent across to the cabinet */
export const droneLab = (t: number): V3 => [LAB[0] + 2.6 - 3.4 * smooth(t / 1.9), 2.1 - 0.3 * smooth(t / 1.9) + 0.05 * Math.sin(t * 7), LAB[2] - 1.2 - 2.4 * smooth(t / 1.9)];
/** Ryan running down the corridor towards the lens (shot 7) */
export const ryanRun = (t: number): V3 => [COR[0] + 0.2, 0, COR[2] - 16 + 4.2 * t];
const camP = (id: number, k: number, f: number, t: number): Cam => {
  switch (id) {
    case 1: return { pos: [-3.2 + k * 0.8, 2.3 + k * 0.3, 3.4 - k * 0.6], look: [5, 1.9, -5.5], fov: 56, roll: 0 };
    case 2: return orb([RYAN_EXT[0] + 0.2, 1.45, RYAN_EXT[2]], 3.8 - k * 0.6, 5, 22 - k * 10, 38);
    case 3: return { pos: [COR[0] + 0.1, 2.3, LINEUP_Z + 6.0 - k * 0.6], look: [COR[0] + 0.1, 1.1, LINEUP_Z - 1.2], fov: 52, roll: 0 };
    case 4: { const d = droneLab(t); return { pos: [LAB[0] + 3.4 - k * 0.6, 2.5, LAB[2] + 3.9], look: [d[0] - 0.4, 1.6, d[2] - 0.4], fov: 52, roll: 0 }; }
    case 5: return { pos: [DUCT[0] + 0.05, 4.0, DUCT[2] - 3.9 + k * 0.35], look: [DUCT[0], 0.1, DUCT[2] - 2.0 + k * 0.35], fov: 40, roll: 0 };
    case 6: { const j = shake(f, 0.5); return { pos: [CAB[0] + 2.6 + j, 1.6, CAB[2] + 5.2 - k * 0.5], look: [CAB[0] + 0.2, 1.2, CAB[2] + 0.8], fov: 48, roll: j * 0.02 }; }
    case 7: { const r = ryanRun(t), j = shake(f, 1); return { pos: [COR[0] + 0.9 + j, 1.75 + j * 0.5, r[2] + 3.6], look: [COR[0] - 0.3, 1.2, r[2] - 6], fov: 52, roll: j * 0.02 }; }
    case 8: return orb([CAB[0] + 0.9, 1.62, CAB[2] + 2.2], 2.3 - k * 0.3, 3, 18, 40);
    case 9: return { pos: [SEC[0] + 1.5, 1.85, SEC[2] + 2.6 - k * 0.4], look: [SEC[0] - 0.3, 1.45, SEC[2] - 1.8], fov: 54, roll: 0 };
    default: return { pos: [HOME[0] + 0.7 - k * 0.15, 1.35, HOME[2] - 1.5 + k * 0.2], look: [HOME[0] - 0.6, 1.0, HOME[2] + 1.2], fov: 50, roll: 0 };
  }
};
export const camAt = (id: number, f: number): Cam => {
  const s = SHOTS[id - 1], k = clamp01((f - s.a) / Math.max(1, s.b - s.a)), t = (f - s.a) / FPS;
  return camP(id, k, f, t);
};
export const SUN_SHOT: Record<number, { az?: number; el?: number }> = { 2: { az: 140, el: 35 } };
export const CLEAR_SHOTS: number[] = [];
export const NO_FOGCARDS: number[] = [];
export const dofAt = (_f: number) => ({ cInf: 0, focus: undefined as undefined | ((f: number) => V3) });
export const D0 = 0;
