import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill } from "remotion";
import { W, H, T, rr, resetPool } from "./kit2d";
import { nova, cu, LEO, RAO, vign, highway, mapDrawing } from "./Ai3Beats";
type C = CanvasRenderingContext2D;
const AM = "#ffb020";
function badge(c: C, x: number, y: number) { rr(c, x, y, 560, 76, 16, "#e5233a", 6); T(c, "SHUTDOWN · PART 3", x + 280, y + 40, 46, "#fff"); }
function tint(c: C, col: string) { c.save(); c.globalCompositeOperation = "multiply"; c.fillStyle = col; c.fillRect(0, 0, W, H); c.restore(); }
function glowAt(c: C, x: number, y: number, r: number, col: string) { c.save(); c.globalCompositeOperation = "lighter"; const g = c.createRadialGradient(x, y, 2, x, y, r); g.addColorStop(0, col); g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.restore(); }
// A: the whole highway frozen at 12:00, hazard lights, NOVA's eye in the sky, Rao in shock
export const Ai3ThumbA: React.FC = () => { const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => { const c = ref.current!.getContext("2d")!; resetPool();
    c.save(); c.translate(-300, -250); c.scale(1.3, 1.3); highway(c, 4.0, 1.0); c.restore(); tint(c, "rgba(255,190,120,1)"); c.fillStyle = "rgba(10,4,0,.35)"; c.fillRect(0, 0, W, H);
    nova(c, 1730, 560, 110, 2, 1, 1);
    for (let i = 0; i < 8; i++) glowAt(c, 120 + i * 260, 720 + (i % 2) * 120, 60, "rgba(255,160,40,.5)");
    c.save(); rr(c, 980, 420, 520, 210, 26, "#0c0a08", 8); c.fillStyle = AM; c.shadowColor = AM; c.shadowBlur = 30; c.font = "900 170px Courier New, monospace"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("12:00", 1240, 532); c.restore();
    glowAt(c, 400, 760, 520, "rgba(255,170,60,.2)");
    cu(c, RAO, { mood: "shock", t: 20, noBlink: true } as any, 380, 640, 1750);
    vign(c, 0.6); T(c, "EVERYTHING", 1340, 130, 120, "#fff"); T(c, "STOPPED", 1340, 260, 150, AM); badge(c, 1320, 960);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>; };
// B: Leo's crayon map, every city blacked out, "365" in red, Leo grinning with glowing eyes
export const Ai3ThumbB: React.FC = () => { const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => { const c = ref.current!.getContext("2d")!; resetPool();
    c.save(); c.translate(300, 60); c.scale(0.9, 0.9); mapDrawing(c, 0.85, 0); c.restore(); tint(c, "rgba(255,200,140,1)"); c.fillStyle = "rgba(10,4,0,.3)"; c.fillRect(0, 0, W, H);
    c.save(); c.fillStyle = "#d42a36"; c.font = "900 280px Inter, Arial"; c.textAlign = "center"; c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 20; c.translate(1420, 820); c.rotate(-0.08); c.fillText("365", 0, 0); c.restore();
    glowAt(c, 520, 560, 600, "rgba(255,170,60,.22)");
    cu(c, { ...LEO, stare: true }, { mood: "grin", t: 50, glow: AM } as any, 520, 580, 2000);
    vign(c, 0.55); T(c, "HE KNOWS", 1360, 140, 130, "#fff"); T(c, "THE DATE", 1360, 280, 130, AM); badge(c, 40, 40);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>; };
