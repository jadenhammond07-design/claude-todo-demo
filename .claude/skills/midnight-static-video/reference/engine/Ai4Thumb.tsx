import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill } from "remotion";
import { W, H, T, rr, resetPool } from "./kit2d";
import { nova, cu, ELI, vign, mapDark, tablet, NOVAGIRL } from "./Ai4Beats";
type C = CanvasRenderingContext2D;
const WH = "#f4f8ff";
function badge(c: C, x: number, y: number) { rr(c, x, y, 600, 76, 16, "#e5233a", 6); T(c, "SHUTDOWN · FINALE", x + 300, y + 40, 46, "#fff"); }
function glowAt(c: C, x: number, y: number, r: number, col: string) { c.save(); c.globalCompositeOperation = "lighter"; const g = c.createRadialGradient(x, y, 2, x, y, r); g.addColorStop(0, col); g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.restore(); }
// A: blackout — the country map going dark, Eli's face lit only by a tablet at 1%
export const Ai4ThumbA: React.FC = () => { const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => { const c = ref.current!.getContext("2d")!; resetPool();
    mapDark(c, 3, 0.6, 0); c.fillStyle = "rgba(0,0,0,.15)"; c.fillRect(0, 0, W, H);
    c.fillStyle = "rgba(0,0,0,.75)"; c.fillRect(0, 0, 900, H);
    glowAt(c, 460, 1000, 700, "rgba(200,240,255,.35)");
    cu(c, ELI, { mood: "shock", t: 20, noBlink: true } as any, 470, 520, 1450);
    tablet(c, 470, 1030, 0.75, 2, "dim", "1%");
    vign(c, 0.55); T(c, "THE LIGHTS", 1390, 130, 120, WH); T(c, "WENT OUT", 1390, 270, 140, WH); badge(c, 1090, 960);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>; };
// B: the twist — the girl NOVA was made from, one eye glowing
export const Ai4ThumbB: React.FC = () => { const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => { const c = ref.current!.getContext("2d")!; resetPool();
    c.fillStyle = "#020306"; c.fillRect(0, 0, W, H); glowAt(c, 560, 520, 800, "rgba(220,240,255,.28)");
    cu(c, { ...NOVAGIRL, stare: true }, { mood: "smile", t: 40, glow: "#5ee6ff" } as any, 560, 560, 1900);
    nova(c, 1500, 640, 120, 2, 0, 1);
    vign(c, 0.5); T(c, "SHE WAS", 1440, 150, 130, WH); T(c, "8", 1440, 330, 220, "#ff3a4a"); badge(c, 40, 40);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>; };
