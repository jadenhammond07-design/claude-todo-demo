// Cinematic stick figure (big-channel survival style): tall thin body, round white head with hair,
// real clothes (top with sleeves + trousers), shoes. One signature colour per character.
import { INK, GROUND } from "./kit2d";
type C = CanvasRenderingContext2D;
export type SL = { col?: string; item?: "hoodie" | "shirt" | "cardigan" | "uniform" | "jacket" | "dress"; cap?: string; clip?: string; clipSide?: number; stare?: boolean; tail?: string; tuft?: string; hair?: string; pants?: string; bald?: boolean };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
function shade(hex: string, f: number) { const n = parseInt(hex.slice(1), 16); let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255; r = Math.round(r * f); g = Math.round(g * f); b = Math.round(b * f); return `rgb(${Math.min(255, r)},${Math.min(255, g)},${Math.min(255, b)})`; }
export function stick(c: C, L: SL, p: any, x: number, fy = GROUND, h = 520) {
  const t = p.t ?? 0, flip = p.flip ? -1 : 1, lw = Math.max(2, h * 0.012), r = h * 0.105;
  const walk = p.walk, amp = p.speed ?? 0, moving = walk !== undefined && amp > 0;
  const bob = moving ? Math.abs(Math.sin(walk)) * h * 0.012 : 0, jit = p.nerv ? Math.sin(t * 2.9) * h * 0.003 : 0;
  const col = L.col ?? "#6a6a74", pants = L.pants ?? (L.item === "dress" ? "#e8e0d8" : "#34425e"), hair = L.hair ?? L.tuft ?? L.tail ?? "#2a1c14";
  c.save(); c.translate(x + jit, fy);
  c.fillStyle = "rgba(0,0,0,.28)"; c.beginPath(); c.ellipse(0, 0, h * 0.11, h * 0.016, 0, 0, 7); c.fill();
  c.translate(0, -bob); c.scale(flip, 1);
  // life: humans breathe, sway and lean with their mood; imposters (stare) stay unnaturally still
  const alive = L.stare ? 0 : 1, md = p.mood ?? "smile";
  const br = Math.sin(t * (md === "worry" || md === "gulp" || md === "shock" ? 0.22 : 0.13)) * alive;
  const runLean = moving && amp > 0.75 ? 0.09 : moving ? 0.03 : 0;
  const lean = runLean + (md === "shock" ? -0.05 : md === "worry" ? 0.025 : md === "angry" ? 0.035 : md === "gulp" ? 0.02 : 0) * (moving ? 0 : 1) + Math.sin(t * 0.045) * 0.012 * alive;
  c.rotate(lean);
  const headY = -h + r - br * h * 0.005, neckY = headY + r * 0.95, shY = neckY + h * 0.035 - br * h * 0.002, hipY = -h * 0.47;
  c.lineCap = "round"; c.lineJoin = "round";
  const limbQ = (a: number[], m: number[], b: number[], w: number, fill: string) => { for (const [ww, cc] of [[w + lw * 2, INK], [w, fill]] as [number, string][]) { c.lineWidth = ww; c.strokeStyle = cc; c.beginPath(); c.moveTo(a[0], a[1]); c.quadraticCurveTo(m[0], m[1], b[0], b[1]); c.stroke(); } };
  if (p.crawl) { // hands-and-knees crawl, facing right
    const ph = (p.walk ?? t * 0.25), sw = Math.sin(ph) * h * 0.05, hip = [-h * 0.2, -h * 0.3 + Math.abs(Math.sin(ph)) * h * 0.01], sh = [h * 0.14, -h * 0.34], hd = [h * 0.3, -h * 0.42];
    const lw2 = h * 0.04, aw = h * 0.03;
    for (const s2 of [-1, 1]) { const o = s2 * sw; limbQ([hip[0], hip[1]], [hip[0] + h * 0.02 + o, -h * 0.12], [hip[0] + h * 0.06 + o, -h * 0.03], lw2, s2 > 0 ? pants : shade(pants, 0.82)); limbQ([hip[0] + h * 0.06 + o, -h * 0.03], [hip[0] - h * 0.08 + o, -h * 0.03], [hip[0] - h * 0.2 + o, -h * 0.05], lw2 * 0.9, s2 > 0 ? pants : shade(pants, 0.82)); }
    limbQ([sh[0], sh[1]], [sh[0] + h * 0.03 - sw, -h * 0.17], [sh[0] + h * 0.04 - sw, -h * 0.01], aw, shade(col, 0.78));
    limbQ([hip[0], hip[1]], [(hip[0] + sh[0]) / 2, -h * 0.36], [sh[0], sh[1]], h * 0.12, col);
    limbQ([sh[0], sh[1]], [sh[0] + h * 0.03 + sw, -h * 0.17], [sh[0] + h * 0.04 + sw, -h * 0.01], aw, col);
    c.fillStyle = "#f4f0ea"; c.strokeStyle = INK; c.lineWidth = lw; for (const s2 of [-1, 1]) { c.beginPath(); c.arc(sh[0] + h * 0.04 + s2 * sw, -h * 0.01, h * 0.017, 0, 7); c.fill(); c.stroke(); }
    const hg = c.createRadialGradient(hd[0] + r * 0.25, hd[1] - r * 0.3, r * 0.1, hd[0], hd[1], r * 1.05); hg.addColorStop(0, "#ffffff"); hg.addColorStop(1, "#d8d8dc");
    c.fillStyle = hg; c.lineWidth = lw * 1.2; c.beginPath(); c.arc(hd[0], hd[1], r, 0, 7); c.fill(); c.stroke();
    if (!L.bald) { c.fillStyle = hair; c.beginPath(); c.arc(hd[0], hd[1], r, Math.PI * 1.0, Math.PI * 2.0); c.closePath(); c.fill(); c.lineWidth = lw; c.stroke(); }
    c.fillStyle = INK; for (const s2 of [-1, 1]) { c.beginPath(); c.ellipse(hd[0] + r * 0.35 + s2 * r * 0.28, hd[1] + r * 0.08, r * 0.065, r * 0.09, 0, 0, 7); c.fill(); }
    c.beginPath(); c.arc(hd[0] + r * 0.35, hd[1] + r * 0.62, r * 0.2, 1.22 * Math.PI, 1.78 * Math.PI); c.lineWidth = lw; c.stroke();
    c.restore(); return; }
  // legs (trousers) + shoes
  const legW = h * 0.04;
  for (const s of [1, -1]) { const ph = moving ? Math.sin(walk + (s > 0 ? Math.PI : 0)) : 0, lift = moving ? Math.max(0, Math.cos(walk + (s > 0 ? Math.PI : 0))) * h * 0.03 * amp : 0; const fx = moving ? ph * h * 0.11 * amp : s * h * 0.035; const hx = s * h * 0.022;
    limbQ([hx, hipY], [lerp(hx, fx, 0.5) + h * 0.006, hipY * 0.5 - lift * 0.5], [fx, -h * 0.02 - lift], legW, s > 0 ? pants : shade(pants, 0.82));
    c.fillStyle = "#1a1a20"; c.beginPath(); c.ellipse(fx + h * 0.018, -h * 0.012 - lift, h * 0.034, h * 0.016, 0, 0, 7); c.fill(); }
  // arms
  const idle = moving ? 0 : alive;
  const def = (s: number) => [s * h * 0.075 + (moving ? -Math.sin(walk + (s > 0 ? 0 : Math.PI)) * h * (amp > 0.75 ? 0.1 : 0.06) * amp : 0) + Math.sin(t * 0.06 + s) * h * 0.008 * idle + (md === "shock" ? s * h * 0.05 : 0) * idle, -h * 0.43 + Math.cos(t * 0.06 + s) * h * 0.006 * idle + (md === "shock" ? -h * 0.06 : 0) * idle];
  let R = def(1), Lh = def(-1); const k = p.armK ?? 1, kR = p.armRK ?? 1, mode = p.arms;
  const tgt = (s: number): number[] | null => { if (mode === "up") return [s * h * 0.13, -h * 1.0]; if (mode === "head") return [s * r * 0.95, headY - r * 0.2]; if (mode === "hold") return [s * h * 0.07, -h * 0.55]; if (mode === "chest") return [s * h * 0.02, -h * 0.62]; if (mode === "point" && s > 0) return [h * 0.3, shY - h * 0.01]; if (mode === "shrug") return [s * h * 0.17, -h * 0.68]; return null; };
  const tr0 = tgt(1), tl0 = tgt(-1);
  const fid = !mode && !p.armR && idle && (md === "worry" || md === "gulp") ? Math.max(0, Math.sin(t * 0.035)) ** 3 : 0;
  const tr = tr0 ?? (fid > 0.02 ? [lerp(R[0], h * 0.03, fid), lerp(R[1], -h * 0.6, fid)] : null), tl = tl0 ?? (fid > 0.02 ? [lerp(Lh[0], -h * 0.02, fid), lerp(Lh[1], -h * 0.58, fid)] : null); if (tr) R = [lerp(R[0], tr[0], k), lerp(R[1], tr[1], k)]; if (tl) Lh = [lerp(Lh[0], tl[0], k), lerp(Lh[1], tl[1], k)];
  if (p.armR) R = [lerp(R[0], p.armR[0] * h, kR), lerp(R[1], -p.armR[1] * h, kR)];
  const sleeve = L.item === "dress" ? "#f0d8c0" : col, armW = h * 0.03;
  const arm = (hx: number, hy: number, s: number, back: boolean) => { const sx = s * h * 0.05, ex = (sx + hx) / 2 + s * h * 0.03, ey = (shY + hy) / 2 + h * 0.03; limbQ([sx, shY + h * 0.01], [ex, ey], [hx, hy], armW, back ? shade(sleeve, 0.78) : sleeve); c.fillStyle = "#f4f0ea"; c.strokeStyle = INK; c.lineWidth = lw; c.beginPath(); c.arc(hx, hy, h * 0.017, 0, 7); c.fill(); c.stroke(); };
  arm(Lh[0], Lh[1], -1, true);
  // torso (top)
  const w1 = h * 0.062, w2 = L.item === "dress" ? h * 0.1 : h * 0.055, top = shY - h * 0.012, bot = L.item === "dress" ? hipY + h * 0.09 : hipY + h * 0.035;
  const g = c.createLinearGradient(-w1, 0, w1, 0); g.addColorStop(0, shade(col, 0.72)); g.addColorStop(0.55, col); g.addColorStop(1, shade(col, 1.12));
  c.fillStyle = g; c.strokeStyle = INK; c.lineWidth = lw; c.beginPath(); c.moveTo(-w1, top + h * 0.02); c.quadraticCurveTo(0, top - h * 0.015, w1, top + h * 0.02); c.lineTo(w2, bot); c.quadraticCurveTo(0, bot + h * 0.01, -w2, bot); c.closePath(); c.fill(); c.stroke();
  if (L.item === "cardigan" || L.item === "jacket" || L.item === "uniform" || L.item === "hoodie") { c.strokeStyle = shade(col, 0.55); c.lineWidth = lw * 0.9; c.beginPath(); c.moveTo(h * 0.004, top + h * 0.03); c.lineTo(h * 0.004, bot); c.stroke(); }
  if (L.item === "hoodie") { c.strokeStyle = "#f4f0ea"; c.lineWidth = lw * 0.8; c.beginPath(); c.moveTo(-h * 0.012, top + h * 0.03); c.lineTo(-h * 0.014, top + h * 0.08); c.moveTo(h * 0.02, top + h * 0.03); c.lineTo(h * 0.022, top + h * 0.08); c.stroke(); }
  if (L.item === "uniform") { c.fillStyle = "#d8c060"; c.beginPath(); c.arc(-w1 * 0.4, top + h * 0.06, h * 0.008, 0, 7); c.fill(); }
  arm(R[0], R[1], 1, false);
  // hood
  if (L.item === "hoodie") { c.fillStyle = shade(col, 0.8); c.strokeStyle = INK; c.lineWidth = lw; c.beginPath(); c.ellipse(-r * 0.25, neckY + r * 0.02, r * 0.85, r * 0.32, 0, 0, 7); c.fill(); c.stroke(); }
  // neck
  c.strokeStyle = INK; c.lineWidth = lw * 1.6; c.beginPath(); c.moveTo(0, neckY - r * 0.1); c.lineTo(0, top + h * 0.005); c.stroke();
  // head group tilts gently (alive only)
  c.save(); c.translate(0, headY + r); c.rotate((Math.sin(t * 0.037) * 0.05 + (md === "worry" ? 0.04 : 0)) * alive); c.translate(0, -(headY + r));
  // ponytail
  if (L.tail) { c.fillStyle = L.tail; c.strokeStyle = INK; c.lineWidth = lw; c.beginPath(); c.ellipse(-r * 1.0, headY + r * 0.15, r * 0.3, r * 0.55, 0.35, 0, 7); c.fill(); c.stroke(); }
  // head
  const hg = c.createRadialGradient(r * 0.25, headY - r * 0.3, r * 0.1, 0, headY, r * 1.05); hg.addColorStop(0, "#ffffff"); hg.addColorStop(1, "#d8d8dc");
  c.fillStyle = hg; c.strokeStyle = INK; c.lineWidth = lw * 1.2; c.beginPath(); c.arc(0, headY, r, 0, 7); c.fill(); c.stroke();
  // hair
  if (!L.bald && !L.cap) { c.fillStyle = hair; c.beginPath(); c.arc(0, headY, r, Math.PI * 1.0, Math.PI * 2.0); c.quadraticCurveTo(r * 0.3, headY - r * 0.42, -r * 0.55, headY - r * 0.3); c.quadraticCurveTo(-r * 0.85, headY - r * 0.1, -r, headY + r * 0.05); c.closePath(); c.fill(); c.lineWidth = lw; c.stroke(); }
  if (L.cap) { c.fillStyle = L.cap; c.strokeStyle = INK; c.lineWidth = lw; c.beginPath(); c.arc(0, headY - r * 0.05, r * 1.0, Math.PI * 1.02, Math.PI * 1.98); c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.ellipse(r * 0.8, headY - r * 0.12, r * 0.6, r * 0.13, 0, 0, 7); c.fill(); c.stroke(); }
  if (L.clip) { c.save(); c.translate((L.clipSide ?? -1) * flip * r * 0.6, headY - r * 0.68); c.rotate((L.clipSide ?? -1) * flip * 0.6); c.fillStyle = L.clip; c.strokeStyle = INK; c.lineWidth = lw * 0.8; c.beginPath(); c.roundRect(-r * 0.32, -r * 0.11, r * 0.64, r * 0.22, r * 0.08); c.fill(); c.stroke(); c.restore(); }
  // face
  const m = p.mood ?? "smile", fx = r * (0.14 + Math.sin(t * 0.021) * 0.06 * alive), ey = headY + r * 0.05 - (p.lookUp ?? 0) * r * 0.14, blink = p.eyesClosed || (!L.stare && !p.noBlink && (t % 100) > 96);
  c.fillStyle = INK; c.strokeStyle = INK; c.lineWidth = lw;
  for (const s of [-1, 1]) { const ex = fx + s * r * 0.32;
    if (L.stare && !p.eyesClosed) { c.fillStyle = "#fff"; c.beginPath(); c.arc(ex, ey, r * 0.2, 0, 7); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(ex, ey, r * 0.055, 0, 7); c.fill(); }
    else if (blink) { c.beginPath(); c.moveTo(ex - r * 0.09, ey); c.lineTo(ex + r * 0.09, ey); c.stroke(); }
    else { c.beginPath(); c.ellipse(ex, ey, r * (m === "shock" ? 0.1 : 0.065), r * (m === "shock" ? 0.12 : 0.09), 0, 0, 7); c.fill(); } }
  c.beginPath();
  if (m === "worry" || m === "gulp") { c.moveTo(fx - r * 0.48, ey - r * 0.2); c.lineTo(fx - r * 0.2, ey - r * 0.3); c.moveTo(fx + r * 0.48, ey - r * 0.2); c.lineTo(fx + r * 0.2, ey - r * 0.3); }
  else if (m === "angry") { c.moveTo(fx - r * 0.48, ey - r * 0.32); c.lineTo(fx - r * 0.18, ey - r * 0.18); c.moveTo(fx + r * 0.48, ey - r * 0.32); c.lineTo(fx + r * 0.18, ey - r * 0.18); }
  else if (m === "shock") { c.moveTo(fx - r * 0.46, ey - r * 0.34); c.lineTo(fx - r * 0.22, ey - r * 0.36); c.moveTo(fx + r * 0.46, ey - r * 0.34); c.lineTo(fx + r * 0.22, ey - r * 0.36); }
  c.stroke(); const my = headY + r * 0.48; c.beginPath();
  if ((p.talk ?? 0) > 0.05 && !L.stare) { const o2 = Math.min(1, p.talk); c.fillStyle = "#5a1a24"; c.ellipse(fx, my - r * 0.02, r * (0.15 + 0.05 * o2), r * (0.035 + 0.17 * o2), 0, 0, 7); c.fill(); c.stroke(); }
  else if (L.stare && (m === "grin" || m === "smile" || m === "laugh")) { c.fillStyle = "#fff"; c.moveTo(fx - r * 0.5, my - r * 0.12); c.quadraticCurveTo(fx, my + r * 0.36, fx + r * 0.5, my - r * 0.12); c.closePath(); c.fill(); c.stroke(); c.beginPath(); for (let i = -2; i <= 2; i++) { c.moveTo(fx + i * r * 0.16, my - r * 0.07); c.lineTo(fx + i * r * 0.16, my + r * 0.1); } c.lineWidth = lw * 0.7; c.stroke(); }
  else if (m === "smile" || m === "grin") { c.arc(fx, my - r * 0.18, r * 0.26, 0.22 * Math.PI, 0.78 * Math.PI); c.stroke(); }
  else if (m === "laugh") { c.fillStyle = "#5a1a24"; c.moveTo(fx - r * 0.3, my - r * 0.08); c.quadraticCurveTo(fx, my + r * 0.34, fx + r * 0.3, my - r * 0.08); c.closePath(); c.fill(); c.stroke(); }
  else if (m === "shock") { c.fillStyle = INK; c.ellipse(fx, my, r * 0.11, r * 0.15, 0, 0, 7); c.fill(); }
  else if (m === "worry") { c.arc(fx, my + r * 0.15, r * 0.22, 1.22 * Math.PI, 1.78 * Math.PI); c.stroke(); }
  else if (m === "gulp") { c.moveTo(fx - r * 0.22, my); for (let i = 1; i <= 4; i++) c.lineTo(fx - r * 0.22 + i * r * 0.11, my + (i % 2 ? -1 : 1) * r * 0.05); c.stroke(); }
  else { c.moveTo(fx - r * 0.2, my); c.lineTo(fx + r * 0.2, my); c.stroke(); }
  if (p.tear) { const k = Math.min(1, p.tear), tx = fx - r * 0.32, ty = ey + r * 0.12 + k * r * 0.45; c.fillStyle = "rgba(150,210,255,.95)"; c.strokeStyle = INK; c.lineWidth = lw * 0.6; c.beginPath(); c.moveTo(tx, ty - r * 0.13); c.quadraticCurveTo(tx + r * 0.08, ty, tx, ty + r * 0.05); c.quadraticCurveTo(tx - r * 0.08, ty, tx, ty - r * 0.13); c.fill(); c.stroke(); if (k > 0.2) { c.strokeStyle = "rgba(150,210,255,.6)"; c.lineWidth = lw * 0.5; c.beginPath(); c.moveTo(tx, ey + r * 0.12); c.lineTo(tx, ty - r * 0.12); c.stroke(); } }
  if (p.glow && L.stare && !p.eyesClosed) { c.save(); c.shadowColor = p.glow; c.shadowBlur = r * 0.6; for (const s of [-1, 1]) { c.fillStyle = p.glow; c.beginPath(); c.arc(fx + s * r * 0.32, ey, r * 0.06, 0, 7); c.fill(); } c.restore(); }
  c.restore(); c.restore();
}
