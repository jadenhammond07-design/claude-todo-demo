# Continue the Stick3D video factory in a new session

1. Unzip the newest `Stick3D-Pack-v*.zip` from this repo/branch (`claude/video-generation-setup-gy32vu`) and follow its MASTER-PROMPT.md "FIRST MESSAGE BEHAVIOUR" (run `00-setup/setup.sh`, read all rules incl. `rules/VIRAL-PLAYBOOK.md`).
2. Free voice: `python3 -m venv /root/.tts-venv && /root/.tts-venv/bin/pip install kokoro-onnx soundfile`, then download `kokoro-v1.0.onnx` and `voices-v1.0.bin` (github.com/thewh1teagle/kokoro-onnx releases, model-files-v1.0) into `/root/.tts-models`. Voice = am_adam, speed 1.2 (tools/tts.py defaults).
3. Output: HD 1080x1920 (remotion.config.ts scale 1.5), on-screen hook + COMMENT BELOW end question on every video, caption + hashtags + post time with each delivery, target 30-40 s.
4. vidIQ connector is connected: use it for every video (see VIRAL-PLAYBOOK.md "vidIQ").
5. After each video: send the HD mp4, rebuild the pack zip (exclude node_modules, chunks*, 99-exports, 02-videos/*/mix.wav), commit + push to this branch.

## Long-form YouTube (16:9, 2D cartoon style) — added later
- Engine: `engine/src/long/` in the pack (kit2d.ts props/backgrounds, *Beats.ts timed scenes, Wealth.tsx/Biz7.tsx compositions; register 1920x1080 in Root). Render with `--scale=1` (fast, ~7 min per 2.5k frames).
- Voice per chapter: `TTS_GAP=0.32 tools/tts.py chapter.txt out.mp3 am_adam 1.0`, align each with `tools/voice/align.py`, stitch with 3 s chapter cards (see 02-videos/wealth/timeline.json build).
- Deliver: mp4 (compress with crf 20 if >100 MB for GitHub), 1280x720 thumbnail, YOUTUBE.txt (3 titles, description with chapter timestamps, tags), .srt subtitles from word timings.
- ~150 words = 1 minute; tell the user if the script is shorter than the length they want.

## Update (latest)
- Newest pack: `Stick3D-Pack-v32.zip` (includes AnimalKit/AnimalBeats, NewHumanBeats + nhmap.json time-remap, puppet `glow` look option for "new human" glowing eyes).
- Long-form voice now: Kokoro blend am_adam 0.55 + am_puck 0.45, per-sentence pacing (short lines 0.93 speed + 0.6s pause), compressor + loudnorm. If re-voicing an already-animated video, remap time via word anchors (see NewHumans.tsx `remap`).
- Starter kit draft for selling: `starter-pack/kit.html` (render to PDF with Playwright). Plan: sell on Etsy + offer Fiverr gigs (script writing / animated Shorts).

## Sound effects: earshot (use in EVERY future episode)
- Skills saved in this repo: `.claude/skills/earshot` and `.claude/skills/real-sound` (from github.com/Leonxlnx/earshot, MIT). They load automatically in sessions on this repo.
- The tool itself must be installed once per new container (no model, no network beyond GitHub/PyPI):
  `uv tool install "earshot @ git+https://github.com/Leonxlnx/earshot"` then `export PATH="$HOME/.local/bin:$PATH"`.
- Usage: `earshot make "small dog low growl" -o growl.wav`. Output is free for commercial use, no credit needed.
- House rule for the 365 Days / Imposters series: add a sound-design pass to every episode and Short:
  dark ominous drone under tense scenes, slow heartbeat before reveals, dog growl when Biscuit growls,
  distant police siren for officers/Day 60, phone vibrating for messages, creaky door for doors.
  Mix SFX ~15–20 dB under the narration (tools/mix_sfx.py style), never over the voice.
- Sample SFX already made: `earshot-sfx/*.mp3`.

## Imposters series state (latest)
- Episode 1 final: `imposters-ep1-LONG.mp4` (13:34, chronological: hook → Day 1 background → Day 60 cliffhanger), Michael voice (Kokoro `am_michael`, natural, no effects; user rejected pitch-shift/echo).
- Style the user approved: dark cinematic stick figures (src/long/stick.ts), minimal on-screen text, vignette grade.
- Scripts: `imposters-ep1-SCRIPT-clean.txt`, `imposters-ep1-ELEVENLABS.txt`; story bibles in `stories/`.
- Shorts must start at the beginning of something interesting, cut on a cliffhanger, then end card "WHAT HAPPENS NEXT? FULL EPISODE ON MY CHANNEL ↓".
- Network: huggingface.co and YouTube are blocked in this environment (user could not approve changes); don't rely on them.

## Cinematic upgrade (user request, applies to ALL future episodes)
- Character life: `stick.ts` adds breathing, sway, head tilt, eye glances, mood lean (shock leans back + arms out, worry fidgets to chest, angry leans in). Imposters (`stare`) stay perfectly still on purpose (creepier).
- Camera: each beat gets a `cam` chosen for the moment (see `setCam` block at the end of `Imp2Beats.ts`; renderer in `Imp2.tsx`):
  push (slow push-in, tension) · pull (reveal / aftermath) · punch (fast zoom on a shock word, `at` = word time) · pan (travel/chase) · still (eerie) · `shake` (handheld chase/panic). Don't overdo it: pick by moment.
- Music: `tools/score.py cues.json duration out.wav` makes an original score with moods dread / pulse / eerie / sad / riser / hit. Mix at about -31 LUFS under the voice (-16 LUFS) with sidechain ducking:
  `[1:a]volume=-1dB[m];[0:a]asplit=2[v][k];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=500[md];[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.95`
  Riser before every big reveal, hit on the reveal word, sad pad on emotional beats, pulse on chases.
- SFX: earshot (sfx bank for Ep2 in pack `sfx-ep2/`), sparse, ~15–20 dB under the voice.

## HyperFrames (HeyGen, Apache 2.0): installed and saved
- Skills saved in repo: `.claude/skills/{hyperframes,hyperframes-cli,hyperframes-registry,media-use,reverse-any-video,style-sampling}` (auto-load on this repo).
- CLI per new container: `npm i -g hyperframes` (tested v0.9.106: `hyperframes init x --example blank`, `hyperframes render`, `hyperframes add <block>` all work here; software GL, ~17 s for a 10 s test).
- Use it for polish on top of the stick-figure engine: transitions (e.g. `flash-through-white`), title cards, kinetic captions, film grain, glitch, camera moves from the ~450-block registry.

## Viral Shorts builder (use for every future Short)
`python3 tools/viral_short.py cfg.json` (see `/tmp`-style config in session notes: timeline, clean episode mp4 without burned captions, sfx dir, tag, sub line, clips[name,start,end,cliff,ffhook,hook,q]).
Techniques baked in: 1.4 s flash-forward of the cliffhanger line, dead-air jump cuts + 1.07x pace, bigger 1600-wide vertical frame, 1–3 word pop captions with yellow keywords and red cliffhanger line, red progress bar, whoosh/riser/boom SFX, 2.2 s loopable end card (question + "full episode on my channel" + "subscribe for part N"). Keep every Short ≤ 25 s.
