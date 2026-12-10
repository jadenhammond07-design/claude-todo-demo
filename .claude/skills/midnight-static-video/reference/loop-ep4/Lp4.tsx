import React, { useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { W, H, resetPool, clamp, rr } from "./kit2d";
import { IMP, IMG, PLATES, secAt, STAMP_SECS, STAMP_TEXT, setNow } from "./Lp4Beats";
const FPS = 30, XF = 0.22;
const sm = (u: number) => u * u * (3 - 2 * u);
const nz = (x: number) => Math.sin(x) * 0.6 + Math.sin(x * 2.3 + 1.7) * 0.3 + Math.sin(x * 5.1 + 0.4) * 0.1;
let loading: Promise<void> | null = null;
const EP2 = new Set(["corner", "cafeteria"]), EP3 = new Set(["bus_station", "bus_side", "bus_aisle", "corner_night", "stairs"]);
const fontP = () => { const ff = new FontFace("Caveat", `url(${staticFile("loop-ep2/caveat.woff2")})`, { weight: "700" }); return ff.load().then((x) => { (document as any).fonts.add(x); }).catch(() => undefined); };
function loadPlates() { if (!loading) loading = Promise.all([...PLATES.map((n) => new Promise<void>((res) => { const im = new Image(); im.onload = () => res(); im.onerror = () => res(); im.src = staticFile(`${EP3.has(n) ? 'loop-ep3' : EP2.has(n) ? 'loop-ep2' : 'loop-ep1'}/${n}.png`); IMG[n] = im; })), fontP()]).then(() => undefined); return loading; }
function drawBeat(c: CanvasRenderingContext2D, i: number, t: number, f: number) {
  const b = IMP[i], end = IMP[i + 1]?.s ?? b.s + 8, u = clamp((t - b.s) / Math.max(1, end - b.s));
  c.save();
  if (!b.card) {
    const cam = b.cam ?? { k: "push", amt: 0.04 };
    const fx = cam.x ?? W / 2, fy = cam.y ?? H / 2; let z = 1, dx = 0, dy = 0;
    if (cam.k === "push") { z = 1 + (cam.amt ?? 0.08) * sm(u); dx = (cam.dx ?? 0) * u; }
    else if (cam.k === "pull") { z = 1 + (cam.amt ?? 0.15) * (1 - sm(u)); }
    else if (cam.k === "punch") { const a = cam.at ?? b.s; const p = clamp((t - a) / 0.2); z = 1 + 0.03 * sm(clamp((t - b.s) / Math.max(0.5, a - b.s))) + (cam.amt ?? 0.3) * (1 - Math.pow(1 - p, 4)) + 0.015 * u; const j = t > a ? Math.exp(-(t - a) * 7) : 0; dx += Math.sin(t * 61) * 16 * j; dy += Math.cos(t * 53) * 12 * j; }
    else if (cam.k === "pan") { z = 1.09; dx = (cam.dx ?? 60) * (0.5 - sm(u)); }
    else if (cam.k === "still") { z = 1.015 + 0.01 * u; }
    if (cam.shake) { z = Math.max(z, 1.04); dx += nz(t * 6) * cam.shake * 9; dy += nz(t * 6 + 11) * cam.shake * 7; }
    c.translate(fx, fy); c.scale(z, z); c.translate(-fx + dx, -fy + dy);
  }
  b.draw(c, t, f); c.restore();
}
export const Lp4Main: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS, ref = useRef<HTMLCanvasElement>(null);
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("plates"));
  useLayoutEffect(() => { loadPlates().then(() => { setReady(true); continueRender(handle); }); }, [handle]);
  useLayoutEffect(() => {
    if (!ready) return;
    const c = ref.current!.getContext("2d")!; resetPool(); c.setTransform(1, 0, 0, 1, 0, 0); c.filter = "none"; c.globalAlpha = 1;
    setNow(t); let i = 0; while (i + 1 < IMP.length && IMP[i + 1].s <= t) i++;
    const into = t - IMP[i].s;
    if (i > 0 && into < XF && !(IMP[i] as any).cut) { drawBeat(c, i - 1, IMP[i].s - 0.001, f); c.globalAlpha = into / XF; drawBeat(c, i, t, f); c.globalAlpha = 1; }
    else drawBeat(c, i, t, f);
    if (!IMP[i].card) { const v = c.createRadialGradient(W / 2, H * 0.48, H * 0.4, W / 2, H / 2, W * 0.64); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,.45)"); c.fillStyle = v; c.fillRect(0, 0, W, H); }
    const s = secAt(t);
    if (!IMP[i].card && STAMP_SECS.has(s) && !(IMP[i] as any).noStamp && !(IMP[i] as any).cam?.noStamp) { c.save(); c.globalAlpha = 0.92; rr(c, 30, 26, s === 11 ? 380 : 330, 58, 10, "rgba(8,8,12,.78)", 3, "#e5233a"); c.fillStyle = "#f4f4f8"; c.font = "800 30px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(STAMP_TEXT(s), s === 11 ? 220 : 195, 56); c.restore(); }
  }, [f, ready]);
  return (<AbsoluteFill style={{ background: "#000" }}><canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} /><Audio src={staticFile("loop-ep4/mix.wav")} /></AbsoluteFill>);
};
