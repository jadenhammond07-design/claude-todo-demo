// THE DAY THAT REFUSED TO END · Episode 1. Detailed painted plates (public/loop-ep1/*.png) + live characters.
// Sleep-paralysis scenes are FIRST PERSON (pov()): blanket, tunnel blur, eyelids, breathing, the figure in the corner.
import { W as WIDTH, H, INK, clamp, lerp, ease, rr, circ, line } from "./kit2d";
import { stick, SL } from "./stick";
import TL from "./lp1_tl.json";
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
export const PLATES = ["street", "bedroom_day", "bedroom_night", "kitchen_day", "kitchen_night", "hallway", "classroom", "store", "pov"];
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
const person = (c: C, L: SL, p: any, x: number, fy: number, h = 520) => stick(c, L, p, x, fy, h * HH);
const ETHAN: SL = { item: "hoodie", col: "#2f5fa8", hair: "#3a2614", pants: "#2a2e3a" };
const OTHER: SL = { ...ETHAN, stare: true };
const MOM: SL = { item: "cardigan", col: "#a8546a", tail: "#5a3a24", pants: "#3a3440" };
const LILY: SL = { item: "dress", col: "#f08ab0", tail: "#7a4a24" };
const MAYA: SL = { item: "jacket", col: "#d89a30", tail: "#1a120c", pants: "#2a3046" };
const RAIN: SL = { item: "jacket", col: "#f0c020", cap: "#e0b010", pants: "#2a2e36" };
const STUD: SL[] = [{ item: "shirt", col: "#5a7a9a", hair: "#111" }, { item: "jacket", col: "#7a6a4a", hair: "#5a3a1a" }, { item: "shirt", col: "#9a5ad8", tail: "#c0702a" }, { item: "shirt", col: "#3a8a5a", hair: "#2a1a10" }, { item: "hoodie", col: "#8a3a3a", tail: "#2a1a10" }];
const KID = 0.62;
function wk(t: number, t0: number, d: number, x0: number, x1: number, h: number, amp = 0.5) { const u = clamp((t - t0) / d), x = lerp(x0, x1, u), moving = t >= t0 && t < t0 + d; return { x, p: { walk: Math.abs(x - x0) / (0.07 * h * HH * amp), speed: moving ? amp : 0, flip: x1 < x0 } }; }
// white headphones around the neck (sits on the stick figure's neck)
function phones(c: C, x: number, fy: number, h: number) { const hh = h * HH, y = fy - hh * 0.752, cx = hh * 0.06, lw = Math.max(2, hh * 0.006);
  c.save(); c.lineCap = "round";
  // band: goes from each ear cup up and behind the neck (it disappears under the chin)
  for (const s of [-1, 1]) { c.strokeStyle = INK; c.lineWidth = Math.max(4, hh * 0.016); c.beginPath(); c.moveTo(x + s * cx, y - hh * 0.02); c.quadraticCurveTo(x + s * cx * 0.95, y - hh * 0.045, x + s * hh * 0.03, y - hh * 0.05); c.stroke(); c.strokeStyle = "#f4f4f4"; c.lineWidth = Math.max(2.5, hh * 0.01); c.stroke(); }
  // ear cups resting on the collar, turned a little outward
  for (const s of [-1, 1]) { c.save(); c.translate(x + s * cx, y); c.rotate(s * 0.35); c.fillStyle = "#f4f4f4"; c.strokeStyle = INK; c.lineWidth = lw; c.beginPath(); c.ellipse(0, 0, hh * 0.019, hh * 0.027, 0, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#c9ccd2"; c.beginPath(); c.ellipse(s * hh * 0.004, 0, hh * 0.009, hh * 0.016, 0, 0, 7); c.fill(); c.restore(); }
  c.restore(); }
function ethan(c: C, x: number, fy: number, h: number, p: any, f: number, other = false) { person(c, other ? OTHER : ETHAN, { t: f, ...p }, x, fy, h); phones(c, x + (p.walk !== undefined && p.speed ? 0 : 0), fy, h); }
const cu = (c: C, L: SL, pose: any, x: number, y0: number, h: number) => person(c, L, pose, x, y0 + 0.895 * h * HH, h);

/* ---------- props ---------- */
function table(c: C, x: number, w: number, top = 830, col = "#6a4a32") { rr(c, x - w / 2, top, w, 26, 6, col, 5); rr(c, x - w / 2 + 20, top + 26, w - 40, H - top, 0, "#4a3424", 5); }
function digital(c: C, x: number, y: number, s: number, txt2: string, ring = 0, t = 0) { c.save(); c.translate(x + (ring ? Math.sin(t * 90) * 6 * s : 0), y); c.scale(s, s); rr(c, -170, -70, 340, 140, 26, "#16181e", 6); rr(c, -150, -52, 300, 104, 12, "#060708", 3); c.fillStyle = "#ff3030"; c.font = "700 92px 'Courier New', monospace"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(txt2, 0, 4); c.restore(); glow(c, x, y, 260 * s, "rgba(255,40,40,A)", 0.35); }
function phoneCU(c: C, t: number, mode: "calls" | "msg" | "photo", k = 1) { c.fillStyle = "#07080b"; c.fillRect(0, 0, WIDTH, H); glow(c, 960, 540, 700, "rgba(120,170,255,A)", 0.18);
  rr(c, 700, 40, 520, 1000, 60, "#14161c", 8); rr(c, 724, 70, 472, 940, 40, "#f4f5f7", 0); c.fillStyle = "#111"; c.font = "700 26px Inter, Arial"; c.textAlign = "center"; c.fillText("7:42", 960, 110);
  if (mode === "calls") { txt(c, "Recents", 960, 190, 44, "#111"); txt(c, "No recent calls", 960, 520, 34, "#8a8e98", "Inter, Arial", 600); }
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
function pillowCU(c: C, t: number) { plate(c, "bedroom_night"); c.save(); c.translate(960, 600); c.scale(2.6, 2.6); c.translate(-175, -670); c.drawImage(IMG.bedroom_night, 0, 0, WIDTH, H); c.restore(); c.save(); c.translate(960, 560); c.strokeStyle = "#f4f4f4"; c.lineWidth = 16; c.beginPath(); c.arc(0, 0, 120, Math.PI * 1.1, Math.PI * 1.9); c.stroke(); circ(c, -112, 50, 40, "#f4f4f4", 5); circ(c, 112, 50, 40, "#f4f4f4", 5); c.restore(); glow(c, 960, 560, 400, "rgba(170,190,255,A)", 0.15); vign(c, 0.6); }
function backpackCU(c: C) { c.fillStyle = "#0c0e14"; c.fillRect(0, 0, WIDTH, H); rr(c, 660, 220, 600, 720, 120, "#4a4e58", 8); rr(c, 740, 560, 440, 300, 50, "#3e424c", 6); line(c, [[700, 330], [1220, 330]], "#c8c8cc", 8); rr(c, 1170, 316, 30, 54, 6, "#d8d8dc", 4); glow(c, 960, 500, 600, "rgba(140,160,220,A)", 0.12); vign(c, 0.7); }
function tv(c: C, t: number, x: number, y: number, s: number, f: number) { c.save(); c.translate(x, y); c.scale(s, s); rr(c, -200, -130, 400, 250, 14, "#111317", 6); c.save(); c.beginPath(); c.rect(-184, -114, 368, 218); c.clip(); const g = c.createLinearGradient(0, -114, 0, 104); g.addColorStop(0, "#2a5aa8"); g.addColorStop(1, "#1a3a78"); c.fillStyle = g; c.fillRect(-184, -114, 368, 218);
  c.fillStyle = "#4aa060"; c.beginPath(); c.moveTo(-20, -60); c.lineTo(140, -80); c.lineTo(170, 40); c.lineTo(10, 70); c.closePath(); c.fill(); circ(c, 80, -20, 26, "#ffd23a", 3); txt(c, "68°", 80, 40, 34, "#fff");
  stick(c, { item: "jacket", col: "#3a3e48", hair: "#222" }, { t: f, arms: "point", mood: "smile" }, -110, 150, 220); c.restore(); c.restore(); glow(c, x, y, 320 * s, "rgba(120,170,255,A)", 0.25); }
function wallClock(c: C, x: number, y: number, r: number, t: number, frozen: number) { circ(c, x, y, r, "#fbfbf8", r * 0.08); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; line(c, [[x + Math.cos(a) * r * 0.78, y + Math.sin(a) * r * 0.78], [x + Math.cos(a) * r * 0.9, y + Math.sin(a) * r * 0.9]], INK, r * 0.05); }
  const sec = frozen >= 0 ? frozen : Math.floor(t); const sa = sec / 60 * Math.PI * 2 - Math.PI / 2; line(c, [[x, y], [x + Math.cos(-Math.PI / 2 + 0.5) * r * 0.5, y + Math.sin(-Math.PI / 2 + 0.5) * r * 0.5]], INK, r * 0.07); line(c, [[x, y], [x + Math.cos(-0.3) * r * 0.72, y + Math.sin(-0.3) * r * 0.72]], INK, r * 0.05); line(c, [[x, y], [x + Math.cos(sa) * r * 0.82, y + Math.sin(sa) * r * 0.82]], "#e5233a", r * 0.025); circ(c, x, y, r * 0.06, "#e5233a", 0); }
function doubleExposure(c: C, t: number) { c.fillStyle = "#000"; c.fillRect(0, 0, WIDTH, H); c.save(); c.globalAlpha = 0.75; c.drawImage(IMG.hallway, 0, 0, WIDTH, H); c.globalAlpha = 0.35; const o = 40 + Math.sin(t * 2) * 30; c.drawImage(IMG.hallway, o, -o * 0.4, WIDTH, H); c.restore(); ethan(c, 820, 1040, 600, { mood: "worry" }, t * 30); c.save(); c.globalAlpha = 0.35; ethan(c, 820 + o, 1040 - o * 0.4, 600, { mood: "worry" }, t * 30); c.restore(); vign(c, 0.6); }

/* ---------- the figure (seen in first person) ---------- */
const CX = 1180, FLOOR = 800, CEIL = 150;
const OFF: { a?: HTMLCanvasElement; b?: HTMLCanvasElement } = {};
function cv(k: "a" | "b") { if (!OFF[k]) { OFF[k] = document.createElement("canvas"); OFF[k]!.width = WIDTH; OFF[k]!.height = H; } const x = OFF[k]!; const g = x.getContext("2d")!; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, WIDTH, H); g.filter = "none"; g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; return { cnv: x, g }; }
type Fig = { wisps?: boolean; vis: number; arm?: "hang" | "door" | "me"; armK?: number; shake?: number; lean?: number; twitch?: number };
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
  const arm = (S: number[], ex: number, ey: number, wx: number, wy: number, fl = 64) => { g.lineWidth = 7; g.beginPath(); g.moveTo(S[0], S[1]); g.lineTo(ex, ey); g.lineTo(wx, wy); g.stroke(); g.beginPath(); g.arc(ex, ey, 5, 0, 7); g.fill(); const ang = Math.atan2(wy - ey, wx - ex); g.lineWidth = 3.2; for (let i = -2; i <= 2; i++) { const a2 = ang + i * 0.13; g.beginPath(); g.moveTo(wx, wy); g.quadraticCurveTo(wx + Math.cos(a2) * fl * 0.55, wy + Math.sin(a2) * fl * 0.55, wx + Math.cos(a2 + 0.2) * fl * (i === 0 ? 1.25 : 1), wy + Math.sin(a2 + 0.2) * fl * (i === 0 ? 1.25 : 1)); g.stroke(); } };
  arm(lS, bx - 66, 450, bx - 58, 700);
  const k = clamp(o.armK ?? 0);
  if (o.arm === "door") arm(rS, lerp(bx + 70, bx + 170, k), lerp(480, 320, k), lerp(bx + 60, bx + 340, k), lerp(735, 330, k), 64 + 40 * k);
  else if (o.arm === "me") { arm(rS, lerp(bx + 70, bx - 30, k), lerp(480, 470, k), lerp(bx + 60, bx - 240, k), lerp(735, 615, k), 64 + 90 * k); }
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
type Pov = Fig & { clock?: string; lids?: number; blur?: number; struggle?: number; door?: number };
function pov(c: C, t: number, o: Pov) {
  const br = Math.sin(t * 1.9);
  c.save(); c.translate(960, 540); c.scale(1 + 0.006 * br, 1 + 0.006 * br); c.translate(-960, -540 + br * 3);
  if ((o.struggle ?? 0) > 0) c.translate(Math.sin(t * 31) * 4 * o.struggle!, Math.cos(t * 27) * 3 * o.struggle!);
  plate(c, "pov"); c.save(); c.globalCompositeOperation = "screen"; c.fillStyle = "rgba(40,55,90,.22)"; c.fillRect(-100, -100, WIDTH + 200, H + 200); c.restore();
  if (o.door) { c.save(); c.globalAlpha = 0.9; c.fillStyle = "#000"; c.beginPath(); c.moveTo(1460, 220); c.lineTo(1460 + 60 * o.door, 210); c.lineTo(1460 + 60 * o.door, 828); c.lineTo(1460, 820); c.closePath(); c.fill(); c.restore(); }
  if (o.vis > 0.01) { const gl = c.createRadialGradient(CX, 430, 40, CX, 430, 420); gl.addColorStop(0, `rgba(80,100,160,${0.28 * o.vis})`); gl.addColorStop(1, 'rgba(80,100,160,0)'); c.fillStyle = gl; c.fillRect(CX - 450, 0, 900, 900); }
  figure(c, t, o);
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

/* ---------- beats ---------- */
const BL = (sec: number, ph: string, nth = 0) => W(sec, ph, nth);
export const IMP: CBeat[] = [
  /* COLD OPEN · first person */
  B(0, (c, t) => pov(c, t, { vis: 0.25 * clamp(t / 6), lids: lids(t, 0.5 - 0.35 * clamp(t / 2.5), [4.2]), struggle: 0.3 }), { k: "still" }),
  B(BL(0, "Something is standing in the corner"), (c, t) => pov(c, t, { vis: 0.25 + 0.6 * ease(t, BL(0, "Something is standing"), 3), lids: lids(t, 0.14) }), { k: "push", amt: 0.35, x: CX, y: 420 }),
  CUT(BL(0, "Too tall"), (c, t) => pov(c, t, { vis: 0.9, lids: lids(t, 0.12), twitch: t > BL(0, "Too thin") ? 1 : 0 }), { k: "push", amt: 0.25, x: CX, y: 300 }),
  B(BL(0, "It lifts one long finger"), (c, t) => pov(c, t, { vis: 1, arm: "me", armK: ease(t, BL(0, "It lifts one long finger"), 2.2), lids: lids(t, 0.12) }), { k: "push", amt: 0.22, x: CX - 60, y: 520 }),
  CUT(BL(0, "Not again"), (c, t) => { const a = BL(0, "Not again"); jolt(c, t, a, 14); pov(c, t, { vis: 1, arm: "me", armK: 1, lean: ease(t, a, 2), lids: lids(t, 0.14), shake: 1 }); glitch(c, t, a + 1.2, 0.3, 0.6); }, { k: "push", amt: 0.5, x: CX + 40, y: 260 }),
  { s: (TLS.find((x: any) => x.card === "title").start as number) - 0.6, card: true, draw: (c: C, t: number) => { const t0 = (TLS.find((x: any) => x.card === "title").start as number) - 0.6; card(c, t, t0, "THE DAY THAT REFUSED TO END", "EPISODE 1  ·  SOMETHING ISN'T RIGHT"); glitch(c, t, t0, 0.25, 0.5); } } as any,
  /* TUESDAY MORNING */
  B(S0(1), (c, t, f) => { c.fillStyle = "#040407"; c.fillRect(0, 0, WIDTH, H); txt(c, "12 HOURS EARLIER", 960, 540, 70, "#f2f2f6", "Inter, Arial", 900, ease(t, S0(1), 0.4)); }, { k: "still" }),
  CUT(BL(1, "Ethan Cole is sixteen"), (c, t, f) => bedroomDay(c, t, f, { mood: "smile", arms: t < BL(1, "And his life") + 1 ? "up" : undefined, armK: 1 }), { k: "push", amt: 0.06 }),
  CUT(BL(1, "His alarm goes off at seven"), (c, t, f) => { plate(c, "bedroom_day"); dark(c, 0.35); digital(c, 960, 540, 2.4, t < BL(1, "Twice") ? "7:00" : "7:09", t < BL(1, "He hits snooze") ? 1 : 0, t); if (t > BL(1, "He hits snooze") && t < BL(1, "He hits snooze") + 0.25) flash(c, t, BL(1, "He hits snooze"), "255,255,255", 0.1); }, P(1, "He hits snooze", 0.12, 960, 540)),
  CUT(BL(1, "Downstairs his mom is making pancakes"), (c, t, f) => kitchen(c, t, f, {}), { k: "push", amt: 0.06 }),
  B(BL(1, "Morning sleepyhead"), (c, t, f) => { kitchen(c, t, f, { ethanX: 1000, ethanP: { flip: false } }); }, { k: "push", amt: 0.12, x: 1150, y: 520 }),
  CUT(BL(1, "Ethan look"), (c, t, f) => { plate(c, "kitchen_day"); c.save(); c.filter = "blur(4px)"; c.drawImage(IMG.kitchen_day, 0, 0); c.restore(); cu(c, LILY, { t: f, mood: "laugh", arms: "up", armK: 0.7 }, 960, 520, 1100 * 0.9); vign(c, 0.5); }, { k: "push", amt: 0.06 }),
  CUT(BL(1, "She holds up the drawing"), (c, t) => drawingCU(c, t), { k: "push", amt: 0.14, x: 960, y: 500 }),
  CUT(BL(1, "Ethan laughs"), (c, t, f) => { const n = wk(t, BL(1, "grabs a pancake") + 0.4, 2.6, 1000, 2100, 520, 0.6); kitchen(c, t, f, { ethanX: n.x, ethanP: { ...n.p, mood: "laugh" } }); }, { k: "pan", dx: 80 }),
  /* ACROSS THE STREET */
  CUT(S0(2), (c, t, f) => { const n = wk(t, S0(2), 11, 120, 860, 500, 0.5); street(c, t, f, { me: n }); }, { k: "pan", dx: -60 }),
  B(BL(2, "Then Ethan stops"), (c, t, f) => street(c, t, f, { me: { x: 860, p: { mood: "worry" } } }), { k: "push", amt: 0.12, x: 860, y: 600 }),
  CUT(BL(2, "Someone is standing on the other side"), (c, t, f) => street(c, t, f, { me: { x: 560, p: { mood: "shock" } }, other: 1380 }), { k: "push", amt: 0.18, x: 1100, y: 520 }),
  CUT(BL(2, "Blue hoodie"), (c, t, f) => street(c, t, f, { other: 1380 }), { k: "push", amt: 1.0, x: 1380, y: 480 }),
  CUT(BL(2, "Its him"), (c, t, f) => { plate(c, "street"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.street, 0, 0); c.restore(); cu(c, ETHAN, { t: f, mood: "shock" }, 960, 470, 1250); phones(c, 960, 470 + 0.895 * 1250 * HH, 1250); vign(c, 0.55); }, P(2, "Its him", 0.2, 960, 420, 0.3)),
  CUT(BL(2, "The other Ethan isnt moving"), (c, t, f) => otherFaceCU(c, t, f, 0), { k: "push", amt: 0.1 }),
  CUT(BL(2, "A truck rolls by"), (c, t, f) => { const a = BL(2, "A truck rolls by"); const x = lerp(-1100, 3300, clamp((t - a) / 3.8)); street(c, t, f, { me: { x: 560, p: { mood: "worry" } }, other: x > 1550 ? undefined : 1380, truckX: x }); }, { k: "push", amt: 0.06 }),
  B(BL(2, "the sidewalk is empty"), (c, t, f) => street(c, t, f, { me: { x: 560, p: { mood: "shock" } } }), { k: "push", amt: 0.3, x: 1380, y: 520 }),
  CUT(BL(2, "Ethan looks up and down the street"), (c, t, f) => street(c, t, f, { me: { x: 860, p: { mood: "worry", flip: Math.floor((t - BL(2, "Ethan looks up")) / 0.9) % 2 === 0 } } }), { k: "push", amt: 0.08 }),
  B(BL(2, "He tells himself"), (c, t, f) => { plate(c, "street"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.street, 0, 0); c.restore(); cu(c, ETHAN, { t: f, mood: "gulp" }, 960, 470, 1250); phones(c, 960, 470 + 0.895 * 1250 * HH, 1250); vign(c, 0.55); }, { k: "push", amt: 0.06 }),
  CUT(BL(2, "And he keeps walking"), (c, t, f) => { const n = wk(t, BL(2, "And he keeps walking"), 4, 600, 2100, 500, 0.85); street(c, t, f, { me: n }); }, { k: "pan", dx: 60 }),
  /* SMALL THINGS */
  CUT(S0(3), (c, t, f) => { const n = wk(t, S0(3) + 0.6, 2.4, 2100, 1180, 590, 0.55); hallway(c, t, f, { mayaX: n.x, mayaP: { ...n.p } }); }, { k: "push", amt: 0.06 }),
  B(BL(3, "So did you ever figure it out"), (c, t, f) => hallway(c, t, f, { mayaP: { mood: "smile", arms: "shrug", armK: 0.6 } }), { k: "push", amt: 0.1, x: 980, y: 520 }),
  CUT(BL(3, "What thing"), (c, t, f) => { plate(c, "hallway"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.hallway, 0, 0); c.restore(); cu(c, ETHAN, { t: f, mood: "worry" }, 960, 470, 1250); phones(c, 960, 470 + 0.895 * 1250 * HH, 1250); vign(c, 0.5); }, { k: "push", amt: 0.06 }),
  CUT(BL(3, "Ethan You called me at midnight"), (c, t, f) => { plate(c, "hallway"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.hallway, 0, 0); c.restore(); cu(c, MAYA, { t: f, mood: "worry", flip: true }, 960, 470, 1250); vign(c, 0.5); }, P(3, "You called me at midnight", 0.14, 960, 420)),
  CUT(BL(3, "Ethan didnt call anyone"), (c, t, f) => hallway(c, t, f, { ethP: { mood: "worry", arms: "hold", armK: 1 }, mayaP: { mood: "worry" } }), { k: "push", amt: 0.1, x: 800, y: 560 }),
  CUT(BL(3, "He checks his phone"), (c, t) => phoneCU(c, t, "calls"), { k: "push", amt: 0.1, x: 960, y: 520 }),
  CUT(BL(3, "At lunch"), (c, t, f) => { const a = BL(3, "walk into the corner store"); const n = wk(t, a - 2.5, 3, 1700, 960, 300, 0.5); store(c, t, f, { x: n.x, p: n.p, a: 1 - clamp((t - (a + 0.6)) / 0.4) }); }, { k: "push", amt: 0.08, x: 1000, y: 560 }),
  CUT(BL(3, "Ethan takes one bite"), (c, t, f) => { plate(c, "store"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.store, 0, 0); c.restore(); cu(c, ETHAN, { t: f, mood: "smile", arms: "hold", armK: 1 }, 960, 470, 1250); rr(c, 1080, 880, 200, 90, 24, "#e8d6a8", 5); vign(c, 0.5); }, { k: "push", amt: 0.06 }),
  CUT(BL(3, "The same man walks out"), (c, t, f) => { const a = BL(3, "The same man walks out"); const n = wk(t, a, 4, 960, 1800, 300, 0.5); store(c, t, f, { x: n.x, p: n.p, bag: true, a: clamp((t - a) / 0.3) }, { mood: "shock", arms: "hold", armK: 0.8 }); }, P(3, "Three seconds later", 0.14, 1100, 560)),
  CUT(BL(3, "in sixth period"), (c, t, f) => { const st = BL(3, "the classroom clock stops"), go = BL(3, "Then it starts ticking"); classroom(c, t, f, t > st && t < go ? Math.floor(st) : -1); }, { k: "push", amt: 0.06 }),
  CUT(BL(3, "The second hand just hangs there"), (c, t, f) => { const st = BL(3, "the classroom clock stops"), go = BL(3, "Then it starts ticking"); plate(c, "classroom"); c.save(); c.filter = "blur(4px)"; c.drawImage(IMG.classroom, 0, 0); c.restore(); wallClock(c, 960, 520, 330, t, t > st && t < go ? Math.floor(st) : -1); vign(c, 0.55); }, { k: "push", amt: 0.1, x: 960, y: 520 }),
  CUT(BL(3, "Nobody else notices"), (c, t, f) => { const st = BL(3, "the classroom clock stops"), go = BL(3, "Then it starts ticking"); classroom(c, t, f, t < go ? Math.floor(st) : -1); }, { k: "push", amt: 0.14, x: 1600, y: 620 }),
  CUT(BL(3, "Sleep scientists say"), (c, t) => doubleExposure(c, t), { k: "push", amt: 0.08 }),
  B(BL(3, "So is Ethan just tired"), (c, t, f) => { classroom(c, t, f, -1); dark(c, 0.25); }, { k: "push", amt: 0.25, x: 1620, y: 560 }),
  /* DINNER + HEADPHONES */
  CUT(S0(4), (c, t, f) => kitchen(c, t, f, { night: true, ethanX: 980, ethanP: { mood: "smile" }, mom: { mood: "smile" } }), { k: "push", amt: 0.06 }),
  CUT(BL(4, "Tomorrow sunny"), (c, t, f) => { c.fillStyle = "#0a0b10"; c.fillRect(0, 0, WIDTH, H); tv(c, t, 960, 520, 2.6, f); vign(c, 0.6); }, { k: "push", amt: 0.06 }),
  CUT(BL(4, "Lily says it with him"), (c, t, f) => { plate(c, "kitchen_night"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.kitchen_night, 0, 0); c.restore(); tv(c, t, 1500, 380, 0.5, f); cu(c, LILY, { t: f, mood: "smile", noBlink: true }, 900, 520, 1000); vign(c, 0.55); }, { k: "push", amt: 0.12, x: 900, y: 460 }),
  CUT(BL(4, "Lily How did you know"), (c, t, f) => { plate(c, "kitchen_night"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.kitchen_night, 0, 0); c.restore(); cu(c, ETHAN, { t: f, mood: "worry" }, 960, 470, 1250); phones(c, 960, 470 + 0.895 * 1250 * HH, 1250); vign(c, 0.5); }, { k: "push", amt: 0.06 }),
  CUT(BL(4, "He says it every night"), (c, t, f) => { plate(c, "kitchen_night"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.kitchen_night, 0, 0); c.restore(); cu(c, LILY, { t: f, mood: "smile", noBlink: true }, 960, 520, 1000); vign(c, 0.6); }, P(4, "every night", 0.12, 960, 440)),
  CUT(BL(4, "Mom just keeps eating"), (c, t, f) => kitchen(c, t, f, { night: true, ethanX: 980, ethanP: { mood: "worry" }, mom: { mood: "smile", arms: Math.floor(t * 1.3) % 2 ? "hold" : undefined, armK: 0.8 }, lily: { mood: "smile", noBlink: true } }), { k: "push", amt: 0.1, x: 1340, y: 560 }),
  CUT(BL(4, "That night Ethan finds"), (c, t) => pillowCU(c, t), { k: "push", amt: 0.12, x: 960, y: 560 }),
  CUT(BL(4, "His backpack is still zipped"), (c) => backpackCU(c), { k: "push", amt: 0.1 }),
  CUT(BL(4, "Lily Were you in my room"), (c, t, f) => { bedroomNight(c, t, f, 1); ethan(c, 900, RF, 520, { mood: "worry", flip: false }, f); person(c, LILY, { t: f, mood: "deadpan", flip: true, noBlink: true }, 1650, RF, 520 * KID); }, { k: "push", amt: 0.08 }),
  CUT(BL(4, "No You were"), (c, t, f) => { bedroomNight(c, t, f, 1); dark(c, 0.3); cu(c, LILY, { t: f, mood: "deadpan", noBlink: true, flip: true }, 960, 520, 1000); vign(c, 0.65); }, P(4, "You came in twice", 0.16, 960, 460)),
  CUT(BL(4, "Ethan decides"), (c, t, f) => { const off = BL(4, "He turns off the light"); bedroomNight(c, t, f, t < off + 0.3 ? 1 : 0); ethan(c, 760, RF, 520, { mood: "deadpan" }, f); dark(c, t > off + 0.3 ? 0.45 : 0); }, { k: "push", amt: 0.06 }),
  CUT(BL(4, "The clock on his nightstand"), (c, t) => { bedroomNight(c, t, 0, 0); dark(c, 0.6); digital(c, 960, 540, 2.4, "11:58"); }, { k: "push", amt: 0.12, x: 960, y: 540 }),
  /* THE FIGURE · first person */
  B(S0(5) - 1.2, (c, t) => { pov(c, t, { vis: 0, lids: 1 - 0.85 * ease(t, S0(5) + 0.3, 1.2) + (t < S0(5) + 0.3 ? 0 : 0) }); }, { k: "still" }),
  B(BL(5, "He cant move his arms"), (c, t) => pov(c, t, { vis: 0, lids: lids(t, 0.15), struggle: t > BL(5, "He tries to yell") && t < BL(5, "This has a name") ? 1.4 : 0.5 }), { k: "still", shake: 0.15 }),
  B(BL(5, "This has a name"), (c, t) => pov(c, t, { vis: 0, lids: lids(t, 0.15, [BL(5, "Your mind") + 0.4]) }), { k: "pan", dx: -260 }),
  B(BL(5, "And a lot of them"), (c, t) => pov(c, t, { vis: 0.12, lids: lids(t, 0.14) }), { k: "push", amt: 0.18, x: CX, y: 480 }),
  CUT(BL(5, "The clock still says"), (c, t) => pov(c, t, { vis: 0.1, lids: lids(t, 0.18), clock: "11:59" }), { k: "push", amt: 0.6, x: 255, y: 827 }),
  CUT(BL(5, "In the corner"), (c, t) => pov(c, t, { vis: 0.15 + 0.45 * ease(t, BL(5, "the dark is shaped wrong"), 3), lids: lids(t, 0.14) }), { k: "push", amt: 0.2, x: CX, y: 480 }),
  B(BL(5, "Something is standing there"), (c, t) => pov(c, t, { vis: 0.65 + 0.3 * ease(t, BL(5, "Something is standing there"), 2), lids: lids(t, 0.14) }), { k: "push", amt: 0.25, x: CX, y: 420 }),
  CUT(BL(5, "Tall enough"), (c, t) => pov(c, t, { vis: 1, lids: lids(t, 0.14), twitch: 0.6 }), { k: "push", amt: 0.6, x: CX + 40, y: 230 }),
  CUT(BL(5, "Arms that hang past its knees"), (c, t) => pov(c, t, { vis: 1, lids: lids(t, 0.14) }), { k: "push", amt: 0.5, x: CX, y: 650 }),
  CUT(BL(5, "No face"), (c, t) => pov(c, t, { vis: 1, lids: lids(t, 0.16) }), { k: "push", amt: 1.0, x: CX + 60, y: 210 }),
  B(BL(5, "It doesnt come closer"), (c, t) => pov(c, t, { vis: 1, lids: lids(t, 0.14, [BL(5, "It doesnt come closer") + 1.2]) }), { k: "pull", amt: 0.2, x: CX, y: 480 }),
  B(BL(5, "It slowly lifts one arm"), (c, t) => pov(c, t, { vis: 1, arm: "door", armK: ease(t, BL(5, "It slowly lifts one arm"), 2.6), lids: lids(t, 0.14) }), { k: "push", amt: 0.12, x: 1300, y: 460 }),
  CUT(BL(5, "and points at the bedroom door"), (c, t) => pov(c, t, { vis: 1, arm: "door", armK: 1, door: ease(t, BL(5, "the bedroom door"), 2), lids: lids(t, 0.14) }), { k: "push", amt: 0.4, x: 1560, y: 520 }),
  CUT(BL(5, "Then it turns"), (c, t) => pov(c, t, { vis: 1, arm: "me", armK: ease(t, BL(5, "And points at Ethan"), 1.6), lids: lids(t, 0.14) }), { ...P(5, "And points at Ethan", 0.35, CX - 40, 520, 0.2) }),
  B(BL(5, "It shakes its head"), (c, t) => pov(c, t, { vis: 1, arm: "me", armK: 1, shake: 1, lids: lids(t, 0.14) }), { k: "push", amt: 0.3, x: CX + 40, y: 260 }),
  CUT(BL(5, "Not again"), (c, t) => { const a = BL(5, "Not again"); jolt(c, t, a, 12); pov(c, t, { vis: 1, arm: "me", armK: 1, shake: 1, lean: ease(t, a, 2.4), lids: lids(t, 0.14) }); glitch(c, t, a + 1.4, 0.3, 0.5); }, { k: "push", amt: 0.7, x: CX + 60, y: 240 }),
  B(BL(5, "Ethan blinks"), (c, t) => { const a = BL(5, "Ethan blinks"); const shut = t > a + 0.2 && t < a + 0.9; pov(c, t, { vis: t < a + 0.55 ? 1 : 0, arm: "me", armK: 1, lids: shut ? 1 : lids(t, 0.14) }); }, { k: "still" }),
  B(BL(5, "The corner is empty"), (c, t) => pov(c, t, { vis: 0, lids: lids(t, 0.12) }), { k: "push", amt: 0.25, x: CX, y: 460 }),
  /* TUESDAY MORNING (again) */
  CUT(S0(6), (c, t) => { plate(c, "bedroom_day"); dark(c, 0.35); digital(c, 960, 540, 2.4, "7:00", 1, t); }, { k: "still" }),
  CUT(BL(6, "Sunlight"), (c, t, f) => bedroomDay(c, t, f, { x: 960, mood: "worry", arms: "up", armK: clamp(1 - (t - BL(6, "Sunlight")) / 3) }), { k: "push", amt: 0.06 }),
  CUT(BL(6, "Just a bad dream"), (c, t, f) => { plate(c, "bedroom_day"); c.save(); c.filter = "blur(5px)"; c.drawImage(IMG.bedroom_day, 0, 0); c.restore(); cu(c, ETHAN, { t: f, mood: "smile" }, 960, 470, 1250); phones(c, 960, 470 + 0.895 * 1250 * HH, 1250); vign(c, 0.45); }, { k: "push", amt: 0.06 }),
  CUT(BL(6, "Morning sleepyhead"), (c, t, f) => { kitchen(c, t, f, { ethanX: 1000, ethanP: { flip: false, mood: "worry" } }); }, { k: "push", amt: 0.12, x: 1150, y: 520 }),
  CUT(BL(6, "On the walk to school"), (c, t, f) => { const n = wk(t, BL(6, "On the walk to school"), 2.2, 200, 760, 500, 0.5); street(c, t, f, { me: { x: n.x, p: { ...n.p, mood: "smile", arms: t > BL(6, "his phone buzzes") ? "hold" : undefined, armK: 1 } } }); if (t > BL(6, "his phone buzzes")) glow(c, n.x + 40, 700, 120, "rgba(160,200,255,A)", 0.6); }, { k: "push", amt: 0.1, x: 760, y: 600 }),
  CUT(BL(6, "A message from a number"), (c, t) => phoneCU(c, t, "msg", (t - BL(6, "No words")) / 0.4), { k: "push", amt: 0.1, x: 960, y: 450 }),
  CUT(BL(6, "Its Ethan walking down"), (c, t) => photo(c, t, (t - BL(6, "Its Ethan walking down")) / 1.2, 0), { k: "push", amt: 0.06 }),
  B(BL(6, "And across the street"), (c, t) => photo(c, t, 1, 0), { k: "push", amt: 1.3, x: 1380, y: 520 }),
  CUT(BL(6, "This time he isnt looking"), (c, t, f) => otherFaceCU(c, t, f, 0), { k: "push", amt: 0.08 }),
  CUT(BL(6, "Hes looking straight at the camera"), (c, t, f) => { const a = BL(6, "straight at the camera"); jolt(c, t, a, 20); otherFaceCU(c, t, f, 1); glitch(c, t, a, 0.35, 0.6); }, P(6, "straight at the camera", 0.35, 960, 400, 0.3)),
  /* ENDING */
  CUT(S0(7), (c, t) => { photo(c, t, 1, 1); dark(c, 0.35); c.save(); c.strokeStyle = "#e5233a"; c.lineWidth = 8; c.beginPath(); c.arc(1380, FY - 140, 170 * ease(t, S0(7) + 0.4, 0.5) + 1, 0, 7); c.stroke(); c.restore(); }, { k: "push", amt: 0.12, x: 1380, y: 500 }),
  CUT(BL(7, "And subscribe"), (c, t) => { c.fillStyle = "#040407"; c.fillRect(0, 0, WIDTH, H); txt(c, "EPISODE 2", 960, 450, 60, "#e5233a", "Inter, Arial", 900, ease(t, BL(7, "And subscribe"), 0.4)); txt(c, "I'VE SEEN THIS BEFORE", 960, 550, 84, "#f2f2f6", "Inter, Arial", 900, ease(t, BL(7, "And subscribe") + 0.3, 0.4)); }, { k: "push", amt: 0.05 }),
  CUT(BL(7, "Because tomorrow"), (c, t) => { pov(c, t, { vis: 0, lids: lids(t, 0.6 - 0.45 * ease(t, BL(7, "Because tomorrow"), 1.5)), clock: "7:00" }); }, { k: "push", amt: 0.1, x: CX, y: 480 }),
];
export const STAMP_SECS = new Set([1, 2, 3, 4, 6]);
