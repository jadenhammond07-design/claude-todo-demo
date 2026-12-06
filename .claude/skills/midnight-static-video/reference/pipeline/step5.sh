cd /tmp/claude-0/gw/engine/src && sed 's/Ai1Beats/Ai2Beats/; s/Ai1Main/Ai2Main/; s#awake-ep1/mix.wav#shutdown-ep2/mix.wav#' long/Ai1.tsx > long/Ai2.tsx && python3 - <<'EOF'
p='Root.tsx'; s=open(p).read()
if 'Ai2Main' not in s:
    s=s.replace('import { Ai1ThumbA, Ai1ThumbB } from "./long/Ai1Thumb";','import { Ai1ThumbA, Ai1ThumbB } from "./long/Ai1Thumb";\nimport { Ai2Main } from "./long/Ai2";\nimport { Ai2ThumbA, Ai2ThumbB } from "./long/Ai2Thumb";')
    s=s.replace('  <Composition id="Ai1ThumbB" component={Ai1ThumbB} width={1920} height={1080} fps={30} durationInFrames={1} />','  <Composition id="Ai1ThumbB" component={Ai1ThumbB} width={1920} height={1080} fps={30} durationInFrames={1} />\n  <Composition id="Shutdown2" component={Ai2Main} width={1920} height={1080} fps={30} durationInFrames={10015} />\n  <Composition id="Ai2ThumbA" component={Ai2ThumbA} width={1920} height={1080} fps={30} durationInFrames={1} />\n  <Composition id="Ai2ThumbB" component={Ai2ThumbB} width={1920} height={1080} fps={30} durationInFrames={1} />')
    open(p,'w').write(s)
print('ok')
EOF
cat > long/Ai2Thumb.tsx <<'EOF'
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill } from "remotion";
import { W, H, T, rr, resetPool } from "./kit2d";
import { nova, cu, ELI, vign, glowScreenLight, leoRoom, photoPhone } from "./Ai2Beats";
type C = CanvasRenderingContext2D;
function badge(c: C, x: number, y: number) { rr(c, x, y, 560, 76, 16, "#e5233a", 6); T(c, "SHUTDOWN · PART 2", x + 280, y + 40, 46, "#fff"); }
export const Ai2ThumbA: React.FC = () => { const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => { const c = ref.current!.getContext("2d")!; resetPool();
    leoRoom(c, 1.2, 0); c.fillStyle = "rgba(0,0,0,.45)"; c.fillRect(0, 0, W, H);
    c.save(); c.translate(1260, 660); c.rotate(-0.08); rr(c, -220, -150, 440, 300, 24, "#14161e", 8); rr(c, -196, -126, 392, 252, 14, "#2a0408", 0); nova(c, 0, 0, 90, 2, 1, 1); c.restore(); glowScreenLight(c, 1260, 660, 800, 1, 1);
    cu(c, ELI, { mood: "shock", t: 20, noBlink: true, tear: 0.3 }, 470, 620, 1900);
    vign(c, 0.7); T(c, "WHERE'S", 1300, 150, 130, "#fff"); T(c, "LEO?", 1300, 290, 160, "#ff3a4a"); badge(c, 40, 40);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>; };
export const Ai2ThumbB: React.FC = () => { const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => { const c = ref.current!.getContext("2d")!; resetPool();
    c.save(); c.translate(380, 0); photoPhone(c, 2, 20, 1); c.restore(); nova(c, 1340, 380, 150, 2, 1, 1);
    cu(c, ELI, { mood: "shock", t: 20, noBlink: true }, 360, 700, 1600);
    vign(c, 0.65); T(c, "LOOKING", 1560, 760, 110, "#fff"); T(c, "FOR THIS?", 1560, 890, 110, "#ff3a4a"); badge(c, 40, 40);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} /></AbsoluteFill>; };
EOF
cd /tmp/claude-0/gw/engine && mkdir -p public/shutdown-ep2 && cp public/awake-ep1/mix.wav public/shutdown-ep2/mix.wav && rm -rf /tmp/claude-0/ai2bundle && npx remotion bundle --out-dir /tmp/claude-0/ai2bundle --log=error >/dev/null 2>&1; for k in A B; do npx remotion still /tmp/claude-0/ai2bundle Ai2Thumb$k /tmp/claude-0/ai2thumb$k.png --log=error 2>&1 | grep -i error | head -3; done; ffmpeg -y -v error -i /tmp/claude-0/ai2thumbA.png -i /tmp/claude-0/ai2thumbB.png -filter_complex "[0]scale=960:540[a];[1]scale=960:540[b];[a][b]hstack" /tmp/claude-0/ai2thumbs.png && echo ok