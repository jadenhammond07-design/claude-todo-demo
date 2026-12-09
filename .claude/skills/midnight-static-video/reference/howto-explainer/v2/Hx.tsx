import React, { useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { W, H, resetPool, clamp } from "./kit2d";
import { IMP, IMG, PLATES, CLIPS, setNow, overlay, sentAt, SENT } from "./HxBeats";
const FPS = 30, XF = 0.2;
const expoOut = (u: number) => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * Math.max(0, u)));
const sm = (u: number) => u * u * (3 - 2 * u);
let loading: Promise<void> | null = null;
function loadPlates() { if (!loading) loading = Promise.all(Object.entries(PLATES).map(([n, dir]) => new Promise<void>((res) => { const im = new Image(); im.onload = () => res(); im.onerror = () => res(); im.src = staticFile(`${dir}/${n}.png`); IMG[n] = im; }))).then(() => undefined); return loading; }
function drawBeat(c: CanvasRenderingContext2D, i: number, t: number, f: number) {
  const b = IMP[i], end = IMP[i + 1]?.s ?? b.s + 8, u = clamp((t - b.s) / Math.max(1, end - b.s));
  c.save();
  const cam = b.cam ?? { k: "push", amt: 0.04 };
  const fx = cam.x ?? W / 2, fy = cam.y ?? H / 2; let z = 1;
  if (cam.k === "push") z = 1 + (cam.amt ?? 0.04) * sm(u);
  else if (cam.k === "pull") z = 1 + (cam.amt ?? 0.15) * (1 - sm(u));
  else if (cam.k === "punch") { const a = cam.at ?? b.s; const p = clamp((t - a) / 0.3); z = 1 + (cam.amt ?? 0.3) * (1 - Math.pow(1 - p, 4)); }
  else if (cam.k === "jc") { const si = sentAt(t); const st = (j: number) => (j >= 0 && SENT[j] >= b.s - 0.05 && j % 2 ? 1 + (cam.amt ?? 0.05) : 1); const u = si >= 0 ? expoOut((t - SENT[si]) / 0.1) : 1; z = st(si - 1) + (st(si) - st(si - 1)) * u; }
  { const k = expoOut((t - b.s) / 0.3); z *= 1 + 0.05 * (1 - k); }
  c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy);
  b.draw(c, t, f); c.restore();
}
export const HxMain: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS, ref = useRef<HTMLCanvasElement>(null);
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("plates"));
  useLayoutEffect(() => { loadPlates().then(() => { setReady(true); continueRender(handle); }); }, [handle]);
  useLayoutEffect(() => {
    if (!ready) return;
    const c = ref.current!.getContext("2d")!; resetPool(); c.setTransform(1, 0, 0, 1, 0, 0); c.filter = "none"; c.globalAlpha = 1;
    setNow(t); let i = 0; while (i + 1 < IMP.length && IMP[i + 1].s <= t) i++;
    const into = t - IMP[i].s;
    const clipAt = (tt: number) => CLIPS.some((cl) => tt >= cl.s && tt < cl.e);
    if (i > 0 && into < XF && !clipAt(t) && !clipAt(IMP[i].s - 0.01)) { const e = expoOut(into / XF), dir = i % 2 ? 1 : -1;
      c.save(); c.translate(-dir * W * e, 0); drawBeat(c, i - 1, IMP[i].s - 0.001, f); c.restore(); c.save(); c.translate(dir * W * (1 - e), 0); drawBeat(c, i, t, f); c.restore();
      c.save(); c.globalAlpha = 0.35 * (1 - e); c.fillStyle = "#fff"; for (let k = 0; k < 14; k++) { const y = (k * 83 + i * 37) % H; c.fillRect(0, y, W, 3 + (k % 3) * 2); } c.restore(); }
    else drawBeat(c, i, t, f);
    if (i > 0 && into < 0.08 && (clipAt(t) || clipAt(IMP[i].s - 0.01))) { c.fillStyle = `rgba(255,255,255,${0.6 * (1 - into / 0.08)})`; c.fillRect(0, 0, W, H); }
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; overlay(c, t);
  }, [f, ready]);
  return (<AbsoluteFill style={{ background: "#000" }}>
    <canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} />
    {CLIPS.map((cl, k) => { const from = Math.round(cl.s * FPS), d = Math.max(1, Math.round((cl.e - cl.s) * FPS)); const [x, y, w, h] = cl.rect;
      return (<Sequence key={k} from={from} durationInFrames={d} layout="none"><OffthreadVideo src={staticFile(`hx/${cl.src}`)} muted startFrom={Math.round((cl.from ?? 0) * FPS)} style={{ position: "absolute", left: `${x / W * 100}%`, top: `${y / H * 100}%`, width: `${w / W * 100}%`, height: `${h / H * 100}%`, objectFit: "cover" }} /></Sequence>); })}
    <Audio src={staticFile("hx/mix.wav")} />
  </AbsoluteFill>);
};
