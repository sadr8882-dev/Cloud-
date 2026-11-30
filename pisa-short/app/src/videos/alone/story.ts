// "Leo Alone" (working title; our own story in the left-home-alone comedy genre). A snowy house on the edge of town:
// the family drives off to the airport without Leo; he has the house to himself; at night two clumsy burglars (Tall
// and Shorty) come in the snowstorm; his traps (icy steps, a paint bucket over the door, ornaments on the floor, a
// swinging paint can) get them; the police take them; the family comes back; a third burglar at the window.
// One living-room set (front door on +z, stairs on -x, the tree, the sofa, the kitchen counter on -z) + the street.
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
export const HOUSE_Z = -11;                    // front face of the house; porch in front
export const PORCH = { x0: -2.2, x1: 2.2, z0: -11, z1: -9.4, y: 0.45 };
export const MAILBOX: V3 = [2.2, 0, -5.0];
export const HEDGE_X = -7.2;
export const ROOM: V3 = [300, 0, 0];           // the living room: x -4..4, z -3.5..3.5; door on +z at x +1.5, stairs along -x
export const DOOR: V3 = [ROOM[0] + 1.5, 0, ROOM[2] + 3.5];
export const SC = { hero: 0.95, adult: 1.0, kid: 0.72 };
export const OBST: [number, number, number][] = [];

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night";
export type ShotDef = { id: number; a: number; b: number; light: Light; party: boolean };
export type Kind = "extD" | "extN" | "int";
const F = (x: number) => Math.round(x * FPS);
/** a 3 s hook first (shot 17: the paint can swinging into Tall, a flash), then shots 1-16, 4 s each */
export const HOOK = 3;
const CUTS = [...Array.from({ length: 16 }, (_, i) => HOOK + i * 4), 0];
export const KIND: Kind[] = ["extD", "int", "int", "int", "extN", "int", "int", "extN", "extN", "int", "int", "int", "int", "extN", "extD", "int", "int"];
export const DURS = { 1: 2010, 2: 2010 } as const;
export const TOTAL = DURS[PART];
export const SHOTS: ShotDef[] = CUTS.map((c, i) => ({ id: i + 1, a: F(c), b: i === 16 ? F(HOOK) : i === 15 ? TOTAL : F(CUTS[i + 1]), light: KIND[i] === "extD" ? "day" : "night", party: false }));
export const FLASH_AT = F(HOOK) - 2;
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => [{ id: shotAt(f).id, alpha: 1 }];
export const kindOf = (id: number) => KIND[id - 1];
export const INTERIOR = SHOTS.filter((s) => KIND[s.id - 1] === "int").map((s) => s.id);
export const shotT = (id: number, f: number) => (f - SHOTS[id - 1].a) / FPS;

// ---------------- vehicles ----------------
/** the family SUV (shots 1, 15), the burglars' van (5), the police car (14): centre, heading (local +z = nose) */
export const suvAt = (id: number, t: number): { p: V3; yaw: number } | null => {
  if (id === 1) return { p: [8 + 4.5 * t * t * 0.4, 0, -1.6], yaw: Math.PI / 2 };
  if (id === 15) return { p: [7.2, 0, -6.5], yaw: Math.PI - 0.1 };
  return null;
};
export const vanAt = (id: number, t: number): { p: V3; yaw: number } | null => {
  if (id === 5) { const k = smooth(t / 2.2); return { p: [-26 + 22 * k, 0, -1.8], yaw: Math.PI / 2 }; }
  if (id === 8 || id === 9) return { p: [-4, 0, -1.8], yaw: Math.PI / 2 };
  return null;
};

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const shake = (f: number, a: number) => a * 0.03 * (Math.sin(f * 0.9) * 0.6 + Math.sin(f * 2.3 + 1.3) * 0.3 + Math.sin(f * 5.1 + 0.4) * 0.1);
const [RX, , RZ] = ROOM;
export const LEO_WIN: V3 = [RX - 1.0, 0, RZ + 2.6];      // at the front window
export const STAIR_TOP: V3 = [RX - 3.1, 1.75, RZ - 1.6];  // the landing
const camP = (id: number, k: number, f: number, t: number): Cam => {
  switch (id) {
    case 1: return { pos: [-5 + k * 2, 2.4, 6.5], look: [6 + 6 * k, 1.2, -4], fov: 54, roll: 0 };
    case 2: return { pos: [RX - 1.1, 2.5, RZ + 0.9], look: [RX - 3.1, 2.6, RZ - 1.6], fov: 54, roll: 0 };
    case 3: return { pos: [RX + 1.3 - k * 0.3, 1.45, RZ - 0.6], look: [RX + 0.4, 1.0, RZ - 2.8], fov: 50, roll: 0 };
    case 4: return { pos: [RX + 2.2, 1.3, RZ + 2.2], look: [RX - 0.6, 0.9, RZ + 0.6], fov: 54, roll: 0 };
    case 5: return { pos: [6, 1.5, 3.8], look: [-3 + 2 * k, 1.1, -2], fov: 50, roll: 0 };
    case 6: return { pos: [RX - 0.1, 1.5, RZ + 0.4], look: [RX - 1.0, 1.25, RZ + 2.8], fov: 54, roll: 0 };
    case 7: return { pos: [RX - 0.6, 1.9, RZ - 0.2 + k * 0.3], look: [RX + 1.4, 0.9, RZ + 3.0], fov: 56, roll: 0 };
    case 8: return { pos: [1.5, 1.45, -7.4], look: [0.2, 1.05, -9.7], fov: 48, roll: 0 };
    case 9: { const j = shake(f, t > 1.0 ? 1.4 * Math.exp(-(t - 1.0) * 2) : 0); return { pos: [2.1 + j, 1.4 + j, -6.6], look: [0.1, 0.75, -8.5], fov: 50, roll: j * 0.03 }; }
    case 10: return { pos: [DOOR[0] - 0.7, 1.7, DOOR[2] - 4.1], look: [DOOR[0], 1.75, DOOR[2] - 0.3], fov: 54, roll: 0 };
    case 11: return { pos: [DOOR[0] - 1.9, 0.9, DOOR[2] - 2.6], look: [DOOR[0] - 0.3, 0.8, DOOR[2] - 1.0], fov: 54, roll: 0 };
    case 12: return { pos: [RX + 0.6, 1.8, RZ + 2.6], look: [RX - 2.4, 1.7, RZ - 0.3], fov: 58, roll: 0 };
    case 13: return { pos: [RX - 1.3, 1.8, RZ + 3.0], look: [RX + 1.2, 0.6, RZ + 1.2], fov: 56, roll: 0 };
    case 14: return { pos: [5.5, 1.6, -2.4], look: [0.5, 1.1, -6.4], fov: 52, roll: 0 };
    case 15: return { pos: [4.4, 1.9, -3.9], look: [0.7, 1.0, -7.9], fov: 52, roll: 0 };
    case 17: return { pos: [RX + 1.0 - k * 0.3, 1.8, RZ + 2.2 - k * 0.3], look: [RX - 2.6, 1.6, RZ + 1.3], fov: 58, roll: 0.06 * k };
    default: return { pos: [RX - 0.4, 1.3, RZ - 0.4 + k * 0.3], look: [RX - 1.0, 1.0, RZ + 3.4], fov: 50, roll: 0 };
  }
};
export const camAt = (id: number, f: number): Cam => {
  const s = SHOTS[id - 1], k = clamp01((f - s.a) / Math.max(1, s.b - s.a)), t = (f - s.a) / FPS;
  return camP(id, k, f, t);
};
export const SUN_SHOT: Record<number, { az?: number; el?: number }> = {};
export const CLEAR_SHOTS: number[] = [];
export const NO_FOGCARDS: number[] = [];
/** a soft film lens: background blur on everything but the wides */
export const dofAt = (f: number) => { const id = shotAt(f).id; return { cInf: [1, 5, 14].includes(id) ? 0 : 4, focus: undefined as undefined | ((f: number) => V3) }; };
export const D0 = 0;
