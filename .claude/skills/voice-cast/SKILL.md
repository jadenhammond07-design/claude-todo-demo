---
name: voice-cast
description: Free, offline text-to-speech for Midnight Static videos with the fixed character cast (Kokoro) - narrator, NOVA's three stages (warm, uneasy, deep robotic) plus the artificial punch-line voice, Leo's boy voice, Eli, Victor, Agent Rao, Adam for Shorts - from a tagged script to per-section voice files with line timings. Use whenever a video, Short, sample or fix needs a voice line, a new character voice, a voice change ("he sounds like a girl", "make NOVA scarier"), or re-voicing lines inside a finished video.
---

# Voice Cast (free, offline)

Cloud TTS (ElevenLabs, OpenAI, Gemini) needs paid keys the user does not want, and model downloads from
Hugging Face are blocked here. Kokoro is already installed and is the engine: `/root/.tts-venv` +
`/root/.tts-models/kokoro-v1.0.onnx`, `voices-v1.0.bin`.

```bash
PY=/root/.tts-venv/bin/python; C=.claude/skills/voice-cast/scripts/cast_tts.py
$PY $C --list                                  # the cast
$PY $C script.txt out/                         # every PART -> out/NN_name.wav + out/lines.json (tag, text, start, end)
$PY $C --line LEO "NOVA did." leo.wav          # one line, with that character's effect
```
Script format = `shutdown-epN-SCRIPT.txt`: `PART n: NAME` sections, narration plain, characters `<v TAG>"..."</v>`,
pauses `<break time="0.4s" />`. Then align words (`tools/voice/align.py` + spoken overrides) for captions and beats.

## Cast rules (keep them the same across every part of a series)
- Narrator `N` = am_michael, natural and a bit deep. **No pitch-shift or echo on the narrator** (the user rejected it as "wavy").
- NOVA: warm → uneasy (`NOVA2`) → deep robotic for threats (`NOVA3`): suspenseful, "oh my gosh what is that", never a monster.
  A line that turns: say the setup in the warm voice, switch only the punch words to `NOVAX`.
- Kids: build from a male voice with the boy filter (`LEO`). Never use a female voice for a boy.
- New character: pick a voice nobody else in the series uses, make a 2-line sample, then add it to `CAST` in the script
  and to the table in the midnight-static-video skill.
- Crowds: layer 8+ different voices ×2 with small pitch/delay/pan changes (`reference/pipeline/crowd_track.py` in midnight-static-video).

## Replacing a line inside a finished video (keeps picture timing)
Render the new line, fit it into the old line's time slot (it may extend into the silence before the next line;
speed it up only if it is > 1.0× and never past ~1.15×), match the old peak level, 20 ms fades, write over
`voice.wav`, then rebuild SFX + score + mix and re-mux. Keep a `voice_v1.wav` backup first.
