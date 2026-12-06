import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { W, H, resetPool, clamp, rr } from "./kit2d";
import { IMP, SEC_DAY, secAt } from "./Ai4Beats";
const FPS = 30, XF = 0.22;
const sm = (u: number) => u * u * (3 - 2 * u);
const nz = (x: number) => Math.sin(x) * 0.6 + Math.sin(x * 2.3 + 1.7) * 0.3 + Math.sin(x * 5.1 + 0.4) * 0.1;
function drawBeat(c: CanvasRenderingContext2D, i: number, t: number, f: number) {
  const b = IMP[i];
  if ((b as any).chop) { t = Math.floor(t * 8) / 8; f = Math.floor(f / 4) * 4; }
  const end = IMP[i + 1]?.s ?? b.s + 8; const u = clamp((t - b.s) / Math.max(1, end - b.s));
  c.save();
  if (!b.card) {
    const cam = b.cam ?? { k: "push", amt: 0.04, dx: i % 2 ? 30 : -30 };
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
export const Ai4Main: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS, ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const c = ref.current!.getContext("2d")!; resetPool();
    let i = 0; while (i + 1 < IMP.length && IMP[i + 1].s <= t) i++;
    const into = t - IMP[i].s;
    if (i > 0 && into < XF && !(IMP[i] as any).cut) { drawBeat(c, i - 1, IMP[i].s - 0.001, f); c.globalAlpha = into / XF; drawBeat(c, i, t, f); c.globalAlpha = 1; }
    else drawBeat(c, i, t, f);
    if (!IMP[i].card) { c.save(); c.globalCompositeOperation = "multiply"; c.fillStyle = "#c4c6d4"; c.fillRect(0, 0, W, H); c.restore(); const v = c.createRadialGradient(W / 2, H * 0.48, H * 0.35, W / 2, H / 2, W * 0.62); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,.62)"); c.fillStyle = v; c.fillRect(0, 0, W, H); }
    if (!IMP[i].card) { const d = SEC_DAY[secAt(t)]; rr(c, 30, 26, 210, 64, 14, "rgba(10,10,16,.85)", 4, "#e5233a"); c.fillStyle = "#fff"; c.font = "900 38px Inter, Arial"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(`DAY ${d}`, 135, 60); }
  }, [f]);
  return (<AbsoluteFill style={{ background: "#000" }}><canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} /><Audio src={staticFile("shutdown-ep4/mix.wav")} /></AbsoluteFill>);
};
