// "30 DAYS TO CURE" episode 1 world. Exterior: a Brightwater city street at the Helix Labs campus (glass and white
// main block with the green helix sign, a taller tower wing, plaza with planters, flag poles, a guard booth, the yellow
// school bus at the kerb, a city skyline all round). Interior sets far off the map, each lit by two movable point
// lights + sky fill: the white lab corridor (ceiling panels, doors, red emergency beacons), LAB 3 (benches, the vial
// cabinet with Z-30, the vent grate), the air duct, the security room (CCTV wall) and Ryan's living room (TV news).
// AFTER group (the outbreak): shattered cabinet, green spill and mist, blood on walls and floors, scattered papers.
import * as THREE from "three";
import { Batch, boxGeo, V, lam, Kit } from "./build";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { cloudHD, ctex } from "./paint";
import { grassReal, brickReal, barkReal, leavesReal } from "./noonpaint";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, twoTone, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { Blocky, bloodOn } from "./blocky";
import {
  FPS, SHOTS, camAt, ShotDef, V3, SUN_SHOT, CLEAR_SHOTS, INTERIOR, ALARM, AFTER, HELIX, BUS, COR, COR_W, COR_H, COR_L, LAB, CAB, VENT_IN, DUCT, SEC, HOME, smooth, clamp01, ryanRun, kindOf, SPILL, GUARD_DOWN, COR_VENT, PHONE,
} from "./story";

export const loadKit = async (): Promise<Kit> => ({});

const beamTex = () => ctex("beamGrad", 64, 256, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.5, "rgba(255,255,255,0.35)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 64, 256);
});
const BEAM_MAT = new THREE.MeshBasicMaterial({ map: beamTex(), color: new THREE.Color(0.55, 0.75, 0.72), transparent: true, opacity: 0.09, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
const beamUnder = (m: THREE.Mesh, x: number, y: number, z: number, h: number) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.9, h, 20, 1, true).translate(x, y - h / 2, z), BEAM_MAT); c.layers.set(NOINK); m.add(c); };
const softTex = () => ctex("softDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const plankTex = (k: string, base: string) => ctex("plank" + k, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let x = 0; x < 512; x += 64) { g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(x, 0, 3, 512); for (let k2 = 0; k2 < 30; k2++) { g.fillStyle = `rgba(0,0,0,${0.05 + r() * 0.08})`; g.fillRect(x + 6 + r() * 54, r() * 512, 1 + r() * 2, 20 + r() * 80); } }
});
const asphaltTex = () => ctex("asphalt", 512, 512, (g, r) => {
  g.fillStyle = "#3a3c40"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 9000; i++) { const c = 40 + Math.floor(r() * 50); g.fillStyle = `rgba(${c},${c},${c + 4},0.6)`; g.fillRect(r() * 512, r() * 512, 2, 2); }
  for (let i = 0; i < 8; i++) { g.strokeStyle = "rgba(20,20,22,0.5)"; g.lineWidth = 2; g.beginPath(); const x = r() * 512, y = r() * 512; g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 120, y + (r() - 0.5) * 60); g.stroke(); }
});
const tileTex = (k: string, base: string, line: string, n: number) => ctex("tile" + k, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  const s = 512 / n;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const v = (r() - 0.5) * 14; g.fillStyle = `rgba(${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${Math.abs(v) / 120})`; g.fillRect(x * s, y * s, s, s); }
  g.strokeStyle = line; g.lineWidth = 3; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, 512); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(512, i * s); g.stroke(); }
  for (let i = 0; i < 1500; i++) { g.fillStyle = "rgba(0,0,0,0.04)"; g.fillRect(r() * 512, r() * 512, 2, 2); }
});
const panelTex = () => ctex("wallPanel", 512, 512, (g, r) => {
  g.fillStyle = "#e9ecee"; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = "rgba(90,100,110,0.35)"; g.lineWidth = 3; for (let x = 0; x <= 512; x += 256) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
  g.fillStyle = "#3aa86a"; g.fillRect(0, 404, 512, 14); g.fillStyle = "#9aa4ac"; g.fillRect(0, 470, 512, 42);
  for (let i = 0; i < 2500; i++) { g.fillStyle = "rgba(0,0,0,0.03)"; g.fillRect(r() * 512, r() * 512, 2, 2); }
});
const metalTex = () => ctex("ductMetal", 512, 512, (g, r) => {
  g.fillStyle = "#8c949c"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(255,255,255,${r() * 0.08})`; g.fillRect(0, r() * 512, 512, 1); }
  g.fillStyle = "rgba(40,44,50,0.6)"; g.fillRect(0, 0, 512, 6); g.fillRect(0, 254, 512, 6);
  g.fillStyle = "#5a6068"; for (let x = 16; x < 512; x += 40) { g.beginPath(); g.arc(x, 14, 4, 0, 7); g.fill(); g.beginPath(); g.arc(x, 268, 4, 0, 7); g.fill(); }
  for (let i = 0; i < 30; i++) { g.fillStyle = "rgba(60,50,40,0.18)"; g.beginPath(); g.ellipse(r() * 512, r() * 512, 10 + r() * 40, 4 + r() * 10, 0, 0, 7); g.fill(); }
});
const glassTex = () => ctex("glassWall", 512, 512, (g) => {
  const gr = g.createLinearGradient(0, 0, 512, 512); gr.addColorStop(0, "#6aa6c8"); gr.addColorStop(0.5, "#2f5f84"); gr.addColorStop(1, "#7ab8d8"); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  g.fillStyle = "rgba(255,255,255,0.18)"; g.beginPath(); g.moveTo(60, 0); g.lineTo(180, 0); g.lineTo(40, 512); g.lineTo(-80, 512); g.fill();
  g.strokeStyle = "#d8dee4"; g.lineWidth = 10; for (let i = 0; i <= 512; i += 128) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.stroke(); } for (let i = 0; i <= 512; i += 170) { g.beginPath(); g.moveTo(0, i); g.lineTo(512, i); g.stroke(); }
});
const towerTex = (k: number, base: string) => ctex("tower" + k, 256, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 256, 512);
  for (let y = 10; y < 512; y += 28) for (let x = 10; x < 256; x += 30) { const lit = r() < 0.18; g.fillStyle = lit ? "#f6e2a0" : r() < 0.5 ? "#2c4258" : "#3a5672"; g.fillRect(x, y, 20, 18); }
});
const sign = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => ctex("sg" + key, w, h, (g) => draw(g));
const textSign = (key: string, s: string, bg: string, fg: string, w = 512, h = 128, font = 64) => sign(key, w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = `800 ${font}px 'DejaVu Sans', sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, w / 2, h / 2 + 2);
});
const helixLogo = (g: CanvasRenderingContext2D, cx: number, cy: number, s: number) => {
  g.lineWidth = s * 0.09; g.lineCap = "round";
  for (const ph of [0, Math.PI]) { g.strokeStyle = ph ? "#2ecc71" : "#a8f0c0"; g.beginPath(); for (let i = 0; i <= 40; i++) { const y = cy - s / 2 + (i / 40) * s, x = cx + Math.sin(i / 40 * Math.PI * 2.2 + ph) * s * 0.28; if (i) g.lineTo(x, y); else g.moveTo(x, y); } g.stroke(); }
  g.strokeStyle = "rgba(200,255,220,0.8)"; g.lineWidth = s * 0.03; for (let i = 2; i < 40; i += 4) { const y = cy - s / 2 + (i / 40) * s, a = i / 40 * Math.PI * 2.2; g.beginPath(); g.moveTo(cx + Math.sin(a) * s * 0.28, y); g.lineTo(cx + Math.sin(a + Math.PI) * s * 0.28, y); g.stroke(); }
};
const helixSign = () => sign("helix", 1024, 256, (g) => {
  g.fillStyle = "#14202a"; g.fillRect(0, 0, 1024, 256); helixLogo(g, 130, 128, 200);
  g.fillStyle = "#f4f8f6"; g.font = "800 120px 'DejaVu Sans', sans-serif"; g.textBaseline = "middle"; g.fillText("HELIX", 250, 110);
  g.fillStyle = "#2ecc71"; g.font = "700 50px 'DejaVu Sans', sans-serif"; g.fillText("L A B S", 262, 200);
});
const bioSign = () => sign("bio", 256, 256, (g) => {
  g.fillStyle = "#f2c230"; g.beginPath(); g.moveTo(128, 8); g.lineTo(250, 236); g.lineTo(6, 236); g.closePath(); g.fill(); g.strokeStyle = "#141414"; g.lineWidth = 12; g.stroke();
  g.strokeStyle = "#141414"; g.lineWidth = 12; for (let k = 0; k < 3; k++) { const a = -Math.PI / 2 + (k * Math.PI * 2) / 3; g.beginPath(); g.arc(128 + Math.cos(a) * 26, 158 + Math.sin(a) * 26, 26, 0, 7); g.stroke(); }
  g.beginPath(); g.arc(128, 158, 12, 0, 7); g.stroke();
});
const splatTex = (k: number, kind: "splat" | "smear" | "hand" | "pool") => ctex("blood" + kind + k, 256, 256, (g) => {
  g.clearRect(0, 0, 256, 256);
  if (kind === "hand") { g.fillStyle = "rgba(130,10,12,0.92)"; g.beginPath(); g.ellipse(128, 160, 46, 52, 0, 0, 7); g.fill(); for (const [x, a, l] of [[78, -0.5, 60], [104, -0.15, 80], [132, 0, 86], [158, 0.15, 76], [188, 0.7, 52]] as const) { g.save(); g.translate(x, 120); g.rotate(a); g.fillRect(-11, -l, 22, l); g.beginPath(); g.arc(0, -l, 11, 0, 7); g.fill(); g.restore(); } g.fillRect(100, 200, 14, 56); g.fillRect(140, 200, 10, 46); return; }
  if (kind === "smear") { g.fillStyle = "rgba(120,8,10,0.9)"; for (let i = 0; i < 5; i++) { g.save(); g.translate(30, 70 + i * 26); g.rotate(-0.12 + i * 0.03); g.fillRect(0, 0, 190 - i * 18, 16); g.restore(); } for (let i = 0; i < 6; i++) { g.fillRect(60 + i * 24, 120, 8, 60 + (i * 37) % 70); } return; }
  if (kind === "pool") { g.fillStyle = "rgba(96,6,8,0.95)"; g.beginPath(); for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2, r = 90 + 22 * Math.sin(i * 2.7 + k); g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r * 0.8); } g.closePath(); g.fill(); g.fillStyle = "rgba(255,255,255,0.12)"; g.beginPath(); g.ellipse(100, 100, 40, 16, -0.3, 0, 7); g.fill(); return; }
  bloodOn(g, 1, k * 17 + 3);
});
/** the CCTV feeds: a camera view per monitor, scan lines, timestamp */
const cctvTex = (k: number) => ctex("cctv" + k, 256, 192, (g, r) => {
  const views = ["lab", "cor", "lobby", "park", "noise", "lab2", "cor2", "noise", "stair"];
  const v = views[k % views.length];
  g.fillStyle = "#101418"; g.fillRect(0, 0, 256, 192);
  if (v === "noise") { for (let i = 0; i < 6000; i++) { const c = Math.floor(r() * 200); g.fillStyle = `rgb(${c},${c},${c})`; g.fillRect(r() * 256, r() * 192, 2, 2); } }
  else {
    g.fillStyle = "#3a4650"; g.fillRect(0, 120, 256, 72); g.fillStyle = "#56626c"; g.beginPath(); g.moveTo(0, 120); g.lineTo(90, 70); g.lineTo(166, 70); g.lineTo(256, 120); g.fill();
    g.fillStyle = "#6a7680"; g.fillRect(90, 20, 76, 50);
    if (v === "lab" || v === "lab2") { g.fillStyle = "#24343c"; g.fillRect(70, 40, 120, 64); g.fillStyle = "#7affa8"; for (let i = 0; i < 10; i++) g.fillRect(80 + i * 11, 60, 5, 14); if (v === "lab") { g.fillStyle = "#1a1a1a"; g.fillRect(150, 34, 34, 8); g.fillRect(144, 30, 12, 3); g.fillRect(178, 30, 12, 3); g.fillStyle = "#7affa8"; g.beginPath(); g.ellipse(130, 150, 50, 14, 0, 0, 7); g.fill(); } }
    if (v === "cor" || v === "cor2") { for (let i = 0; i < 4; i++) { g.fillStyle = "#c8ccd0"; g.fillRect(100 + i * 6, 30 + i * 4, 56 - i * 12, 3); } if (v === "cor2") { g.fillStyle = "#5a7a5a"; for (const x of [100, 130, 150]) { g.fillRect(x, 90, 12, 34); g.beginPath(); g.arc(x + 6, 84, 8, 0, 7); g.fill(); } } }
    if (v === "lobby") { g.fillStyle = "#2ecc71"; g.fillRect(104, 28, 48, 10); g.fillStyle = "#c8a040"; for (const x of [60, 90, 170]) { g.fillRect(x, 100, 12, 30); g.beginPath(); g.arc(x + 6, 94, 8, 0, 7); g.fill(); } }
    if (v === "park") { g.fillStyle = "#e8b818"; g.fillRect(40, 110, 130, 36); g.fillStyle = "#24343c"; for (let i = 0; i < 5; i++) g.fillRect(50 + i * 22, 116, 16, 10); }
    if (v === "stair") { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#4a5660" : "#5e6a74"; g.fillRect(60 + i * 8, 150 - i * 14, 140 - i * 16, 14); } }
  }
  g.globalAlpha = 0.25; g.fillStyle = "#000"; for (let y = 0; y < 192; y += 3) g.fillRect(0, y, 256, 1); g.globalAlpha = 1;
  g.fillStyle = "#e8f4e8"; g.font = "700 14px 'DejaVu Sans Mono', monospace"; g.fillText(`CAM ${String(k + 1).padStart(2, "0")}`, 8, 18); g.fillText("10:42:17", 176, 18);
  if (v !== "noise") { g.fillStyle = "#ff3030"; g.beginPath(); g.arc(14, 180, 5, 0, 7); g.fill(); g.fillStyle = "#e8f4e8"; g.fillText("REC", 24, 185); }
});
const camMainTex = () => ctex("cctvMain", 512, 384, (g) => {
  g.fillStyle = "#121a1e"; g.fillRect(0, 0, 512, 384);
  g.fillStyle = "#3e4a52"; g.fillRect(0, 250, 512, 134); g.fillStyle = "#26323a"; g.fillRect(120, 60, 280, 150);
  g.fillStyle = "#58646c"; for (let s = 0; s < 3; s++) g.fillRect(130, 100 + s * 40, 260, 4);
  for (let i = 0; i < 14; i++) { g.fillStyle = i === 7 ? "#ffef7a" : "#7affa8"; g.fillRect(140 + i * 18, 76 + (i % 3) * 40, 8, 22); }
  // the drone, tilted, hitting the shelf; green spray and falling glass
  g.save(); g.translate(300, 120); g.rotate(0.35); g.fillStyle = "#111"; g.fillRect(-40, -6, 80, 12); g.fillRect(-56, -10, 26, 4); g.fillRect(30, -10, 26, 4); g.fillStyle = "#ff3030"; g.fillRect(-4, -2, 8, 4); g.restore();
  g.fillStyle = "rgba(122,255,168,0.9)"; for (let i = 0; i < 40; i++) { const a = Math.PI * 0.2 + (i / 40) * Math.PI * 0.6, d = 20 + (i * 37) % 90; g.beginPath(); g.arc(270 + Math.cos(a) * d, 150 + Math.sin(a) * d, 3 + (i % 3), 0, 7); g.fill(); }
  g.fillStyle = "#cfe8f0"; for (let i = 0; i < 12; i++) g.fillRect(230 + (i * 23) % 90, 190 + (i * 41) % 60, 6, 3);
  g.strokeStyle = "#ff4040"; g.lineWidth = 4; g.strokeRect(225, 70, 130, 120);
  g.globalAlpha = 0.25; g.fillStyle = "#000"; for (let y = 0; y < 384; y += 3) g.fillRect(0, y, 512, 1); g.globalAlpha = 1;
  g.fillStyle = "#e8f4e8"; g.font = "700 24px 'DejaVu Sans Mono', monospace"; g.fillText("CAM 03 - LAB 3", 14, 32); g.fillText("10:41:58", 380, 32);
  g.fillStyle = "#ff3030"; g.fillText("● REC", 14, 368);
});
const tvTex = () => ctex("tvNews", 512, 288, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 288); gr.addColorStop(0, "#8ab4d8"); gr.addColorStop(1, "#d8e8f0"); g.fillStyle = gr; g.fillRect(0, 0, 512, 288);
  g.fillStyle = "#e8ecee"; g.fillRect(120, 70, 280, 140); g.fillStyle = "#2f5f84"; for (let x = 130; x < 400; x += 34) g.fillRect(x, 80, 26, 120);
  g.fillStyle = "#14202a"; g.fillRect(200, 52, 120, 22); helixLogo(g, 214, 63, 20);
  g.fillStyle = "rgba(90,200,120,0.55)"; for (let i = 0; i < 8; i++) { g.beginPath(); g.arc(160 + i * 30, 70 - (i % 3) * 14, 26, 0, 7); g.fill(); }
  g.fillStyle = "#c81e1e"; g.fillRect(0, 206, 512, 44); g.fillStyle = "#ffffff"; g.font = "800 26px 'DejaVu Sans', sans-serif"; g.fillText("BREAKING: OUTBREAK AT HELIX LABS", 14, 238);
  g.fillStyle = "#101418"; g.fillRect(0, 250, 512, 38); g.fillStyle = "#f2c230"; g.font = "700 18px 'DejaVu Sans', sans-serif"; g.fillText("CITY IN LOCKDOWN  •  STAY INSIDE  •  DO NOT APPROACH THE INFECTED", 10, 275);
  g.fillStyle = "#c81e1e"; g.fillRect(420, 14, 76, 30); g.fillStyle = "#fff"; g.font = "800 20px 'DejaVu Sans', sans-serif"; g.fillText("LIVE", 434, 37);
});
const dnaScreen = () => ctex("dnaScr", 256, 160, (g) => {
  g.fillStyle = "#0c1a24"; g.fillRect(0, 0, 256, 160); helixLogo(g, 60, 80, 120);
  g.fillStyle = "#7affa8"; g.font = "700 13px 'DejaVu Sans Mono', monospace"; ["Z-30 SEQUENCE", "MUTATION: 97%", "STABLE: NO", "DAY 30 >> AIRBORNE"].forEach((s, i) => g.fillText(s, 110, 40 + i * 22));
  g.fillStyle = "#ff4040"; g.fillRect(110, 124, 120, 10);
});
const boardTex = () => ctex("whiteboard", 512, 256, (g) => {
  g.fillStyle = "#f6f8f8"; g.fillRect(0, 0, 512, 256); g.strokeStyle = "#2a3a8a"; g.fillStyle = "#2a3a8a"; g.font = "700 28px 'DejaVu Sans', sans-serif";
  g.fillText("Z-30 TRIALS", 20, 40); g.font = "22px 'DejaVu Sans', sans-serif"; g.fillText("subject 7: aggressive (!!)", 20, 80); g.fillText("incubation: 2-6 h", 20, 112); g.fillText("cure = 5 parts?", 20, 144);
  g.fillStyle = "#c81e1e"; g.font = "800 30px 'DejaVu Sans', sans-serif"; g.fillText("DO NOT OPEN", 300, 220); g.lineWidth = 4; g.strokeStyle = "#c81e1e"; g.strokeRect(290, 186, 210, 48);
  g.strokeStyle = "#2a3a8a"; g.lineWidth = 3; g.beginPath(); g.moveTo(320, 60); g.lineTo(380, 110); g.lineTo(450, 70); g.lineTo(480, 130); g.stroke();
});
const homeBack = () => ctex("duskBack", 1024, 512, (g, r) => {
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, "#3a3a7a"); gr.addColorStop(0.5, "#d8705a"); gr.addColorStop(1, "#f4b070"); g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 14; i++) { const x = i * 76 + r() * 30, h = 140 + r() * 240; g.fillStyle = "#2a2440"; g.fillRect(x, 512 - h, 66, h); g.fillStyle = "#f6d890"; for (let k = 0; k < 10; k++) if (r() < 0.35) g.fillRect(x + 8 + (k % 3) * 18, 512 - h + 16 + Math.floor(k / 3) * 30, 10, 14); }
  g.fillStyle = "rgba(90,200,120,0.45)"; g.beginPath(); g.ellipse(700, 330, 140, 50, 0, 0, 7); g.fill();
  g.fillStyle = "rgba(40,30,30,0.6)"; for (let i = 0; i < 3; i++) { g.beginPath(); g.ellipse(200 + i * 300, 260 - i * 30, 60, 160, 0.2, 0, 7); g.fill(); }
});

const BLD_COLS = ["#c8ccd4", "#a8b4c0", "#d8cfc0", "#8a9aaa", "#b8a898", "#9aa8a0"];

type ShotLook = { hemi: string; hemiI: number; sun: string; sunI: number; a?: [V3, string, number]; b?: [V3, string, number]; alarm?: boolean; dim?: number };

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private pA = new THREE.PointLight("#ffffff", 0, 0, 2); private pB = new THREE.PointLight("#ffffff", 0, 0, 2);
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private sunCache = new Map<number, THREE.Vector3>();
  private cloudMaps: Record<"day" | "golden" | "night", THREE.Texture[]>;
  private clouds: THREE.Mesh[] = [];
  private rigs: Blocky[] = [];
  private panelMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.25, 1.3, 1.35) });
  private beaconMat = new THREE.MeshBasicMaterial({ color: "#5a1010" });
  private vialMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.45, 2.2, 0.8) });
  private spillMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.35, 1.7, 0.55), transparent: true, opacity: 0.92, depthWrite: false });
  private screens = new THREE.Group(); private after = new THREE.Group(); private before = new THREE.Group();
  private mist = new THREE.Group(); private beaconGlow = new THREE.Group();
  private panels: THREE.Mesh[] = []; private black = new THREE.Color(0, 0, 0);
  private ductWall!: THREE.Mesh; private ventGrate!: THREE.Group; private phone!: THREE.Group; private ductTop!: THREE.Mesh;
  private drone = new THREE.Group(); private rotors: THREE.Mesh[] = [];
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();

  constructor(kit: Kit, shadowSize = 2048) {
    void kit;
    const R = this.root;
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() },
        c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() }, stars: { value: 0 } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; uniform float stars; varying vec3 vP;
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
    this.cloudMaps = { day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)), golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)), night: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.night.cloud)) };
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 + 0.3, d = 620 + (i % 3) * 60;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 130 + (i % 4) * 30; m.position.set(Math.cos(a) * d, 90 + (i % 4) * 40, Math.sin(a) * d); m.scale.set(w, w / 2, 1);
      m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }

    const b = new Batch();
    const uvBox = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, tile = 2) => boxGeo(V(x0, y0, z0), V(x1, y1, z1), tile);
    const quad = (x0: number, x1: number, z0: number, z1: number, u: number, v: number, y = 0) => {
      const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, y, (z0 + z1) / 2);
      const uv = g.attributes.uv as THREE.BufferAttribute; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) * u, uv.getY(k) * v); return g;
    };
    const C = (key: string, col: string) => lam("c" + key, () => ({ color: col }));
    const white = C("White", "#eef0f2"), grey = C("Grey", "#8a9098"), dark = C("Dark", "#2a2e34"), steel = C("Steel", "#b8c0c8"), black = C("Black", "#16181c");
    const green = C("Green", "#2ecc71"), yellow = C("Yellow", "#f2c230"), red = C("Red", "#c8302c"), wood = lam("cWood", () => ({ map: plankTex("w", "#9a6a44") }));
    const plane = (tex: THREE.Texture, w: number, h: number, p: V3, ry = 0, basic = false, grp: THREE.Object3D = R) => {
      const tint = tex === glassTex() ? 0.42 : 1;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), basic ? new THREE.MeshBasicMaterial({ map: tex, toneMapped: true, color: new THREE.Color(tint, tint, tint) }) : twoTone(new THREE.MeshLambertMaterial({ map: tex, transparent: true, alphaTest: 0.05 })));
      m.position.set(...p); m.rotation.y = ry; m.receiveShadow = !basic; grp.add(m); return m;
    };
    const ceiling = (x0: number, z0: number, x1: number, z1: number, y: number, matl: THREE.Material) => { const m = new THREE.Mesh(boxGeo(V(x0, y, z0), V(x1, y + 0.15, z1), 2, true), matl); m.castShadow = false; m.receiveShadow = false; R.add(m); };
    const decal = (kind: "splat" | "smear" | "hand" | "pool", k: number, w: number, p: V3, o: { flat?: boolean; ry?: number; rot?: number } = {}) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w), twoTone(new THREE.MeshLambertMaterial({ map: splatTex(k, kind), transparent: true, alphaTest: 0.1, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })));
      m.position.set(...p); if (o.flat) { m.rotation.set(-Math.PI / 2, 0, o.rot ?? 0); } else { m.rotation.set(0, o.ry ?? 0, o.rot ?? 0); } m.receiveShadow = true; this.after.add(m); return m;
    };

    // =============== EXTERIOR: the Helix Labs campus on a city street ===============
    b.add(quad(-400, 400, -400, 400, 90, 90, -0.02), lam("eGrass", () => ({ map: grassReal() })));
    b.add(quad(-60, 60, -1, 5, 30, 3, 0.0), lam("eAsph", () => ({ map: asphaltTex() })));
    for (let x = -58; x < 58; x += 4) b.add(quad(x, x + 2, 1.9, 2.1, 1, 1, 0.01), white); // lane dashes
    b.add(quad(-60, 60, -14, -1, 30, 6, 0.02), lam("ePave", () => ({ map: tileTex("pave", "#c8c4bc", "rgba(90,86,80,0.5)", 4) })));
    b.add(quad(-60, 60, 5, 8, 30, 1.5, 0.02), lam("ePave", () => ({ map: tileTex("pave", "#c8c4bc", "rgba(90,86,80,0.5)", 4) })));
    b.add(uvBox(-60, 0, -1.15, 60, 0.14, -0.95, 1), grey); b.add(uvBox(-60, 0, 4.95, 60, 0.14, 5.15, 1), grey); // kerbs
    { // the main block: white frame, glass curtain wall, entrance canopy, the sign; a taller tower wing
      const [hx, , hz] = HELIX, fz = hz + 8;
      b.add(uvBox(hx - 16, 0, hz - 8, hx + 16, 12, fz, 3), lam("eWhiteW", () => ({ color: "#e8eaec" })));
      plane(glassTex(), 26, 9, [hx - 1, 6.6, fz + 0.03], 0, true);
      for (let x = -13; x <= 11; x += 4) b.add(uvBox(hx + x - 0.15, 2.1, fz, hx + x + 0.15, 11.2, fz + 0.25, 1), white); // mullion fins
      b.add(uvBox(hx - 16.2, 11.8, hz - 8.2, hx + 16.2, 12.4, fz + 0.2, 2), grey); // roof edge
      b.add(uvBox(hx - 5, 3.0, fz, hx + 5, 3.3, fz + 3.4, 2), white); // canopy
      for (const sx of [-4.6, 4.6]) b.add(new THREE.CylinderGeometry(0.12, 0.12, 3.0, 10).translate(hx + sx, 1.5, fz + 3.1), steel);
      plane(glassTex(), 6, 2.9, [hx, 1.45, fz + 0.06], 0, true);
      b.add(uvBox(hx - 0.05, 0, fz + 0.04, hx + 0.05, 2.9, fz + 0.12, 1), steel);
      for (let i = 0; i < 3; i++) b.add(uvBox(hx - 4 - i * 0.3, 0, fz + 0.6 + i * 0.35, hx + 4 + i * 0.3, 0.16 * (3 - i), fz + 0.95 + i * 0.35, 1), grey);
      plane(helixSign(), 8, 2, [hx, 4.4, fz + 3.42], 0, true);
      b.add(uvBox(hx + 10, 0, hz - 6, hx + 19, 21, hz + 4, 3), lam("eTower", () => ({ map: towerTex(9, "#d8dde2") })));
      plane(glassTex(), 9, 18, [hx + 14.5, 11, hz + 4.03], 0, true);
      for (const [x, z, w] of [[-10, -20, 3], [-4, -22, 2.4], [4, -21, 3.4]] as const) b.add(uvBox(hx + x, 12.4, z - 1, hx + x + w, 13.6, z + 1, 1), steel);
      b.add(new THREE.CylinderGeometry(0.08, 0.08, 6, 6).translate(hx + 16, 24, hz - 1), steel);
      for (let i = 0; i < 3; i++) { const x = hx - 12 + i * 1.6; b.add(new THREE.CylinderGeometry(0.06, 0.06, 7, 8).translate(x, 3.5, fz + 4.5), steel); b.add(new THREE.PlaneGeometry(1.4, 0.8).translate(x + 0.72, 6.4, fz + 4.5), lam("eFlag" + i, () => ({ color: ["#2ecc71", "#f4f6f8", "#2f5f84"][i], side: THREE.DoubleSide }))); }
      // planters with trees, benches, a guard booth with a barrier, bike rack, bollards, lamp posts
      for (const x of [-12, -7, 7, 12]) { b.add(uvBox(x - 0.8, 0, -7.6, x + 0.8, 0.6, -6.0, 1), grey); b.add(new THREE.CylinderGeometry(0.12, 0.16, 2.4, 8).translate(x, 1.6, -6.8), lam("eBark", () => ({ map: barkReal() }))); b.add(new THREE.IcosahedronGeometry(1.2, 1).translate(x, 3.4, -6.8), lam("eLeaf", () => ({ map: leavesReal(1), color: "#6aa65a" }))); }
      for (const x of [-9.5, 9.5]) { b.add(uvBox(x - 1, 0.42, -4.4, x + 1, 0.5, -4.0, 1), wood); for (const sx of [-0.8, 0.8]) b.add(uvBox(x + sx - 0.06, 0, -4.35, x + sx + 0.06, 0.45, -4.05, 1), dark); }
      b.add(uvBox(-19, 0, -4, -16.6, 2.6, -1.8, 1), white); plane(glassTex(), 2.2, 1.0, [-17.8, 1.7, -1.78], 0, true); b.add(uvBox(-19.2, 2.6, -4.2, -16.4, 2.8, -1.6, 1), green);
      b.add(new THREE.BoxGeometry(5, 0.14, 0.14).translate(-13.6, 1.0, -1.5), lam("eBar", () => ({ color: "#e83a3a" })));
      for (let x = -40; x <= 40; x += 13) { b.add(new THREE.CylinderGeometry(0.08, 0.1, 5, 8).translate(x, 2.5, -1.4), dark); b.add(uvBox(x - 0.1, 4.9, -1.4, x + 0.1, 5.0, -0.2, 1), dark); b.add(uvBox(x - 0.25, 4.75, -0.5, x + 0.25, 4.9, -0.1, 1), this.panelMat as unknown as THREE.Material); }
      for (let x = 2; x < 6; x += 0.6) b.add(new THREE.TorusGeometry(0.32, 0.03, 6, 14, Math.PI).translate(x, 0.02, -2.4), steel);
      // the yellow school bus at the kerb
      const [bx, , bz] = BUS, busY = lam("eBus", () => ({ color: "#f2b81a" }));
      b.add(new RoundedBoxGeometry(11, 2.6, 2.6, 3, 0.25).translate(bx, 1.75, bz), busY);
      b.add(uvBox(bx - 5.5, 0.35, bz - 1.32, bx + 5.5, 0.62, bz + 1.32, 1), black);
      for (let i = 0; i < 8; i++) for (const s of [-1, 1]) b.add(uvBox(bx - 4.6 + i * 1.2, 2.0, bz + s * 1.31 - 0.02, bx - 3.7 + i * 1.2, 2.75, bz + s * 1.31 + 0.02, 1), lam("eBusWin", () => ({ color: "#26343e" })));
      b.add(uvBox(bx + 5.48, 1.9, bz - 1.1, bx + 5.52, 2.8, bz + 1.1, 1), lam("eBusWin", () => ({ color: "#26343e" })));
      for (const s of [-1, 1]) b.add(uvBox(bx - 5.5, 1.35, bz + s * 1.31 - 0.02, bx + 5.5, 1.5, bz + s * 1.31 + 0.02, 1), black);
      for (const wx of [-3.6, 3.4]) for (const s of [-1, 1]) b.add(new THREE.CylinderGeometry(0.55, 0.55, 0.4, 16).rotateX(Math.PI / 2).translate(bx + wx, 0.55, bz + s * 1.2), black);
      plane(textSign("bus", "SCHOOL BUS", "#f2b81a", "#111111", 512, 96, 64), 3.6, 0.6, [bx - 1, 3.25, bz - 1.33], Math.PI, true);
      b.add(uvBox(bx + 5.5, 0.6, bz - 1.2, bx + 5.7, 0.9, bz + 1.2, 1), black);
      // city skyline all round
      for (let i = 0; i < 46; i++) { const a = i * 2.39996, d = 80 + (i % 7) * 18, x = Math.cos(a) * d, z = Math.sin(a) * d - 20, w = 10 + (i % 4) * 4, h = 18 + ((i * 37) % 50);
        if (Math.abs(x) < 30 && z > -40 && z < 20) continue;
        b.add(uvBox(x - w / 2, 0, z - w / 2, x + w / 2, h, z + w / 2, 0), lam("eTw" + (i % 6), () => ({ map: towerTex(i % 6, BLD_COLS[i % 6]) }))); }
      for (let i = 0; i < 9; i++) { const x = -40 + i * 10, h = 9 + (i % 3) * 4; if (Math.abs(x) < 8) continue; b.add(uvBox(x - 4, 0, 9, x + 4, h, 17, 0), lam("eTw" + (i % 6), () => ({ map: towerTex(i % 6, BLD_COLS[i % 6]) }))); }
      void hz;
    }

    // =============== SET: the lab corridor (along -z) ===============
    {
      const [cx, , cz] = COR, z0 = cz + 2, z1 = cz + 2 - COR_L, W = COR_W, H = COR_H;
      const floor = lam("iFloor", () => ({ map: tileTex("floor", "#c8ccd0", "rgba(80,88,96,0.45)", 4) })), wall = lam("iPanel", () => ({ map: panelTex() }));
      b.add(uvBox(cx - W - 0.2, -0.1, z1, cx + W + 0.2, 0.0, z0 + 6, 1.2), floor);
      b.add(uvBox(cx - W - 0.2, 0, z1, cx - W, H, z0 + 6, 2.2), wall); b.add(uvBox(cx + W, 0, z1, cx + W + 0.2, H, z0 + 6, 2.2), wall);
      ceiling(cx - W - 0.2, z1, cx + W + 0.2, z0 + 6, H, C("Ceil", "#dfe2e4"));
      for (let z = z0 + 4; z > z1; z -= 3) { const m = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.04, 1.6).translate(cx, H - 0.02, z), this.panelMat); R.add(m); this.panels.push(m); beamUnder(m, cx, H - 0.04, z, H - 0.1); }
      // doors left and right with a wire-glass window and a sign; biohazard, extinguisher, notice board, clock, beacons
      const labels = ["LAB 1", "LAB 2", "LAB 3", "STORAGE", "LAB 4", "COLD ROOM", "LAB 5", "SERVER"];
      for (let i = 0; i < 8; i++) {
        const s = i % 2 ? 1 : -1, z = z0 - 3 - Math.floor(i / 2) * 6 - (s > 0 ? 2.2 : 0), x = cx + s * (W - 0.02);
        b.add(uvBox(x - (s > 0 ? 0.06 : 0), 0, z - 0.6, x + (s > 0 ? 0 : 0.06), 2.3, z + 0.6, 1), C("Door", "#4a6a8a"));
        b.add(uvBox(x - s * 0.04 - 0.02, 1.25, z - 0.25, x - s * 0.04 + 0.02, 1.85, z + 0.25, 1), C("DoorGl", "#9ec6d8"));
        b.add(uvBox(x - s * 0.07 - 0.02, 1.0, z + 0.38, x - s * 0.07 + 0.02, 1.08, z + 0.5, 1), steel);
        plane(textSign("door" + i, labels[i], "#14202a", "#f4f8f6", 384, 96, 48), 0.8, 0.2, [x - s * 0.05, 2.5, z], s > 0 ? -Math.PI / 2 : Math.PI / 2, true);
        if (i % 3 === 0) plane(bioSign(), 0.36, 0.36, [x - s * 0.05, 1.55, z + 0.95], s > 0 ? -Math.PI / 2 : Math.PI / 2);
      }
      for (const z of [z0 - 6, z0 - 18]) { b.add(new THREE.CylinderGeometry(0.1, 0.1, 0.5, 12).translate(cx - W + 0.14, 0.8, z), red); b.add(uvBox(cx - W, 1.2, z - 0.2, cx - W + 0.04, 1.5, z + 0.2, 1), textSign("fire", "FIRE", "#c8302c", "#fff", 256, 128, 64) ? lam("iFireS", () => ({ map: textSign("fire", "FIRE", "#c8302c", "#fff", 256, 128, 64) })) : red); }
      b.add(uvBox(cx + W - 0.03, 1.1, z0 - 10.6, cx + W, 1.9, z0 - 9.2, 1), C("Cork", "#b8925a"));
      for (let k = 0; k < 5; k++) b.add(uvBox(cx + W - 0.04, 1.2 + (k % 2) * 0.3, z0 - 10.4 + k * 0.24, cx + W - 0.03, 1.45 + (k % 2) * 0.3, z0 - 10.22 + k * 0.24, 1), C("Paper" + (k % 3), ["#f6f6ee", "#f2e6a0", "#e8f0f8"][k % 3]));
      b.add(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 20).rotateZ(Math.PI / 2).translate(cx - W + 0.03, 2.55, z0 - 12), white);
      b.add(uvBox(cx + W - 0.4, 0, z0 - 15, cx + W, 1.1, z0 - 14.6, 1), C("Cooler", "#d8e0e8")); b.add(new THREE.CylinderGeometry(0.15, 0.15, 0.4, 12).translate(cx + W - 0.2, 1.3, z0 - 14.8), C("CoolW", "#8ac8f0"));
      for (let z = z0 - 2; z > z1; z -= 6) for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2).translate(cx + s * (W - 0.15), H - 0.5, z), this.beaconMat); R.add(m);
        const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: new THREE.Color(3, 0.3, 0.2), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); gl.position.set(cx + s * (W - 0.18), H - 0.45, z); gl.scale.setScalar(1.3); gl.layers.set(NOINK); this.beaconGlow.add(gl); }
      // the glass double doors at the far end
      b.add(uvBox(cx - W, 0, z1 + 0.1, cx + W, 0.1, z1 + 0.2, 1), steel); plane(glassTex(), W * 2, 2.6, [cx, 1.3, z1 + 0.15], 0, true);
      // the outbreak: blood smears and hand prints on the walls, pools and drag trails on the floor
      decal("hand", 1, 0.45, [cx - W + 0.02, 1.4, z0 - 8.4], { ry: Math.PI / 2, rot: 0.2 }); decal("hand", 2, 0.42, [cx - W + 0.02, 1.1, z0 - 8.9], { ry: Math.PI / 2, rot: -0.3 });
      decal("smear", 1, 1.4, [cx + W - 0.02, 1.1, z0 - 12.5], { ry: -Math.PI / 2 }); decal("splat", 3, 1.2, [cx - W + 0.02, 1.7, z0 - 15], { ry: Math.PI / 2 });
      decal("pool", 1, 1.8, [cx + 0.6, 0.012, z0 - 13.5], { flat: true }); decal("smear", 4, 2.2, [cx - 0.3, 0.014, z0 - 16], { flat: true, rot: 1.4 }); decal("splat", 6, 1.2, [cx - 0.8, 0.016, z0 - 9], { flat: true });
      decal("hand", 4, 0.4, [cx + W - 0.02, 1.25, z0 - 17.4], { ry: -Math.PI / 2, rot: 0.5 }); decal("splat", 8, 1.0, [cx + W - 0.02, 2.0, z0 - 6.5], { ry: -Math.PI / 2 });
      for (let i = 0; i < 9; i++) { const pp = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.3).rotateX(-Math.PI / 2).rotateY(i * 1.3), twoTone(new THREE.MeshLambertMaterial({ color: "#f6f6ee" }))); pp.position.set(cx - 1 + (i * 0.37) % 2, 0.02, z0 - 10 - i * 0.7); this.after.add(pp); }
    }

    // =============== SET: LAB 3 ===============
    {
      const [lx, , lz] = LAB, W = 6, D = 5, H = 3.3;
      const floor = lam("lFloor", () => ({ map: tileTex("lfloor", "#d4dadc", "rgba(80,90,96,0.4)", 4) })), wall = lam("iPanel", () => ({ map: panelTex() }));
      b.add(uvBox(lx - W, -0.1, lz - D, lx + W, 0, lz + D, 1.2), floor);
      b.add(uvBox(lx - W - 0.2, 0, lz - D - 0.2, lx + W + 0.2, H, lz - D, 2.2), wall);
      b.add(uvBox(lx - W - 0.2, 0, lz - D, lx - W, H, lz + D, 2.2), wall); b.add(uvBox(lx + W, 0, lz - D, lx + W + 0.2, H, lz + D, 2.2), wall);
      b.add(uvBox(lx - W, 0, lz + D, lx + W, H, lz + D + 0.2, 2.2), wall);
      ceiling(lx - W - 0.2, lz - D - 0.2, lx + W + 0.2, lz + D + 0.2, H, C("Ceil", "#dfe2e4"));
      for (const [x, z] of [[-3, -2], [0, -2], [3, -2], [-3, 2], [0, 2], [3, 2]] as const) { const m = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.04, 0.9).translate(lx + x, H - 0.02, lz + z), this.panelMat); R.add(m); this.panels.push(m); beamUnder(m, lx + x, H - 0.04, lz + z, H - 0.1); }
      // two island benches with microscopes, racks of coloured tubes, beakers, monitors with the DNA screen
      const bench = (x: number, z: number) => {
        b.add(uvBox(x - 2.0, 0, z - 0.6, x + 2.0, 0.85, z + 0.6, 1), C("Cab", "#dfe4e8")); b.add(uvBox(x - 2.05, 0.85, z - 0.65, x + 2.05, 0.92, z + 0.65, 1), black);
        for (let k = 0; k < 4; k++) b.add(uvBox(x - 1.9 + k * 1, 0.1, z + 0.6, x - 1.0 + k * 1, 0.8, z + 0.61, 1), C("CabD", "#c8d0d6"));
        b.add(uvBox(x - 1.6, 0.92, z - 0.15, x - 1.3, 0.96, z + 0.15, 1), dark); b.add(new THREE.CylinderGeometry(0.04, 0.04, 0.4, 8).translate(x - 1.45, 1.15, z - 0.05), dark); b.add(new THREE.CylinderGeometry(0.05, 0.03, 0.2, 10).rotateX(0.5).translate(x - 1.45, 1.38, z + 0.05), dark);
        for (let k = 0; k < 6; k++) b.add(new THREE.CylinderGeometry(0.025, 0.025, 0.16, 8).translate(x - 0.5 + k * 0.07, 1.02, z + 0.2), C("Tube" + (k % 4), ["#e83a3a", "#3a8ae8", "#f2c230", "#9a4ae8"][k % 4]));
        b.add(uvBox(x - 0.56, 0.92, z + 0.12, x - 0.06, 0.96, z + 0.28, 1), steel);
        for (const [dx, h, c] of [[0.3, 0.2, "#8ad8f0"], [0.55, 0.14, "#f0a8d8"], [0.75, 0.24, "#a8f0b0"]] as const) b.add(new THREE.CylinderGeometry(0.07, 0.08, h, 12).translate(x + dx, 0.92 + h / 2, z - 0.2), lam("lBk" + c, () => ({ color: c, transparent: true, opacity: 0.75 })));
        b.add(uvBox(x + 1.1, 0.92, z - 0.1, x + 1.7, 1.32, z - 0.06, 1), black); plane(dnaScreen(), 0.56, 0.36, [x + 1.4, 1.12, z - 0.05], 0, true); b.add(uvBox(x + 1.37, 0.92, z - 0.12, x + 1.43, 0.98, z - 0.04, 1), black);
      };
      bench(lx - 2.2, lz + 0.4); bench(lx + 2.6, lz + 0.4);
      for (const x of [lx - 3.4, lx + 1.4]) { b.add(new THREE.CylinderGeometry(0.22, 0.22, 0.06, 14).translate(x, 0.7, lz + 1.5), dark); b.add(new THREE.CylinderGeometry(0.03, 0.03, 0.65, 6).translate(x, 0.35, lz + 1.5), steel); }
      // the vial cabinet on the back wall: steel frame, glass doors, four shelves of glowing green vials, Z-30 in the middle
      const [kx, , kz] = CAB;
      b.add(uvBox(kx - 1.3, 0, kz - 0.4, kx + 1.3, 2.4, kz - 0.36, 1), C("CabBack", "#2a3238"));
      for (const sx of [-1.3, 1.3]) b.add(uvBox(kx + sx - 0.05, 0, kz - 0.4, kx + sx + 0.05, 2.4, kz + 0.25, 1), steel);
      b.add(uvBox(kx - 1.35, 2.4, kz - 0.4, kx + 1.35, 2.5, kz + 0.25, 1), steel); b.add(uvBox(kx - 1.35, 0, kz - 0.4, kx + 1.35, 0.5, kz + 0.25, 1), steel);
      for (let s = 0; s < 4; s++) {
        const y = 0.75 + s * 0.45; b.add(uvBox(kx - 1.25, y - 0.02, kz - 0.36, kx + 1.25, y, kz + 0.2, 1), C("Shelf", "#9aa4ac"));
        for (let k = 0; k < 12; k++) { if (s === 2 && k === 6) continue; const x = kx - 1.1 + k * 0.2; const m = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.2, 10).translate(x, y + 0.12, kz - 0.05), this.vialMat); R.add(m); b.add(new THREE.CylinderGeometry(0.04, 0.04, 0.04, 10).translate(x, y + 0.24, kz - 0.05), s % 2 ? red : C("Cap", "#e8e8e8")); }
      }
      const z30 = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.3, 14).translate(kx + 0.1, 1.82, kz - 0.02), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 3.0, 0.6) })); this.before.add(z30);
      plane(textSign("z30", "Z-30", "#f2c230", "#111", 256, 128, 80), 0.16, 0.08, [kx + 0.1, 1.78, kz + 0.045], 0, true, this.before);
      const vg = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: new THREE.Color(0.25, 1.1, 0.4), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); vg.position.set(kx, 1.4, kz + 0.1); vg.scale.set(3.4, 2.4, 1); vg.layers.set(NOINK); R.add(vg);
      const glass = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 1.9).translate(kx, 1.45, kz + 0.24), new THREE.MeshBasicMaterial({ color: "#cfe8f4", transparent: true, opacity: 0.16, depthWrite: false })); glass.layers.set(NOINK); this.before.add(glass);
      b.add(uvBox(kx - 0.03, 0.5, kz + 0.2, kx + 0.03, 2.4, kz + 0.26, 1), steel);
      plane(bioSign(), 0.5, 0.5, [kx, 2.78, kz - 0.36], 0); plane(textSign("bh", "BIOHAZARD  LEVEL 4", "#f2c230", "#111", 512, 96, 44), 1.6, 0.3, [kx, 3.1, kz - 0.36], 0, true);
      // the vent grate high on the back wall (where the drone came in), fume hood, fridge, whiteboard, hazard tape
      const [vx, vy, vz] = VENT_IN;
      b.add(uvBox(vx - 0.55, vy - 0.4, vz - 0.02, vx + 0.55, vy + 0.4, vz + 0.04, 1), black);
      for (let k = 0; k < 6; k++) b.add(uvBox(vx - 0.5, vy - 0.34 + k * 0.13, vz + 0.02, vx + 0.5, vy - 0.3 + k * 0.13, vz + 0.1, 1), steel);
      b.add(uvBox(lx - W + 0.05, 0, lz - D + 0.05, lx - W + 1.6, 2.4, lz - D + 1.0, 1), C("Hood", "#d8dee2")); plane(glassTex(), 1.4, 0.8, [lx - W + 0.83, 1.5, lz - D + 1.02], 0, true);
      b.add(uvBox(lx + W - 1.2, 0, lz - D + 0.05, lx + W - 0.05, 2.1, lz - D + 0.9, 1), C("Fridge", "#e8ecee")); plane(textSign("fr", "SAMPLES  -80°C", "#2f5f84", "#fff", 384, 96, 40), 0.9, 0.22, [lx + W - 0.62, 1.7, lz - D + 0.91], 0, true);
      plane(boardTex(), 2.2, 1.1, [lx - W + 0.03, 1.7, lz + 0.8], Math.PI / 2);
      for (let k = 0; k < 10; k++) b.add(uvBox(lx - 2 + k * 0.4, 0.002, lz - 3.5, lx - 1.8 + k * 0.4, 0.008, lz - 3.4, 1), k % 2 ? yellow : black);
      for (const s of [-1, 1]) plane(bioSign(), 0.4, 0.4, [lx + s * (W - 0.02), 1.8, lz - 1.5], s > 0 ? -Math.PI / 2 : Math.PI / 2);
      b.add(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 20).rotateX(Math.PI / 2).translate(lx + 2, 2.6, lz - D + 0.03), white);
      // AFTER: glass shards and the broken vial, the green spill and its mist, blood on the bench and the back wall, a knocked chair, papers
      const shardM = new THREE.MeshBasicMaterial({ color: "#dff2fa", side: THREE.DoubleSide, transparent: true, opacity: 0.8 });
      for (let i = 0; i < 40; i++) { const g = new THREE.BufferGeometry(); const s = 0.04 + ((i * 37) % 10) / 100; g.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0, s, 0, s * 0.3, s * 0.2, 0, s * 1.1], 3)); const m = new THREE.Mesh(g, shardM); m.position.set(kx - 1.2 + ((i * 0.53) % 2.4), 0.012, kz + 0.4 + ((i * 0.37) % 1.4)); m.rotation.y = i; m.layers.set(NOINK); this.after.add(m); }
      const spill = new THREE.Mesh(new THREE.CircleGeometry(1, 28).rotateX(-Math.PI / 2), this.spillMat); spill.scale.set(1.1, 1, 0.7); spill.position.set(kx + 0.2, 0.015, kz + 0.9); spill.layers.set(NOINK); this.after.add(spill);
      for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.CircleGeometry(0.2 + (i % 3) * 0.08, 14).rotateX(-Math.PI / 2), this.spillMat); m.position.set(kx - 0.6 + i * 0.35, 0.016, kz + 1.7 + (i % 2) * 0.3); m.layers.set(NOINK); this.after.add(m); }
      for (let i = 0; i < 7; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: new THREE.Color(0.25, 0.9, 0.35), transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending })); sp.userData = { x: kx - 0.8 + i * 0.3, z: kz + 0.9 + (i % 3) * 0.2, k: i }; sp.layers.set(NOINK); this.mist.add(sp); }
      decal("splat", 11, 1.3, [kx + 1.9, 1.5, kz - 0.36], {}); decal("smear", 12, 1.2, [kx - 2.1, 1.2, kz - 0.36], {}); decal("pool", 13, 1.6, [lx - 0.6, 0.013, lz - 1.5], { flat: true });
      decal("hand", 14, 0.4, [lx - 2.2 + 1.2, 0.93, lz + 0.4], { flat: true, rot: 0.6 }); decal("splat", 15, 0.9, [lx - 2.2 - 0.6, 0.931, lz + 0.4], { flat: true });
      const ch = new THREE.Group(); ch.add(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.06, 14), twoTone(new THREE.MeshLambertMaterial({ color: "#2a2e34" }))));
      ch.position.set(lx - 0.6, 0.22, lz - 2.3); ch.rotation.z = 1.4; this.after.add(ch);
      for (let i = 0; i < 12; i++) { const pp = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.3).rotateX(-Math.PI / 2).rotateY(i * 1.1), twoTone(new THREE.MeshLambertMaterial({ color: i % 4 ? "#f6f6ee" : "#f2e6a0" }))); pp.position.set(lx - 2 + (i * 0.61) % 3.5, 0.02 + i * 0.0005, lz - 2.8 + (i * 0.43) % 2); this.after.add(pp); }
    }

    // =============== SET: the air duct (square, along -z, a slatted grate at the +z end) ===============
    {
      const [dx, , dz] = DUCT, h = 0.95, w = 0.5, mt = lam("dMetal", () => ({ map: metalTex() }));
      b.add(uvBox(dx - w - 0.05, -0.05, dz - 12, dx + w + 0.05, 0, dz + 2.6, 1.0), mt);
      b.add(uvBox(dx - w - 0.05, 0, dz - 12, dx - w, h, dz + 2.6, 1.0), mt); this.ductWall = new THREE.Mesh(boxGeo(V(dx + w, 0, dz - 12), V(dx + w + 0.05, h, dz + 2.6), 1.0), mt); this.ductWall.receiveShadow = true; R.add(this.ductWall);
      this.ductTop = new THREE.Mesh(boxGeo(V(dx - w - 0.05, h, dz - 12), V(dx + w + 0.05, h + 0.15, dz + 2.6), 1.0, true), mt); this.ductTop.castShadow = false; R.add(this.ductTop);
      // slatted floor grates: light comes up through the slats
      for (const z of [dz - 1.6, dz - 6.4]) { b.add(uvBox(dx - 0.36, 0.0, z - 0.36, dx + 0.36, 0.01, z + 0.36, 1), black); for (let k = 0; k < 6; k++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.012, 0.06).translate(dx, 0.008, z - 0.3 + k * 0.12), this.panelMat); R.add(m); } }
      // the grate at the end, glowing from the lab beyond
      b.add(uvBox(dx - w, 0, dz + 2.5, dx + w, h, dz + 2.55, 1), black);
      for (let k = 0; k < 7; k++) R.add(new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.05, 0.02).translate(dx, 0.12 + k * 0.12, dz + 2.48), this.panelMat));
      // cobwebs, dust, a lost screw
      for (let i = 0; i < 18; i++) b.add(new THREE.SphereGeometry(0.03 + (i % 3) * 0.015, 6, 4).scale(1, 0.3, 1).translate(dx - 0.4 + (i * 0.17) % 0.8, 0.01, dz - 9 + i * 0.55), C("Dust", "#6a6e72"));
    }

    // =============== SET: the security room (monitor wall on -z) ===============
    {
      const [sx, , sz] = SEC, W = 3.2, D = 2.6, H = 2.9, wall = C("SecWall", "#5a6470");
      b.add(uvBox(sx - W, -0.1, sz - D, sx + W, 0, sz + D + 2, 1.2), lam("sFloor", () => ({ map: tileTex("sfloor", "#5a5e66", "rgba(30,32,36,0.6)", 4) })));
      b.add(uvBox(sx - W - 0.2, 0, sz - D - 0.2, sx + W + 0.2, H, sz - D, 2), wall); b.add(uvBox(sx - W - 0.2, 0, sz - D, sx - W, H, sz + D + 2, 2), wall); b.add(uvBox(sx + W, 0, sz - D, sx + W + 0.2, H, sz + D + 2, 2), wall);
      ceiling(sx - W - 0.2, sz - D - 0.2, sx + W + 0.2, sz + D + 2, H, C("CeilD", "#4a5058"));
      b.add(uvBox(sx - 2.6, 0.95, sz - D + 0.02, sx + 2.6, 2.75, sz - D + 0.12, 1), black);
      for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { if (r < 2 && (c === 1 || c === 2)) continue; plane(cctvTex(r * 4 + c), 1.12, 0.52, [sx - 1.95 + c * 1.3, 2.42 - r * 0.6, sz - D + 0.13], 0, true, this.screens); }
      plane(camMainTex(), 2.5, 1.12, [sx, 2.12, sz - D + 0.13], 0, true, this.screens);
      b.add(uvBox(sx - 2.8, 0, sz - D + 0.3, sx + 2.8, 0.78, sz - D + 1.2, 1), C("Desk", "#3a3e46")); b.add(uvBox(sx - 2.85, 0.78, sz - D + 0.25, sx + 2.85, 0.83, sz - D + 1.25, 1), black);
      b.add(uvBox(sx - 0.5, 0.83, sz - D + 0.75, sx + 0.3, 0.86, sz - D + 1.0, 1), dark); b.add(new THREE.CylinderGeometry(0.05, 0.05, 0.12, 12).translate(sx + 0.8, 0.89, sz - D + 0.9), C("Mug", "#e8e8e8"));
      b.add(uvBox(sx - 1.4, 0.83, sz - D + 0.7, sx - 1.32, 1.05, sz - D + 0.78, 1), black); b.add(new THREE.CylinderGeometry(0.006, 0.006, 0.14, 4).translate(sx - 1.34, 1.12, sz - D + 0.74), black);
      b.add(new THREE.CylinderGeometry(0.25, 0.25, 0.08, 14).translate(sx + 0.6, 0.5, sz - D + 1.9), black); b.add(uvBox(sx + 0.36, 0.54, sz - D + 2.1, sx + 0.84, 1.1, sz - D + 2.16, 1), black);
      const scrGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: new THREE.Color(0.25, 0.4, 0.5), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); scrGlow.position.set(sx, 1.9, sz - D + 0.5); scrGlow.scale.set(7, 3, 1); scrGlow.layers.set(NOINK); R.add(scrGlow);
      decal("smear", 21, 1.0, [sx + 1.6, 0.81, sz - D + 0.9], { flat: true, rot: 0.3 }); decal("pool", 22, 1.4, [sx - 1.2, 0.012, sz + 0.2], { flat: true }); decal("hand", 23, 0.4, [sx + W - 0.02, 1.3, sz - 0.6], { ry: -Math.PI / 2 });
      R.add(this.screens);
    }

    // =============== SET: Ryan's living room (TV on the -z wall, window on +x) ===============
    {
      const [hx, , hz] = HOME, W = 3.4, D = 2.8, H = 2.8, wall = C("HomeWall", "#b89a7a");
      b.add(uvBox(hx - W, -0.1, hz - D, hx + W, 0, hz + D + 3, 1.2), lam("hFloor", () => ({ map: plankTex("h", "#8a5e3a") })));
      b.add(uvBox(hx - W - 0.2, 0, hz - D - 0.2, hx + W + 0.2, H, hz - D, 2), wall); b.add(uvBox(hx - W - 0.2, 0, hz - D, hx - W, H, hz + D + 3, 2), wall);
      const wx = hx + W, wz = hz - 0.6;
      b.add(uvBox(wx, 0, hz - D, wx + 0.2, 0.9, hz + D + 3, 2), wall); b.add(uvBox(wx, 2.3, hz - D, wx + 0.2, H, hz + D + 3, 2), wall);
      b.add(uvBox(wx, 0.9, hz - D, wx + 0.2, 2.3, wz - 1, 2), wall); b.add(uvBox(wx, 0.9, wz + 1, wx + 0.2, 2.3, hz + D + 3, 2), wall);
      for (const z of [wz - 1, wz, wz + 1]) b.add(uvBox(wx - 0.02, 0.9, z - 0.04, wx + 0.22, 2.3, z + 0.04, 1), white);
      b.add(uvBox(wx - 0.02, 1.58, wz - 1, wx + 0.22, 1.62, wz + 1, 1), white);
      const back = new THREE.Mesh(new THREE.PlaneGeometry(24, 12).rotateY(-Math.PI / 2).translate(wx + 6, 2.4, wz), new THREE.MeshBasicMaterial({ map: homeBack(), fog: false })); back.layers.set(NOINK); R.add(back);
      for (const s of [-1, 1]) b.add(uvBox(wx - 0.12, 0.6, wz + s * 1.25 - 0.25, wx - 0.08, 2.5, wz + s * 1.25 + 0.25, 1), C("Curtain", "#6a3a3a"));
      ceiling(hx - W - 0.2, hz - D - 0.2, hx + W + 0.2, hz + D + 3, H, C("CeilH", "#e8e0d4"));
      b.add(uvBox(hx - W - 0.2, 0, hz + D + 3, hx + W + 0.2, H, hz + D + 3.2, 2), wall); b.add(uvBox(hx - 0.6, 0, hz + D + 2.95, hx + 0.4, 2.1, hz + D + 3.0, 1), C("Door", "#4a6a8a"));
      // couch, coffee table with chips and soda, TV on a low cabinet, lamp, bookshelf, photo, plant, rug, wall clock
      const sofa = C("Sofa", "#3a5a7a");
      b.add(new RoundedBoxGeometry(2.6, 0.45, 0.95, 3, 0.08).translate(hx - 0.4, 0.3, hz + 1.2), sofa); b.add(new RoundedBoxGeometry(2.6, 0.75, 0.25, 3, 0.08).translate(hx - 0.4, 0.75, hz + 1.62), sofa);
      for (const s of [-1, 1]) b.add(new RoundedBoxGeometry(0.25, 0.6, 0.95, 3, 0.08).translate(hx - 0.4 + s * 1.38, 0.45, hz + 1.2), sofa);
      for (const s of [-1, 1]) b.add(new RoundedBoxGeometry(0.4, 0.38, 0.12, 3, 0.05).rotateX(-0.25).translate(hx - 0.4 + s * 0.8, 0.72, hz + 1.48), C("Cushion" + s, s > 0 ? "#e8b84a" : "#c8463a"));
      b.add(uvBox(hx - 1.2, 0.38, hz - 0.2, hx + 0.4, 0.44, hz + 0.4, 1), wood); for (const [x, z] of [[-1.1, -0.1], [0.3, -0.1], [-1.1, 0.3], [0.3, 0.3]] as const) b.add(uvBox(hx + x - 0.03, 0, hz + z - 0.03, hx + x + 0.03, 0.38, hz + z + 0.03, 1), dark);
      b.add(new THREE.CylinderGeometry(0.035, 0.035, 0.12, 10).translate(hx - 0.2, 0.5, hz + 0.1), red); b.add(uvBox(hx - 0.8, 0.44, hz, hx - 0.5, 0.6, hz + 0.08, 1), yellow);
      b.add(uvBox(hx - 1.8, 0, hz - D + 0.05, hx + 0.8, 0.5, hz - D + 0.5, 1), wood);
      b.add(uvBox(hx - 1.35, 0.55, hz - D + 0.2, hx + 0.35, 1.55, hz - D + 0.28, 1), black); b.add(uvBox(hx - 0.55, 0.5, hz - D + 0.15, hx - 0.45, 0.56, hz - D + 0.35, 1), black);
      plane(tvTex(), 1.6, 0.9, [hx - 0.5, 1.05, hz - D + 0.285], 0, true, this.screens);
      const tvGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: new THREE.Color(0.35, 0.4, 0.6), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); tvGlow.position.set(hx - 0.5, 1.05, hz - D + 0.5); tvGlow.scale.set(3.4, 2.2, 1); tvGlow.layers.set(NOINK); R.add(tvGlow);
      b.add(new THREE.CylinderGeometry(0.15, 0.2, 0.06, 14).translate(hx - 2.3, 0.03, hz + 1.5), dark); b.add(new THREE.CylinderGeometry(0.02, 0.02, 1.5, 6).translate(hx - 2.3, 0.8, hz + 1.5), dark);
      b.add(new THREE.CylinderGeometry(0.18, 0.26, 0.32, 16, 1, true).translate(hx - 2.3, 1.62, hz + 1.5), lam("hShade", () => ({ color: "#f4e2b8", side: THREE.DoubleSide })));
      b.add(uvBox(hx - W + 0.05, 0, hz - 1.6, hx - W + 0.45, 2.0, hz + 0.2, 1), wood);
      for (let s = 0; s < 4; s++) for (let k = 0; k < 7; k++) b.add(new THREE.BoxGeometry(0.28, 0.26 + (k % 3) * 0.04, 0.08).translate(hx - W + 0.25, 0.2 + s * 0.48 + (k % 3) * 0.02, hz - 1.45 + k * 0.2), C("Bk" + ((k + s) % 5), ["#c8302c", "#2f6f8a", "#f2c94c", "#3a6a4a", "#8a4ab0"][(k + s) % 5]));
      plane(textSign("photo", "MOM & RYAN", "#e8dcc0", "#3a2a1e", 384, 256, 44), 0.5, 0.34, [hx + 1.4, 1.75, hz - D + 0.02], 0);
      b.add(new THREE.CylinderGeometry(0.2, 0.16, 0.4, 12).translate(hx + 2.8, 0.2, hz - D + 0.5), C("Pot", "#b8642a")); b.add(new THREE.IcosahedronGeometry(0.42, 1).translate(hx + 2.8, 0.85, hz - D + 0.5), lam("eLeaf", () => ({ map: leavesReal(1), color: "#6aa65a" })));
      b.add(uvBox(hx - 2.2, 0.0, hz - 1.0, hx + 1.4, 0.012, hz + 2.0, 1), lam("hRug", () => ({ map: tileTex("rug", "#8a4a4a", "rgba(240,210,160,0.5)", 6) })));
      b.add(new THREE.CylinderGeometry(0.18, 0.18, 0.04, 20).rotateX(Math.PI / 2).translate(hx - 2.4, 2.1, hz - D + 0.02), white);
      R.add(this.screens);
    }

    // =============== the drone (Ryan's): body, 4 arms, spinning rotors, LEDs ===============
    {
      const bm = twoTone(new THREE.MeshLambertMaterial({ color: "#1c1e22" })), am = twoTone(new THREE.MeshLambertMaterial({ color: "#e83a3a" }));
      this.drone.add(new THREE.Mesh(new RoundedBoxGeometry(0.22, 0.07, 0.3, 2, 0.02), bm));
      for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
        const arm = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.02, 0.2).rotateY(Math.atan2(x, z)).translate(x * 0.1, 0.01, z * 0.12), am); this.drone.add(arm);
        const mot = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.04, 10).translate(x * 0.17, 0.03, z * 0.19), bm); this.drone.add(mot);
        const rot = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.004, 18), new THREE.MeshBasicMaterial({ color: "#9aa4ac", transparent: true, opacity: 0.4, depthWrite: false })); rot.position.set(x * 0.17, 0.055, z * 0.19); this.drone.add(rot); this.rotors.push(rot);
      }
      for (const [c, z] of [[new THREE.Color(3, 0.3, 0.2), 0.15], [new THREE.Color(0.3, 3, 0.5), -0.15]] as const) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.015, 8, 6), new THREE.MeshBasicMaterial({ color: c })); l.position.set(0, 0.0, z); this.drone.add(l); }
      this.drone.traverse((o) => { (o as THREE.Mesh).castShadow = true; });
      this.drone.visible = false; R.add(this.drone);
    }

    { // the corridor ceiling vent: a dark hole, its grate hanging open on one hinge
      const [vx, vy, vz] = COR_VENT;
      R.add(new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.02, 0.7).translate(vx, vy - 0.005, vz), new THREE.MeshBasicMaterial({ color: "#050607" })));
      b.add(uvBox(vx - 0.38, vy - 0.04, vz - 0.38, vx + 0.38, vy - 0.01, vz - 0.33, 1), steel); b.add(uvBox(vx - 0.38, vy - 0.04, vz + 0.33, vx + 0.38, vy - 0.01, vz + 0.38, 1), steel);
      const gr = new THREE.Group(); for (let k = 0; k < 6; k++) gr.add(new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.012, 0.05).translate(0, 0, 0.05 + k * 0.11), twoTone(new THREE.MeshLambertMaterial({ color: "#b8c0c8" }))));
      gr.position.set(vx, vy - 0.03, vz - 0.33); gr.rotation.x = 1.25; this.ventGrate = gr; R.add(gr);
    }
    { // Ryan's phone: black slab, the lock screen with the message
      const scr = ctex("phoneScr", 256, 512, (g) => {
        const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, "#1a2240"); gr.addColorStop(1, "#06080e"); g.fillStyle = gr; g.fillRect(0, 0, 256, 512);
        g.fillStyle = "#e8ecf4"; g.textAlign = "center"; g.font = "300 66px 'DejaVu Sans', sans-serif"; g.fillText("21:47", 128, 110); g.font = "16px 'DejaVu Sans', sans-serif"; g.fillText("Friday, Day 1", 128, 138);
        g.fillStyle = "rgba(235,240,250,0.92)"; g.beginPath(); g.roundRect(14, 190, 228, 110, 16); g.fill();
        g.fillStyle = "#2a2e38"; g.textAlign = "left"; g.font = "700 15px 'DejaVu Sans', sans-serif"; g.fillText("UNKNOWN NUMBER", 30, 220); g.font = "13px 'DejaVu Sans', sans-serif"; g.fillStyle = "#6a6e78"; g.fillText("now", 200, 220);
        g.fillStyle = "#14161c"; g.font = "700 22px 'DejaVu Sans', sans-serif"; g.fillText("Nice flying,", 30, 256); g.fillText("Ryan.", 30, 284);
        g.fillStyle = "rgba(255,255,255,0.5)"; g.beginPath(); g.roundRect(88, 486, 80, 6, 3); g.fill();
      });
      const ph = new THREE.Group(); ph.add(new THREE.Mesh(new RoundedBoxGeometry(0.085, 0.01, 0.17, 2, 0.006), twoTone(new THREE.MeshLambertMaterial({ color: "#121418" }))));
      const sm = new THREE.Mesh(new THREE.PlaneGeometry(0.077, 0.16).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: scr, color: new THREE.Color(1.15, 1.15, 1.15) })); sm.position.y = 0.0055; sm.rotation.y = Math.PI; ph.add(sm);
      ph.position.set(...PHONE); ph.rotation.set(-0.35, 0, 0); ph.visible = false; this.phone = ph; R.add(ph);
      const pg = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: new THREE.Color(0.25, 0.3, 0.45), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); pg.scale.setScalar(0.5); pg.position.y = 0.05; pg.layers.set(NOINK); ph.add(pg);
    }
    R.add(this.after, this.before, this.mist, this.beaconGlow);
    b.build(R);
  }

  private shotSun(id: number, s: ShotDef, L: LightPreset) {
    let v = this.sunCache.get(id);
    if (v) return v;
    let fx = 0, fz = 0;
    for (let f = s.a; f < s.b; f += 3) { const c = camAt(id, f), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1; fx += x / n; fz += z / n; }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const inside = INTERIOR.includes(s.id);
    const az = THREE.MathUtils.degToRad(SUN_SHOT[id]?.az ?? (inside ? 160 : L.az)), el = THREE.MathUtils.degToRad(SUN_SHOT[id]?.el ?? (inside ? 74 : L.el));
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az);
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
    this.sunCache.set(id, v);
    return v;
  }
  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  /** per-shot interior light: sky fill, the (overhead) sun, and two movable point lights */
  private look(id: number): ShotLook {
    const [cx, , cz] = COR, [lx, , lz] = LAB, [dx, , dz] = DUCT, [sx, , sz] = SEC, [hx, , hz] = HOME;
    switch (kindOf(id)) {
      case "cor": return { hemi: "#9ab0b8", hemiI: 0.5, sun: "#d8ecf0", sunI: 0.6, a: [[cx + 1.0, 2.5, cz - 4.2], "#cfeee8", 10], b: [[cx, 2.7, cz - 15], "#a8f0c8", 6], dim: 0.85 };
      case "lab": return { hemi: "#9ab0b8", hemiI: 0.5, sun: "#d8ecf0", sunI: 0.5, a: [[lx + 2.4, 2.9, lz + 0.4], "#cfeee8", 8], b: [[CAB[0], 1.4, CAB[2] + 1.0], "#7affa8", 7], dim: 0.75 };
      case "duct": return { hemi: "#6a7888", hemiI: 0.5, sun: "#ffffff", sunI: 0.0, a: [[dx, 0.7, dz + 1.2], "#ffe8c8", 5], b: [[dx, 0.8, dz - 2.6], "#c8dcff", 3.5] };
      case "labG": return { hemi: "#4a6050", hemiI: 0.45, sun: "#d8e8f0", sunI: 0.3, a: [[SPILL[0] + 0.4, 0.3, SPILL[2] + 1.4], "#5aff8a", 8], b: [[lx + 2.4, 2.9, lz + 0.4], "#cfeee8", 5], dim: 0.4 };
      case "labA": return { hemi: "#604850", hemiI: 0.45, sun: "#d8e8f0", sunI: 0.35, a: [[GUARD_DOWN[0] + 0.8, 0.4, GUARD_DOWN[2] + 1.2], "#5aff8a", 5], b: [[lx + 2, 2.8, lz + 1], "#ff2a1a", 10], alarm: true, dim: 0.35 };
      case "corA": return { hemi: "#5a4850", hemiI: 0.45, sun: "#d8e8f0", sunI: 0.3, a: [[cx, 2.6, cz - 13], "#ff2a1a", 10], b: [[cx + 0.7, 2.1, cz - 9], "#cfe0f8", 8], alarm: true, dim: 0.35 };
      case "sec": return { hemi: "#3a4a60", hemiI: 0.45, sun: "#8aa4c8", sunI: 0.3, a: [[sx, 1.9, sz - 1.2], "#8ac0ff", 13], b: [[sx + 1.5, 2.6, sz + 1], "#ff3a2a", 3] };
      case "home": return { hemi: "#5a5068", hemiI: 0.45, sun: "#ff9a60", sunI: 0.5, a: [[hx - 2.3, 1.7, hz + 1.8], "#ffb070", 3], b: [[hx - 0.5, 1.1, hz - 1.1], "#8ab0ff", 10] };
      default: return { hemi: "#8a96a0", hemiI: 1.4, sun: "#d8dce4", sunI: 2.4 };
    }
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], L = LIGHTS[s.light], night = s.light === "night";
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.05; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const K = LOOK[s.light], sunDir = this.shotSun(id, s, L), inside = INTERIOR.includes(id), Lk = this.look(id);
    const alarm = ALARM.includes(id), pulse = alarm ? 0.5 + 0.5 * Math.sin(t * 7) : 0;
    this.hemi.color.set(Lk.hemi); this.hemi.groundColor.set(inside ? "#3a3a40" : "#6a8a4a"); this.hemi.intensity = Lk.hemiI * (alarm ? 0.85 + 0.3 * pulse : 1);
    this.sun.color.set(Lk.sun); this.sun.intensity = Lk.sunI; this.sun.shadow.radius = 4; this.sun.shadow.blurSamples = 12;
    for (const [pl, q] of [[this.pA, Lk.a], [this.pB, Lk.b]] as const) {
      if (!q) { pl.intensity = 0; continue; }
      pl.position.set(...q[0]); pl.color.set(q[1]); pl.intensity = q[2] * (alarm && q[1] === "#ff2a1a" ? 0.3 + 1.0 * pulse : 1);
    }
    if (id === 12) this.pB.position.set(COR[0] + 0.6, 2.0, ryanRun((f - s.a) / FPS)[2] + 1.6); // the white key travels in front of Ryan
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
    const SKY = ["#9aa2a8", "#8a949c", "#78848e", "#687482", "#586474"]; // overcast, heavy
    SKY.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((dg) => THREE.MathUtils.degToRad(dg));
    su.e.value.set(e[1], e[2], e[3], e[4]); su.stars.value = 0;
    this.sky.position.copy(cam.position); this.sky.visible = !inside;
    this.ductTop.visible = kindOf(id) !== "duct"; // the duct shot is a cutaway from above
    untone("#94a0a4", this.fog.color); this.fog.near = 25; this.fog.far = 220;
    scene.fog = inside || CLEAR_SHOTS.includes(id) ? null : this.fog; scene.background = inside ? this.black : null; this.sun.castShadow = Lk.sunI > 0.3;
    for (let i = 0; i < this.clouds.length; i++) { const m = this.clouds[i]; m.visible = !inside; m.lookAt(cam.position.x, m.position.y, cam.position.z); (m.material as THREE.MeshBasicMaterial).map = this.cloudMaps.night[i % 4]; }
    // ceiling panels flicker in the alarm; red beacons pulse; the vials glow; the spill and mist breathe
    const buzz = Math.sin(t * 23) * Math.sin(t * 7.1) > 0.55 ? 0.35 : 1, flick = (Lk.dim ?? 1) * (alarm ? (Math.sin(t * 31) > 0.85 ? 0.5 : 1) : buzz);
    this.panelMat.color.setRGB(1.25 * flick, 1.32 * flick, 1.3 * flick);
    this.panels.forEach((m, i) => { m.visible = !(inside && (i % 3 === 1 || (alarm && i % 2 === 0))); });
    BEAM_MAT.color.setRGB(alarm ? 0.9 : 0.55, alarm ? 0.3 : 0.75, alarm ? 0.28 : 0.72); BEAM_MAT.opacity = 0.09 * flick / (Lk.dim ?? 1) * (Lk.dim ?? 1 > 0.5 ? 1 : 1.6);
    this.beaconMat.color.set(alarm ? new THREE.Color(3.2 * (0.25 + pulse), 0.25, 0.15) : new THREE.Color("#5a1010"));
    this.beaconGlow.visible = alarm; this.beaconGlow.children.forEach((g) => { (g as THREE.Sprite).material.opacity = 0.2 + 0.8 * pulse; });
    const after = AFTER.includes(id); this.after.visible = after; this.before.visible = !after; this.mist.visible = after;
    this.mist.children.forEach((sp) => { const { x, z, k } = sp.userData as { x: number; z: number; k: number }; const ph = (t * 0.25 + k / 7) % 1; sp.position.set(x + 0.2 * Math.sin(t + k), 0.1 + ph * 1.2, z); sp.scale.setScalar(0.6 + ph * 1.4); (sp as THREE.Sprite).material.opacity = 0.4 * (1 - ph); });
    this.spillMat.color.setRGB(0.35, 1.5 + 0.2 * Math.sin(t * 2), 0.55);
    // ---- cast + effects ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right, sun: sunDir });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    this.phone.visible = id === 17;
    this.drone.visible = !!st.drone;
    if (st.drone) { this.drone.position.set(...st.drone.p); this.drone.rotation.set(st.drone.pitch ?? 0.08, st.drone.yaw, st.drone.roll ?? 0); this.rotors.forEach((r, i) => { r.rotation.y = t * 60 + i; }); }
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
    void smooth; void clamp01; void night; void VENT_IN; void COR_H; void COR_L;
    return focus;
  }
}
export { smooth };
export type { V3 };
