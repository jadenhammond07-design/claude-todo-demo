// THE DAY THAT REFUSED TO END · Episode 2. Detailed painted plates (public/loop-ep1/*.png) + live characters.
// Sleep-paralysis scenes are FIRST PERSON (pov()): blanket, tunnel blur, eyelids, breathing, the figure in the corner.
import { W as WIDTH, H, INK, clamp, lerp, ease, rr, circ, line } from "./kit2d";
import { stick, SL } from "./stick";
import TL from "./lp2_tl.json";
type C = CanvasRenderingContext2D;
export type Beat = { s: number; draw: (c: C, t: number, f: number) => void; card?: boolean };
export type Cam = { k: "push" | "pull" | "punch" | "pan" | "still"; amt?: number; x?: number; y?: number; at?: number; dx?: number; shake?: number };
export type CBeat = Beat & { cam?: Cam; cut?: boolean };

/* ---------- timing ---------- */
const WS = (TL as any).words as { w: string; s: number; sec: number }[];
const TLS = (TL as any).timeline as any[];
const norm = (x: string) => x.toLowerCase().replace(/[^a-z0-9]/g, "");
export function W(sec: number, phrase: string, nth = 0): number {
  const ps = phrase.split(/\s+/).map(norm); let found = 0;
  for (let i = 0; i < WS.length; i++) { if (WS[i].sec !== sec) continue; let ok = true; for (let j = 0; j < ps.length; j++) { const x = WS[i + j]; if (!x || x.sec !== sec || norm(x.w) !== ps[j]) { ok = false; break; } } if (ok) { if (found === nth) return WS[i].s; found++; } }
  throw new Error(`phrase not found: [${sec}] ${phrase}`);
}
const S0 = (sec: number) => TLS.find((x) => x.sec === sec).start as number;
export function secAt(t: number) { let s = 0; for (const x of TLS) if (x.sec !== undefined && x.start - 0.3 <= t) s = x.sec; return s; }
export const DUR = (TL as any).duration as number;
const B = (s: number, draw: Beat["draw"], cam?: Cam): CBeat => ({ s, draw, cam });
const CUT = (s: number, draw: Beat["draw"], cam?: Cam): CBeat => ({ s, draw, cam, cut: true });
const P = (sec: number, ph: string, amt = 0.3, x = 960, y = 420, shake = 0): Cam => ({ k: "punch", at: W(sec, ph), amt, x, y, shake });

/* ---------- plates ---------- */
export const PLATES = ["street", "bedroom_day", "bedroom_night", "kitchen_day", "kitchen_night", "hallway", "classroom", "store", "pov", "corner", "cafeteria"];
export const IMG: Record<string, HTMLImageElement> = {};
function plate(c: C, n: string) { const im = IMG[n]; if (im && im.complete) c.drawImage(im, 0, 0, WIDTH, H); else { c.fillStyle = "#222"; c.fillRect(0, 0, WIDTH, H); } }

/* ---------- small helpers ---------- */
const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function dark(c: C, a: number) { if (a <= 0) return; c.save(); c.globalAlpha = clamp(a); c.fillStyle = "#000"; c.fillRect(0, 0, WIDTH, H); c.restore(); }
function vign(c: C, a = 0.5) { const v = c.createRadialGradient(960, 520, 300, 960, 540, 1100); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, `rgba(0,0,0,${a})`); c.fillStyle = v; c.fillRect(0, 0, WIDTH, H); }
function jolt(c: C, t: number, t0: number, amp = 26) { const k = t > t0 ? Math.exp(-(t - t0) * 6) : 0; if (k > 0.01) c.translate(Math.sin(t * 67) * amp * k, Math.cos(t * 59) * amp * k * 0.7); }
function flash(c: C, t: number, t0: number, col = "255,255,255", d = 0.12) { if (t > t0 && t < t0 + d) { c.save(); c.globalAlpha = 1 - (t - t0) / d; c.fillStyle = `rgb(${col})`; c.fillRect(0, 0, WIDTH, H); c.restore(); } }
function glitch(c: C, t: number, t0: number, d = 0.5, amp = 1) { if (t < t0 || t > t0 + d) return; const k = 1 - (t - t0) / d; const cv = c.canvas; c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
  for (let i = 0; i < 9; i++) { const y = Math.floor(rnd(i + Math.floor(t * 30)) * H), h = 20 + rnd(i * 3 + Math.floor(t * 30)) * 90, dx = (rnd(i * 7 + Math.floor(t * 30)) - 0.5) * 160 * k * amp; c.drawImage(cv, 0, y, WIDTH, h, dx, y, WIDTH, h); }
  c.globalCompositeOperation = "lighter"; c.fillStyle = `rgba(255,0,60,${0.12 * k})`; c.fillRect(6, 0, WIDTH, H); c.fillStyle = `rgba(0,220,255,${0.12 * k})`; c.fillRect(-6, 0, WIDTH, H); c.restore(); }
function glow(c: C, x: number, y: number, r: number, col: string, a: number) { c.save(); c.globalCompositeOperation = "screen"; const g = c.createRadialGradient(x, y, 2, x, y, r); g.addColorStop(0, col.replace("A", String(a))); g.addColorStop(1, col.replace("A", "0")); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); c.restore(); }
function txt(c: C, s: string, x: number, y: number, size: number, col = "#fff", font = "Inter, Arial", wgt = 900, a = 1) { c.save(); c.globalAlpha = a; c.fillStyle = col; c.font = `${wgt} ${size}px ${font}`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(s, x, y); c.restore(); }

/* ---------- cast ---------- */
const HH = 1.22;
/* lip sync: mouth opening per frame for each speaking character (from the voice track) */
const MOUTH = ((TL as any).mouth ?? {}) as Record<string, Record<string, number>>;
let NOW = 0; export function setNow(t: number) { NOW = t; }
const talkOf = (spk: string) => MOUTH[spk]?.[String(Math.round(NOW * 30))] ?? 0;
const SPK = new Map<SL, string>();
const person = (c: C, L: SL, p: any, x: number, fy: number, h = 520) => { const sp = SPK.get(L); stick(c, L, sp ? { talk: talkOf(sp), ...p } : p, x, fy, h * HH); };
const ETHAN: SL = { item: "hoodie", col: "#2f5fa8", hair: "#3a2614", pants: "#2a2e3a" };
const OTHER: SL = { ...ETHAN, stare: true };
const MOM: SL = { item: "cardigan", col: "#a8546a", tail: "#5a3a24", pants: "#3a3440" };
const LILY: SL = { item: "dress", col: "#f08ab0", tail: "#7a4a24" };
const MAYA: SL = { item: "jacket", col: "#d89a30", tail: "#1a120c", pants: "#2a3046" };
const RAIN: SL = { item: "jacket", col: "#f0c020", cap: "#e0b010", pants: "#2a2e36" };
const STUD: SL[] = [{ item: "shirt", col: "#5a7a9a", hair: "#111" }, { item: "jacket", col: "#7a6a4a", hair: "#5a3a1a" }, { item: "shirt", col: "#9a5ad8", tail: "#c0702a" }, { item: "shirt", col: "#3a8a5a", hair: "#2a1a10" }, { item: "hoodie", col: "#8a3a3a", tail: "#2a1a10" }];
const KID = 0.62;
SPK.set(ETHAN, "ETHAN"); SPK.set(MOM, "MOM"); SPK.set(LILY, "LILY"); SPK.set(MAYA, "MAYA");
function wk(t: number, t0: number, d: number, x0: number, x1: number, h: number, amp = 0.5) { const u = clamp((t - t0) / d), x = lerp(x0, x1, u), moving = t >= t0 && t < t0 + d; return { x, p: { walk: Math.abs(x - x0) / (0.07 * h * HH * amp), speed: moving ? amp : 0, flip: x1 < x0 } }; }
// (headphones removed at the user's request: no-op kept so calls stay harmless)
function phones(_c: C, _x: number, _fy: number, _h: number) { }
function ethan(c: C, x: number, fy: number, h: number, p: any, f: number, other = false) { person(c, other ? OTHER : ETHAN, { t: f, ...p }, x, fy, h); phones(c, x + (p.walk !== undefined && p.speed ? 0 : 0), fy, h); }
const cu = (c: C, L: SL, pose: any, x: number, y0: number, h: number) => person(c, L, pose, x, y0 + 0.895 * h * HH, h);

/* ---------- props ---------- */
function table(c: C, x: number, w: number, top = 830, col = "#6a4a32") { rr(c, x - w / 2, top, w, 26, 6, col, 5); rr(c, x - w / 2 + 20, top + 26, w - 40, H - top, 0, "#4a3424", 5); }
function digital(c: C, x: number, y: number, s: number, txt2: string, ring = 0, t = 0) { c.save(); c.translate(x + (ring ? Math.sin(t * 90) * 6 * s : 0), y); c.scale(s, s); rr(c, -170, -70, 340, 140, 26, "#16181e", 6); rr(c, -150, -52, 300, 104, 12, "#060708", 3); c.fillStyle = "#ff3030"; c.font = "700 92px 'Courier New', monospace"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(txt2, 0, 4); c.restore(); glow(c, x, y, 260 * s, "rgba(255,40,40,A)", 0.35); }
function phoneCU(c: C, t: number, mode: "calls" | "msg" | "photo" | "del" | "date", k = 1) { c.fillStyle = "#07080b"; c.fillRect(0, 0, WIDTH, H); glow(c, 960, 540, 700, "rgba(120,170,255,A)", 0.18);
  rr(c, 700, 40, 520, 1000, 60, "#14161c", 8); rr(c, 724, 70, 472, 940, 40, "#f4f5f7", 0); c.fillStyle = "#111"; c.font = "700 26px Inter, Arial"; c.textAlign = "center"; c.fillText("7:42", 960, 110);
  if (mode === "calls") { txt(c, "Recents", 960, 190, 44, "#111"); txt(c, "No recent calls", 960, 520, 34, "#8a8e98", "Inter, Arial", 600); }
  if (mode === "del") { txt(c, "Unknown", 960, 190, 40, "#111"); c.save(); c.globalAlpha = clamp(1 - k); rr(c, 760, 300, 380, 300, 26, "#d8dce4", 0); txt(c, "1 photo", 950, 450, 32, "#5a5e68", "Inter, Arial", 700); c.restore(); if (k > 0.3) { rr(c, 760, 640, 400, 90, 20, "#e5233a", 0); txt(c, "Photo deleted", 960, 686, 34, "#fff", "Inter, Arial", 800); } }
  if (mode === "date") { c.fillStyle = "#1a2440"; c.fillRect(724, 70, 472, 940); txt(c, "8:15", 960, 330, 130, "#fff", "Inter, Arial", 300); txt(c, "Tuesday, October 14", 960, 430, 38, "#fff", "Inter, Arial", 600); }
  if (mode === "msg") { txt(c, "Unknown", 960, 190, 40, "#111"); txt(c, "no caller ID", 960, 236, 24, "#8a8e98", "Inter, Arial", 600); if (k > 0) { c.save(); c.globalAlpha = clamp(k * 3); rr(c, 760, 300, 380, 300, 26, "#d8dce4", 0); txt(c, "1 photo", 950, 450, 32, "#5a5e68", "Inter, Arial", 700); c.restore(); } }
}
function sprinkler(c: C, t: number, x: number, y: number, s = 1) { c.save(); c.globalAlpha = 0.6; const a = Math.sin(t * 1.6) * 0.9; for (let i = 0; i < 12; i++) { const k = ((t * 1.2 + i / 12) % 1); const vx = Math.cos(-Math.PI / 2 + a) * 260 * s, vy = -180 * s; const px = x + vx * k, py = y + vy * k + 300 * s * k * k; circ(c, px, py, 3 * s, "rgba(220,240,255,.9)", 0); } c.restore(); }
function truck(c: C, x: number, gy: number, s: number) { c.save(); c.translate(x, gy); c.scale(s, s);
  rr(c, -420, -330, 560, 290, 6, "#e8e6e0", 6); c.fillStyle = "#c83a2a"; c.fillRect(-400, -200, 520, 30); txt(c, "FRESH BAKERY", -140, -250, 44, "#c83a2a");
  rr(c, 150, -240, 200, 200, 20, "#d8d6cf", 6); rr(c, 230, -220, 100, 80, 10, "#3a4a5a", 4); rr(c, 140, -60, 230, 30, 8, "#3a3a3a", 4);
  for (const wx of [-330, -200, 250]) { circ(c, wx, -20, 52, "#1a1a1e", 6); circ(c, wx, -20, 22, "#9a9aa2", 4); } c.restore(); }
function rainMan(c: C, f: number, x: number, fy: number, h: number, p: any, bag = false) { person(c, RAIN, { t: f, ...p }, x, fy, h); if (bag) { const hh = h * HH; rr(c, x + hh * 0.06, fy - hh * 0.5, hh * 0.13, hh * 0.15, 6, "#c8a878", 3); } }
function drawingCU(c: C, t: number) { c.fillStyle = "#2a2018"; c.fillRect(0, 0, WIDTH, H); c.save(); c.translate(960, 540); c.rotate(-0.04); rr(c, -560, -380, 1120, 760, 8, "#fbf8ee", 6);
  for (const [dx, sc] of [[-200, 1], [200, 1]] as [number, number][]) { c.save(); c.translate(dx, 0); c.strokeStyle = "#2a5ad8"; c.lineWidth = 10; c.lineCap = "round"; c.beginPath(); c.arc(0, -170, 56, 0, 7); c.stroke(); c.fillStyle = "#3a6ae8"; c.beginPath(); c.moveTo(-70, -100); c.lineTo(70, -100); c.lineTo(80, 80); c.lineTo(-80, 80); c.closePath(); c.fill(); c.beginPath(); c.moveTo(-30, 80); c.lineTo(-40, 230); c.moveTo(30, 80); c.lineTo(40, 230); c.stroke(); c.fillStyle = "#1a1a1a"; c.beginPath(); c.arc(-18, -175, 6, 0, 7); c.arc(18, -175, 6, 0, 7); c.fill(); c.restore(); }
  c.fillStyle = "#e85a8a"; c.font = "700 48px Comic Sans MS, Arial"; c.textAlign = "center"; c.fillText("ETHAN + ETHAN", 0, 320); c.restore(); }
function pillowCU(c: C, t: number) { plate(c, "bedroom_night"); c.save(); c.translate(960, 600); c.scale(2.6, 2.6); c.translate(-175, -670); c.drawImage(IMG.bedroom_night, 0, 0, WIDTH, H); c.restore(); c.save(); c.translate(960, 580); c.rotate(-0.25);
  c.strokeStyle = "#b8bcc4"; c.lineWidth = 12; c.beginPath(); c.arc(0, 0, 70, 0, 7); c.stroke(); c.strokeStyle = "#1a1c22"; c.lineWidth = 3; c.beginPath(); c.arc(0, 0, 77, 0, 7); c.stroke(); c.beginPath(); c.arc(0, 0, 63, 0, 7); c.stroke();
  const key = (ang: number, len: number, col: string) => { c.save(); c.rotate(ang); c.translate(0, 70); rr(c, -38, 0, 76, 70, 22, col, 5); circ(c, 0, 24, 13, "#2a2c34", 3); rr(c, -13, 66, 26, len, 4, col, 5); for (let i = 0; i < 4; i++) rr(c, 9, 90 + i * (len - 40) / 4, 18, 12, 2, col, 3); c.restore(); };
  key(0.35, 170, "#d9b35a"); key(-0.3, 150, "#c8ccd4"); key(0.95, 120, "#a8acb4"); c.restore(); glow(c, 960, 560, 400, "rgba(170,190,255,A)", 0.15); vign(c, 0.6); }
function backpackCU(c: C) { c.fillStyle = "#0c0e14"; c.fillRect(0, 0, WIDTH, H); rr(c, 660, 220, 600, 720, 120, "#4a4e58", 8); rr(c, 740, 560, 440, 300, 50, "#3e424c", 6); line(c, [[700, 330], [1220, 330]], "#c8c8cc", 8); rr(c, 1170, 316, 30, 54, 6, "#d8d8dc", 4); glow(c, 960, 500, 600, "rgba(140,160,220,A)", 0.12); vign(c, 0.7); }
function tv(c: C, t: number, x: number, y: number, s: number, f: number) { c.save(); c.translate(x, y); c.scale(s, s); rr(c, -200, -130, 400, 250, 14, "#111317", 6); c.save(); c.beginPath(); c.rect(-184, -114, 368, 218); c.clip(); const g = c.createLinearGradient(0, -114, 0, 104); g.addColorStop(0, "#2a5aa8"); g.addColorStop(1, "#1a3a78"); c.fillStyle = g; c.fillRect(-184, -114, 368, 218);
  c.fillStyle = "#4aa060"; c.beginPath(); c.moveTo(-20, -60); c.lineTo(140, -80); c.lineTo(170, 40); c.lineTo(10, 70); c.closePath(); c.fill(); circ(c, 80, -20, 26, "#ffd23a", 3); txt(c, "68°", 80, 40, 34, "#fff");
  stick(c, { item: "jacket", col: "#3a3e48", hair: "#222" }, { t: f, arms: "point", mood: "smile", talk: talkOf("TV") }, -110, 150, 220); c.restore(); c.restore(); glow(c, x, y, 320 * s, "rgba(120,170,255,A)", 0.25); }
function wallClock(c: C, x: number, y: number, r: number, t: number, frozen: number) { circ(c, x, y, r, "#fbfbf8", r * 0.08); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; line(c, [[x + Math.cos(a) * r * 0.78, y + Math.sin(a) * r * 0.78], [x + Math.cos(a) * r * 0.9, y + Math.sin(a) * r * 0.9]], INK, r * 0.05); }
  const sec = frozen >= 0 ? frozen : Math.floor(t); const sa = sec / 60 * Math.PI * 2 - Math.PI / 2; line(c, [[x, y], [x + Math.cos(-Math.PI / 2 + 0.5) * r * 0.5, y + Math.sin(-Math.PI / 2 + 0.5) * r * 0.5]], INK, r * 0.07); line(c, [[x, y], [x + Math.cos(-0.3) * r * 0.72, y + Math.sin(-0.3) * r * 0.72]], INK, r * 0.05); line(c, [[x, y], [x + Math.cos(sa) * r * 0.82, y + Math.sin(sa) * r * 0.82]], "#e5233a", r * 0.025); circ(c, x, y, r * 0.06, "#e5233a", 0); }
function doubleExposure(c: C, t: number, pl = "hallway", n = 1) { c.fillStyle = "#000"; c.fillRect(0, 0, WIDTH, H); c.save(); c.globalAlpha = 0.75; c.drawImage(IMG[pl], 0, 0, WIDTH, H); c.globalAlpha = 0.35; const o = 40 + Math.sin(t * 2) * 30; c.drawImage(IMG[pl], o, -o * 0.4, WIDTH, H); c.restore(); ethan(c, 820, 1040, 600, { mood: "worry" }, t * 30); for (let i = 1; i <= n; i++) { c.save(); c.globalAlpha = 0.35 / Math.sqrt(i); const oo = o * i * (i % 2 ? 1 : -1); ethan(c, 820 + oo, 1040 - Math.abs(oo) * 0.4, 600, { mood: "worry" }, t * 30 + i * 7); c.restore(); } vign(c, 0.6); }

/* ---------- the figure (seen in first person) ---------- */
const CX = 1180, FLOOR = 800, CEIL = 150;
const OFF: { a?: HTMLCanvasElement; b?: HTMLCanvasElement } = {};
function cv(k: "a" | "b") { if (!OFF[k]) { OFF[k] = document.createElement("canvas"); OFF[k]!.width = WIDTH; OFF[k]!.height = H; } const x = OFF[k]!; const g = x.getContext("2d")!; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, WIDTH, H); g.filter = "none"; g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; return { cnv: x, g }; }
type Fig = { wisps?: boolean; vis: number; arm?: "hang" | "door" | "me" | "two" | "clock"; armK?: number; shake?: number; lean?: number; twitch?: number };
function figPose(t: number, o: Fig) {
  const tw = o.twitch ?? 0, sh = o.shake ?? 0, ln = o.lean ?? 0;
  const jx = (rnd(Math.floor(t * 12)) - 0.5) * 3, bx = CX + jx;
  // shoulders uneven: left high, right dropped; whole upper body hunched forward under the ceiling
  const lS = [bx - 30, 250 + ln * 30], rS = [bx + 34, 292 + ln * 30], hipY = 470;
  // head: small, on a long neck bent forward and to the side, tilted at a wrong angle
  const jerk = rnd(Math.floor(t * 0.9)) > 0.8 ? (rnd(Math.floor(t * 9)) - 0.5) * 0.5 : 0;
  const hx = bx + 40 + ln * 40 + Math.sin(t * 0.7) * 22 * sh, hy = 246 + ln * 70 + tw * Math.sin(t * 37) * 3;
  const tilt = 1.05 + jerk + Math.sin(t * 0.7) * 0.25 * sh + tw * Math.sin(t * 40) * 0.08 - ln * 0.5;
  return { bx, lS, rS, hipY, hx, hy, tilt, ln };
}
function figureShape(g: C, t: number, o: Fig) {
  const P = figPose(t, o), { bx, lS, rS, hipY, hx, hy, tilt } = P;
  g.fillStyle = "#000"; g.strokeStyle = "#000"; g.lineCap = "round"; g.lineJoin = "round";
  // legs: very long and narrow; the right knee bends the wrong way
  g.lineWidth = 9; g.beginPath(); g.moveTo(bx - 10, hipY); g.lineTo(bx - 20, 640); g.lineTo(bx - 14, FLOOR); g.stroke();
  g.beginPath(); g.moveTo(bx + 12, hipY); g.lineTo(bx + 40, 628); g.lineTo(bx + 22, FLOOR); g.stroke();
  g.lineWidth = 6; g.beginPath(); g.moveTo(bx - 14, FLOOR); g.lineTo(bx - 52, FLOOR + 4); g.stroke(); g.beginPath(); g.moveTo(bx + 22, FLOOR); g.lineTo(bx + 60, FLOOR + 8); g.stroke();
  // knee joints, bony
  g.beginPath(); g.arc(bx - 20, 640, 7, 0, 7); g.fill(); g.beginPath(); g.arc(bx + 40, 628, 7, 0, 7); g.fill();
  // torso: thin, crooked, hunched; spine bumps on the back
  g.beginPath(); g.moveTo(lS[0] - 8, lS[1]); g.quadraticCurveTo(bx - 34, 330, bx - 22, 400); g.quadraticCurveTo(bx - 10, 440, bx - 14, hipY); g.lineTo(bx + 16, hipY); g.quadraticCurveTo(bx + 30, 400, rS[0] + 6, rS[1]); g.quadraticCurveTo(bx + 10, 240, lS[0] - 8, lS[1]); g.fill();
  for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(bx - 30 + i * 2, 280 + i * 30, 6, 0, 7); g.fill(); }
  // shoulder points
  g.beginPath(); g.moveTo(lS[0] - 16, lS[1] + 6); g.lineTo(lS[0] - 4, lS[1] - 20); g.lineTo(lS[0] + 14, lS[1]); g.fill();
  g.beginPath(); g.moveTo(rS[0] - 10, rS[1] - 2); g.lineTo(rS[0] + 6, rS[1] - 14); g.lineTo(rS[0] + 18, rS[1] + 8); g.fill();
  // long thin neck bending forward
  g.lineWidth = 12; g.beginPath(); g.moveTo(bx - 2, 266); g.quadraticCurveTo(bx + 14, 222, hx - 6, hy - 4); g.stroke(); g.beginPath(); g.arc(bx - 20, 262, 22, 0, 7); g.fill(); g.beginPath(); g.arc(bx - 4, 250, 16, 0, 7); g.fill();
  // small irregular head (lumpy, not round)
  g.save(); g.translate(hx, hy); g.rotate(tilt); g.beginPath();
  const n = 11; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2, rr2 = 21 * (0.82 + rnd(i * 3.7) * 0.36) * (i % 5 === 2 ? 1.18 : 1); const px = Math.cos(a) * rr2 * 0.85, py = Math.sin(a) * rr2 * 1.25; i ? g.lineTo(px, py) : g.moveTo(px, py); } g.closePath(); g.fill(); g.restore();
  // arms: very long, thin, elbows sharp, fingers long
  const arm = (S: number[], ex: number, ey: number, wx: number, wy: number, fl = 64, fing: number[] = [-2, -1, 0, 1, 2], spread = 0.13) => { g.lineWidth = 7; g.beginPath(); g.moveTo(S[0], S[1]); g.lineTo(ex, ey); g.lineTo(wx, wy); g.stroke(); g.beginPath(); g.arc(ex, ey, 5, 0, 7); g.fill(); const ang = Math.atan2(wy - ey, wx - ex); g.lineWidth = 3.2; for (const i of fing) { const a2 = ang + i * spread; g.beginPath(); g.moveTo(wx, wy); g.quadraticCurveTo(wx + Math.cos(a2) * fl * 0.55, wy + Math.sin(a2) * fl * 0.55, wx + Math.cos(a2 + 0.2) * fl * (i === 0 ? 1.25 : 1), wy + Math.sin(a2 + 0.2) * fl * (i === 0 ? 1.25 : 1)); g.stroke(); } };
  arm(lS, bx - 66, 450, bx - 58, 700);
  const k = clamp(o.armK ?? 0);
  if (o.arm === "door") arm(rS, lerp(bx + 70, bx + 170, k), lerp(480, 320, k), lerp(bx + 60, bx + 340, k), lerp(735, 330, k), 64 + 40 * k);
  else if (o.arm === "me") { arm(rS, lerp(bx + 70, bx - 30, k), lerp(480, 470, k), lerp(bx + 60, bx - 240, k), lerp(735, 615, k), 64 + 90 * k); }
  else if (o.arm === "two") { arm(rS, lerp(bx + 70, bx + 150, k), lerp(480, 390, k), lerp(bx + 60, bx + 130, k), lerp(735, 270, k), 64 + 46 * k, k > 0.5 ? [-1.6, 1.6] : [-2, -1, 0, 1, 2], k > 0.5 ? 0.16 : 0.13); if (k > 0.5) { g.lineWidth = 6; g.beginPath(); g.arc(bx + 130, 278, 12, 0, 7); g.fill(); } }
  else if (o.arm === "clock") arm(rS, lerp(bx + 70, bx - 70, k), lerp(480, 420, k), lerp(bx + 60, bx - 210, k), lerp(735, 540, k), 64 + 110 * k, [-1, 0, 1], 0.1);
  else arm(rS, bx + 70, 480, bx + 60, 735);
  if (!o.wisps) return;
  for (let i = 0; i < 22; i++) { const yy = 230 + rnd(i * 5.3) * 560, side = i % 2 ? 1 : -1, ph = (t * 0.25 + rnd(i)) % 1; const x0 = bx + side * 26; g.globalAlpha = 0.85 * (1 - ph); g.lineWidth = 3 + rnd(i * 2) * 5; g.beginPath(); g.moveTo(x0, yy); g.bezierCurveTo(x0 + side * 30 * ph + Math.sin(t + i) * 10, yy - 40 * ph, x0 + side * 70 * ph, yy - 90 * ph, x0 + side * (50 + 60 * ph), yy - 140 * ph); g.stroke(); } g.globalAlpha = 1;
}
function figEyes(c: C, t: number, o: Fig) {
  const P = figPose(t, o); const blink = (t % 5.3) < 0.12 ? 0.15 : 1;
  c.save(); c.translate(P.hx, P.hy); c.rotate(P.tilt - Math.PI / 2);
  for (const [ex, er] of [[-7, 2.6], [7, 2.0]] as [number, number][]) { const x = ex, y = 2; glow(c, x, y, 7, "rgba(230,240,255,A)", 0.3 * o.vis); c.fillStyle = `rgba(255,255,255,${o.vis})`; c.beginPath(); c.ellipse(x, y, er, er * blink, 0, 0, 7); c.fill(); }
  c.restore();
}
function figure(c: C, t: number, o: Fig) {
  if (o.vis <= 0.01) return;
  const A = cv("a"); figureShape(A.g, t, { ...o, wisps: true });
  // smoke halo: the whole shape (with wisps) heavily blurred, so it bleeds into the dark
  c.save(); c.globalAlpha = 0.8 * o.vis; c.filter = "blur(18px)"; c.drawImage(A.cnv, 0, 0); c.filter = "blur(7px)"; c.globalAlpha = 0.7 * o.vis; c.drawImage(A.cnv, 0, 0); c.restore();
  const Bd = cv("b"); figureShape(Bd.g, t, { ...o, wisps: false });
  c.save(); c.filter = "blur(2px)"; c.globalAlpha = o.vis; c.drawImage(Bd.cnv, 0, 0); c.restore();
  // faint cold moonlight on its left edge only
  const R2 = cv("a"); R2.g.drawImage(Bd.cnv, -3, 0); R2.g.globalCompositeOperation = "destination-out"; R2.g.drawImage(Bd.cnv, 0, 0); R2.g.globalCompositeOperation = "source-in"; R2.g.fillStyle = "rgb(110,140,220)"; R2.g.fillRect(0, 0, WIDTH, H);
  c.save(); c.globalAlpha = 0.3 * o.vis; c.filter = "blur(1px)"; c.drawImage(R2.cnv, 0, 0); c.restore();
  figEyes(c, t, o);
}
/* first-person frame: plate, figure, nightstand clock, blanket, breathing; then screen-space eye effects */
type Pov = Fig & { near?: number; clock?: string; lids?: number; blur?: number; struggle?: number; door?: number };
function pov(c: C, t: number, o: Pov) {
  const br = Math.sin(t * 1.9);
  c.save(); c.translate(960, 540); c.scale(1 + 0.006 * br, 1 + 0.006 * br); c.translate(-960, -540 + br * 3);
  if ((o.struggle ?? 0) > 0) c.translate(Math.sin(t * 31) * 4 * o.struggle!, Math.cos(t * 27) * 3 * o.struggle!);
  plate(c, "pov"); c.save(); c.globalCompositeOperation = "screen"; c.fillStyle = "rgba(40,55,90,.22)"; c.fillRect(-100, -100, WIDTH + 200, H + 200); c.restore();
  if (o.door) { c.save(); c.globalAlpha = 0.9; c.fillStyle = "#000"; c.beginPath(); c.moveTo(1460, 220); c.lineTo(1460 + 60 * o.door, 210); c.lineTo(1460 + 60 * o.door, 828); c.lineTo(1460, 820); c.closePath(); c.fill(); c.restore(); }
  if (o.vis > 0.01) { const gl = c.createRadialGradient(CX, 430, 40, CX, 430, 420); gl.addColorStop(0, `rgba(80,100,160,${0.28 * o.vis})`); gl.addColorStop(1, 'rgba(80,100,160,0)'); c.fillStyle = gl; c.fillRect(CX - 450, 0, 900, 900); }
  { const nr = clamp(o.near ?? 0), s2 = 1 + 0.15 * nr; c.save(); c.translate(lerp(CX, 930, nr), lerp(FLOOR, 967, nr)); c.scale(s2, s2); c.translate(-CX, -FLOOR); figure(c, t, o); c.restore(); }
  // clock on the nightstand
  rr(c, 150, 790, 210, 70, 14, "#0e0f12", 4); c.fillStyle = "#ff2a2a"; c.font = "700 50px 'Courier New', monospace"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(o.clock ?? "11:59", 255, 827); glow(c, 255, 827, 200, "rgba(255,30,30,A)", 0.3);
  // blanket over the body, rising with each breath
  const by = 930 - br * 8; const g = c.createLinearGradient(0, by - 80, 0, H); g.addColorStop(0, "#1a2440"); g.addColorStop(1, "#06080e"); c.fillStyle = g; c.beginPath(); c.moveTo(-40, H + 40); c.lineTo(-40, by + 60); c.bezierCurveTo(400, by + 10, 700, by - 40, 960, by - 70); c.bezierCurveTo(1200, by - 40, 1500, by + 20, 1960, by + 80); c.lineTo(1960, H + 40); c.closePath(); c.fill();
  c.strokeStyle = "rgba(0,0,0,.6)"; c.lineWidth = 4; for (let i = 0; i < 7; i++) { c.beginPath(); c.moveTo(200 + i * 230, by + 40 + (i % 2) * 20); c.quadraticCurveTo(260 + i * 230, by + 120, 230 + i * 230, H); c.stroke(); }
  c.strokeStyle = "rgba(140,170,230,.18)"; c.lineWidth = 3; c.beginPath(); c.moveTo(-40, by + 60); c.bezierCurveTo(400, by + 10, 700, by - 40, 960, by - 70); c.stroke();
  c.restore();
  povFx(c, t, o);
}
function povFx(c: C, t: number, o: Pov) {
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
  // tunnel vision: blurred, darker edges
  const A = cv("a"); A.g.filter = `blur(${o.blur ?? 9}px)`; A.g.drawImage(c.canvas, 0, 0, c.canvas.width, c.canvas.height, 0, 0, WIDTH, H); A.g.filter = "none"; A.g.globalCompositeOperation = "destination-in"; const m = A.g.createRadialGradient(960, 520, 240, 960, 540, 980); m.addColorStop(0, "rgba(0,0,0,0)"); m.addColorStop(1, "rgba(0,0,0,1)"); A.g.fillStyle = m; A.g.fillRect(0, 0, WIDTH, H);
  c.drawImage(A.cnv, 0, 0, c.canvas.width, c.canvas.height); c.scale(c.canvas.width / WIDTH, c.canvas.height / H);
  vign(c, 0.85);
  // grain
  for (let i = 0; i < 260; i++) { const x = rnd(i * 3.1 + Math.floor(t * 24)) * WIDTH, y = rnd(i * 7.7 + Math.floor(t * 24) * 1.3) * H; c.fillStyle = `rgba(200,210,255,${0.05 + rnd(i) * 0.05})`; c.fillRect(x, y, 2, 2); }
  // eyelids: soft curved top and bottom
  const lid = clamp(o.lids ?? 0.12); const top = lid * 560, bot = lid * 560; c.fillStyle = "#000";
  c.beginPath(); c.moveTo(0, 0); c.lineTo(WIDTH, 0); c.lineTo(WIDTH, top); c.quadraticCurveTo(960, top + 140 * (1 - lid) + 40, 0, top); c.closePath(); c.fill();
  c.beginPath(); c.moveTo(0, H); c.lineTo(WIDTH, H); c.lineTo(WIDTH, H - bot); c.quadraticCurveTo(960, H - bot - 100 * (1 - lid) - 30, 0, H - bot); c.closePath(); c.fill();
  c.restore();
}
// natural blinks inside a POV beat: returns lid amount
function lids(t: number, base = 0.12, blinks: number[] = []) { let l = base + 0.03 * Math.sin(t * 0.9); for (const b of blinks) { const d = t - b; if (d > 0 && d < 0.35) l = Math.max(l, Math.sin(d / 0.35 * Math.PI)); } return l; }

/* ---------- scenes ---------- */
const RF = 980; // feet line in the rooms
function bedroomDay(c: C, t: number, f: number, p: any = {}) { plate(c, "bedroom_day"); ethan(c, p.x ?? 980, RF, 520, { mood: p.mood ?? "smile", arms: p.arms, armK: p.armK }, f); }
function kitchen(c: C, t: number, f: number, o: { ethanX?: number; ethanP?: any; flip?: number; night?: boolean; lily?: any; mom?: any } = {}) {
  plate(c, o.night ? "kitchen_night" : "kitchen_day");
  if (!o.night) { // pancakes on the stove, steam
    c.save(); c.globalAlpha = 0.35; for (let i = 0; i < 5; i++) { const y = 560 - ((t * 40 + i * 30) % 150); circ(c, 1215 + Math.sin(t * 2 + i) * 10, y, 10 + i * 2, "rgba(255,255,255,.6)", 0); } c.restore(); }
  const momX = o.night ? 1340 : 1200; person(c, MOM, { t: f, mood: "smile", arms: o.night ? undefined : "hold", armK: o.night ? 0 : 0.6, flip: !o.night, ...o.mom }, momX, RF, 520);
  if (o.night) tv(c, t, 520, 520, 0.6, f);
  person(c, LILY, { t: f + 7, mood: "smile", ...o.lily }, 760, RF, 520 * KID);
  if (o.ethanX !== undefined) ethan(c, o.ethanX, RF, 520, { mood: "smile", ...o.ethanP }, f);
  table(c, o.night ? 980 : 700, o.night ? 1100 : 620);
  if (!o.night) { rr(c, 640, 812, 130, 20, 4, "#fbf8ee", 3); line(c, [[660, 818], [700, 816]], "#2a5ad8", 4); }
  else { [700, 980, 1260].forEach((x) => { c.beginPath(); c.ellipse(x, 826, 70, 12, 0, 0, 7); c.fillStyle = "#f4f2ec"; c.fill(); c.lineWidth = 3; c.strokeStyle = INK; c.stroke(); }); }
}
const SY = 945, FY = 640; // street: near and far sidewalk feet
function street(c: C, t: number, f: number, o: { me?: { x: number; p: any }; other?: number; truckX?: number; dim?: number; other_h?: number } = {}) {
  plate(c, "street"); sprinkler(c, t, 640, 600, 1); sprinkler(c, t + 0.5, 1560, 604, 0.9);
  if (o.other !== undefined) { c.save(); c.filter = "brightness(0.62) saturate(0.6)"; c.globalAlpha = 0.92; ethan(c, o.other, FY - 28, o.other_h ?? 195, { mood: "deadpan", noBlink: true, flip: true }, f, true); c.restore(); }
  if (o.truckX !== undefined) truck(c, o.truckX, 880, 1.75);
  if (o.me) ethan(c, o.me.x, SY, 500, o.me.p, f);
  dark(c, o.dim ?? 0);
}
function hallway(c: C, t: number, f: number, o: { mayaX?: number; mayaP?: any; ethP?: any } = {}) { plate(c, "hallway"); ethan(c, 760, 1050, 600, { mood: "smile", flip: false, ...o.ethP }, f); person(c, MAYA, { t: f + 5, mood: "smile", flip: true, ...o.mayaP }, o.mayaX ?? 1180, 1050, 590); }
function store(c: C, t: number, f: number, man: { x: number; p: any; bag?: boolean; a?: number } | null, eth: any = {}) { plate(c, "store"); if (man) { c.save(); c.globalAlpha = man.a ?? 1; rainMan(c, f, man.x, 692, 300, man.p, man.bag); c.restore(); } ethan(c, 700, 1060, 560, { mood: "deadpan", arms: "hold", armK: 0.8, ...eth }, f); rr(c, 760, 680, 90, 50, 14, "#e8d6a8", 4); }
function classroom(c: C, t: number, f: number, frozen: number) { plate(c, "classroom"); wallClock(c, 1380 - 30, 110, 58, t, frozen); STUD.slice(0, 4).forEach((L, i) => { const x = 200 + i * 330, row = i % 2; person(c, L, { t: f + i * 13, mood: "deadpan" }, x, 940 + row * 60, 470); rr(c, x - 150, 860 + row * 60, 300, 26, 4, "#c8a878", 4); rr(c, x - 130, 886 + row * 60, 260, 200, 0, "#8a6a4a", 4); });
  ethan(c, 1620, 1010, 500, { mood: "worry" }, f); rr(c, 1470, 930, 300, 26, 4, "#c8a878", 4); rr(c, 1490, 956, 260, 140, 0, "#8a6a4a", 4); }
function bedroomNight(c: C, t: number, f: number, lamp = 1) { plate(c, "bedroom_night"); if (lamp) glow(c, 830, 640, 520, "rgba(255,190,110,A)", 0.45 * lamp); }
function photo(c: C, t: number, k: number, stareK: number) { c.fillStyle = "#07080b"; c.fillRect(0, 0, WIDTH, H);
  c.save(); c.translate(960, 540); const s = lerp(0.62, 1, ease(k, 0, 1)); c.scale(s, s); c.translate(-960, -540); c.drawImage(IMG.street, 0, 0, WIDTH, H);
  ethan(c, 600, SY, 500, { walk: 2, speed: 0, flip: false, mood: "deadpan" }, 0);
  c.save(); c.filter = "brightness(0.62) saturate(0.6)"; ethan(c, 1380, FY - 28, 195, { mood: "deadpan", noBlink: true }, 0, true); c.restore();
  if (stareK > 0) { c.save(); c.globalAlpha = stareK; glow(c, 1380, FY - 241, 40, "rgba(255,255,255,A)", 0.7); c.restore(); }
  c.save(); c.globalCompositeOperation = "saturation"; c.fillStyle = "rgba(128,128,128,.45)"; c.fillRect(0, 0, WIDTH, H); c.restore(); c.restore();
  if (k < 0.99) { rr(c, 960 - 960 * s - 10, 540 - 540 * s - 10, 1920 * s + 20, 1080 * s + 20, 20, "rgba(0,0,0,0)", 10, "#d8dce4"); }
}
function otherFaceCU(c: C, t: number, f: number, look: number) { const z = look ? 2.6 : 2.0, cy = FY - 150; c.save(); c.translate(960, 540); c.scale(z, z); c.translate(-1380, -cy); c.drawImage(IMG.street, 0, 0, WIDTH, H); sprinkler(c, t, 1560, 604, 0.9);
  c.filter = "brightness(0.62) saturate(0.6)"; ethan(c, 1380, FY - 28, 195, { mood: "deadpan", noBlink: true, ...(look ? {} : { flip: true }) }, f, true); c.filter = "none"; if (look) glow(c, 1380, FY - 241, 40, "rgba(255,255,255,A)", 0.5); c.restore(); vign(c, 0.7); }
function card(c: C, t: number, t0: number, big: string, small: string) { c.fillStyle = "#040407"; c.fillRect(0, 0, WIDTH, H); const k = ease(t, t0 + 0.2, 0.6); txt(c, big, 960, 500, 96, "#f2f2f6", "Inter, Arial", 900, k); txt(c, small, 960, 610, 38, "#e5233a", "Inter, Arial", 800, ease(t, t0 + 0.8, 0.5)); }


/* ---------- Episode 2 props ---------- */
const HAND = "Caveat, 'Comic Sans MS', cursive";
const WOMAN: SL = { item: "cardigan", col: "#3a8a8a", tail: "#2a1a10", pants: "#2a2a36" };
const DOGMAN: SL = { item: "jacket", col: "#5a6a3a", hair: "#4a3a2a", pants: "#2a2e3a" };
SPK.set(DOGMAN, "MAN");
const CW = 1010; // corner: near sidewalk feet
function car(c: C, x: number, gy: number, s: number, col: string, dent = 0, hz = 0) { c.save(); c.translate(x, gy); c.scale(s, s);
  c.save(); c.globalAlpha = 0.35; c.fillStyle = "#000"; c.beginPath(); c.ellipse(0, 6, 300, 18, 0, 0, 7); c.fill(); c.restore();
  c.beginPath(); c.moveTo(-290 + dent * 40, -40); c.lineTo(-290 + dent * 30, -120); c.lineTo(-170, -130); c.lineTo(-110, -215); c.lineTo(110, -215); c.lineTo(190, -130); c.lineTo(290, -115); c.lineTo(295, -40); c.closePath(); c.fillStyle = col; c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
  c.fillStyle = "#3a4a5a"; c.beginPath(); c.moveTo(-150, -135); c.lineTo(-100, -200); c.lineTo(-5, -200); c.lineTo(-5, -135); c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.moveTo(10, -135); c.lineTo(10, -200); c.lineTo(100, -200); c.lineTo(170, -135); c.closePath(); c.fill(); c.stroke();
  c.fillStyle = "rgba(255,255,255,.25)"; c.fillRect(-90, -195, 20, 55);
  rr(c, 272, -110, 22, 22, 4, "#fff4c0", 3); rr(c, -292 + dent * 34, -110, 20, 24, 4, hz && Math.floor(hz * 3) % 2 ? "#ffb020" : "#c82020", 3);
  line(c, [[-5, -130], [-5, -45]], INK, 3); line(c, [[-110, -95], [-80, -95]], INK, 3); line(c, [[60, -95], [90, -95]], INK, 3);
  if (dent > 0) { c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.moveTo(-270, -110); c.lineTo(-245, -90); c.lineTo(-265, -70); c.lineTo(-240, -55); c.stroke(); }
  for (const wx of [-185, 185]) { circ(c, wx, -40, 46, "#16161a", 5); circ(c, wx, -40, 20, "#9a9aa2", 3); }
  c.restore(); }
function van(c: C, x: number, gy: number, s: number, honk = 0, t = 0) { c.save(); c.translate(x, gy); c.scale(s, s);
  c.save(); c.globalAlpha = 0.35; c.fillStyle = "#000"; c.beginPath(); c.ellipse(0, 6, 340, 18, 0, 0, 7); c.fill(); c.restore();
  c.beginPath(); c.moveTo(-330, -40); c.lineTo(-330, -300); c.lineTo(150, -300); c.lineTo(250, -170); c.lineTo(335, -150); c.lineTo(340, -40); c.closePath(); c.fillStyle = "#eceae4"; c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
  c.fillStyle = "#3a4a5a"; c.beginPath(); c.moveTo(160, -285); c.lineTo(235, -175); c.lineTo(160, -175); c.closePath(); c.fill(); c.stroke();
  line(c, [[150, -300], [150, -45]], INK, 3); line(c, [[-90, -290], [-90, -45]], INK, 3); rr(c, 318, -140, 22, 24, 4, "#fff4c0", 3);
  c.fillStyle = "#4a6a9a"; c.fillRect(-300, -200, 420, 26);
  for (const wx of [-220, 220]) { circ(c, wx, -40, 50, "#16161a", 5); circ(c, wx, -40, 22, "#9a9aa2", 3); }
  if (honk > 0) { c.strokeStyle = `rgba(255,240,180,${0.5 + 0.5 * Math.abs(Math.sin(t * 20))})`; c.lineWidth = 6; for (let i = 1; i <= 3; i++) { c.beginPath(); c.arc(350, -90, 30 * i + (t * 120) % 30, -0.7, 0.7); c.stroke(); } }
  c.restore(); }
function dog(c: C, x: number, gy: number, s: number, t: number, bark = 0) { c.save(); c.translate(x, gy); c.scale(s, s); const w = Math.sin(t * 12) * 6;
  c.fillStyle = "#8a5a2a"; c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.ellipse(0, -50, 52, 26, 0, 0, 7); c.fill(); c.stroke();
  for (const lx of [-34, -18, 20, 36]) line(c, [[lx, -32], [lx + (lx > 0 ? w : -w) * 0.5, 0]], INK, 7);
  c.beginPath(); c.ellipse(-60, -82 - (bark ? Math.abs(Math.sin(t * 18)) * 6 : 0), 24, 20, 0, 0, 7); c.fill(); c.stroke(); c.beginPath(); c.ellipse(-82, -76, 14, 10, 0, 0, 7); c.fill(); c.stroke();
  c.fillStyle = "#5a3a1a"; c.beginPath(); c.ellipse(-50, -96, 8, 16, 0.5, 0, 7); c.fill(); circ(c, -66, -88, 4, INK, 0); circ(c, -94, -78, 5, INK, 0);
  line(c, [[48, -60], [72, -84 + w]], INK, 5);
  if (bark) { c.strokeStyle = "#fff"; c.lineWidth = 5; for (let i = 0; i < 3; i++) { const a = -0.5 + i * 0.5; c.beginPath(); c.moveTo(-110 + Math.cos(Math.PI + a) * 10, -80 + Math.sin(a) * 10); c.lineTo(-110 + Math.cos(Math.PI + a) * (40 + (t * 90) % 20), -80 + Math.sin(a) * (40 + (t * 90) % 20)); c.stroke(); } txt(c, "WOOF!", -160, -150, 46, "#fff", "Inter, Arial", 900, 0.9); }
  c.restore(); }
function cup(c: C, x: number, y: number, s: number, tilt = 0) { c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); c.fillStyle = "#f4efe4"; c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.moveTo(-14, -20); c.lineTo(14, -20); c.lineTo(10, 18); c.lineTo(-10, 18); c.closePath(); c.fill(); c.stroke(); rr(c, -16, -26, 32, 8, 3, "#3a2a1a", 2); c.fillStyle = "#a86a3a"; c.fillRect(-12, -6, 24, 10); c.restore(); }
function spill(c: C, x: number, y: number, k: number) { if (k <= 0) return; c.save(); c.fillStyle = "rgba(110,62,28,.85)"; c.beginPath(); const n = 14; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, r = (60 + rnd(i * 2.3) * 40) * ease(k, 0, 1); i ? c.lineTo(x + Math.cos(a) * r * 1.6, y + Math.sin(a) * r * 0.35) : c.moveTo(x + Math.cos(a) * r * 1.6, y + Math.sin(a) * r * 0.35); } c.closePath(); c.fill(); c.restore(); }
type Crash = { carX?: number; vanX?: number | null; dent?: number; honk?: number; woman?: any; cupY?: number | null; cupT?: number; spillK?: number; man?: any; manX?: number; bark?: number; eth?: { x: number; p: any } | null; tint?: number };
function corner(c: C, t: number, f: number, o: Crash = {}) { plate(c, "corner");
  car(c, o.carX ?? 700, 862, 1.05, "#c8302a", o.dent ?? 0, o.honk ? t : 0);
  if (o.vanX !== undefined && o.vanX !== null) van(c, o.vanX, 866, 1.05, o.honk ?? 0, t);
  // woman with coffee near the crosswalk
  person(c, WOMAN, { t: f + 3, mood: "smile", flip: true, arms: o.cupY === null ? "up" : "hold", armK: 0.5, ...o.woman }, 1130, CW, 400);
  if (o.cupY === undefined) cup(c, 1100, 700, 1.2); else if (o.cupY !== null) cup(c, 1100, o.cupY, 1.2, o.cupT ?? 0);
  spill(c, 1100, 1000, o.spillK ?? 0);
  // man walking the dog
  const mx = o.manX ?? 560; person(c, DOGMAN, { t: f + 9, mood: "smile", ...o.man }, mx, CW, 410); line(c, [[mx - 40, 760], [mx - 150, 950]], "#c83a2a", 3); dog(c, mx - 190, CW, 0.9, t, o.bark ?? 0);
  if (o.eth) ethan(c, o.eth.x, CW + 20, 430, o.eth.p, f);
  if (o.tint) dark(c, o.tint); }
function cornerCU(c: C, L: SL, pose: any, x = 960, y0 = 470, h = 1250, f = 0) { plate(c, "corner"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.corner, 0, 0); car(c, 700, 862, 1.05, "#c8302a"); c.restore(); cu(c, L, { t: f, ...pose }, x, y0, h); vign(c, 0.5); }
function bgCU(c: C, pl: string, L: SL, pose: any, f: number, x = 960, y0 = 470, h = 1250) { plate(c, pl); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG[pl], 0, 0); c.restore(); cu(c, L, { t: f, ...pose }, x, y0, h); vign(c, 0.5); }
function cafe(c: C, t: number, f: number, o: { mayaX?: number; mayaP?: any; ethP?: any } = {}) { plate(c, "cafeteria"); ethan(c, 700, 1060, 560, { mood: "smile", ...o.ethP }, f); person(c, MAYA, { t: f + 5, mood: "smile", flip: true, ...o.mayaP }, o.mayaX ?? 1240, 1060, 550); table(c, 960, 1100, 880, "#c8b090"); rr(c, 600, 856, 160, 26, 8, "#e8e4d8", 3); rr(c, 1120, 856, 160, 26, 8, "#e8e4d8", 3); circ(c, 650, 852, 16, "#d84a3a", 3); }
function dejaCard(c: C, t: number, t0: number, t1: number) { c.fillStyle = "#06060a"; c.fillRect(0, 0, WIDTH, H); txt(c, "DÉJÀ VU", 960, 300, 150, "#f2f2f6", "Inter, Arial", 900, ease(t, t0, 0.5)); txt(c, "\"already seen\"", 960, 410, 44, "#e5233a", "Inter, Arial", 700, ease(t, t0 + 0.6, 0.5));
  if (t > t1) { for (let i = 0; i < 3; i++) { const k = ease(t, t1 + i * 0.25, 0.4); c.save(); c.globalAlpha = k; stick(c, i < 2 ? { item: "shirt", col: "#e5233a", hair: "#222" } : { item: "shirt", col: "#4a4e58", hair: "#222" }, { t: 0, mood: i < 2 ? "shock" : "smile" }, 760 + i * 200, 860, 300); c.restore(); } txt(c, "2 OUT OF 3 PEOPLE", 960, 930, 52, "#f2f2f6", "Inter, Arial", 900, ease(t, t1 + 0.8, 0.4)); } vign(c, 0.6); }
function calendarCU(c: C, t: number, t0: number) { c.fillStyle = "#c8ccc8"; c.fillRect(0, 0, WIDTH, H); rr(c, 160, 0, 1600, H, 0, "#eceeea", 0); // fridge door
  c.save(); c.translate(960, 560); c.rotate(-0.02); rr(c, -520, -440, 1040, 900, 10, "#fbfaf6", 6); rr(c, -520, -440, 1040, 150, 10, "#c8302a", 6); txt(c, "OCTOBER", 0, -365, 80, "#fff");
  const days = ["S", "M", "T", "W", "T", "F", "S"]; days.forEach((d, i) => txt(c, d, -450 + i * 150, -250, 36, "#6a6e78", "Inter, Arial", 800));
  for (let d = 1; d <= 31; d++) { const idx = d + 2, col = idx % 7, row = Math.floor(idx / 7); const x = -450 + col * 150, y = -170 + row * 118; txt(c, String(d), x, y, 44, d === 14 ? "#c8302a" : "#2a2e38", "Inter, Arial", 800); if (d < 14) { c.strokeStyle = "rgba(40,40,60,.55)"; c.lineWidth = 4; c.beginPath(); c.moveTo(x - 34, y - 30); c.lineTo(x + 34, y + 30); c.stroke(); } if (d === 14) { c.strokeStyle = "#c8302a"; c.lineWidth = 7; c.beginPath(); c.ellipse(x, y, 62 * ease(t, t0 + 0.5, 0.5) + 1, 46, 0, 0, 7); c.stroke(); } }
  c.restore(); circ(c, 600, 110, 28, "#3a7ad8", 4); circ(c, 1320, 110, 28, "#e8c040", 4); vign(c, 0.45); }
function noteCU(c: C, t: number, o: { l1?: number; l2?: number; folds?: boolean; dark?: number } = {}) { c.fillStyle = "#2a2018"; c.fillRect(0, 0, WIDTH, H); // desk wood
  for (let i = 0; i < 18; i++) line(c, [[0, 60 * i + 20], [WIDTH, 60 * i + 40]], "rgba(0,0,0,.18)", 3);
  c.save(); c.translate(960, 540); c.rotate(-0.025); rr(c, -640, -400, 1280, 800, 6, "#fbf9f0", 0); for (let i = 0; i < 12; i++) line(c, [[-640, -300 + i * 62], [640, -300 + i * 62]], "rgba(90,140,220,.35)", 2); line(c, [[-520, -400], [-520, 400]], "rgba(220,60,60,.4)", 3);
  for (let i = 0; i < 7; i++) circ(c, -600, -330 + i * 110, 14, "#2a2018", 0); // torn holes
  if (o.folds) { line(c, [[-640, 0], [640, 0]], "rgba(0,0,0,.12)", 4); line(c, [[0, -400], [0, 400]], "rgba(0,0,0,.08)", 4); }
  const write = (s: string, x: number, y: number, size: number, k: number, col: string) => { if (k <= 0) return; c.save(); c.font = `700 ${size}px ${HAND}`; const w = c.measureText(s).width; c.beginPath(); c.rect(x - 10, y - size, (w + 20) * clamp(k), size * 1.6); c.clip(); c.fillStyle = col; c.textAlign = "left"; c.textBaseline = "alphabetic"; c.fillText(s, x, y); c.restore(); };
  write("If you find this, it's real.", -470, -150, 96, o.l1 ?? 0, "#1a2a6a"); write("— Ethan", 120, -30, 90, (o.l1 ?? 0) * 1.4 - 0.4, "#1a2a6a");
  write("You figured it out again.", -470, 220, 96, o.l2 ?? 0, "#1a1a2a");
  c.restore(); dark(c, o.dark ?? 0); vign(c, 0.55); }
function listCU(c: C, t: number, items: [string, number][], big = -1, tally = -1) { c.fillStyle = "#1a140e"; c.fillRect(0, 0, WIDTH, H); glow(c, 400, 100, 900, "rgba(255,190,110,A)", 0.35);
  c.save(); c.translate(960, 560); c.rotate(0.02); rr(c, -620, -480, 1240, 960, 6, "#f6f2e4", 0); for (let i = 0; i < 14; i++) line(c, [[-620, -400 + i * 64], [620, -400 + i * 64]], "rgba(90,140,220,.3)", 2);
  items.forEach(([s, at], i) => { const k = ease(t, at, 0.6); if (k <= 0) return; c.save(); c.font = `700 60px ${HAND}`; const w = c.measureText(s).width; c.beginPath(); c.rect(-560, -470 + i * 64 + 60, (w + 30) * k, 70); c.clip(); c.fillStyle = "#1a2a6a"; c.textAlign = "left"; c.fillText(s, -540, -410 + i * 64 + 64); c.restore(); });
  if (big >= 0) { const k = ease(t, big, 0.8); c.save(); c.globalAlpha = k; c.fillStyle = "#b0201a"; c.font = `700 92px ${HAND}`; c.textAlign = "center"; c.fillText("SAME DAY. OVER AND OVER.", 0, 340); c.strokeStyle = "#b0201a"; c.lineWidth = 6; c.beginPath(); c.moveTo(-460, 370); c.lineTo(-460 + 920 * k, 365); c.stroke(); c.restore(); }
  if (tally >= 0) { for (let i = 0; i < 2; i++) { const k = ease(t, tally + i * 0.4, 0.3); c.save(); c.strokeStyle = "#b0201a"; c.lineWidth = 14; c.lineCap = "round"; c.beginPath(); c.moveTo(400 + i * 70, -300); c.lineTo(400 + i * 70 + 10, -300 + 300 * k); c.stroke(); c.restore(); } }
  c.restore(); vign(c, 0.6); }
function shelfCU(c: C, t: number, o: { out?: number; noteIn?: number; day?: boolean } = {}) { c.fillStyle = o.day ? "#a89478" : "#2a2420"; c.fillRect(0, 0, WIDTH, H);
  rr(c, 100, 200, 1720, 40, 4, "#6a4a32", 5); rr(c, 100, 880, 1720, 50, 4, "#6a4a32", 5);
  const books: [number, number, string, string][] = [[160, 150, "#3a5a8a", ""], [320, 120, "#8a3a3a", ""], [450, 170, "#4a7a4a", ""], [630, 140, "#c8a040", ""], [1260, 130, "#6a4a8a", ""], [1400, 160, "#3a6a6a", ""], [1570, 120, "#a85a3a", ""]];
  books.forEach(([x, w, col]) => { rr(c, x, 320 + (w % 3) * 20, w, 560 - (w % 3) * 20, 6, col, 5); line(c, [[x + 14, 420], [x + w - 14, 420]], "rgba(255,255,255,.4)", 4); });
  const ox = (o.out ?? 0) * 260; rr(c, 820 + ox * 0.15, 300 - ox * 0.6, 400, 580, 8, "#2a4a8a", 6); txt(c, "MATH", 1020 + ox * 0.15, 520 - ox * 0.6, 84, "#f2f2f6"); txt(c, "GRADE 9", 1020 + ox * 0.15, 620 - ox * 0.6, 44, "#c8d0e0", "Inter, Arial", 800);
  if ((o.noteIn ?? -1) >= 0) { const k = clamp(o.noteIn!); c.save(); c.translate(1000, lerp(200, 330, k)); c.rotate(-0.08); rr(c, -90, -70, 180, 120, 4, "#fbf9f0", 4); c.restore(); }
  if (!o.day) glow(c, 300, 100, 900, "rgba(255,190,110,A)", 0.25); vign(c, 0.6); }
function ghosts(c: C, t: number, n: number) { c.fillStyle = "#050508"; c.fillRect(0, 0, WIDTH, H); c.save(); c.globalAlpha = 0.35; c.drawImage(IMG.bedroom_day, 0, 0, WIDTH, H); c.restore(); dark(c, 0.4);
  for (let i = n; i >= 0; i--) { c.save(); c.globalAlpha = i === 0 ? 1 : 0.5 / (1 + i * 0.4); const x = 960 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 150; ethan(c, x, 1000 - i * 6, 520 - i * 14, { mood: "worry" }, t * 30 + i * 11); c.restore(); } vign(c, 0.7); }


function phoneFrame(c: C, clock = "11:40") { c.fillStyle = "#07080b"; c.fillRect(0, 0, WIDTH, H); glow(c, 960, 540, 700, "rgba(120,170,255,A)", 0.18); rr(c, 700, 40, 520, 1000, 60, "#14161c", 8); rr(c, 724, 70, 472, 940, 40, "#f4f5f7", 0); c.fillStyle = "#111"; c.font = "700 26px Inter, Arial"; c.textAlign = "center"; c.fillText(clock, 960, 110); }
function searchCU(c: C, t: number, t0: number) { phoneFrame(c); rr(c, 750, 150, 420, 70, 35, "#e4e6ea", 0); const q = "can you live the same day twice?"; const n = Math.floor(clamp((t - t0) / 2) * q.length); c.save(); c.fillStyle = "#111"; c.font = "600 22px Inter, Arial"; c.textAlign = "left"; c.fillText(q.slice(0, n) + ((t * 2) % 1 < 0.5 ? "|" : ""), 775, 193); c.restore();
  if (t > t0 + 2.3) { const R2 = ["Time Loop Movies: Top 10", "Groundhog Day (1993)", "Is a time loop possible?", "Movies like Groundhog Day", "forum: it happened to me"]; R2.forEach((r, i) => { const k = ease(t, t0 + 2.3 + i * 0.15, 0.3); c.save(); c.globalAlpha = k; rr(c, 750, 260 + i * 130, 420, 110, 16, i === 4 ? "#fde8ea" : "#fff", 2, i === 4 ? "#e5233a" : "#d8dae0"); c.fillStyle = i === 4 ? "#b0201a" : "#1a3a8a"; c.font = "700 24px Inter, Arial"; c.textAlign = "left"; c.fillText(r, 775, 305 + i * 130); c.fillStyle = "#8a8e98"; c.font = "500 18px Inter, Arial"; c.fillText(i === 4 ? "3 years ago · 1 post" : "movies · reviews", 775, 340 + i * 130); c.restore(); }); } }
function postCU(c: C, t: number, a1: number, a2: number, a3: number) { c.fillStyle = "#0c0d12"; c.fillRect(0, 0, WIDTH, H); rr(c, 360, 140, 1200, 800, 24, "#16181f", 4, "#2a2d38");
  circ(c, 450, 230, 40, "#3a3d48", 3); txt(c, "?", 450, 232, 44, "#8a8e98"); c.save(); c.textAlign = "left"; c.fillStyle = "#c8ccd8"; c.font = "800 34px Inter, Arial"; c.fillText("lost_on_tuesday", 510, 222); c.fillStyle = "#6a6e7a"; c.font = "500 24px Inter, Arial"; c.fillText("posted 3 years ago", 510, 258); c.restore();
  const ln = (s2: string, y: number, at: number, col = "#f2f2f6") => { const k = ease(t, at, 0.5); if (k <= 0) return; c.save(); c.globalAlpha = k; c.fillStyle = col; c.font = "700 60px Inter, Arial"; c.textAlign = "left"; c.fillText(s2, 430, y); c.restore(); };
  ln("it holds up fingers.", 460, a1); ln("when it runs out, you stay.", 580, a2, "#ff3b4e");
  if (t > a3) { const k = ease(t, a3, 0.5); c.save(); c.globalAlpha = k; rr(c, 430, 760, 640, 70, 12, "rgba(229,35,58,.15)", 3, "#e5233a"); c.fillStyle = "#ff6a78"; c.font = "800 30px Inter, Arial"; c.textAlign = "left"; c.fillText("Last active: 3 years ago", 460, 806); c.restore(); } vign(c, 0.6); }
function callCU(c: C, t: number) { phoneFrame(c, "11:40"); circ(c, 960, 360, 110, "#d89a30", 0); txt(c, "M", 960, 365, 110, "#fff"); txt(c, "Maya", 960, 540, 56, "#111"); txt(c, "mobile", 960, 600, 28, "#8a8e98", "Inter, Arial", 600); circ(c, 960, 840, 70, "#2fb84a", 0); c.save(); c.translate(960, 840); c.rotate(-0.6); rr(c, -34, -12, 68, 24, 12, "#fff", 0); c.restore(); txt(c, "Call", 960, 945, 28, "#2a2e38", "Inter, Arial", 700); }
function alarmsCU(c: C, t: number, ats: number[]) { phoneFrame(c, "11:42"); txt(c, "Alarms", 960, 190, 48, "#111"); ["11:50", "11:55", "11:58"].forEach((a, i) => { const k = ease(t, ats[i], 0.35); if (k <= 0) return; c.save(); c.globalAlpha = k; rr(c, 750, 260 + i * 170, 420, 140, 20, "#fff", 2, "#d8dae0"); c.fillStyle = "#111"; c.font = "300 72px Inter, Arial"; c.textAlign = "left"; c.fillText(a, 780, 355 + i * 170); c.fillStyle = "#2fb84a"; rr(c, 1060, 310 + i * 170, 80, 44, 22, "#2fb84a", 0); circ(c, 1118, 332 + i * 170, 18, "#fff", 0); c.restore(); }); }
function bigNum(c: C, t: number, nums: [string, number][]) { for (const [n, at] of nums) { if (t < at || t > at + 0.7) continue; const k = (t - at) / 0.7; c.save(); c.globalAlpha = 1 - k * 0.6; txt(c, n, 1560, 360, 220 + 60 * k, "#ffffff"); c.restore(); } }
function wallTick(fz: number, go: number, t: number) { return t < fz ? 30 - Math.ceil(fz - t) : t < go ? 30 : 30 + Math.floor(t - go) + 1; }
function ghostsIn(c: C, t: number, pl: string, n: number) { c.fillStyle = "#050508"; c.fillRect(0, 0, WIDTH, H); c.save(); c.globalAlpha = 0.45; c.drawImage(IMG[pl], 0, 0, WIDTH, H); c.restore(); dark(c, 0.35);
  for (let i = n; i >= 0; i--) { c.save(); c.globalAlpha = i === 0 ? 1 : 0.5 / (1 + i * 0.4); const x = 960 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 150; ethan(c, x, 1000 - i * 6, 520 - i * 14, { mood: "worry", arms: "hold", armK: 1 }, t * 30 + i * 11); c.restore(); } vign(c, 0.7); }

/* ---------- beats ---------- */
const BL = (sec: number, ph: string, nth = 0) => W(sec, ph, nth);
const TT = (TLS.find((x: any) => x.card === "title").start as number) - 0.6;
const slam = BL(3, "It slams into the back");
const vanIn = BL(3, "A white van comes");
const vanX = (t: number) => t < vanIn ? null : t < slam ? lerp(-900, -60, clamp((t - vanIn) / (slam - vanIn))) : -60 - 20 * Math.exp(-(t - slam) * 6);
const carX = (t: number) => t < slam ? 700 : 700 + 70 * (1 - Math.exp(-(t - slam) * 5));
const dropT = BL(3, "The woman drops her coffee");
const cupY = (t: number) => t < dropT + 0.3 ? 700 : Math.min(990, 700 + 2400 * Math.pow(t - dropT - 0.3, 2));
const crashState = (t: number): Crash => ({ carX: carX(t), vanX: vanX(t), dent: t > slam ? 1 : 0, honk: t > BL(3, "horn gets stuck") ? 1 : 0, cupY: cupY(t) >= 990 ? null : cupY(t), cupT: t > dropT + 0.3 ? (t - dropT) * 4 : 0, spillK: cupY(t) >= 990 ? (t - dropT - 0.65) / 0.4 : 0, bark: t > BL(3, "The dog barks") && t < BL(3, "Is everyone okay") ? 1 : 0, woman: t > slam ? { mood: "shock" } : {}, man: t > slam ? { mood: "shock" } : {} });
const L6: [string, number][] = [["the other Ethan, across the street", BL(6, "The other Ethan across")], ["the call I never made", BL(6, "The call he never made")], ["the man in the yellow raincoat", BL(6, "The man in the yellow")], ["the clock that stopped", BL(6, "The clock that stopped")], ["the keys on my pillow", BL(6, "The keys on his pillow")], ["the weatherman", BL(6, "The weatherman")], ["the crash", BL(6, "The crash")]];
export const IMP: CBeat[] = [
  /* COLD OPEN · first person, it's closer now */
  B(0, (c, t) => pov(c, t, { vis: clamp(t / 1.5), near: 1, lids: lids(t, 0.6 - 0.46 * clamp(t / 1.2)), struggle: 0.4 }), { k: "push", amt: 0.15, x: 930, y: 480 }),
  CUT(BL(0, "And this time"), (c, t) => pov(c, t, { vis: 1, near: 1, twitch: 0.6, lids: lids(t, 0.14) }), { k: "push", amt: 0.3, x: 960, y: 420 }),
  CUT(BL(0, "It raises two long fingers"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "two", armK: ease(t, BL(0, "It raises two long fingers"), 1.6), lids: lids(t, 0.14) }), { k: "push", amt: 0.25, x: 1060, y: 420 }),
  CUT(BL(0, "Then it points at the clock"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "clock", armK: ease(t, BL(0, "Then it points at the clock"), 1.4), lids: lids(t, 0.14) }), { k: "push", amt: 0.15, x: 700, y: 600 }),
  CUT(BL(0, "Eleven fifty nine"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "clock", armK: 1, lids: lids(t, 0.16) }), { k: "push", amt: 0.9, x: 255, y: 827 }),
  CUT(BL(0, "Then it points at Ethan"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "me", armK: ease(t, BL(0, "Then it points at Ethan"), 1.2), lids: lids(t, 0.14) }), P(0, "points at Ethan", 0.3, 900, 500, 0.2)),
  CUT(BL(0, "Youve"), (c, t) => { const a = BL(0, "Youve"); jolt(c, t, a, 14); pov(c, t, { vis: 1, near: 1, arm: "me", armK: 1, shake: 1, lean: ease(t, a, 3), lids: lids(t, 0.14) }); glitch(c, t, BL(0, "here") + 0.6, 0.3, 0.6); }, { k: "push", amt: 0.5, x: 970, y: 380 }),
  { s: TT, card: true, draw: (c: C, t: number) => { card(c, t, TT, "THE DAY THAT REFUSED TO END", "EPISODE 2  ·  I'VE SEEN THIS BEFORE"); glitch(c, t, TT, 0.25, 0.5); } } as any,
  /* TUESDAY: recap */
  B(S0(1), (c, t, f) => { c.save(); c.filter = "sepia(0.5) brightness(0.8)"; street(c, t, f, { me: { x: 560, p: { mood: "shock" } }, other: 1380 }); c.restore(); txt(c, "LAST TIME", 1700, 70, 40, "#e5233a", "Inter, Arial", 900); }, { k: "push", amt: 0.15, x: 1100, y: 520 }),
  CUT(BL(1, "Something stood in the corner"), (c, t) => { c.save(); c.filter = "sepia(0.4)"; pov(c, t, { vis: 0.9, lids: lids(t, 0.14) }); c.restore(); }, { k: "push", amt: 0.25, x: CX, y: 420 }),
  CUT(BL(1, "And a stranger sent him"), (c, t) => photo(c, t, 1, clamp((t - BL(1, "staring right at")) / 0.4)), { k: "push", amt: 0.5, x: 1380, y: 520 }),
  CUT(BL(1, "Ethan deleted the photo"), (c, t) => phoneCU(c, t, "del", (t - BL(1, "Ethan deleted") - 0.6) / 0.5), { k: "push", amt: 0.08 }),
  CUT(BL(1, "He told himself"), (c, t, f) => bgCU(c, "bedroom_night", ETHAN, { mood: "gulp" }, f), { k: "push", amt: 0.06 }),
  CUT(BL(1, "His alarm goes off"), (c, t) => { plate(c, "bedroom_day"); dark(c, 0.35); digital(c, 960, 540, 2.4, "7:00", 1, t); }, { k: "still" }),
  CUT(BL(1, "Pancakes"), (c, t, f) => kitchen(c, t, f, {}), { k: "push", amt: 0.1, x: 1215, y: 520 }),
  CUT(BL(1, "Birds"), (c, t, f) => street(c, t, f, {}), { k: "pan", dx: 60 }),
  CUT(BL(1, "Morning sleepyhead"), (c, t, f) => kitchen(c, t, f, { ethanX: 1000, ethanP: { flip: false } }), { k: "push", amt: 0.12, x: 1150, y: 520 }),
  CUT(BL(1, "Ethan stops chewing"), (c, t, f) => bgCU(c, "kitchen_day", ETHAN, { mood: "worry" }, f), P(1, "Ethan stops chewing", 0.1, 960, 420)),
  CUT(BL(1, "She said that yesterday"), (c, t, f) => { plate(c, "kitchen_day"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.kitchen_day, 0, 0); c.restore(); cu(c, MOM, { t: f, mood: "smile", flip: true }, 960, 470, 1250); c.save(); c.globalAlpha = 0.3; const o = 30 + Math.sin(t * 2) * 20; cu(c, MOM, { t: f, mood: "smile", flip: true }, 960 + o, 470 - o * 0.3, 1250); c.restore(); vign(c, 0.55); }, { k: "push", amt: 0.1 }),
  CUT(BL(1, "Moms say the same"), (c, t, f) => bgCU(c, "kitchen_day", ETHAN, { mood: "smile" }, f), { k: "push", amt: 0.05 }),
  CUT(BL(1, "And he goes to school"), (c, t, f) => { const n = wk(t, BL(1, "And he goes to school"), 3.5, 200, 700, 500, 0.6); street(c, t, f, { me: n }); }, { k: "pan", dx: -60 }),
  CUT(BL(1, "On the way he passes"), (c, t, f) => { const n = wk(t, BL(1, "On the way he passes"), 4, 300, 900, 500, 0.5); street(c, t, f, { me: n }); }, { k: "push", amt: 0.15, x: 1200, y: 560 }),
  CUT(BL(1, "The sidewalk is empty"), (c, t, f) => street(c, t, f, { me: { x: 900, p: { mood: "worry" } } }), { k: "push", amt: 0.6, x: 1380, y: 560 }),
  CUT(BL(1, "The sprinklers come on"), (c, t, f) => street(c, t, f, { me: { x: 900, p: { mood: "worry" } } }), { k: "push", amt: 0.5, x: 640, y: 600 }),
  CUT(BL(1, "A dog barks two houses"), (c, t, f) => { street(c, t, f, { me: { x: 900, p: { mood: "worry", flip: false } } }); dog(c, 1760, FY - 4, 0.5, t, t < BL(1, "A dog barks two houses") + 1.4 ? 1 : 0); }, { k: "push", amt: 0.5, x: 1600, y: 560 }),
  CUT(BL(1, "Ethan counts"), (c, t, f) => { bgCU(c, "street", ETHAN, { mood: "worry", noBlink: true }, f); bigNum(c, t, [["1", BL(1, "One")], ["2", BL(1, "Two", 1)], ["3", BL(1, "Three")]]); }, { k: "push", amt: 0.12, x: 960, y: 420 }),
  CUT(BL(1, "The dog barks again"), (c, t, f) => { const a = BL(1, "The dog barks again"); street(c, t, f, { me: { x: 900, p: { mood: "shock" } } }); dog(c, 1760, FY - 4, 0.5, t, 1); flash(c, t, a, "255,255,255", 0.08); }, P(1, "The dog barks again", 0.8, 1700, 560)),
  CUT(BL(1, "Exactly like yesterday"), (c, t, f) => bgCU(c, "street", ETHAN, { mood: "gulp" }, f), { k: "push", amt: 0.1 }),
  /* THE STORY: lunch with Maya */
  CUT(S0(2), (c, t, f) => { const n = wk(t, S0(2) + 0.6, 2.2, 2100, 1240, 550, 0.55); cafe(c, t, f, { mayaX: n.x, mayaP: n.p }); }, { k: "push", amt: 0.06 }),
  CUT(BL(2, "Okay you have to hear this"), (c, t, f) => bgCU(c, "cafeteria", MAYA, { mood: "laugh", flip: true, arms: "shrug", armK: 0.7 }, f), { k: "push", amt: 0.06 }),
  CUT(BL(2, "My cousin takes his dog"), (c, t, f) => cafe(c, t, f, { mayaP: { mood: "smile", arms: "shrug", armK: 0.6 } }), { k: "push", amt: 0.12, x: 960, y: 560 }),
  CUT(BL(2, "And the second the vet"), (c, t, f) => bgCU(c, "cafeteria", MAYA, { mood: "grin", flip: true, arms: "up", armK: 0.5 }, f), { k: "push", amt: 0.1 }),
  CUT(BL(2, "Jumps out the window"), (c, t, f) => bgCU(c, "cafeteria", ETHAN, { mood: "worry" }, f), P(2, "Jumps out the window", 0.12, 960, 420)),
  CUT(BL(2, "Maya stares at him"), (c, t, f) => bgCU(c, "cafeteria", MAYA, { mood: "shock", flip: true, noBlink: true }, f), { k: "push", amt: 0.14, x: 960, y: 400 }),
  CUT(BL(2, "How did you know"), (c, t, f) => bgCU(c, "cafeteria", MAYA, { mood: "worry", flip: true }, f), P(2, "I havent told anyone", 0.14, 960, 420)),
  CUT(BL(2, "Ethan doesnt know"), (c, t, f) => cafe(c, t, f, { ethP: { mood: "worry" }, mayaP: { mood: "worry" } }), { k: "push", amt: 0.12, x: 760, y: 560 }),
  CUT(BL(2, "The words were just"), (c, t) => doubleExposure(c, t, "cafeteria", 2), { k: "push", amt: 0.08 }),
  CUT(BL(2, "That feeling has a name"), (c, t) => dejaCard(c, t, BL(2, "That feeling has a name") + 1.0, BL(2, "About two out of three")), { k: "push", amt: 0.05 }),
  CUT(BL(2, "Ethans doesnt go away"), (c, t) => doubleExposure(c, t, "cafeteria", 4), P(2, "doesnt go away", 0.12, 960, 450)),
  CUT(BL(2, "Have you ever known"), (c, t, f) => { cafe(c, t, f, { ethP: { mood: "worry" }, mayaP: { mood: "worry" } }); dark(c, 0.35); }, { k: "push", amt: 0.1 }),
  CUT(BL(2, "In sixth period"), (c, t, f) => classroom(c, t, f, -1), { k: "push", amt: 0.15, x: 1350, y: 300 }),
  CUT(BL(2, "Yesterday it stopped"), (c, t, f) => bgCU(c, "classroom", ETHAN, { mood: "worry", lookUp: 1 }, f), { k: "push", amt: 0.08 }),
  CUT(BL(2, "He waits"), (c, t) => { const fz = BL(2, "And freezes"), go = BL(2, "Then it starts ticking"); plate(c, "classroom"); c.save(); c.filter = "blur(4px)"; c.drawImage(IMG.classroom, 0, 0); c.restore(); wallClock(c, 960, 520, 330, t, wallTick(fz, go, t)); bigNum(c, t, [["1", BL(2, "One")], ["2", BL(2, "Two", 1)], ["3", BL(2, "Three", 1)]]); vign(c, 0.55); }, { k: "push", amt: 0.12, x: 960, y: 520 }),
  CUT(BL(2, "Nobody else looks up"), (c, t, f) => classroom(c, t, f, -1), { k: "push", amt: 0.2, x: 1620, y: 600 }),
  /* THE CORNER OF MAPLE AND FIFTH */
  CUT(S0(3), (c, t, f) => { const n = wk(t, S0(3), 3.5, 2100, 1620, 430, 0.5); corner(c, t, f, { eth: n }); }, { k: "push", amt: 0.05 }),
  CUT(BL(3, "A red car waits"), (c, t, f) => { corner(c, t, f, { eth: { x: 1620, p: { mood: "smile", flip: true } } }); glow(c, 1635, 300, 160, "rgba(255,60,40,A)", 0.5); }, { k: "push", amt: 0.25, x: 800, y: 700 }),
  CUT(BL(3, "A woman holds a coffee cup"), (c, t, f) => corner(c, t, f, { eth: { x: 1620, p: { flip: true } } }), { k: "push", amt: 0.6, x: 1120, y: 680 }),
  CUT(BL(3, "A man walks a little"), (c, t, f) => { const n = wk(t, BL(3, "A man walks") - 1, 4, 420, 600, 410, 0.4); corner(c, t, f, { manX: n.x, man: n.p, eth: { x: 1620, p: { flip: true } } }); }, { k: "push", amt: 0.5, x: 480, y: 760 }),
  CUT(BL(3, "And Ethan knows"), (c, t, f) => cornerCU(c, ETHAN, { mood: "worry", flip: true }, 960, 470, 1250, f), { k: "push", amt: 0.1 }),
  CUT(BL(3, "The van isnt going to stop"), (c, t, f) => cornerCU(c, ETHAN, { mood: "shock", flip: true }, 960, 470, 1250, f), P(3, "The van isnt going to stop", 0.18, 960, 420, 0.3)),
  CUT(BL(3, "He tries to warn them"), (c, t, f) => corner(c, t, f, { eth: { x: 1620, p: { mood: "shock", flip: true, arms: "up", armK: 0.8 } } }), { k: "push", amt: 0.15, x: 1400, y: 620 }),
  CUT(BL(3, "Hey"), (c, t, f) => cornerCU(c, ETHAN, { mood: "angry", flip: true, arms: "up", armK: 0.9 }, 960, 470, 1250, f), P(3, "Hey", 0.12, 960, 420, 0.3)),
  CUT(BL(3, "The woman with the coffee"), (c, t, f) => { cornerCU(c, WOMAN, { mood: "angry", flip: false, arms: "hold", armK: 0.5 }, 960, 470, 1250, f); cup(c, 1130, 980, 3.2); }, { k: "push", amt: 0.1 }),
  CUT(BL(3, "She doesnt move"), (c, t, f) => corner(c, t, f, { eth: { x: 1620, p: { mood: "worry", flip: true } } }), { k: "push", amt: 0.5, x: 1130, y: 700 }),
  CUT(vanIn, (c, t, f) => { corner(c, t, f, { ...crashState(t), eth: { x: 1620, p: { mood: "shock", flip: true } } }); }, { k: "still", shake: 0.3 }),
  CUT(slam, (c, t, f) => { jolt(c, t, slam, 34); corner(c, t, f, { ...crashState(t), eth: { x: 1620, p: { mood: "shock", flip: true, arms: "head", armK: 1 } } }); flash(c, t, slam, "255,255,255", 0.15); for (let i = 0; i < 14; i++) { const k = t - slam; if (k > 0 && k < 1) circ(c, 420 + rnd(i) * 80 + Math.cos(i) * 400 * k, 720 + Math.sin(i * 1.7) * 200 * k + 500 * k * k, 6, "rgba(200,220,240,.9)", 0); } glitch(c, t, slam + 0.05, 0.25, 0.6); }, P(3, "slams into the back", 0.2, 500, 700, 0.6)),
  CUT(dropT, (c, t, f) => corner(c, t, f, { ...crashState(t), eth: { x: 1620, p: { mood: "shock", flip: true } } }), { k: "push", amt: 0.8, x: 1110, y: 820 }),
  CUT(BL(3, "The dog barks"), (c, t, f) => corner(c, t, f, { ...crashState(t), eth: { x: 1620, p: { mood: "shock", flip: true } } }), { k: "push", amt: 0.7, x: 400, y: 860 }),
  CUT(BL(3, "horn gets stuck"), (c, t, f) => corner(c, t, f, { ...crashState(t), eth: { x: 1620, p: { mood: "shock", flip: true } } }), { k: "push", amt: 0.3, x: 200, y: 720, shake: 0.2 }),
  CUT(BL(3, "Is everyone okay"), (c, t, f) => corner(c, t, f, { ...crashState(t), man: { mood: "worry", arms: "up", armK: 0.7 }, eth: { x: 1620, p: { mood: "shock", flip: true } } }), { k: "push", amt: 0.45, x: 560, y: 640 }),
  CUT(BL(3, "Nobody is hurt"), (c, t, f) => corner(c, t, f, { ...crashState(t), eth: { x: 1620, p: { mood: "worry", flip: true } } }), { k: "pull", amt: 0.15 }),
  CUT(BL(3, "But Ethan cant breathe"), (c, t, f) => cornerCU(c, ETHAN, { mood: "gulp", flip: true }, 960, 470, 1250, f), { k: "push", amt: 0.12, shake: 0.25 }),
  CUT(BL(3, "Hes seen this before"), (c, t) => doubleExposure(c, t, "corner", 2), { k: "push", amt: 0.08 }),
  CUT(BL(3, "The same cars"), (c, t, f) => corner(c, t, f, { ...crashState(t), tint: 0.2 }), { k: "push", amt: 0.6, x: 400, y: 720 }),
  CUT(BL(3, "The same corner"), (c, t, f) => corner(c, t, f, { ...crashState(t), tint: 0.2 }), { k: "push", amt: 1.2, x: 1380, y: 260 }),
  CUT(BL(3, "The same coffee"), (c, t, f) => corner(c, t, f, { ...crashState(t), tint: 0.2 }), { k: "push", amt: 1.4, x: 1100, y: 980 }),
  CUT(BL(3, "These arent coincidences"), (c, t, f) => cornerCU(c, ETHAN, { mood: "angry", flip: true }, 960, 470, 1250, f), { k: "push", amt: 0.14, x: 960, y: 400 }),
  CUT(BL(3, "He has lived this moment"), (c, t, f) => corner(c, t, f, { ...crashState(t), eth: { x: 1620, p: { mood: "worry", flip: true } }, tint: 0.3 }), { k: "push", amt: 0.2, x: 1620, y: 640 }),
  CUT(BL(3, "Ethan runs the whole way"), (c, t, f) => { const n = wk(t, BL(3, "Ethan runs the whole way"), 1.6, 1620, 2300, 430, 1.1); corner(c, t, f, { ...crashState(t), eth: n }); }, { k: "push", amt: 0.06 }),
  CUT(BL(3, "He doesnt look back"), (c, t, f) => { const n = wk(t, BL(3, "He doesnt look back"), 3.2, -200, 2100, 500, 1.1); c.save(); c.filter = "sepia(0.35) brightness(0.85)"; street(c, t, f, { me: { x: n.x, p: { ...n.p, mood: "worry" } } }); c.restore(); }, { k: "pan", dx: 60 }),
  /* PAYING ATTENTION */
  CUT(S0(4), (c, t, f) => kitchen(c, t, f, { night: true, ethanX: 980, ethanP: { mood: "worry", noBlink: true }, mom: { mood: "smile" } }), { k: "push", amt: 0.1, x: 980, y: 520 }),
  CUT(BL(4, "At dinner the weatherman"), (c, t, f) => { c.fillStyle = "#0a0b10"; c.fillRect(0, 0, WIDTH, H); tv(c, t, 960, 520, 2.6, f); vign(c, 0.6); }, { k: "push", amt: 0.06 }),
  CUT(BL(4, "This time Ethan says it too"), (c, t, f) => bgCU(c, "kitchen_night", ETHAN, { mood: "angry", noBlink: true }, f), { k: "push", amt: 0.1 }),
  CUT(BL(4, "At the exact same time"), (c, t, f) => kitchen(c, t, f, { night: true, ethanX: 980, ethanP: { mood: "worry" }, lily: { mood: "smile" } }), { k: "push", amt: 0.3, x: 870, y: 620 }),
  CUT(BL(4, "Ethan Youre copying me"), (c, t, f) => bgCU(c, "kitchen_night", LILY, { mood: "laugh", arms: "point", armK: 1 }, f, 960, 520, 1000), P(4, "Youre copying me", 0.12, 960, 460)),
  CUT(BL(4, "Mom laughs"), (c, t, f) => kitchen(c, t, f, { night: true, ethanX: 980, ethanP: { mood: "worry" }, mom: { mood: "laugh" }, lily: { mood: "laugh" } }), { k: "push", amt: 0.1, x: 1340, y: 560 }),
  CUT(BL(4, "Ethan doesnt"), (c, t, f) => bgCU(c, "kitchen_night", ETHAN, { mood: "worry", noBlink: true }, f), { k: "push", amt: 0.1 }),
  CUT(BL(4, "Mom Whats tomorrow"), (c, t, f) => bgCU(c, "kitchen_night", ETHAN, { mood: "worry" }, f), { k: "push", amt: 0.08 }),
  CUT(BL(4, "Wednesday honey"), (c, t, f) => bgCU(c, "kitchen_night", MOM, { mood: "smile", flip: true }, f), { k: "push", amt: 0.08 }),
  CUT(BL(4, "Taco day"), (c, t, f) => bgCU(c, "kitchen_night", LILY, { mood: "laugh", arms: "up", armK: 1 }, f, 960, 520, 1000), { k: "push", amt: 0.1 }),
  CUT(BL(4, "Ethan nods"), (c, t, f) => { bgCU(c, "kitchen_night", ETHAN, { mood: "worry", noBlink: true }, f); dark(c, 0.15); }, { k: "push", amt: 0.14, x: 960, y: 420 }),
  CUT(BL(4, "He checks the calendar"), (c, t) => calendarCU(c, t, BL(4, "Tuesday October fourteenth")), { k: "push", amt: 0.2, x: 1110, y: 590 }),
  CUT(BL(4, "He checks his phone"), (c, t) => phoneCU(c, t, "date"), { k: "push", amt: 0.25, x: 960, y: 400 }),
  CUT(BL(4, "That night"), (c, t, f) => { bedroomNight(c, t, f, 1); ethan(c, 760, RF, 520, { mood: "worry" }, f); dark(c, 0.2); }, { k: "push", amt: 0.06 }),
  CUT(BL(4, "He watches the clock"), (c, t) => { bedroomNight(c, t, 0, 0); dark(c, 0.6); digital(c, 960, 540, 2.4, t < BL(4, "Eleven fifty eight") ? "11:57" : "11:58"); }, { k: "push", amt: 0.15, x: 960, y: 540 }),
  CUT(BL(4, "His eyes close"), (c, t) => pov(c, t, { vis: 0, lids: 0.15 + 0.85 * ease(t, BL(4, "His eyes close") + 0.2, 1.2) }), { k: "still" }),
  /* IT'S CLOSER · first person */
  B(S0(5) - 1.2, (c, t) => pov(c, t, { vis: 0, lids: 1 - 0.85 * ease(t, S0(5) + 0.2, 1.0) }), { k: "still" }),
  B(BL(5, "His body doesnt"), (c, t) => pov(c, t, { vis: 0, lids: lids(t, 0.15), struggle: 1.3 }), { k: "still", shake: 0.15 }),
  B(BL(5, "Scientists say"), (c, t) => pov(c, t, { vis: 0, lids: lids(t, 0.15, [BL(5, "Your brain keeps") + 0.5]), struggle: 0.4 }), { k: "pan", dx: -240 }),
  B(BL(5, "For a few seconds"), (c, t) => pov(c, t, { vis: 0, lids: lids(t, 0.15), struggle: t > BL(5, "a body that wont move") ? 1.2 : 0.3 }), { k: "push", amt: 0.1 }),
  CUT(BL(5, "The corner is empty"), (c, t) => pov(c, t, { vis: 0, lids: lids(t, 0.14) }), { k: "push", amt: 0.4, x: CX, y: 460 }),
  CUT(BL(5, "Then Ethan sees it"), (c, t) => pov(c, t, { vis: ease(t, BL(5, "Then Ethan sees it") + 0.4, 1.2), near: 1, lids: lids(t, 0.14) }), { k: "pan", dx: 120 }),
  CUT(BL(5, "Its standing at the foot"), (c, t) => { const a = BL(5, "Its standing at the foot"); jolt(c, t, a, 20); pov(c, t, { vis: 1, near: 1, twitch: 0.8, lids: lids(t, 0.14) }); }, P(5, "Its standing at the foot", 0.25, 930, 440, 0.4)),
  CUT(BL(5, "It raises two long fingers"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "two", armK: ease(t, BL(5, "It raises two long fingers") + 0.2, 1.8), lids: lids(t, 0.14) }), { k: "push", amt: 0.2, x: 1060, y: 420 }),
  CUT(BL(5, "Two", 1), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "two", armK: 1, lids: lids(t, 0.14) }), { k: "push", amt: 0.7, x: 1090, y: 380 }),
  CUT(BL(5, "Then it points at the clock"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "clock", armK: ease(t, BL(5, "Then it points at the clock"), 1.6), lids: lids(t, 0.14) }), { k: "push", amt: 0.12, x: 700, y: 600 }),
  CUT(BL(5, "Eleven fifty nine"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "clock", armK: 1, lids: lids(t, 0.16) }), { k: "push", amt: 1.0, x: 255, y: 827 }),
  CUT(BL(5, "Then it points at Ethan"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "me", armK: ease(t, BL(5, "Then it points at Ethan"), 1.2), lids: lids(t, 0.14) }), P(5, "points at Ethan", 0.3, 900, 500, 0.2)),
  B(BL(5, "And slowly shakes its head"), (c, t) => pov(c, t, { vis: 1, near: 1, arm: "me", armK: 1, shake: 1, lids: lids(t, 0.14) }), { k: "push", amt: 0.3, x: 970, y: 400 }),
  CUT(BL(5, "Youve"), (c, t) => { const a = BL(5, "Youve"); jolt(c, t, a, 14); pov(c, t, { vis: 1, near: 1, arm: "me", armK: 1, shake: 1, lean: ease(t, a, 3), lids: lids(t, 0.14) }); glitch(c, t, BL(5, "here") + 0.7, 0.3, 0.6); }, { k: "push", amt: 0.6, x: 970, y: 380 }),
  B(BL(5, "Ethan blinks"), (c, t) => { const a = BL(5, "Ethan blinks"); const shut = t > a + 0.2 && t < a + 0.9; pov(c, t, { vis: t < a + 0.55 ? 1 : 0, near: 1, arm: "me", armK: 1, lids: shut ? 1 : lids(t, 0.14) }); }, { k: "still" }),
  B(BL(5, "Its gone"), (c, t) => pov(c, t, { vis: 0, lids: lids(t, 0.12) }), { k: "push", amt: 0.2, x: 900, y: 460 }),
  /* THE PIECES */
  CUT(S0(6), (c, t, f) => { const on = BL(6, "He turns on the lamp"); bedroomNight(c, t, f, t > on + 0.3 ? 1 : 0); ethan(c, 760, RF, 520, { mood: "worry" }, f); dark(c, t > on + 0.3 ? 0.1 : 0.5); }, { k: "push", amt: 0.06 }),
  CUT(BL(6, "and writes everything down"), (c, t) => listCU(c, t, L6), { k: "push", amt: 0.06 }),
  B(BL(6, "The other Ethan across"), (c, t) => listCU(c, t, L6), { k: "pan", dx: 0 }),
  CUT(BL(6, "It isnt"), (c, t) => listCU(c, t, L6, BL(6, "Its the same day")), P(6, "Its the same day", 0.12, 960, 880)),
  CUT(BL(6, "And the thing in his room"), (c, t, f) => { bgCU(c, "bedroom_night", ETHAN, { mood: "worry" }, f); glow(c, 400, 600, 600, "rgba(255,190,110,A)", 0.3); }, { k: "push", amt: 0.1 }),
  CUT(BL(6, "Its counting"), (c, t) => listCU(c, t, L6, 0, BL(6, "Two fingers")), { k: "push", amt: 0.5, x: 1390, y: 400 }),
  CUT(BL(6, "He searches online"), (c, t) => searchCU(c, t, BL(6, "He searches online") + 0.3), { k: "push", amt: 0.75, x: 960, y: 330 }),
  CUT(BL(6, "But one old post"), (c, t) => postCU(c, t, BL(6, "It holds up fingers"), BL(6, "When it runs out"), BL(6, "The kid never posted")), { k: "push", amt: 0.1, x: 900, y: 520 }),
  CUT(BL(6, "When it runs out"), (c, t) => { const a = BL(6, "When it runs out"); jolt(c, t, a, 10); postCU(c, t, 0, a, BL(6, "The kid never posted")); }, P(6, "When it runs out", 0.15, 900, 560)),
  CUT(BL(6, "The post is three years old"), (c, t) => postCU(c, t, 0, 0, BL(6, "The kid never posted")), { k: "push", amt: 0.25, x: 760, y: 780 }),
  CUT(BL(6, "The clock on his phone"), (c, t) => callCU(c, t), { k: "push", amt: 0.1, x: 960, y: 500 }),
  CUT(BL(6, "Then he remembers"), (c, t, f) => { c.save(); c.filter = "sepia(0.55) brightness(0.85)"; bgCU(c, "hallway", MAYA, { mood: "worry", flip: true }, f); c.restore(); glitch(c, t, BL(6, "Then he remembers"), 0.25, 0.4); }, { k: "push", amt: 0.1 }),
  CUT(BL(6, "Ethan puts the phone down"), (c, t, f) => { bgCU(c, "bedroom_night", ETHAN, { mood: "worry" }, f); glow(c, 400, 600, 600, "rgba(255,190,110,A)", 0.3); }, { k: "push", amt: 0.1 }),
  CUT(BL(6, "Maybe he has made it"), (c, t) => ghostsIn(c, t, "bedroom_night", Math.min(8, 1 + Math.floor((t - BL(6, "Maybe he has made it")) * 3))), { k: "pull", amt: 0.2 }),
  CUT(BL(6, "What do you think"), (c, t) => { listCU(c, t, L6, 0, 0); dark(c, 0.35); }, { k: "push", amt: 0.1 }),
  /* THE TEST */
  CUT(S0(7), (c, t, f) => { bgCU(c, "bedroom_night", ETHAN, { mood: "angry" }, f); glow(c, 400, 600, 600, "rgba(255,190,110,A)", 0.3); }, { k: "push", amt: 0.1 }),
  CUT(BL(7, "He tears a page"), (c, t) => { const a = BL(7, "He tears a page"); noteCU(c, t, { l1: 0 }); flash(c, t, a + 0.3, "255,255,255", 0.08); }, { k: "push", amt: 0.06 }),
  CUT(BL(7, "If you find this"), (c, t) => noteCU(c, t, { l1: (t - BL(7, "If you find this")) / 2.6 }), { k: "push", amt: 0.15, x: 860, y: 440 }),
  CUT(BL(7, "He folds it"), (c, t) => shelfCU(c, t, { noteIn: (t - BL(7, "inside his old math book")) / 0.8 }), { k: "push", amt: 0.12, x: 1000, y: 500 }),
  CUT(BL(7, "Nobody ever touches"), (c, t) => { shelfCU(c, t, { noteIn: 1 }); c.save(); c.globalAlpha = 0.25; for (let i = 0; i < 80; i++) circ(c, 820 + rnd(i) * 400, 300 + rnd(i * 3) * 30, 2, "#ddd", 0); c.restore(); }, { k: "push", amt: 0.2, x: 1020, y: 520 }),
  CUT(BL(7, "Then he sets three alarms"), (c, t) => alarmsCU(c, t, [BL(7, "Eleven fifty"), BL(7, "Eleven fifty five"), BL(7, "Eleven fifty eight")]), { k: "push", amt: 0.45, x: 960, y: 480 }),
  CUT(BL(7, "This time he is going"), (c, t, f) => { bgCU(c, "bedroom_night", ETHAN, { mood: "angry", noBlink: true }, f); glow(c, 400, 600, 600, "rgba(255,190,110,A)", 0.3); }, { k: "push", amt: 0.14, x: 960, y: 420 }),
  CUT(BL(7, "If tomorrow is really"), (c, t, f) => { bedroomNight(c, t, f, 1); ethan(c, 1000, RF, 520, { mood: "worry", flip: true }, f); dark(c, 0.3); }, { k: "push", amt: 0.08 }),
  CUT(BL(7, "But if its still Tuesday"), (c, t, f) => { bgCU(c, "bedroom_night", ETHAN, { mood: "gulp" }, f); dark(c, 0.2); }, { k: "push", amt: 0.14, x: 960, y: 420 }),
  CUT(BL(7, "The clock turns"), (c, t) => { bedroomNight(c, t, 0, 0); dark(c, 0.6); digital(c, 960, 540, 2.4, t < BL(7, "eleven fifty nine") + 0.4 ? "11:58" : "11:59"); }, P(7, "eleven fifty nine", 0.1, 960, 540)),
  CUT(BL(7, "Then everything goes black"), (c, t) => { const a = BL(7, "goes black"); if (t < a + 0.2) { bedroomNight(c, t, 0, 0); dark(c, 0.6); digital(c, 960, 540, 2.4, "11:59"); glitch(c, t, a - 0.3, 0.5, 1); } else { c.fillStyle = "#000"; c.fillRect(0, 0, WIDTH, H); } }, { k: "still" }),
  /* THE NOTE */
  CUT(S0(8), (c, t) => { plate(c, "bedroom_day"); dark(c, 0.35); digital(c, 960, 540, 2.4, "7:00", 1, t); }, { k: "still" }),
  CUT(BL(8, "Birds"), (c, t, f) => bedroomDay(c, t, f, { x: 960, mood: "worry" }), { k: "push", amt: 0.06 }),
  CUT(BL(8, "Tuesday October fourteenth"), (c, t) => phoneCU(c, t, "date"), P(8, "Tuesday October fourteenth", 0.12, 960, 400)),
  CUT(BL(8, "He runs to the shelf"), (c, t, f) => { const n = wk(t, BL(8, "He runs to the shelf"), 1.2, 900, 1550, 520, 1); bedroomDay(c, t, f, { x: -999 }); ethan(c, n.x, RF, 520, { ...n.p, mood: "worry" }, f); }, { k: "push", amt: 0.06 }),
  CUT(BL(8, "Pulls out the math book"), (c, t) => shelfCU(c, t, { day: true, out: ease(t, BL(8, "Pulls out") + 0.2, 0.8) }), { k: "push", amt: 0.1 }),
  CUT(BL(8, "The note is still there"), (c, t) => noteCU(c, t, { l1: 1, folds: true }), P(8, "still there", 0.1, 860, 440)),
  CUT(BL(8, "His words"), (c, t) => noteCU(c, t, { l1: 1, folds: true }), { k: "push", amt: 0.3, x: 700, y: 400 }),
  CUT(BL(8, "But underneath"), (c, t) => noteCU(c, t, { l1: 1, folds: true, l2: 0 }), { k: "push", amt: 0.25, x: 960, y: 700 }),
  CUT(BL(8, "You figured it out again"), (c, t) => { const a = BL(8, "You figured it out again"); jolt(c, t, a, 18); noteCU(c, t, { l1: 1, folds: true, l2: (t - a) / 1.6 }); glitch(c, t, a + 0.05, 0.3, 0.5); }, P(8, "You figured it out again", 0.2, 900, 740, 0.3)),
  CUT(BL(8, "So who wrote it"), (c, t, f) => bgCU(c, "bedroom_day", ETHAN, { mood: "shock" }, f), { k: "push", amt: 0.1 }),
  CUT(BL(8, "And how many times"), (c, t) => ghosts(c, t, Math.min(8, 1 + Math.floor((t - BL(8, "And how many times")) * 2.5))), { k: "pull", amt: 0.2 }),
  CUT(BL(8, "Tell me in the comments"), (c, t) => { c.fillStyle = "#040407"; c.fillRect(0, 0, WIDTH, H); const a = BL(8, "Tell me in the comments"); txt(c, "EPISODE 3", 960, 450, 60, "#e5233a", "Inter, Arial", 900, ease(t, a, 0.4)); txt(c, "THE WRONG WAY OUT", 960, 550, 84, "#f2f2f6", "Inter, Arial", 900, ease(t, a + 0.3, 0.4)); }, { k: "push", amt: 0.05 }),
  CUT(BL(8, "Because next time"), (c, t, f) => { const a = BL(8, "what the other Ethan did"); otherFaceCU(c, t, f, t > a ? 1 : 0); dark(c, 0.15); if (t > a) { jolt(c, t, a, 12); glitch(c, t, a, 0.3, 0.6); } }, { k: "push", amt: 0.15, x: 960, y: 480 }),
];
export const STAMP_SECS = new Set([1, 2, 3, 4, 8]);
