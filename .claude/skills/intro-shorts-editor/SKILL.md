---
name: intro-shorts-editor
description: Edit the intro (first 0-15 s) of any long video, and cut, fix or re-edit Shorts/TikToks/Reels, for both channels (Midnight Static horror and Slider Academy track & field). Use when the user says "fix the intro", "make the intro better/shorter", "edit the start", "make a short from this", "fix this short", "recut", "the first seconds are boring", or sends an mp4 to trim, tighten, re-hook or add captions/sound to.
---

# Intro & Shorts editor

Plain English with the user. Never ask technical questions. Pick defaults, do the edit, send the mp4 (SendUserFile), commit and push.
Read `.claude/skills/channel-memory/CHANNEL-RULES.md` and `LESSONS.md` first. They override this file.

## Intro rules (long videos)
- No logo, no "welcome back", no "hey guys". Start on the most shocking/useful moment (cold open).
- Hook: 3-8 s. Then a recap or a "here's what you'll get": 5-10 s. Total intro under 15 s.
- The first frame must work on mute: big face/action + 1-3 words of on-screen text (above the caption zone, y <= ~860 at 1080p).
- Promise only what the video pays off.
- Midnight Static: never open in the bedroom with the monster at the bed. Use a jump-scare hit (screech + boom) at the first beat. Then the "LAST TIME" recap (~10 s).
- Slider Academy: open on the result (a fast rep, a time, "9 WEEKS"). Text stamps must not overlap each other or the captions.

## Shorts rules
- 15-25 s, 9:16 1080x1920. Hook line in the first 1-2 s (spoken + on-screen text).
- One idea, one payoff/cliffhanger, then the end card "FULL STORY ON MY CHANNEL" + subscribe.
- Only the best 2 per episode. Set the long video as the Related Video.
- Loud and clear: -14 LUFS, limiter 0.95, voice on top.
- Give each Short: title (⭐), short description, hashtags, post day and time.

## How to edit (ffmpeg, in the scratchpad)
1. Look first: make a frame sheet of the first 20 s (`ffmpeg -ss T -frames:v 1` every 1-2 s) and read it. Find the dead seconds.
2. Cut pieces separately, then join them with the concat demuxer. Never splice many trims in one ffmpeg run.
3. Move the hook to the front: trim the best 3-8 s, then concat `hook + rest`. Add a 2-frame white flash or a whoosh at the cut.
4. Text: burn an ASS file (Anton/Bebas, black outline 8) or use PIL frames. Keep 3-7 words.
5. Sound: SFX from `/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5` or the real-sfx/earshot skills. Music ducked with sidechaincompress.
   Audio length: `-af apad -t <dur>`, never `-shortest`.
6. Vertical from 16:9: `crop=ih*9/16:ih` centered on the subject (or `scale=1080:-2,pad=1080:1920` with a blurred copy behind).
7. Shorts from an episode: `ace-epN/shorts.py` (clips list: name, start, end, hook text) or `tools/viral_short.py`.
8. Encode: libx264 crf 20-23, yuv420p, aac 160k, 48 kHz. Long videos under ~95 MB.
9. Check after: frame sheet of the result, `ebur128` loudness, and duration. Then deliver.

## Related skills
viral-hooks (hook lines), short-form-edit, yt-shorts (pick clips), viral-captions-and-ctas, yt-retention (where people leave).
