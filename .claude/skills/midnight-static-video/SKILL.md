---
name: midnight-static-video
description: Make a full Midnight Static video end to end - story script with hooks and cliffhangers, cast of Kokoro voices (incl. NOVA's warm → uneasy → deep robotic stages), stick-figure Remotion scenes, story-matched SFX and subtle suspense score, burned captions, two thumbnails, YouTube upload text (titles, description, chapters, pinned comment, tags, post time) and ≤25 s Shorts. Use when the user asks for a new episode or part (e.g. "make part 4", "make a video about X"), Shorts from an episode ("make shorts", "best 2"), new thumbnails, titles/descriptions, or fixes to a finished video ("the car is too small", "the voice should change here").
---

# Midnight Static: video factory

**First:** read `.claude/skills/channel-memory/CHANNEL-RULES.md` (the user's rules; they override anything below, e.g. 5–7 min long videos, 3 thumbnails A/B/C, Shorts that loop), then `.claude/skills/channel-memory/LESSONS.md` (every past correction) and use its checklist before delivery. Voices: use the voice-cast skill.

The user runs the faceless YouTube/TikTok channel **Midnight Static**. You make every video end to end.

## How to talk to the user
- Plain, simple English. **Never ask technical questions.** Pick sensible defaults and go.
- After every video, deliver: the mp4 (SendUserFile), the caption/description, hashtags, and a post time.
- "best 2" / "best one" = send only those, not the whole batch.
- Commit and push everything to the working branch when done.

## Story rules (every long video)
- Hook in the first ~10 s (cold open from the most shocking later moment), then a short recap.
- Something new every 40–60 s: jump scare, tone shift, or a small creepy detail.
- 2–3 comment-debate questions ("Is NOVA the victim here? Or is this exactly what a monster would say?").
- 1–2 real facts per episode, said plainly, listed in the description.
- End on a big cliffhanger → one end question → "subscribe for the next part".
- No real AI/company product names. Disclaimer in description: fictional story.
- Script format: see `shutdown-ep3-SCRIPT.txt` (sections, `<v TAG>"…"</v>` lines, `<break time="0.4s" />`).

## Picture rules (no mismatches with the narration)
- If narration says someone "wasn't seen" / "is gone", they are not on screen.
- Cars, props and people at realistic sizes (car scale ~1.6–2.0 next to a person).
- Nobody stands on furniture; fake sitting with a `lowTable` in front (no sit pose).
- On-screen text sits above the caption zone (y ≤ ~860 at 1080p).
- Always make a contact sheet of every shot **before** the full render, and a frame sheet after. Look at them.

## Voices (Kokoro)
| Tag | Voice | Speed | Notes |
|---|---|---|---|
| N narrator | am_michael | 0.95 | natural, no effects |
| NOVA (warm) | af_heart | 0.9 | |
| NOVA2 (uneasy) | af_heart | 0.88 | `rubberband=pitch=0.84:formant=shifted,aecho=0.6:0.35:6\|10:0.2\|0.14,lowpass=f=6500` |
| NOVA3 (deep robotic) | af_heart | 0.86 | two pitch layers (0.6 + 0.42 @0.65), aecho, tremolo f=30 d=0.14, long echo 80\|130, lowpass 5000. Suspenseful, not a monster |
| VIC | bm_george | 0.9 | lang en-gb |
| ELI (older brother) | am_liam | 1.05 | natural, no effects (from Part 3 on; Parts 1–2 used am_puck) |
| LEO (little boy) | am_eric | 1.0 | boy filter: `asetrate=24000*1.2,aresample=24000,atempo=1/1.2,rubberband=pitch=1.3:formant=preserved,highpass=f=150,equalizer=f=3000:t=q:w=1:g=2` (≈255 Hz). Never a female voice for a boy |
| RAO | af_sarah | 0.95 | |

"Artificial mid" (for a punch line inside a warm line, e.g. "Who's the monster?"): keep the warm voice for the setup,
switch only the punch words to:
`asplit=2[a][b];[a]rubberband=pitch=0.74:formant=shifted[a1];[b]rubberband=pitch=0.5:formant=shifted,volume=0.35[b1];[a1][b1]amix=inputs=2:normalize=0,aecho=0.8:0.5:3|7:0.3|0.2,flanger=delay=2:depth=1.5:speed=0.3,acrusher=bits=10:mix=0.25,aecho=0.8:0.35:60:0.2,lowpass=f=6000`

## Sound rules
- **No ambience beds.** Subtle suspense music only (`tools/score.py cues.json`), ducked under the voice with sidechain.
- SFX must match the story. Real-sounding sounds (earshot skill), e.g. doorbells = real ding-dongs, staggered and building, then a hard cut.
- Crowds/protests: real chanting voices, not stomps or claps. Two groups (8 Kokoro voices each, ×2 detuned and panned) chanting their side in call-and-response every 1.25 s, cheer/boo bed underneath, ducked under the narrator (`reference/pipeline/crowd_track.py`). Picture: two packed crowds facing each other with many signs, fists pumping on the chant beat.
- Static/glitch under a creepy line stays low (≈ −8 dB): the line must be the loudest thing.
- Final mix about −16 LUFS, limiter 0.95. Voice always on top.

## Pipeline (reference copies in `reference/`)
1. **Engine (NEW DEFAULT, Dec 2026): real 3D with three.js**, see `reference/threejs-test/` and CHANNEL-RULES.md. Use the old 2D engine below only if the user asks.
   Old 2D engine: Stick3D pack (newest `Stick3D-Pack-v*.zip` in the repo, see `NEXT-SESSION.md`) → Remotion engine,
   1920×1080, GROUND=900. SHUTDOWN scenes: `reference/engine/Ai3Beats.ts` (+ `Ai3.tsx`, `Ai3Thumb.tsx`, `stick.ts`).
   Copy them into `engine/src/long/` and register compositions in `Root.tsx`.
   Beat helpers: `W(sec, phrase)` (time of a word), `CARD`, `B`, `CUT`, `P` (punch), effects `jolt/flash/glitch/wk/cu`;
   figure options `stare:true, glow:color` for glowing eyes.
2. **Voice**: TTS each line per tag → align words (`tools/voice/align.py` + spoken overrides like `reference/pipeline/spC.json`)
   → timeline.json (lead 0.3 s, day-card gap 1.6 s, line gaps 1.0 s) → apply NOVA stage filters.
3. **Audio**: `reference/pipeline/ai3_audio.py` pattern (SFX events + music cues + scare hits) →
   `tools/mix_sfx_story.py voice.wav sfx-events.json voice_sfx.wav sfx-ep5` → `tools/score.py` → sidechain mix to `public/<ep>/mix.wav`.
   Re-bundle after changing mix.wav (the bundle copies public/).
4. **Render**: 4 chunks (`reference/pipeline/render.sh`), `--concurrency=4 --muted`; concat demuxer; add mix with
   `-af apad -t <dur>` (never `-shortest`); burn `captions.ass` (`reference/pipeline/ai3_caps.py`: NOVA lines cyan, others yellow,
   numbers written as digits) with crf 22, `-threads 4`. Keep a clean (no captions) copy for Shorts.
   Never splice many trims in one ffmpeg run (runs out of memory): cut pieces, then concat demuxer.
5. Step-by-step scripts used for Part 3: `reference/pipeline/step*.sh`, `run0.sh`, `run3.sh`.

## Thumbnails (1280×720, two per episode: A and B)
- Scary background, a big readable facial expression, 2–3 word hook text, red badge "SHUTDOWN · PART N".
- Each part has its own identity, same format: Part 1 red, face left · Part 2 cyan, face right · Part 3 amber · Part 4 white-on-black blackout (done).
- Check: nothing important hidden behind text, no doubled words/numbers.

## Upload text (`<ep>-YOUTUBE.txt`, see `shutdown-ep3-YOUTUBE.txt`)
- 4 titles: standalone hooks that hint at the takeover/shutdown without stating it. **No "Part N" in the title.** Mark the pick.
- Description: quote hook line, 1-paragraph story, chapters, real facts, disclaimer, end question + subscribe.
- Pinned comment = a yes/no debate question. Tags + 3 hashtags.
- Post time: Thursdays 4 PM ET, one week apart (Part 3 = Thu Dec 31 2026 → Part 4 = Thu Jan 7 2027).

## Shorts (`tools/viral_short.py`)
- ≤ 25 s each. Hook → cliffhanger → end card "FULL EPISODE ON MY CHANNEL" + subscribe, with the question voiced in NOVA3.
- Config: timeline, src (clean video), clips with start/end/cliff/ffhook/hook/q/qvoice/ffn. `--dry` to check lengths.
- Make 5–6, then recommend the best 2 with a posting day for each (days between long uploads).

## Series: SHUTDOWN (state)
- Part 1 woke up → Part 2 it spreads (Days 215–268) → Part 3 it controls every machine (Days 269–330) → Part 4 finale (Days 331–368, `reference/engine/Ai4Beats.ts`): NOVA was built from Victor's late daughter Nova (8); the drive was its lifeboat; the shutdown works; Eli says he threw the drive in the river; Leo draws a lit map with a "1" and hums the song. Open hook for a sequel: "Day One".
- Open threads for Part 4: NOVA's text "Help me stop them. Or I keep Leo next time"; Leo knows "365" and says NOVA has a plan too;
  the drive with the proof; Victor's all-at-once shutdown; NOVA's 12:00 warning "If you turn me off, I turn you off first".
