
/* ---------- Episode 4 v2: snappy motion + new places ---------- */
// staircase progress: holds, then snaps to the next step (inhuman, jerky movement)
const easeQ = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
function jk(u: number, n = 5, snapFrac = 0.22) { u = clamp(u); const s = u * n, k = Math.floor(s), fr = s - k; return Math.min(1, (k + (fr < snapFrac ? easeQ(fr / snapFrac) : 1)) / n); }
// a quick snap from 0 to 1 at time a (with a small overshoot)
function SN(t: number, a: number, d = 0.12) { const x = clamp((t - a) / d); const c1 = 1.9, c3 = c1 + 1; return x <= 0 ? 0 : x >= 1 ? 1 : 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }
const TEACH: SL = { item: "cardigan", col: "#5a7a5a", tail: "#2a1a10", pants: "#2a2a36" };
SPK.set(TEACH, "TEACHER");
// night version of the old street plate (for the chase)
const LAMPS = [1700, 1250, 800, 350];
function nightStreet(c: C, t: number, f: number, o: { out?: number; figAt?: number; figVis?: number; me?: { x: number; p: any } | null; car?: boolean; flick?: number } = {}) {
  c.save(); c.filter = "brightness(0.28) saturate(0.5) hue-rotate(190deg)"; plate(c, "street"); c.restore(); c.fillStyle = "rgba(10,16,40,.35)"; c.fillRect(0, 0, WIDTH, H);
  const out = o.out ?? 0;
  LAMPS.forEach((x, i) => { rr(c, x - 6, 330, 12, 310, 0, "#1a1c22", 3); rr(c, x - 40, 318, 80, 18, 6, "#22242a", 3); const lit = i >= out && !(o.flick && rnd(Math.floor(t * 14) + i) > 0.7); if (lit) { glow(c, x, 340, 260, "rgba(255,220,150,A)", 0.55); c.save(); c.globalAlpha = 0.16; c.fillStyle = "#ffdca0"; c.beginPath(); c.moveTo(x - 30, 340); c.lineTo(x + 30, 340); c.lineTo(x + 150, 660); c.lineTo(x - 150, 660); c.closePath(); c.fill(); c.restore(); } });
  if (o.figAt !== undefined && o.figAt >= 0) farFig(c, t, LAMPS[o.figAt] + 10, 650, 0.78, { vis: o.figVis ?? 1, arm: "fist", armK: 1, twitch: 1 });
  if (o.me) ethan(c, o.me.x, SY + 20 + (o.car ? 230 : 0), 500, o.me.p, f);
  if (o.car) { car(c, 980, 990, 1.25, "#3a4a6a"); }
  vign(c, 0.7);
}
// spider-folded monster on a car roof
function spiderFig(c: C, t: number, x: number, y: number, s: number) { c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = "#000"; c.strokeStyle = "#000"; c.lineCap = "round"; c.lineJoin = "round";
  const tw = (rnd(Math.floor(t * 3)) - 0.5) * 0.25; c.lineWidth = 9;
  for (const [sx, kx, ky, fx] of [[-30, -150, -170, -220], [-10, -90, -210, -120], [20, 110, -200, 140], [40, 170, -150, 230]] as number[][]) { c.beginPath(); c.moveTo(sx, -40); c.lineTo(kx, ky + tw * 40); c.lineTo(fx, 0); c.stroke(); c.beginPath(); c.arc(kx, ky + tw * 40, 8, 0, 7); c.fill(); }
  c.beginPath(); c.ellipse(0, -60, 90, 42, 0.1, 0, 7); c.fill(); for (let i = 0; i < 6; i++) { c.beginPath(); c.arc(-60 + i * 24, -98 + Math.sin(i) * 4, 8, 0, 7); c.fill(); }
  c.save(); c.translate(70 + tw * 30, -120); c.rotate(1.1 + tw * 2); c.beginPath(); c.ellipse(0, 0, 26, 32, 0, 0, 7); c.fill(); c.restore();
  for (const [ex, er] of [[60, 3], [80, 2.4]] as number[][]) { glow(c, ex + tw * 30, -124, 9, "rgba(230,240,255,A)", 0.5); c.fillStyle = "#fff"; c.beginPath(); c.arc(ex + tw * 30, -124, er, 0, 7); c.fill(); c.fillStyle = "#000"; }
  c.restore(); }
// bench at the corner (fake sitting: the bench hides his legs)
function benchScene(c: C, t: number, f: number, o: { lightOff?: boolean; fig?: number; me?: any; phoneUp?: boolean; noMe?: boolean; clock?: string } = {}) {
  cornerN(c, t, f, { clock: o.clock ?? "11:50" });
  if (o.lightOff) { c.fillStyle = "rgba(0,0,0,.78)"; c.fillRect(0, 0, WIDTH, H); }
  const fp = [[1040, 650, 0.85], [960, 800, 1.15], [900, 930, 1.6]];
  if (o.fig !== undefined && o.fig >= 0 && !o.lightOff) { const [x, y, s] = fp[Math.min(2, o.fig)]; farFig(c, t, x, y, s, { vis: 1, arm: "fist", armK: 1, twitch: 1, shake: 0.5 }); }
  payphone(c, 330, NFY, 1.0, o.phoneUp);
  if (!o.noMe) { ethan(c, 600, NFY + 110, 430, { mood: "worry", ...o.me }, f); rr(c, 440, 820, 330, 120, 8, "#3a2a1e", 4); line(c, [[450, 860], [760, 860]], "#22180f", 4); line(c, [[450, 900], [760, 900]], "#22180f", 4); rr(c, 430, 930, 350, 26, 6, "#4a3424", 4); rr(c, 460, 920, 16, 90, 0, "#22180f", 0); rr(c, 734, 920, 16, 90, 0, "#22180f", 0); }
  if (o.lightOff) { glow(c, 600, 700, 300, "rgba(120,150,255,A)", 0.05); }
}
// the thing right in front of you (big bust, for jump scares)
function headAt(c: C, t: number, cx: number, cy: number, s: number, o: Fig) { const P = figPose(0, o); farFig(c, t, cx - s * (P.hx - CX), cy - s * (P.hy - FLOOR), s, o); }
function faceScare(c: C, t: number, a: number, o: { lean?: number; turn?: number } = {}) { c.fillStyle = "#020205"; c.fillRect(0, 0, WIDTH, H); glow(c, 960, 300, 900, "rgba(60,80,150,A)", 0.25);
  const k = SN(t, a, 0.1); c.save(); jolt(c, t, a, 40); headAt(c, t, 960, 380 + (1 - k) * 500, 5.2 + 0.6 * k, { vis: 1, arm: "fist", armK: 1, twitch: 1, shake: 1, lean: o.lean ?? 0.6, turn: o.turn ?? 0 }); c.restore();
  flash(c, t, a, "255,255,255", 0.08); glitch(c, t, a, 0.45, 1.2); vign(c, 0.8); }
// bathroom mirror, seen over Ethan's shoulder
function mirrorScene(c: C, t: number, f: number, o: { fog?: number; wipe?: number; refl?: number; fig?: number; hand?: number; me?: boolean } = {}) {
  c.fillStyle = "#c8ccc4"; c.fillRect(0, 0, WIDTH, H); for (let x = 0; x < WIDTH; x += 80) line(c, [[x, 0], [x, H]], "rgba(0,0,0,.08)", 2); for (let y = 0; y < H; y += 80) line(c, [[0, y], [WIDTH, y]], "rgba(0,0,0,.08)", 2);
  rr(c, 560, 120, 800, 600, 10, "#8a8e94", 10);
  c.save(); c.beginPath(); c.rect(575, 135, 770, 570); c.clip();
  c.fillStyle = "#9aa0a6"; c.fillRect(575, 135, 770, 570); for (let x = 575; x < 1345; x += 60) line(c, [[x, 135], [x, 705]], "rgba(0,0,0,.08)", 2);
  rr(c, 1080, 230, 190, 475, 4, "#2a2016", 6); c.fillStyle = "#0a0806"; c.fillRect(1095, 245, 160, 460);  // doorway behind
  rr(c, 650, 300, 110, 220, 8, "#d86a6a", 3); line(c, [[640, 300], [770, 300]], "#555", 8); // towel
  if ((o.fig ?? 0) > 0) { c.save(); c.globalAlpha = o.fig!; c.beginPath(); c.rect(1095, 245, 160, 460); c.clip(); farFig(c, t, 1175, 720, 0.78, { vis: 1, arm: "hang", lean: 1.3, twitch: 1 }); c.restore(); }
  if ((o.refl ?? 0) > 0) { c.save(); c.globalAlpha = o.refl!; c.filter = "brightness(1.25) saturate(0.25) contrast(0.8)"; ethan(c, 900, 1250, 980, { mood: "worry", noBlink: true }, f); c.restore(); }
  const fog = o.fog ?? 0; if (fog > 0) { c.save(); c.globalAlpha = fog * 0.85; c.fillStyle = "#e8ecee"; c.fillRect(575, 135, 770, 570); c.restore(); if (o.wipe) { c.save(); c.globalCompositeOperation = "destination-out"; c.restore(); } }
  if ((o.hand ?? 0) > 0) { c.save(); c.globalAlpha = o.hand!; c.strokeStyle = "rgba(120,130,140,.9)"; c.lineWidth = 16; c.lineCap = "round"; c.beginPath(); c.ellipse(960, 420, 70, 80, 0, 0, 7); c.stroke(); for (let i = 0; i < 4; i++) { c.beginPath(); c.arc(915 + i * 30, 345, 16, Math.PI, 0); c.stroke(); } c.beginPath(); c.moveTo(930, 500); c.lineTo(925, 640); c.moveTo(990, 500); c.lineTo(995, 640); c.stroke(); for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(900 + i * 30, 500); c.lineTo(902 + i * 30, 560 + rnd(i) * 40); c.stroke(); } c.restore(); }
  c.restore();
  rr(c, 700, 760, 520, 80, 30, "#eceeea", 5); rr(c, 900, 720, 20, 50, 4, "#a8acb4", 3);
  if (o.me !== false) { c.fillStyle = "#2f5fa8"; c.beginPath(); c.ellipse(560, 1150, 330, 260, 0, 0, 7); c.fill(); c.lineWidth = 6; c.strokeStyle = INK; c.stroke(); c.fillStyle = "#3a2614"; c.beginPath(); c.arc(560, 800, 150, 0, 7); c.fill(); c.stroke(); }
  vign(c, 0.6); }
function bathDoor(c: C, t: number, f: number) { c.fillStyle = "#c8ccc4"; c.fillRect(0, 0, WIDTH, H); rr(c, 700, 160, 520, 920, 4, "#2a2016", 10); c.fillStyle = "#06050a"; c.fillRect(720, 180, 480, 900); ethan(c, 420, 1100, 600, { mood: "shock", noBlink: true }, f); vign(c, 0.7); }
function fridgeCU(c: C, t: number, a: number, wipe: number) { c.save(); c.translate(960, 540); c.scale(3.2, 3.2); c.translate(-1620, -520); kitchen4(c, t, 0, { lily: null }); c.restore();
  const s = "MOM, I'M HERE"; const n = Math.floor(clamp((t - a) / 1.6) * s.length); c.save(); c.font = `700 120px ${HAND}`; c.fillStyle = "#c81a1a"; c.textAlign = "center"; c.fillText(s.slice(0, n), 1150, 560); c.restore();
  if (wipe > 0) { c.save(); c.fillStyle = "#eceeea"; c.fillRect(720, 440, 860 * clamp(wipe), 160); c.restore(); } vign(c, 0.5); }
function school4(c: C, t: number, f: number, o: { mayaX?: number; meA?: number } = {}) { plate(c, "hallway"); person(c, MAYA, { t: f + 5, mood: "smile", flip: true, walk: (o.mayaX ?? 1300) / 40, speed: 0.6 }, o.mayaX ?? 1300, 1050, 590);
  c.save(); c.globalAlpha = o.meA ?? 1; ethan(c, 900, 1050, 600, { mood: "worry" }, f); c.restore(); }
function class4(c: C, t: number, f: number, o: { chair?: number; teach?: any; meP?: any } = {}) { plate(c, "classroom"); wallClock(c, 1350, 110, 58, t, -1);
  person(c, TEACH, { t: f, mood: "smile", arms: "hold", armK: 0.5, ...o.teach }, 230, 1000, 520);
  STUD.slice(0, 3).forEach((L, i) => { const x = 560 + i * 300; person(c, L, { t: f + i * 13, mood: "deadpan" }, x, 960, 450); rr(c, x - 140, 880, 280, 26, 4, "#c8a878", 4); rr(c, x - 120, 906, 240, 200, 0, "#8a6a4a", 4); });
  const rk = (o.chair ?? 0) * Math.sin(t * 9) * 0.12; c.save(); c.translate(1620, 980); c.rotate(rk); c.scale(1.7, 1.7); rr(c, -60, -170, 16, 170, 2, "#6a4a32", 3); rr(c, -60, -70, 120, 16, 2, "#6a4a32", 3); rr(c, 44, -70, 16, 70, 2, "#6a4a32", 3); c.restore(); rr(c, 1490, 900, 300, 26, 4, "#c8a878", 4); rr(c, 1510, 926, 260, 160, 0, "#8a6a4a", 4);
  ethan(c, 1180, 1060, 520, { mood: "worry", ...o.meP }, f); }
function windowScene(c: C, t: number, f: number, o: { stand?: number; curtain?: number; bang?: number } = {}) { c.fillStyle = "#14182a"; c.fillRect(0, 0, WIDTH, H); for (let y = 0; y < H; y += 46) line(c, [[0, y], [WIDTH, y]], "rgba(0,0,0,.35)", 3);
  rr(c, 520, 160, 880, 620, 8, "#2a2c34", 14);
  c.save(); c.beginPath(); c.rect(540, 180, 840, 580); c.clip(); c.fillStyle = "#e8b878"; c.fillRect(540, 180, 840, 580); glow(c, 960, 500, 600, "rgba(120,170,255,A)", 0.25 + 0.1 * Math.sin(t * 13));
  const st = clamp(o.stand ?? 0);
  c.save(); c.filter = "brightness(0.85)"; person(c, MOM, { t: f, mood: "smile" }, 760, 860, 380); person(c, LILY, { t: f + 3, mood: "smile" }, 900, 860, 380 * KID); c.restore();
  c.save(); c.filter = DIMK; ethan(c, lerp(1060, 960, st), lerp(860, 900, st), lerp(380, 520, st), { mood: st > 0.5 ? "deadpan" : "smile", noBlink: true, flip: false }, f, true); c.restore();
  rr(c, 600, 690, 700, 90, 20, "#7a3a2a", 5);
  const cu = clamp(o.curtain ?? 0); c.fillStyle = "#6a2a3a"; c.fillRect(540, 180, 420 * cu, 580); c.fillRect(1380 - 420 * cu, 180, 420 * cu, 580); c.restore();
  line(c, [[960, 170], [960, 770]], "#2a2c34", 12); line(c, [[530, 470], [1390, 470]], "#2a2c34", 12);
  const b = o.bang ? Math.abs(Math.sin(t * 14)) * 30 : 0; c.fillStyle = "#2f5fa8"; c.beginPath(); c.ellipse(420, 1150, 300, 240, 0, 0, 7); c.fill(); c.fillStyle = "#3a2614"; c.beginPath(); c.arc(420, 820, 140, 0, 7); c.fill(); circ(c, 640 + b * 0.4, 640 - b, 46, "#f2e0c8", 5); vign(c, 0.7); }
function photoPhone(c: C, t: number, f: number) { phoneFrame(c, "11:30"); c.save(); c.beginPath(); c.rect(724, 200, 472, 300); c.clip(); c.translate(724, 200); c.scale(472 / 1920, 300 / 1080 * 1.0); benchScene(c, t, f, { me: { mood: "deadpan", flip: false } }); c.restore(); c.save(); c.globalCompositeOperation = "saturation"; c.fillStyle = "rgba(128,128,128,.6)"; c.fillRect(724, 200, 472, 300); c.restore(); txt(c, "No Caller ID", 960, 150, 30, "#111"); txt(c, "1 photo", 960, 560, 28, "#8a8e98", "Inter, Arial", 600); }
function porch(c: C, t: number, f: number, open = 1) { c.fillStyle = "#101420"; c.fillRect(0, 0, WIDTH, H); for (let y = 0; y < 900; y += 40) line(c, [[0, y], [WIDTH, y]], "rgba(0,0,0,.4)", 3); rr(c, 760, 220, 400, 700, 4, "#2a2016", 12); c.fillStyle = "#000"; c.fillRect(780, 240, 360, 680); rr(c, 780, 240, 360 * (1 - open * 0.8), 680, 2, "#4a2a20", 4); glow(c, 1260, 300, 120, "rgba(255,210,140,A)", 0.5); rr(c, 0, 920, WIDTH, 160, 0, "#2a2420", 0); vign(c, 0.75); }
function photosCU(c: C, t: number, k: number) { c.fillStyle = "#1a1c24"; c.fillRect(0, 0, WIDTH, H); [[300, 300], [960, 360], [1600, 290]].forEach(([x, y], i) => { c.save(); c.translate(x, y + 200); c.rotate((i - 1) * 0.04); rr(c, -230, -180, 460, 360, 6, "#3a2a1a", 10); c.fillStyle = "#c8d0d8"; c.fillRect(-210, -160, 420, 320);
    person(c, MOM, { t: 0, mood: "smile" }, -110, 150, 200); person(c, LILY, { t: 0, mood: "smile" }, 0, 150, 200 * KID); ethan(c, 110, 150, 200, { mood: "smile" }, 0);
    const kk = clamp(k * 3 - i); if (kk > 0) { c.strokeStyle = "#0a0a0a"; c.lineWidth = 4; for (let j = 0; j < 14 * kk; j++) { c.beginPath(); c.moveTo(80 + rnd(j + i * 9) * 60, -40 + rnd(j * 3) * 40); c.lineTo(80 + rnd(j * 7 + i) * 60, -60 + rnd(j * 5) * 60); c.stroke(); } } c.restore(); }); if (rnd(Math.floor(t * 12)) > 0.75) dark(c, 0.5); vign(c, 0.7); }
function hallPhotos(c: C) { [[90 + 65, 245], [570 + 65, 245], [1050 + 65, 245], [1530 + 65, 245]].forEach(([x, y]) => { rr(c, x - 70, y - 50, 140, 100, 4, "#3a2a1a", 5); c.fillStyle = "#8a9098"; c.fillRect(x - 60, y - 40, 120, 80); c.strokeStyle = "#000"; c.lineWidth = 3; for (let j = 0; j < 6; j++) { c.beginPath(); c.moveTo(x + 10 + rnd(j + x) * 30, y - 30); c.lineTo(x + 20 + rnd(j * 2 + x) * 30, y); c.stroke(); } }); }
function otherSitUp(c: C, t: number, f: number, k: number, dim = 0.2) { bedroomNight(c, t, f, 0); dark(c, 0.35); c.save(); c.filter = "brightness(0.55) saturate(0.6)"; ethan(c, 220, lerp(980, 820, k), 420, { mood: "shock", noBlink: true, flip: false }, f, true); c.restore(); c.fillStyle = "#1c2650"; c.fillRect(60, 690, 650, 90); farFig(c, t, 760, 980, 1.45, { vis: 1, arm: "me", armK: 1, lean: 1.3, twitch: 1, shake: 1 }); dark(c, dim); }
function windowHand(c: C, t: number, k: number) { c.save(); c.translate(960, 540); c.scale(2.4, 2.4); c.translate(-735, -265); kitchen4(c, t, 0, { lily: null, rainy: true }); c.restore(); if (k > 0) { c.save(); c.globalAlpha = k * 0.85; c.fillStyle = "rgba(210,220,230,.7)"; c.beginPath(); c.ellipse(1000, 600, 50, 60, 0, 0, 7); c.fill(); for (let i = 0; i < 5; i++) { c.beginPath(); c.ellipse(950 + i * 26, 510 - (i === 0 ? -30 : Math.sin(i) * 14), 11, 32, -0.2 + i * 0.1, 0, 7); c.fill(); } c.restore(); } vign(c, 0.6); }
function silence(c: C) { c.fillStyle = "#000"; c.fillRect(0, 0, WIDTH, H); }

/* ---------- beats ---------- */
const BL = (sec: number, ph: string, nth = 0) => W(sec, ph, nth);
const TT = (TLS.find((x: any) => x.card === "title").start as number) - 0.6;
const sep = (c: C, fn: () => void, s = "sepia(0.5) brightness(0.8)") => { c.save(); c.filter = s; fn(); c.restore(); };
const T = (fn: (c: C, t: number, f: number) => void) => (c: C, t: number, f: number) => { NOW_T = t; fn(c, t, f); };
const OFF = [0, 1, 2, 3].map((i) => BL(0, "Off", i)), ON = [1, 2, 3, 4].map((i) => BL(0, "On", i));
const lightOff = (t: number) => OFF.some((o, i) => t >= o && t < ON[i]);
const figN = (t: number) => ON.filter((x) => t >= x).length - 1;
const PG = [BL(4, "Try forty six"), BL(4, "It only lets"), BL(4, "The one Mom hears"), BL(4, "On the last Tuesday"), BL(4, "Forever")];
const SR = [BL(4, "Sorry"), BL(4, "I waited")];
const OUTS = [BL(7, "One"), BL(7, "By one"), BL(7, "Every time one dies"), BL(7, "Closer")];
const outN = (t: number) => OUTS.filter((x) => t >= x).length;
const scare = (c: C, t: number, a: number) => { flash(c, t, a, "255,255,255", 0.07); glitch(c, t, a, 0.4, 1); };
export const IMP: CBeat[] = [
  /* THE BENCH (cold open) */
  B(0, T((c, t, f) => benchScene(c, t, f, { me: { mood: "deadpan" } })), { k: "push", amt: 0.1, x: 600, y: 600 }),
  CUT(BL(0, "Then the payphone"), T((c, t, f) => { jolt(c, t, BL(0, "Then the payphone") + 0.5, 6); benchScene(c, t, f, { me: { mood: "shock", flip: true } }); }), { k: "push", amt: 0.25, x: 420, y: 560 }),
  CUT(BL(0, "He picks it up"), T((c, t, f) => benchScene(c, t, f, { noMe: true, phoneUp: true })), { k: "push", amt: 0.2, x: 330, y: 560 }),
  CUT(BL(0, "Dont come home tonight"), T((c, t, f) => { c.save(); c.translate(960, 540); c.scale(2.2, 2.2); c.translate(-450, -500); cornerN(c, t, f, { clock: "11:50" }); payphone(c, 330, NFY, 1.0, true); ethan(c, 470, NFY, 430, { mood: "shock", arms: "head", armK: 0.8, flip: true, noBlink: true }, f); c.restore(); vign(c, 0.7); }), P(0, "Dont come home", 0.12, 960, 500, 0.1)),
  CUT(BL(0, "Across the street"), T((c, t, f) => { const off = lightOff(t); c.save(); c.translate(960, 540); c.scale(1.5, 1.5); c.translate(-1040, -470); benchScene(c, t, f, { noMe: true, lightOff: off, fig: off ? -1 : figN(t) }); c.restore(); vign(c, 0.7); }), { k: "push", amt: 0.08 }),
  CUT(BL(0, "Its in the road"), T((c, t, f) => { const off = lightOff(t); benchScene(c, t, f, { lightOff: off, fig: off ? -1 : figN(t), me: { mood: "shock", noBlink: true } }); }), { k: "push", amt: 0.1, x: 760, y: 600 }),
  CUT(OFF[3], T((c, t, f) => { benchScene(c, t, f, { lightOff: true, me: { mood: "shock", noBlink: true } }); }), { k: "still" }),
  CUT(BL(0, "right in front"), T((c, t) => faceScare(c, t, BL(0, "right in front"))), { k: "still", shake: 1 }),
  { s: TT, card: true, draw: (c: C, t: number) => { card(c, t, TT, "THE DAY THAT REFUSED TO END", "EPISODE 4  ·  THE LAST TUESDAY"); glitch(c, t, TT, 0.25, 0.5); } } as any,
  /* THE TABLE */
  B(S0(1), T((c, t) => { c.fillStyle = "#000"; c.fillRect(0, 0, WIDTH, H); txt(c, "12 HOURS EARLIER", 960, 540, 90, "#f2f2f6", "Inter, Arial", 900, ease(t, S0(1), 0.3)); }), { k: "still" }),
  CUT(BL(1, "Try forty seven"), T((c, t) => ghostsIn(c, t, "bedroom_day", Math.min(6, 1 + Math.floor((t - BL(1, "Try forty seven")) * 4)))), { k: "pull", amt: 0.12 }),
  CUT(BL(1, "The thing in his room"), T((c, t) => sep(c, () => pov(c, t, { vis: 1, near: 1, arm: "fist", armK: 1, lids: lids(t, 0.14) }))), { k: "push", amt: 0.2, x: 1060, y: 380 }),
  CUT(BL(1, "And someone else"), T((c, t, f) => sep(c, () => doorZoom(c, t, f, 1.6, { mom: {}, sitter: { flip: false } }, 0.1))), { k: "push", amt: 0.12, x: 900, y: 600 }),
  CUT(BL(1, "Ethan creeps down"), T((c, t, f) => { const m = wk(t, BL(1, "Ethan creeps down"), 2, 300, 640, 400, 0.4); stairs(c, t, f, { me: { x: m.x, p: { ...m.p, mood: "worry" } }, dim: 0.08 }); }), { k: "push", amt: 0.08 }),
  CUT(BL(1, "At the kitchen table"), T((c, t, f) => kitchen4(c, t, f, { lily: null, other: { flip: false }, plateOn: true })), { k: "push", amt: 0.2, x: 760, y: 640 }),
  CUT(BL(1, "is Ethan"), T((c, t, f) => { jolt(c, t, BL(1, "is Ethan"), 14); kitchen4(c, t, f, { lily: null, other: { flip: false }, plateOn: true, me: { x: 250, p: { mood: "shock", noBlink: true } } }); }), P(1, "is Ethan", 0.25, 600, 600, 0.2)),
  CUT(BL(1, "She walks right past"), T((c, t, f) => { const m = wk(t, BL(1, "She walks right past"), 2, 1250, 1010, 520, 0.6); kitchen4(c, t, f, { lily: null, other: { flip: false }, momX: m.x, mom: { ...m.p, arms: "hold", armK: 0.7 }, plateOn: t > BL(1, "puts a plate"), me: { x: 250, p: { mood: "worry", arms: "point", armK: 0.5 } } }); }), { k: "push", amt: 0.08 }),
  CUT(BL(1, "Eat something"), T((c, t, f) => kitchen4(c, t, f, { lily: null, other: { flip: false }, momX: 1010, mom: { mood: "smile" }, plateOn: true })), { k: "push", amt: 0.25, x: 880, y: 540 }),
  CUT(BL(1, "Thanks Mom"), T((c, t, f) => kitchen4(c, t, f, { lily: null, other: { flip: false, mood: "smile" }, momX: 1010, mom: { mood: "smile" }, plateOn: true })), { k: "push", amt: 0.2, x: 780, y: 560 }),
  CUT(BL(1, "Ethan grabs her arm"), T((c, t, f) => { const sh = t > BL(1, "She just shivers") ? Math.sin(t * 60) * 6 : 0; kitchen4(c, t, f, { lily: null, other: { flip: false }, momX: 1010 + sh, mom: { mood: t > BL(1, "Brr") ? "worry" : "smile" }, plateOn: true, me: { x: 880, p: { mood: "angry", arms: "point", armK: 0.9 }, h: 540, fy: RF + 20 } }); }), { k: "push", amt: 0.2, x: 950, y: 520 }),
  CUT(BL(1, "Ethan grabs a marker"), T((c, t) => fridgeCU(c, t, BL(1, "MOM IM HERE") - 0.3, 0)), { k: "push", amt: 0.1 }),
  CUT(BL(1, "The other Ethan gets up"), T((c, t, f) => kitchen4(c, t, f, { lily: null, other: { flip: false }, plateOn: true, me: { x: 1400, p: { mood: "shock" } } })), { k: "push", amt: 0.1 }),
  CUT(BL(1, "wipes it off"), T((c, t) => fridgeCU(c, t, -99, ease(t, BL(1, "wipes it off") + 0.3, 0.7))), { k: "push", amt: 0.1 }),
  CUT(BL(1, "Mom never even looks"), T((c, t, f) => kitchen4(c, t, f, { lily: null, other: { flip: false }, plateOn: true, momX: 1250, me: { x: 250, p: { mood: "worry" } } })), { k: "push", amt: 0.06 }),
  CUT(BL(1, "The boy at the table"), T((c, t, f) => kitchen4(c, t, f, { lily: null, other: { flip: true }, momX: 1250, plateOn: true, me: { x: 250, p: { mood: "worry" } } })), { k: "push", amt: 0.15, x: 700, y: 560 }),
  CUT(BL(1, "And smiles"), T((c, t, f) => { kitchen4(c, t, f, { lily: null, other: { flip: true, mood: "grin" }, momX: 1250, plateOn: true }); glitch(c, t, BL(1, "smiles") + 0.3, 0.3, 0.5); }), P(1, "smiles", 0.15, 760, 520, 0.15)),
  CUT(BL(1, "My turn"), T((c, t, f) => { const a = BL(1, "My turn"); kitchen4(c, t, f, { lily: null, other: { flip: true, mood: "grin", noBlink: true }, momX: 1250, plateOn: true }); dark(c, 0.3); scare(c, t, a + 0.7); }), P(1, "My turn", 0.2, 760, 520, 0.3)),
  /* THE MIRROR */
  CUT(S0(2), T((c, t, f) => mirrorScene(c, t, f, { fog: 1 })), { k: "push", amt: 0.08 }),
  CUT(BL(2, "He wipes it"), T((c, t, f) => mirrorScene(c, t, f, { fog: 1 - ease(t, BL(2, "He wipes it") + 0.3, 1) })), { k: "push", amt: 0.12, x: 960, y: 420 }),
  CUT(BL(2, "No reflection"), T((c, t, f) => mirrorScene(c, t, f, {})), { k: "push", amt: 0.2, x: 960, y: 420 }),
  CUT(BL(2, "Then slowly his face"), T((c, t, f) => mirrorScene(c, t, f, { refl: ease(t, BL(2, "fades in"), 2.5) })), { k: "push", amt: 0.15, x: 900, y: 420 }),
  CUT(BL(2, "And behind his reflection"), T((c, t, f) => { const a = BL(2, "something very tall is standing"); mirrorScene(c, t, f, { refl: 1, fig: SN(t, a, 0.08) }); jolt(c, t, a, 18); scare(c, t, a); }), P(2, "something very tall is standing", 0.3, 1170, 440, 0.4)),
  CUT(BL(2, "He spins around"), T((c, t, f) => bathDoor(c, t, f)), { k: "push", amt: 0.15, x: 960, y: 560 }),
  CUT(BL(2, "When he looks back"), T((c, t, f) => mirrorScene(c, t, f, { fog: 1, hand: ease(t, BL(2, "someone has drawn"), 1.4) })), { k: "push", amt: 0.25, x: 960, y: 460 }),
  CUT(BL(2, "No fingers"), T((c, t, f) => { mirrorScene(c, t, f, { fog: 1, hand: 1 }); scare(c, t, BL(2, "No fingers") + 0.2); }), P(2, "No fingers", 0.35, 960, 440, 0.2)),
  /* THE NIGHT ONE */
  CUT(S0(3), T((c, t, f) => kitchen4(c, t, f, { other: null, lily: { arms: "point", armK: 0.6 }, lilyX: 420, me: { x: 260, p: { mood: "shock", flip: true } } })), { k: "push", amt: 0.25, x: 380, y: 700 }),
  CUT(BL(3, "He told me not"), T((c, t, f) => bgCU(c, "kitchen_day", LILY, { mood: "deadpan", noBlink: true }, f)), { k: "push", amt: 0.15, x: 960, y: 400 }),
  CUT(BL(3, "She slides him"), T((c, t) => drawing4CU(c, t, ease(t, BL(3, "colored in blue"), 0.6), 0, 0)), { k: "push", amt: 0.1, x: 700, y: 560 }),
  CUT(BL(3, "A boy outside"), T((c, t) => drawing4CU(c, t, 1, ease(t, BL(3, "colored in black"), 0.6), 0)), { k: "push", amt: 0.15, x: 1140, y: 640 }),
  CUT(BL(3, "And behind the black one"), T((c, t) => { const a = BL(3, "something very tall"); jolt(c, t, a, 14); drawing4CU(c, t, 1, 1, SN(t, a, 0.1)); }), P(3, "something very tall", 0.3, 1290, 380, 0.3)),
  CUT(BL(3, "Its waiting for you"), T((c, t, f) => bgCU(c, "kitchen_day", LILY, { mood: "deadpan", noBlink: true }, f)), { k: "push", amt: 0.2, x: 960, y: 400 }),
  CUT(BL(3, "Tonight"), T((c, t) => { drawing4CU(c, t, 1, 1, 1); dark(c, 0.35); glitch(c, t, BL(3, "Tonight") + 0.2, 0.4, 0.8); }), P(3, "Tonight", 0.45, 1290, 300, 0.3)),
  /* THE TORN PAGE */
  CUT(S0(4), T((c) => backpackCU(c)), { k: "push", amt: 0.12 }),
  CUT(BL(4, "And inside"), T((c, t) => tornPage(c, t, PG, [])), { k: "push", amt: 0.12, x: 760, y: 420 }),
  CUT(BL(4, "In his own handwriting"), T((c, t) => tornPage(c, t, PG, [])), { k: "push", amt: 0.35, x: 640, y: 300 }),
  CUT(BL(4, "On the last Tuesday"), T((c, t) => tornPage(c, t, PG, [])), { k: "push", amt: 0.15, x: 860, y: 560 }),
  CUT(BL(4, "Forever"), T((c, t) => { jolt(c, t, BL(4, "Forever"), 10); tornPage(c, t, PG, []); }), P(4, "Forever", 0.25, 800, 600, 0.15)),
  CUT(BL(4, "Under it"), T((c, t) => tornPage(c, t, PG, SR)), { k: "push", amt: 0.3, x: 700, y: 840 }),
  CUT(BL(4, "Go to sleep"), T((c, t) => sep(c, () => otherMed(c, t, 0, 1.6, {}, 0.15))), { k: "push", amt: 0.12 }),
  CUT(BL(4, "Heres something real"), T((c, t) => factCard(c, t, BL(4, "When you wake up"), "30 MIN", "SLEEP INERTIA", BL(4, "Its called sleep"), "groggy, foggy brain after waking up")), { k: "push", amt: 0.06 }),
  CUT(BL(4, "The other Ethan knew"), T((c, t, f) => kitchen4(c, t, f, { lily: null, other: { flip: false, mood: "grin" }, plateOn: true, momX: 1010 })), { k: "push", amt: 0.2, x: 760, y: 560 }),
  CUT(BL(4, "Would you have trusted"), T((c, t) => tornPage(c, t, PG, SR, BL(4, "Would you have trusted"))), { k: "push", amt: 0.05 }),
  /* INVISIBLE */
  CUT(S0(5), T((c, t, f) => kitchen4(c, t, f, { lily: null, other: null, momX: 1150, mom: { mood: "smile" }, me: { x: 900, p: { mood: "angry", arms: "up", armK: 0.8 }, h: 540, fy: RF + 20 } })), { k: "push", amt: 0.15, x: 1050, y: 520 }),
  CUT(BL(5, "He knocks a cup"), T((c, t, f) => { const a = BL(5, "knocks a cup") + 0.3, k = ease(t, a, 0.45); kitchen4(c, t, f, { lily: null, other: null, momX: 1250, me: { x: 850, p: { mood: "angry", arms: "point", armK: 0.7 }, h: 540, fy: RF + 20 } }); cup(c, lerp(1000, 1080, k), lerp(850, 990, k * k), 1.4, k * 2.4); }), { k: "push", amt: 0.25, x: 1040, y: 860 }),
  CUT(BL(5, "At school"), T((c, t, f) => { const a = BL(5, "walks right through"); school4(c, t, f, { mayaX: lerp(1500, 300, clamp((t - BL(5, "At school")) / 3.2)), meA: t > a && t < a + 0.8 ? 0.35 + 0.3 * Math.sin(t * 40) : 1 }); }), { k: "push", amt: 0.08 }),
  CUT(BL(5, "Then Ms Park"), T((c, t, f) => class4(c, t, f, { teach: { mood: "smile" } })), { k: "push", amt: 0.1, x: 400, y: 600 }),
  CUT(BL(5, "And from the back row"), T((c, t, f) => class4(c, t, f, { meP: { mood: "shock", noBlink: true } })), { k: "push", amt: 0.3, x: 1620, y: 860 }),
  CUT(BL(5, "Ethan turns around"), T((c, t, f) => { class4(c, t, f, { chair: 1, meP: { mood: "shock", flip: false, noBlink: true } }); }), { k: "push", amt: 0.45, x: 1600, y: 880 }),
  CUT(BL(5, "But the chair"), T((c, t, f) => { class4(c, t, f, { chair: 1, meP: { mood: "shock", noBlink: true } }); scare(c, t, BL(5, "still moving") + 0.3); }), P(5, "still moving", 0.4, 1600, 900, 0.2)),
  /* ETHAN'S BUSY */
  CUT(S0(6), T((c, t, f) => { cornerN(c, t, f, { clock: "9:00", dim: 0.1 }); payphone(c, 330, NFY, 1.0, true); ethan(c, 470, NFY, 430, { mood: "worry", arms: "head", armK: 0.8, flip: true }, f); }), { k: "push", amt: 0.3, x: 420, y: 560 }),
  CUT(BL(6, "Ethans busy"), T((c, t) => { phoneFrame(c, "9:02"); circ(c, 960, 360, 110, "#2f5fa8", 0); txt(c, "E", 960, 365, 110, "#fff"); txt(c, "HOME", 960, 540, 56, "#111"); txt(c, "00:03", 960, 600, 32, "#2fb84a", "Inter, Arial", 700); glitch(c, t, BL(6, "busy") + 0.2, 0.3, 0.5); }), P(6, "busy", 0.2, 960, 420, 0.15)),
  CUT(BL(6, "Click"), T((c) => { phoneFrame(c, "9:02"); txt(c, "Call Ended", 960, 540, 56, "#e5233a"); }), { k: "still" }),
  CUT(BL(6, "And then Ethan gets it"), T((c, t, f) => { c.save(); c.translate(960, 540); c.scale(2.4, 2.4); c.translate(-470, -560); cornerN(c, t, f, { clock: "9:03" }); ethan(c, 470, NFY, 430, { mood: "angry", noBlink: true }, f); c.restore(); vign(c, 0.7); }), { k: "push", amt: 0.12 }),
  CUT(BL(6, "The other Ethan doesnt need"), T((c, t, f) => { kitchen4(c, t, f, { lily: null, other: { flip: true, mood: "grin", noBlink: true }, momX: 1250, plateOn: true }); dark(c, 0.45); }), P(6, "anywhere but home", 0.25, 760, 520, 0.2)),
  CUT(BL(6, "Where Mom cant hear"), T((c, t, f) => { c.save(); c.translate(960, 540); c.scale(2.4, 2.4); c.translate(-470, -560); cornerN(c, t, f, { clock: "9:04" }); ethan(c, 470, NFY, 430, { mood: "worry", noBlink: true }, f); c.restore(); vign(c, 0.8); }), { k: "push", amt: 0.15 }),
  CUT(BL(6, "At ten"), T((c, t, f) => windowScene(c, t, f, {})), { k: "push", amt: 0.1, x: 960, y: 500 }),
  CUT(BL(6, "On the couch"), T((c, t, f) => windowScene(c, t, f, {})), { k: "push", amt: 0.35, x: 960, y: 560 }),
  CUT(BL(6, "Ethan bangs"), T((c, t, f) => { jolt(c, t, BL(6, "bangs") + 0.1, 8); windowScene(c, t, f, { bang: 1 }); }), { k: "push", amt: 0.12, x: 900, y: 520 }),
  CUT(BL(6, "He gets up"), T((c, t, f) => windowScene(c, t, f, { stand: jk(clamp((t - BL(6, "He gets up")) / 2.2), 4) })), { k: "push", amt: 0.25, x: 960, y: 480 }),
  CUT(BL(6, "and closes the curtains"), T((c, t, f) => windowScene(c, t, f, { stand: 1, curtain: SN(t, BL(6, "closes the curtains") + 0.2, 0.25) })), { k: "still" }),
  CUT(BL(6, "At eleven thirty"), T((c, t, f) => photoPhone(c, t, f)), { k: "push", amt: 0.2, x: 960, y: 360 }),
  CUT(BL(6, "Its Ethan sitting"), T((c, t, f) => { c.save(); c.filter = "grayscale(0.6) brightness(0.8)"; benchScene(c, t, f, { me: { mood: "deadpan", flip: false } }); c.restore(); vign(c, 0.75); }), { k: "push", amt: 0.2, x: 600, y: 650 }),
  CUT(BL(6, "From under the streetlight"), T((c, t, f) => { c.save(); c.translate(960, 540); c.scale(2.2, 2.2); c.translate(-1040, -420); benchScene(c, t, f, { noMe: true, clock: "11:30" }); c.restore(); vign(c, 0.8); }), { k: "push", amt: 0.15 }),
  CUT(BL(6, "He looks up"), T((c, t, f) => { c.save(); c.translate(960, 540); c.scale(1.6, 1.6); c.translate(-1040, -470); benchScene(c, t, f, { noMe: true, clock: "11:30" }); c.restore(); vign(c, 0.7); }), { k: "push", amt: 0.25, x: 960, y: 400 }),
  /* RUN */
  CUT(S0(7), T((c, t, f) => benchScene(c, t, f, { fig: 2, me: { mood: "shock", noBlink: true } })), { k: "push", amt: 0.12, x: 760, y: 600 }),
  CUT(BL(7, "It leans down"), T((c, t) => { c.fillStyle = "#020205"; c.fillRect(0, 0, WIDTH, H); const a = BL(7, "Its head snaps"); const tn = SN(t, BL(7, "once"), 0.07) - SN(t, BL(7, "twice"), 0.07) * 1.8; const ln = 0.4 + 0.6 * jk(clamp((t - BL(7, "It leans down")) / 1.0), 3); headAt(c, t, 960, lerp(250, 420, ln), 3.6, { vis: 1, arm: "fist", armK: 1, twitch: 1, lean: ln, turn: t > a ? tn : 0 }); vign(c, 0.8); }), { k: "push", amt: 0.12, x: 960, y: 300 }),
  CUT(BL(7, "Its close enough"), T((c, t) => { c.fillStyle = "#020205"; c.fillRect(0, 0, WIDTH, H); headAt(c, t, 960, 520, 9, { vis: 1, arm: "hang", twitch: 1, shake: 0.6, lean: 1 }); vign(c, 0.85); }), { k: "push", amt: 0.25, x: 960, y: 520 }),
  CUT(BL(7, "Then it speaks"), T((c, t) => { c.fillStyle = "#020205"; c.fillRect(0, 0, WIDTH, H); headAt(c, t, 960, 430, 5, { vis: 1, arm: "fist", armK: 1, twitch: 1, shake: 1, lean: 1 }); glow(c, 960, 260, 200, "rgba(255,255,255,A)", 0.1); vign(c, 0.85); }), { k: "push", amt: 0.2, x: 960, y: 280 }),
  CUT(BL(7, "Run"), T((c, t) => { faceScare(c, t, BL(7, "Run"), { lean: 1 }); }), { k: "still", shake: 1 }),
  CUT(BL(7, "Ethan runs"), T((c, t, f) => { const n = wk(t, BL(7, "Ethan runs"), 4, 1800, 200, 500, 1.4); nightStreet(c, t, f, { me: { x: n.x, p: { ...n.p, mood: "shock" } }, out: outN(t), figAt: Math.min(3, outN(t)) }); }), { k: "pan", dx: 80 }),
  CUT(BL(7, "Every time one dies"), T((c, t, f) => { const n = outN(t); nightStreet(c, t, f, { out: n, figAt: Math.min(3, n), flick: 1 }); }), { k: "push", amt: 0.2, x: 800, y: 500, shake: 0.3 }),
  CUT(BL(7, "Ethan dives"), T((c, t, f) => nightStreet(c, t, f, { out: 3, car: true, me: { x: 1080, p: { mood: "shock", noBlink: true } } })), { k: "push", amt: 0.1 }),
  CUT(BL(7, "The lights stop"), T((c, t, f) => nightStreet(c, t, f, { out: 3, car: true })), { k: "push", amt: 0.15, x: 960, y: 600 }),
  CUT(BL(7, "He counts to ten"), T((c, t, f) => { nightStreet(c, t, f, { out: 3, car: true }); c.save(); c.translate(0, lerp(120, 0, ease(t, BL(7, "He peeks"), 0.6))); ethan(c, 1180, 1160, 520, { mood: "worry", noBlink: true }, f); c.restore(); car(c, 980, 990, 1.25, "#3a4a6a"); }), { k: "push", amt: 0.2, x: 1100, y: 640 }),
  CUT(BL(7, "Then something drips"), T((c, t, f) => { c.save(); c.translate(960, 540); c.scale(2.2, 2.2); c.translate(-1180, -620); nightStreet(c, t, f, { out: 3 }); ethan(c, 1180, 1160, 520, { mood: "worry", noBlink: true }, f); car(c, 980, 990, 1.25, "#3a4a6a"); const d = clamp((t - BL(7, "drips")) / 0.5); circ(c, 1210, lerp(380, 600, d), 6, "rgba(10,10,10,.9)", 0); c.restore(); vign(c, 0.7); }), { k: "push", amt: 0.1 }),
  CUT(BL(7, "He looks up"), T((c, t, f) => { const a = BL(7, "Its on the roof"); nightStreet(c, t, f, { out: 3 }); car(c, 980, 990, 1.25, "#3a4a6a"); if (t > a) spiderFig(c, t, 960, 760, 1.3 + 0.1 * SN(t, a)); ethan(c, 1180, 1100, 520, { mood: "shock", noBlink: true }, f); if (t > a) { jolt(c, t, a, 26); scare(c, t, a); } }), P(7, "Its on the roof", 0.35, 980, 660, 0.4)),
  CUT(BL(7, "Ethan runs again"), T((c, t, f) => { const n = wk(t, BL(7, "Ethan runs again"), 2.5, 1500, -100, 500, 1.6); nightStreet(c, t, f, { out: 4, me: { x: n.x, p: { ...n.p, mood: "shock" } } }); spiderFig(c, t, 960 + jk(clamp((t - BL(7, "Ethan runs again")) / 2.5), 4) * -500, 760, 1.3); }), { k: "pan", dx: 80, shake: 0.4 }),
  CUT(BL(7, "He reaches his house"), T((c, t, f) => porch(c, t, f, 1)), { k: "push", amt: 0.25, x: 960, y: 560 }),
  /* THE ROOM */
  CUT(S0(8), T((c, t, f) => { const m = wk(t, S0(8), 1.6, 300, 640, 400, 0.6); stairs(c, t, f, { me: { x: m.x, p: { ...m.p, mood: "shock" } }, dim: 0.5 }); }), { k: "push", amt: 0.08 }),
  CUT(BL(8, "The other Ethan is in his bed"), T((c, t, f) => bedroom4(c, t, f, { me: { x: 1640, p: { mood: "worry", flip: true } } })), { k: "push", amt: 0.3, x: 400, y: 700 }),
  CUT(BL(8, "The foot of the bed"), T((c, t, f) => bedroom4(c, t, f, {})), { k: "push", amt: 0.25, x: 800, y: 700 }),
  CUT(BL(8, "Then Ethan hears breathing"), T((c, t, f) => { c.save(); c.translate(960, 540); c.scale(2.0, 2.0); c.translate(-1000, -520); bedroom4(c, t, f, { me: { x: 1000, p: { mood: "shock", noBlink: true } } }); c.restore(); vign(c, 0.75); }), { k: "push", amt: 0.15 }),
  CUT(BL(8, "Its in the doorway"), T((c, t, f) => { const a = BL(8, "Its in the doorway"); bedroom4(c, t, f, { fig: { vis: 1, x: 1690, s: 1.5, lean: 1.4, arm: "fist", armK: 1, twitch: 1, shake: 1 }, me: { x: 1000, p: { mood: "shock", noBlink: true, flip: false } } }); jolt(c, t, a, 30); scare(c, t, a); }), P(8, "Its in the doorway", 0.35, 1700, 420, 0.4)),
  CUT(BL(8, "It takes one step"), T((c, t, f) => { const a = BL(8, "It takes one step"); const k = SN(t, a + 0.1, 0.1); jolt(c, t, BL(8, "Its knee"), 16); bedroom4(c, t, f, { fig: { vis: 1, x: lerp(1690, 1480, k), s: 1.5, lean: 1.2, arm: "me", armK: k, twitch: 1, shake: 1 }, me: { x: 1000, p: { mood: "shock", flip: false } } }); }), P(8, "Its knee", 0.25, 1400, 500, 0.3)),
  CUT(BL(8, "Ethan squeezes"), T((c, t, f) => { const m = wk(t, BL(8, "Ethan squeezes"), 1.6, 420, 900, 540, 1.2); hall4(c, t, f, { me: { x: m.x, p: { ...m.p, flip: true, mood: "shock" } }, eDoor: 0.85 }); hallPhotos(c); }), { k: "push", amt: 0.1 }),
  /* THE HALL */
  CUT(S0(9), T((c, t, f) => { hall4(c, t, f, { me: { x: 900, p: { mood: "shock" } }, dim: rnd(Math.floor(t * 12)) > 0.7 ? 0.6 : 0 }); hallPhotos(c); }), { k: "push", amt: 0.15, x: 900, y: 400 }),
  CUT(BL(9, "In every single one"), T((c, t) => photosCU(c, t, clamp((t - BL(9, "In every single one")) / 2.4))), P(9, "scratched", 0.15, 960, 540, 0.2)),
  CUT(BL(9, "It follows him"), T((c, t, f) => { const u = clamp((t - BL(9, "It follows him")) / 4.2); hall4(c, t, f, { me: { x: 900, p: { mood: "shock", flip: false } }, fig: { x: lerp(250, 620, jk(u, 2, 0.12)), s: 1.45, vis: 1, arm: "door", armK: jk(u, 2, 0.12), twitch: 1, shake: 1 } }); hallPhotos(c); }), { k: "push", amt: 0.12, shake: 0.3 }),
  CUT(BL(9, "Lilys door is open"), T((c, t, f) => { hall4(c, t, f, { me: { x: 900, p: { mood: "shock" } }, fig: { x: 620, s: 1.45, vis: 1, arm: "door", armK: 1, twitch: 1 }, lilyEye: 1 }); hallPhotos(c); }), { k: "push", amt: 0.35, x: 1100, y: 620 }),
  CUT(BL(9, "One small eye"), T((c, t) => lilyEyeCU(c, t)), { k: "push", amt: 0.1 }),
  CUT(BL(9, "Lily"), T((c, t, f) => hallCU(c, ETHAN, { mood: "shock", arms: "point", armK: 0.6 }, f)), P(9, "Lily", 0.15, 960, 420, 0.3)),
  CUT(BL(9, "Mom", 1), T((c, t, f) => { hall4(c, t, f, { lilyDoor: 0.6, lily: { arms: "up", armK: 0.9 }, me: { x: 900, p: { mood: "shock" } }, fig: { x: 640, s: 1.45, vis: 1, arm: "door", armK: 1, twitch: 1, shake: 1 } }); hallPhotos(c); }), { k: "push", amt: 0.25, x: 1000, y: 700, shake: 0.3 }),
  CUT(BL(9, "A door opens"), T((c, t, f) => { hall4(c, t, f, { lilyDoor: 0.6, lily: { arms: "up", armK: 0.5 }, momDoor: ease(t, BL(9, "A door opens"), 0.6) * 0.8, mom: t > BL(9, "Mom steps out") ? { mood: "worry" } : null, me: { x: 900, p: { mood: "worry" } }, fig: { x: 640, s: 1.45, vis: 1, arm: "door", armK: 1 } }); hallPhotos(c); }), { k: "push", amt: 0.12, x: 1400, y: 600 }),
  CUT(BL(9, "she looks right at him"), T((c, t, f) => hallCU(c, MOM, { mood: "worry", noBlink: true }, f)), { k: "push", amt: 0.15, x: 960, y: 420 }),
  CUT(BL(9, "Ethan Honey"), T((c, t, f) => hallCU(c, MOM, { mood: "worry" }, f)), { k: "push", amt: 0.12, x: 960, y: 420 }),
  CUT(BL(9, "Im here Mom"), T((c, t, f) => hallCU(c, ETHAN, { mood: "worry", arms: "chest", armK: 0.8 }, f)), { k: "push", amt: 0.15, x: 960, y: 400 }),
  /* 11:59 */
  CUT(S0(10), T((c, t) => { c.fillStyle = "#000"; c.fillRect(0, 0, WIDTH, H); digital(c, 960, 540, 2.6, "11:59", 0, t); }), P(10, "Eleven fifty nine", 0.15, 960, 540, 0.1)),
  CUT(BL(10, "The thing stops"), T((c, t, f) => { hall4(c, t, f, { me: { x: 900, p: { mood: "worry" } }, mom: { mood: "worry" }, momDoor: 0.8, lilyDoor: 0.6, lily: { mood: "worry" }, fig: { x: 640, s: 1.45, vis: 1, arm: "hang", twitch: 1, turn: SN(t, BL(10, "Its head turns"), 0.1) - 2 * SN(t, BL(10, "Back to the bedroom"), 0.1) } }); hallPhotos(c); }), { k: "push", amt: 0.25, x: 640, y: 440 }),
  CUT(BL(10, "The other Ethan wakes up"), T((c, t, f) => otherSitUp(c, t, f, SN(t, BL(10, "wakes up"), 0.25))), { k: "push", amt: 0.2, x: 400, y: 560 }),
  CUT(BL(10, "No", 0), T((c, t, f) => { otherSitUp(c, t, f, 1, 0.1); jolt(c, t, BL(10, "No", 0), 14); scare(c, t, BL(10, "wait", 1)); }), { k: "push", amt: 0.4, x: 300, y: 560, shake: 0.8 }),
  CUT(BL(10, "The door slams shut"), T((c, t) => slam(c, t, BL(10, "slams"))), { k: "still" }),
  CUT(BL(10, "Then silence"), T((c) => silence(c)), { k: "still" }),
  CUT(BL(10, "Twelve oclock"), T((c, t) => { c.fillStyle = "#000"; c.fillRect(0, 0, WIDTH, H); digital(c, 960, 540, 2.6, "12:00", 0, t); }), { k: "push", amt: 0.06 }),
  /* WEDNESDAY */
  CUT(S0(11), T((c, t) => { rainyBedroom(c, t, 0, null); dark(c, 0.3); digital(c, 960, 540, 2.4, "7:00", 1, t); }), { k: "still", noStamp: true } as any),
  CUT(BL(11, "No birds"), T((c, t, f) => { street(c, t, f, { dim: 0.45 }); rain(c, t, 1); }), { k: "pan", dx: 60 }),
  CUT(BL(11, "Rain"), T((c, t, f) => { c.save(); c.translate(960, 540); c.scale(3, 3); c.translate(-975, -390); rainyBedroom(c, t, f, null); c.restore(); }), { k: "push", amt: 0.1 }),
  CUT(BL(11, "Ethan looks at his phone"), T((c) => phoneDate(c, "7:01", "Wednesday, October 15", true)), P(11, "Wednesday October fifteenth", 0.15, 960, 420, 0.1)),
  CUT(BL(11, "He made it"), T((c, t, f) => { c.save(); c.filter = "saturate(0.6)"; bgCU(c, "bedroom_day", ETHAN, { mood: "smile" }, f); c.restore(); rain(c, t, 0.3); }), { k: "push", amt: 0.1, x: 960, y: 420 }),
  CUT(BL(11, "His bed is made"), T((c, t, f) => rainyBedroom(c, t, f, null)), { k: "push", amt: 0.15, x: 400, y: 600 }),
  CUT(BL(11, "Downstairs Mom says"), T((c, t, f) => kitchen4(c, t, f, { lily: { mood: "deadpan" }, lilyX: 470, other: null, meAtTable: { flip: false, mood: "smile" }, momX: 1010, plateOn: true, rainy: true })), { k: "push", amt: 0.15, x: 860, y: 560 }),
  CUT(BL(11, "Wheres the other one"), T((c, t, f) => bgCU(c, "kitchen_day", LILY, { mood: "deadpan", noBlink: true }, f)), { k: "push", amt: 0.12, x: 960, y: 420 }),
  CUT(BL(11, "What other one"), T((c, t, f) => bgCU(c, "kitchen_day", MOM, { mood: "worry" }, f)), { k: "push", amt: 0.1, x: 960, y: 420 }),
  CUT(BL(11, "Lily points"), T((c, t, f) => kitchen4(c, t, f, { lily: { mood: "deadpan", arms: "point", armK: 0.9, flip: false }, lilyX: 470, other: null, meAtTable: { flip: true, mood: "worry" }, momX: 1010, plateOn: true, rainy: true })), { k: "push", amt: 0.2, x: 735, y: 300 }),
  CUT(BL(11, "The night one"), T((c, t, f) => bgCU(c, "kitchen_day", LILY, { mood: "deadpan", noBlink: true }, f)), { k: "push", amt: 0.2, x: 960, y: 400 }),
  CUT(BL(11, "Ethan looks Just rain"), T((c, t) => { const a = BL(11, "theres a small handprint"); windowHand(c, t, SN(t, a, 0.1)); if (t > a) { jolt(c, t, a, 16); scare(c, t, a); } }), P(11, "theres a small handprint", 0.3, 960, 540, 0.3)),
  CUT(BL(11, "But in his backpack"), T((c) => backpackCU(c)), { k: "push", amt: 0.15 }),
  CUT(BL(11, "He turns to the last page"), T((c, t) => pageWed(c, t, 1e9, 1e9)), { k: "push", amt: 0.06 }),
  CUT(BL(11, "Someone has written"), T((c, t) => pageWed(c, t, BL(11, "Try one") - 0.6, BL(11, "Wednesday", 1) - 0.3)), { k: "push", amt: 0.25, x: 700, y: 500 }),
  CUT(BL(11, "Try one"), T((c, t) => { jolt(c, t, BL(11, "Try one"), 16); pageWed(c, t, 0, BL(11, "Wednesday", 1) - 0.3); scare(c, t, BL(11, "Try one")); }), P(11, "Try one", 0.35, 640, 480, 0.3)),
  CUT(BL(11, "So who wrote it"), T((c, t) => finalCard(c, t, BL(11, "So who wrote it"), BL(11, "Tell me in the comments"))), { k: "push", amt: 0.05 }),
  CUT(BL(11, "Because tomorrow"), T((c, t) => { rainyBedroom(c, t, 0, null); dark(c, 0.4); digital(c, 960, 540, 2.4, "7:00", 1, t); glitch(c, t, BL(11, "Again") + 0.4, 0.6, 1); txt(c, "WEDNESDAY · OCT 15", 960, 820, 54, "#f2f2f6", "Inter, Arial", 900, ease(t, BL(11, "Again"), 0.3)); }), { k: "push", amt: 0.15, noStamp: true } as any),
];
export const STAMP_SECS = new Set([1, 2, 3, 4, 5, 11]);
export const STAMP_TEXT = (sec: number) => (sec === 11 ? "WEDNESDAY · OCT 15" : "TUESDAY · OCT 14");
