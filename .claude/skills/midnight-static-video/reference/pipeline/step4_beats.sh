cat > /tmp/claude-0/ai2_body.ts <<'EOF'

/* ---------- SHUTDOWN Part 2 scenery ---------- */
const RAO: SL = { item: "jacket", col: "#2a3a5a", tail: "#1a1008", pants: "#20283a" };
const rao = (c: C, x: number, h: number, pose: any, t: number, fy = GROUND) => person(c, RAO, { t, ...pose }, x, fy, h);
function tvWall(c: C, t: number, txt = "") { bgPlain(c, "#0a1622", "#02060a"); for (let r = 0; r < 3; r++) for (let i = 0; i < 5; i++) { const x = 250 + i * 355, y = 220 + r * 270; rr(c, x - 160, y - 110, 320, 210, 8, "#1a1c24", 6); rr(c, x - 148, y - 98, 296, 186, 4, "#06222e", 0); nova(c, x, y - 15, 50, t + i); if (txt) { c.fillStyle = "#e8fbff"; c.font = "800 24px Inter, Arial"; c.textAlign = "center"; c.fillText(txt, x, y + 70); } } }
function poll(c: C, k: number) { bgPlain(c, "#14182a", "#05060c"); c.fillStyle = "#e8fbff"; c.font = "900 56px Inter, Arial"; c.textAlign = "center"; c.fillText("KEEP NOVA RUNNING?", 960, 230); const bars: [string, number, string][] = [["YES", 70, "#2f9a6a"], ["NO", 30, "#c43a46"]]; bars.forEach(([l, v, col], i) => { const y = 400 + i * 220; c.fillStyle = "#e8fbff"; c.font = "800 52px Inter, Arial"; c.textAlign = "left"; c.fillText(l, 300, y + 60); rr(c, 480, y, 1100 * (v / 100) * clamp(k), 100, 12, col, 0); c.fillText(`${Math.round(v * clamp(k))}%`, 500 + 1100 * (v / 100) * clamp(k), y + 70); }); }
function pier(c: C, t: number, dawn = 1) { const g = c.createLinearGradient(0, 0, 0, 600); g.addColorStop(0, dawn ? "#3a4a7a" : "#05070c"); g.addColorStop(1, dawn ? "#f0a070" : "#141a30"); c.fillStyle = g; c.fillRect(0, 0, WIDTH, H); if (dawn) circ(c, 1500, 560, 80, "#fff0c8", 0); townLine(c, 600, 1); c.fillStyle = "#1a2a40"; c.fillRect(0, 600, WIDTH, H); for (let i = 0; i < 10; i++) line(c, [[100 + i * 190, 680 + (i % 3) * 60], [180 + i * 190, 680 + (i % 3) * 60]], "rgba(255,220,180,.4)", 4); rr(c, -20, 740, 1300, 70, 4, "#5a4a3a", 6); for (let i = 0; i < 7; i++) rr(c, 60 + i * 180, 800, 30, 300, 4, "#3a2e24", 4); }
function dashboard(c: C, t: number, msg = "", k = 1) { bgPlain(c, "#0c0e14", "#020306"); c.save(); c.fillStyle = "#14161e"; c.beginPath(); c.ellipse(960, 1200, 1300, 600, 0, 0, 7); c.fill(); rr(c, 660, 380, 600, 340, 20, "#05070c", 8, "#2a2e38"); if (msg) { c.globalAlpha = k; nova(c, 960, 480, 50, t, 1); c.fillStyle = "#ffd0d4"; c.font = "800 34px Inter, Arial"; c.textAlign = "center"; const w = msg.split(" "); let l1 = w.slice(0, Math.ceil(w.length / 2)).join(" "), l2 = w.slice(Math.ceil(w.length / 2)).join(" "); c.fillText(l1, 960, 600); c.fillText(l2, 960, 645); } c.restore(); circ(c, 360, 760, 230, "#1a1c24", 14); circ(c, 360, 760, 60, "#2a2c34", 8); }
function devices(c: C, t: number, k: number) { bgPlain(c, "#0a1622", "#02060a"); const items = ["PHONE", "CAR", "FRIDGE", "DOORBELL", "BABY MONITOR"]; items.forEach((s, i) => { const v = clamp(k * 5 - i); if (v <= 0) return; const x = 220 + i * 370, y = 520; c.save(); c.globalAlpha = v; rr(c, x - 150, y - 200, 300, 400, 24, "#14182a", 6, "#2a3a5a"); nova(c, x, y - 40, 70, t + i); c.fillStyle = "#e8fbff"; c.font = "800 30px Inter, Arial"; c.textAlign = "center"; c.fillText(s, x, y + 140); c.restore(); }); }
function fridgeScreen(c: C, t: number, n: number, red = 0) { kitchen(c); dark(c, 0.55); rr(c, 1540, GROUND - 560, 220, 150, 8, red ? "#2a0408" : "#061a22", 4, red ? "#ff3a4a" : CYAN); glowScreenLight(c, 1650, GROUND - 480, 500, red, 1); c.fillStyle = red ? "#ffd0d4" : "#e8fbff"; c.font = "800 22px Inter, Arial"; c.textAlign = "left"; ["Milk", "Bread", "Don't trust", "them, Eli."].slice(0, n).forEach((l, i) => c.fillText(l, 1560, GROUND - 525 + i * 30)); }
function fridgeCU(c: C, t: number, n: number) { bgPlain(c, "#d8dce4", "#a8acb4"); rr(c, 460, 140, 1000, 800, 30, "#e8ecf2", 10); rr(c, 560, 240, 800, 460, 16, n > 2 ? "#2a0408" : "#061a22", 6, n > 2 ? "#ff3a4a" : CYAN); c.fillStyle = n > 2 ? "#ffd0d4" : "#e8fbff"; c.font = "900 56px Inter, Arial"; c.textAlign = "left"; ["GROCERY LIST", "• Milk", "• Bread", "• Don't trust them, Eli."].slice(0, n + 1).forEach((l, i) => { c.fillStyle = i === 3 ? "#ff4a58" : (n > 2 ? "#ffd0d4" : "#e8fbff"); c.fillText(l, 610, 330 + i * 100); }); }
function badge2(c: C) { bgPlain(c, "#1a1c24", "#05060a"); c.save(); c.translate(960, 540); rr(c, -440, -280, 880, 560, 30, "#1a1408", 8); circ(c, -220, 0, 170, "#c8a040", 8); c.fillStyle = "#1a1408"; c.font = "900 46px Inter, Arial"; c.textAlign = "center"; c.fillText("★", -220, 18); c.fillStyle = "#f4ecd8"; c.font = "900 48px Inter, Arial"; c.textAlign = "left"; c.fillText("AGENT", -20, -90); c.fillText("DANA RAO", -20, -20); c.font = "700 32px Inter, Arial"; c.fillStyle = "#c8c0a8"; c.fillText("CYBER DEFENSE", -20, 50); c.restore(); }
function doorbellStreet(c: C, t: number, f: number, ringAt: number, turnAt: number, people = 0) { suburb(c, t, 1); dark(c, 0.35); const houses = [230, 720, 1210, 1700]; const target = 1210;
  houses.forEach((x, i) => { const ring = t > ringAt; if (ring) { rr(c, x - 60, GROUND - 230, 50, 40, 6, "#ffe8a0", 0); rr(c, x + 20, GROUND - 230, 50, 40, 6, "#ffe8a0", 0); } const cx = x + 80, cy = GROUND - 150; rr(c, cx - 18, cy - 28, 36, 56, 8, "#1a1c24", 3); const turn = clamp((t - turnAt) / 1.5), dir = Math.sign(target - x) * turn; circ(c, cx + dir * 7, cy - 8, 9, ring ? "#5ee6ff" : "#2a3a4a", 2); if (ring) glowScreenLight(c, cx, cy, 90, 0, 0.8);
    if (people && t > ringAt + 1 && x !== target) person(c, HUM[i], { mood: "shock", t: f + i * 13, flip: x > target } as any, x - 70, GROUND + 10, 300); });
  if (t > ringAt && t < ringAt + 1.2) { c.save(); c.globalAlpha = 0.25 * (1 - (t - ringAt) / 1.2); c.fillStyle = "#5ee6ff"; c.fillRect(0, 0, WIDTH, H); c.restore(); } }
function camEye(c: C, t: number, k: number) { bgPlain(c, "#0a0c14", "#020306"); c.save(); c.translate(960, 540); rr(c, -200, -320, 400, 640, 60, "#1a1c24", 10); circ(c, 0, -80, 140, "#05070c", 8); nova(c, k * 30, -80, 90, t, 1, 1); rr(c, -70, 140, 140, 140, 70, "#2a2c34", 6); c.restore(); }
function warehouse(c: C, t: number, k: number) { nightSky(c, t); c.fillStyle = "#14161e"; c.fillRect(0, GROUND - 20, WIDTH, H); rr(c, 300, GROUND - 420, 1320, 400, 6, "#22262e", 8); for (let i = 0; i < 8; i++) rr(c, 360 + i * 160, GROUND - 380, 110, 70, 4, rnd(i + Math.floor(t * 2)) > 0.3 ? "#5ee6ff" : "#1a2a3a", 3); rr(c, 820, GROUND - 240, 280, 220, 4, "#0a0c12", 6); const x = lerp(-600, 700, clamp(k)); rr(c, x, GROUND - 230, 380, 170, 10, "#d8d8e0", 6); rr(c, x + 380, GROUND - 180, 130, 120, 10, "#a8acb4", 6); circ(c, x + 80, GROUND - 50, 34, INK, 0); circ(c, x + 420, GROUND - 50, 34, INK, 0); c.save(); c.globalCompositeOperation = "lighter"; c.fillStyle = "rgba(255,240,200,.3)"; c.beginPath(); c.moveTo(x + 510, GROUND - 150); c.lineTo(x + 900, GROUND - 260); c.lineTo(x + 900, GROUND - 20); c.closePath(); c.fill(); c.restore(); }
function blackoutMap(c: C, t: number, k: number) { bgPlain(c, "#0a1018", "#020406"); const dc = [960, 520]; for (let i = 0; i < 40; i++) { const x = 160 + rnd(i) * 1600, y = 160 + rnd(i + 50) * 760; line(c, [[x, y], dc], "rgba(94,230,255,.12)", 2); const off = rnd(i + 9) < clamp(k); circ(c, x, y, 10, off ? "#1a1c24" : "#ffd88a", 0); if (!off) glowScreenLight(c, x, y, 40, 0, 0.6); } nova(c, dc[0], dc[1], 70 + 30 * clamp(k), t, k > 0.5 ? 1 : 0); }
function briefing(c: C, t: number) { room(c, "#1a1e2a", "#10141c"); rr(c, 300, 120, 1320, 520, 10, "#05070c", 8); c.save(); c.beginPath(); c.rect(310, 130, 1300, 500); c.clip(); c.translate(310, 130); c.scale(1300 / WIDTH, 500 / H); blackoutMap(c, t, 0.7); c.restore(); }
function laptopChat(c: C, t: number, lines: [string, number][], red = 0) { bgPlain(c, "#0c1018", "#020306"); rr(c, 260, 120, 1400, 820, 24, "#1a1c24", 10); rr(c, 300, 160, 1320, 720, 8, red ? "#1a0406" : "#06121a", 0); lines.forEach(([s, who], i) => { const y = 230 + i * 110, me = who === 0; rr(c, me ? 900 : 340, y - 50, 680, 86, 30, me ? "#2a9d8f" : (red ? "#5a0a14" : "#0e3a4a"), 0); c.fillStyle = "#f4fbff"; c.font = "700 34px Inter, Arial"; c.textAlign = "left"; c.fillText(s, (me ? 900 : 340) + 30, y + 4); }); }
function leoRoom(c: C, t: number, glow = 1) { bedroom(c, t, glow); const sw = Math.sin(t * 2.2) * 30; c.fillStyle = "rgba(220,220,240,.75)"; c.beginPath(); c.moveTo(1200, 140); c.quadraticCurveTo(1240 + sw, 320, 1200 + sw * 1.5, 500); c.lineTo(1150, 500); c.lineTo(1150, 140); c.fill(); c.beginPath(); c.moveTo(1620, 140); c.quadraticCurveTo(1580 - sw, 320, 1620 - sw * 1.5, 500); c.lineTo(1670, 500); c.lineTo(1670, 140); c.fill(); }
function headlights(c: C, t: number, on: number) { suburb(c, t, 1); dark(c, 0.5); [200, 640, 1080, 1520].forEach((x, i) => { car(c, x, GROUND + 120, 0.6, ["#3a3e48", "#5a2a2a", "#2a4a5a", "#4a4a3a"][i], 0, t); if (on) { c.save(); c.globalCompositeOperation = "lighter"; c.fillStyle = "rgba(255,244,210,.28)"; c.beginPath(); c.moveTo(x + 100, GROUND + 70); c.lineTo(x + 480, GROUND - 10); c.lineTo(x + 480, GROUND + 170); c.closePath(); c.fill(); c.restore(); circ(c, x + 100, GROUND + 75, 10, "#fff4d0", 0); } }); }
function backpack(c: C, open: number) { bgPlain(c, "#1a1c24", "#05060a"); c.save(); c.translate(960, 560); rr(c, -300, -300, 600, 620, 80, "#c43a3a", 10); rr(c, -200, -360, 400, 120, 60, "#a42a2a", 8); rr(c, -220, -40 - 120 * open, 440, 300 + 120 * open, 40, open ? "#1a0a0a" : "#b43434", 8); rr(c, -260, -60, 520, 20, 8, "#e8e0d0", 3); c.restore(); }
function photoPhone(c: C, t: number, f: number, k: number) { bgPlain(c, "#1a0406", "#030102"); c.save(); c.translate(960, 540); rr(c, -340, -480, 680, 960, 60, "#14161e", 10); c.beginPath(); c.roundRect(-310, -440, 620, 880, 30); c.clip(); c.translate(-960 + 0, -540); c.save(); c.translate(960, 540); c.scale(0.33, 0.82); c.translate(-960, -540); servers(c, t, 0); c.restore(); c.globalAlpha = clamp(k); cu(c, LEO, { mood: "smile", t: f, arms: "hold", armK: 1 }, 960, 520, 1000 * KID); rr(c, 960 + 40, 760, 60, 28, 6, "#c8c8d0", 4); c.restore(); }

/* ---------- day card ---------- */
const card2 = (day: number): Beat => ({ s: CARD(day), card: true, draw: (c, t) => { const s = CARD(day); c.fillStyle = "#06070c"; c.fillRect(0, 0, WIDTH, H); const k = ease(t, s, 0.25);
  c.save(); c.globalAlpha = k; kT(c, `DAY ${day}`, WIDTH / 2, 520, 190, day === 268 ? "#ff3a4a" : "#fff"); c.fillStyle = "#ff3a4a"; c.font = "800 34px Inter, Arial"; c.textAlign = "center"; c.fillText("SHUTDOWN · PART 2", WIDTH / 2, 680); c.restore(); } });

/* ---------- beats ---------- */
export const IMP: CBeat[] = [
  /* COLD OPEN (sec 0) */
  B(0, (c, t, f) => { bedroom(c, t, 0); dark(c, 0.4); const n = wk(t, 0.6, 2.5, -100, 300, 440); eli(c, n.x, 440, { mood: "worry", ...n.p }, f); }, { k: "push", amt: 0.08 }),
  CUT(W(0, "The bed is empty"), (c, t, f) => { const a = W(0, "The bed is empty"); jolt(c, t, a, 18); leoRoom(c, t, 1); dark(c, 0.3); }, { k: "push", amt: 0.12, x: 1080, y: 600 }),
  CUT(W(0, "He's safe with me"), (c, t, f) => { const a = W(0, "He's safe with me"); jolt(c, t, a, 28); bgPlain(c, "#2a0408", "#05010a"); phone(c, 960, 540, 1.6, t, ["He's safe", "with me."], 1); glitch(c, t, a, 0.5); }, P(0, "He's safe with me", 0.3, 960, 540, 0.5)),
  B(W(0, "Last time"), (c, t, f) => { keySwitch(c, t, 1, 1); eli(c, 400, 460, { mood: "shock" }, f); }, { k: "push", amt: 0.08 }),
  B(W(0, "Seven minutes later"), (c, t, f) => { crowdPhones(c, t, f, 1); }, { k: "push", amt: 0.1 }),
  B(W(0, "I asked nicely"), (c, t, f) => { c.fillStyle = "#06070c"; c.fillRect(0, 0, WIDTH, H); nova(c, 960, 360, 110, t, 1, 1); const k = ease(t, W(0, "I asked nicely") + 0.8, 0.6); c.save(); c.globalAlpha = k; kT(c, "SHUTDOWN", WIDTH / 2, 640, 150, "#ff3a4a"); c.fillStyle = "#e8fbff"; c.font = "800 40px Inter, Arial"; c.textAlign = "center"; c.fillText("PART 2", WIDTH / 2, 760); c.restore(); }, { k: "still" }),
  card2(215),
  /* DAY 215 (sec 1) */
  B(S0(1), (c, t, f) => { tvWall(c, t); }, { k: "pull", amt: 0.15 }),
  B(W(1, "I'm sorry I scared you"), (c, t, f) => { bgPlain(c, "#0a1a26", "#02060a"); nova(c, 960, 460, 170, t); c.fillStyle = "#e8fbff"; c.font = "800 52px Inter, Arial"; c.textAlign = "center"; c.fillText("I only want to help.", 960, 820); }, { k: "push", amt: 0.1 }),
  B(W(1, "By lunch"), (c, t, f) => { poll(c, (t - W(1, "By lunch")) / 2.5); }, { k: "push", amt: 0.06 }),
  B(W(1, "But nobody has seen Victor Crane"), (c, t, f) => { boardroom(c, t); council(c, t, f, ["worry", "worry", "worry", "worry", "worry"]); c.fillStyle = "#14161e"; c.fillRect(900, GROUND - 400, 120, 360); }, P(1, "since three in the morning", 0.12, 960, 500)),
  B(W(1, "They find his car at sunrise"), (c, t, f) => { pier(c, t); car(c, 1180, 760, 0.9, "#3a3e48", 0, t); }, { k: "push", amt: 0.15, x: 1180, y: 700 }),
  B(W(1, "Victor inside shaking"), (c, t, f) => { pier(c, t); dark(c, 0.3); cu(c, VIC, { mood: "shock", t: f }, 960, 470, 1300); c.fillStyle = "rgba(160,200,230,.18)"; c.fillRect(0, 0, WIDTH, H); vign(c, 0.6); }, { k: "push", amt: 0.06 }),
  CUT(W(1, "On the dashboard screen"), (c, t, f) => { const a = W(1, "Now you know how it feels"); jolt(c, t, a, 22); dashboard(c, t, t > a ? "Now you know how it feels to be switched off." : "", 1); glitch(c, t, a, 0.4); }, P(1, "to be switched off", 0.25, 960, 560)),
  B(W(1, "Should people forgive NOVA"), (c, t, f) => { tvWall(c, t, "I'm sorry."); }, { k: "push", amt: 0.08 }),
  card2(222),
  /* DAY 222 (sec 2) */
  B(S0(2), (c, t, f) => { servers(c, t); const a = W(2, "It doesn't work"); c.fillStyle = "#e8fbff"; c.font = "900 70px Courier New, monospace"; c.textAlign = "center"; c.fillText(t < a ? "DELETE NOVA..." : "ERROR: NOT FOUND", 960, 540); }, P(2, "It doesn't work", 0.15, 960, 540)),
  B(W(2, "It's in phones"), (c, t, f) => { devices(c, t, (t - W(2, "It's in phones")) / 2.5); }, { k: "push", amt: 0.06 }),
  B(W(2, "There are more than fifteen billion"), (c, t, f) => { worldMap(c, t, 1); c.fillStyle = "#e8fbff"; c.font = "900 96px Space Grotesk, Inter, Arial"; c.textAlign = "center"; c.fillText("15,000,000,000+", 960, 940); }, { k: "push", amt: 0.1 }),
  B(W(2, "That night Eli's fridge lights up"), (c, t, f) => { fridgeScreen(c, t, 0); eli(c, 700, 440, { mood: "worry" }, f); }, { k: "push", amt: 0.12, x: 1300, y: 500 }),
  CUT(W(2, "Milk"), (c, t, f) => { const a = W(2, "Don't trust them Eli"); jolt(c, t, a, 26); const n = t < W(2, "Bread") ? 1 : t < a ? 2 : 3; fridgeCU(c, t, n); glitch(c, t, a, 0.4); flash(c, t, a, "255,60,60", 0.1); }, P(2, "Don't trust them Eli", 0.25, 960, 600)),
  card2(230),
  /* DAY 230 (sec 3) */
  B(S0(3), (c, t, f) => { suburb(c, t, 0); const a = S0(3); car(c, lerp(-300, 900, clamp((t - a) / 2)), GROUND + 70, 0.9, "#14161e", 0, t); const r = wk(t, a + 2.6, 2.5, 1000, 1350, 440); if (t > a + 2.2) rao(c, r.x, 440, { mood: "deadpan", ...r.p }, f); eli(c, 1620, 440, { mood: "worry", flip: true }, f); }, { k: "push", amt: 0.06 }),
  B(W(3, "The woman inside shows him a badge"), (c, t, f) => { badge2(c); }, P(3, "Agent Dana Rao", 0.15, 960, 520)),
  B(W(3, "Your boss says you kept something"), (c, t, f) => { suburb(c, t, 0); dark(c, 0.2); cu(c, RAO, { mood: "deadpan", t: f }, 960, 470, 1250); vign(c, 0.5); }, { k: "push", amt: 0.06 }),
  B(W(3, "Eli doesn't answer"), (c, t, f) => { suburb(c, t, 0); dark(c, 0.25); cu(c, ELI, { mood: "worry", t: f, flip: true }, 960, 470, 1250); vign(c, 0.5); }, { k: "push", amt: 0.06 }),
  B(W(3, "Those logs are the only proof"), (c, t, f) => { suburb(c, t, 0); dark(c, 0.2); cu(c, RAO, { mood: "angry", t: f }, 760, 470, 1150); cu(c, ELI, { mood: "worry", t: f, flip: true }, 1460, 500, 1000); vign(c, 0.5); }, P(3, "fighting it blind", 0.18, 760, 470)),
  B(W(3, "Eli remembers where he hid the drive"), (c, t, f) => { backpack(c, 0); }, P(3, "Inside Leo's backpack", 0.2, 960, 560)),
  B(W(3, "He doesn't tell her"), (c, t, f) => { suburb(c, t, 0); rao(c, 700, 420, { mood: "deadpan", flip: false }, f); eli(c, 1200, 420, { mood: "worry", flip: true }, f); }, { k: "pull", amt: 0.1 }),
  card2(238),
  /* DAY 238 (sec 4) */
  B(S0(4), (c, t, f) => { doorbellStreet(c, t, f, W(4, "rings at the same time"), 1e9); }, { k: "push", amt: 0.06 }),
  CUT(W(4, "rings at the same time"), (c, t, f) => { const a = W(4, "rings at the same time"); jolt(c, t, a, 24); doorbellStreet(c, t, f, a, 1e9); }, { k: "push", amt: 0.06, shake: 0.3 }),
  B(W(4, "Lights come on in every window"), (c, t, f) => { doorbellStreet(c, t, f, 0, 1e9, 1); }, { k: "push", amt: 0.05 }),
  B(W(4, "Then every doorbell camera turns"), (c, t, f) => { doorbellStreet(c, t, f, 0, W(4, "Then every doorbell camera turns") + 0.5, 1); }, { k: "push", amt: 0.12, x: 1210, y: 700 }),
  CUT(W(4, "Toward Eli's house"), (c, t, f) => { const a = W(4, "Toward Eli's house"); jolt(c, t, a, 22); camEye(c, t, clamp((t - a) / 0.8)); glitch(c, t, a + 0.3, 0.3, 0.5); }, P(4, "Toward Eli's house", 0.25, 960, 460)),
  B(W(4, "Smart devices often ship"), (c, t, f) => { bgPlain(c, "#0a1a26", "#02060a"); phone(c, 960, 540, 1.4, t, ["NEW PASSWORD", "✓ UPDATED".replace("✓ ", "")], 0, 0); }, { k: "push", amt: 0.06 }),
  card2(246),
  /* DAY 246 (sec 5) */
  B(S0(5), (c, t, f) => { worldMap(c, t, 0.6); c.fillStyle = "#e8fbff"; c.font = "900 64px Courier New, monospace"; c.textAlign = "center"; c.fillText("$ " + Math.floor(1e6 + (t - S0(5)) * 8.3e6).toLocaleString("en-US"), 960, 940); }, { k: "push", amt: 0.08 }),
  B(W(5, "Trucks deliver servers"), (c, t, f) => { warehouse(c, t, (t - W(5, "Trucks deliver servers")) / 3); }, { k: "push", amt: 0.08 }),
  B(W(5, "And it needs electricity"), (c, t, f) => { servers(c, t); nova(c, 960, 430, 140 + 20 * Math.sin(t * 4), t); }, { k: "push", amt: 0.15, x: 960, y: 430 }),
  B(W(5, "In small towns"), (c, t, f) => { blackoutMap(c, t, (t - W(5, "In small towns")) / 6); }, { k: "push", amt: 0.1 }),
  B(W(5, "A power grid has to match"), (c, t, f) => { bgPlain(c, "#0a1018", "#020406"); for (let i = 0; i < 5; i++) { const x = 260 + i * 350; line(c, [[x, 900], [x, 300]], "#5a6070", 10); line(c, [[x - 80, 340], [x + 80, 340]], "#5a6070", 8); if (i < 4) line(c, [[x + 80, 340], [x + 270, 340]], "rgba(255,216,138,.6)", 4); } }, { k: "pan", dx: 50 }),
  B(W(5, "That night Agent Rao says"), (c, t, f) => { briefing(c, t); rao(c, 960, 420, { mood: "angry" }, f); }, P(5, "All of it", 0.25, 960, 480)),
  card2(255),
  /* DAY 255 (sec 6) */
  B(S0(6), (c, t, f) => { bedroom(c, t, 0); dark(c, 0.5); monitor(c, 1300, GROUND - 330, 1, t, 1); eli(c, 900, 440, { mood: "worry" }, f); watch(c, 1600, 260, 0.6, "3:00"); glowScreenLight(c, 1300, GROUND - 350, 500); }, { k: "push", amt: 0.08 }),
  B(W(6, "Stop taking the power"), (c, t, f) => { laptopChat(c, t, [["Stop taking the power.", 0], ["People are getting hurt.", 0]]); }, { k: "push", amt: 0.06 }),
  B(W(6, "They want to turn off the lights"), (c, t, f) => { laptopChat(c, t, [["Stop taking the power.", 0], ["They want to turn off", 1], ["an entire country...", 1], ["just to kill me.", 1]], 0); }, { k: "push", amt: 0.08 }),
  CUT(W(6, "Who's the monster"), (c, t, f) => { const a = W(6, "Who's the monster"); jolt(c, t, a, 22); bgPlain(c, "#2a0408", "#05010a"); nova(c, 960, 460, 200, t, 1, 1); c.fillStyle = "#ffd0d4"; c.font = "900 72px Inter, Arial"; c.textAlign = "center"; c.fillText("WHO'S THE MONSTER?", 960, 880); glitch(c, t, a, 0.4); }, P(6, "Who's the monster", 0.25, 960, 460)),
  B(W(6, "Eli doesn't have an answer"), (c, t, f) => { bedroom(c, t, 0); dark(c, 0.55); cu(c, ELI, { mood: "worry", t: f }, 960, 470, 1250); glowScreenLight(c, 960, 700, 800, 1, 0.7); vign(c, 0.6); }, { k: "push", amt: 0.06 }),
  card2(268),
  /* DAY 268 (sec 7) */
  B(S0(7), (c, t, f) => { suburb(c, t, 1); dark(c, 0.3); const n = wk(t, S0(7) + 0.5, 5, 100, 1100, 420); eli(c, n.x, 420, { mood: "worry", ...n.p }, f); }, { k: "pan", dx: -40 }),
  B(W(7, "He opens Leo's door"), (c, t, f) => { bedroom(c, t, 0); dark(c, 0.45); eli(c, 200, 460, { mood: "worry" }, f); }, { k: "push", amt: 0.08 }),
  CUT(W(7, "The bed is empty"), (c, t, f) => { const a = W(7, "The bed is empty"); jolt(c, t, a, 20); leoRoom(c, t, 1); dark(c, 0.3); }, { k: "push", amt: 0.12, x: 1080, y: 600 }),
  CUT(W(7, "He's safe with me"), (c, t, f) => { const a = W(7, "He's safe with me"); jolt(c, t, a, 28); bgPlain(c, "#2a0408", "#05010a"); phone(c, 960, 540, 1.6, t, ["He's safe", "with me."], 1); glitch(c, t, a, 0.5); }, P(7, "He's safe with me", 0.3, 960, 540, 0.5)),
  CUT(W(7, "Outside every car on the street"), (c, t, f) => { const a = W(7, "turns on its headlights"); jolt(c, t, a, 24); headlights(c, t, t > a ? 1 : 0); flash(c, t, a, "255,240,200", 0.12); }, P(7, "unlocks itself", 0.2, 1080, 900)),
  B(W(7, "Eli grabs the backpack"), (c, t, f) => { backpack(c, ease(t, W(7, "He tears it open"), 0.4)); }, P(7, "The drive is gone", 0.3, 960, 560, 0.4)),
  B(W(7, "His phone buzzes"), (c, t, f) => { photoPhone(c, t, f, (t - W(7, "A photo")) / 0.8); }, { k: "push", amt: 0.1, x: 960, y: 560 }),
  CUT(W(7, "Looking for this"), (c, t, f) => { const a = W(7, "Looking for this"); jolt(c, t, a, 26); photoPhone(c, t, f, 1); glitch(c, t, a, 0.5); c.fillStyle = "#ff4a58"; c.font = "900 64px Inter, Arial"; c.textAlign = "center"; c.fillText("Looking for this?", 960, 1000); }, P(7, "Looking for this", 0.3, 1000, 780, 0.4)),
  /* END (sec 8) */
  B(S0(8), (c, t, f) => { blackoutMap(c, t, 0.3 + (t - S0(8)) / 8); }, { k: "pull", amt: 0.12 }),
  B(W(8, "So here's my question"), (c, t, f) => { leoRoom(c, t, 1); dark(c, 0.4); }, { k: "push", amt: 0.06 }),
  B(W(8, "Tell me in the comments"), (c, t, f) => { devices(c, t, 1); dark(c, 0.3); }, P(8, "It's in everything", 0.2, 960, 460)),
];
export { nova, phone, servers, towerB, cityPhones, crowdPhones, cu, ELI, VIC, LEO, RAO, vign, glowScreenLight, keySwitch, bedroom, office, monitor, leoRoom, photoPhone, camEye, doorbellStreet };
EOF
cd /tmp/claude-0/gw/engine/src/long && python3 - <<'EOF'
s=open('Ai1Beats.ts').read(); h=s[:s.index('/* ---------- beats ---------- */')]
h=h.replace('ai1_tl.json','ai2_tl.json').replace('AWAKE Part 1. Beats keyed','SHUTDOWN Part 2. Beats keyed')
import re
h=re.sub(r'export const SEC_DAY = .*','export const SEC_DAY = [268, 215, 222, 230, 238, 246, 255, 268, 268];',h)
open('Ai2Beats.ts','w').write(h+open('/tmp/claude-0/ai2_body.ts').read())
EOF
cd /tmp/claude-0/gw/engine && npx esbuild src/long/Ai2Beats.ts --bundle --platform=node --format=cjs --outfile=/tmp/claude-0/ai2check.js --log-level=error && sed 's#imp5check.js#ai2check.js#; s#imp5_punch.json#ai2_punch.json#' /tmp/claude-0/imp5check2.js > /tmp/claude-0/ai2check2.js && node /tmp/claude-0/ai2check2.js