---
name: channel-memory
description: Long-term memory for the user's Midnight Static channel and every past project - what the user asked for, every correction they made, what got views and what flopped, and a pre-delivery checklist built from those lessons. Read LESSONS.md before starting or fixing ANY video, Short, thumbnail, title, voice or series part, and update it whenever the user gives feedback, corrects something, or reports how a video performed. Also use to answer "what did we do before", "why did that flop", "don't repeat that mistake", or when starting a new session on this channel.
---

# Channel Memory

The goal: never make the user repeat a correction. Every complaint they have made is in `LESSONS.md`,
grouped by topic, with the rule it became.

## Every time
1. **Before work:** read `CHANNEL-RULES.md` (the user's channel rules, these win over older notes), then `LESSONS.md` (whole file, it is short) and the series section in the
   midnight-static-video skill. Plan against the checklist at the bottom of `LESSONS.md`.
2. **Before delivery:** go through the checklist line by line against the contact sheet / frames / mix.
   Fix anything that fails before sending.
3. **After feedback:** when the user corrects something, praises something, or reports numbers, add one line
   under the right heading: `- YYYY-MM-DD <what happened> → RULE: <what to do from now on>`. If it changes a
   checklist item, edit the checklist too. Commit `LESSONS.md` with the rest of the work.
4. **Performance:** when the user reports which videos/Shorts did well or flopped, log it in *What worked /
   what flopped* with the reason you found, and turn the pattern into a rule.

## Digging into history
`python3 .claude/skills/channel-memory/scripts/extract_feedback.py /tmp/fb.txt [--grep word]` pulls every message
the user typed from this container's session records (they disappear with the container, so copy anything
important into `LESSONS.md`). Also useful: `MY-VIDEOS.md`, `NEXT-SESSION.md`, each `*-YOUTUBE.txt` and `*-SCRIPT.txt`
in the repo, and the `graphify` skill for a map of the engine code.
