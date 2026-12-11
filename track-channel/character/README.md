# Slider A character (V6) — saved master copy

The official Slider A athlete: lean grey sculpted sprinter, black/orange kit,
orange visor, left arm compression sleeve, black calf sleeves, orange wristband
(right wrist), black spikes with the Slider A emblem. Built in three.js
(signed-distance body -> marching cubes), no outside models, 100% original.

## Files
- `sliderA-character-v6.html` — the character + stadium + camera + film look.
  Needs `node_modules/three` (r0.169) next to it (symlink is fine).
- `cap.js FROM TO OUTDIR STEP` — renders the 5 s sprint video frames (1080x1920 @2x).
- `prof.js OUT.png '<pose json>'` — renders one square still in any pose (`window.renderProfile`).
- `profile_pose.json` — the three-point-stance profile picture pose.
- `ov3.py` + `sfx3.json` — text overlays and sound cues for the sprint video.
- `srv.sh` — starts the local web server the renderer loads the page from.

## Pose controls for `renderProfile` (degrees)
lean (trunk forward), lift (body height), fth/fkf/fpf (front leg: thigh, knee, ankle),
rth/rkf/rpf (back leg), dfw/deb/dab (down arm), bfw/beb (back arm),
head (head tilt, negative = look up), hy (head turn), ca/cr/cy (camera angle, distance, height),
lx/ly/lz (camera target), wz (track position), fov.

## Running pose
`renderFrame(f)` = 5 s clip: real-speed side tracking (0–2.5 s) -> slow-mo swing to the front.
Sprint cycle keyframes: TH/KN/AN (legs), SHK/ELK (arms), smooth body bounce (LF).

## Rules learned
- Reset `normal_cache` every frame, give every mesh a big poly budget (400000),
  and keep culling margins >= 0.12, or the kit flickers / cracks.
- Volumes follow the body (`G.T(...)`), so any pose works.

## Profile picture v7 (set position in the blocks)
`node prof.js out.png "$(cat profile_pose_set.json)"` — `studio:1` switches to the clean
studio look (dark backdrop with orange glow, starting blocks, front key light).
- Front angle: `node prof.js out.png "$(cat profile_pose_front.json)"`
