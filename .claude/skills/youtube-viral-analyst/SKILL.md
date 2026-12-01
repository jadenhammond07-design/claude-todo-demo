---
name: youtube-viral-analyst
description: Analyze YouTube/TikTok channel statistics and finished videos and turn them into concrete "do this next" advice for going viral - CTR, audience retention drop points, Shorts swipe-away, subs per view, title/thumbnail patterns, posting time, hook and pacing audits. Use when the user shares YouTube Studio exports (CSV/zip), analytics screenshots (retention graph, CTR, traffic sources, top videos), asks "why did this flop / blow up", "how do I go viral", "what should Part N do differently", or before uploading a new video or Short to audit it.
---

# YouTube Viral Analyst

The user runs a faceless YouTube/TikTok channel (animated stick-figure survival series "365 Days: The Imposters",
animal and science explainers, plus Shorts ≤ 25 s). Talk in plain English, no technical questions, and always end with
a short numbered list of **specific changes** for the next upload, not general theory.

## 1. Get the data (no YouTube API here — the network blocks it)

Ask for (or use whatever they already sent):
- **Export**: YouTube Studio → Analytics → *Advanced mode* → pick Content tab, last 28/90 days → Export (↓) → CSV.
  They can send the .zip or the "Table data.csv".
- **Retention per video**: open a video in Studio → Analytics → Engagement → audience retention → *See more* → Export.
- **Screenshots** are fine too: retention graph, "Impressions & how they led to watch time" funnel, traffic sources,
  Shorts "Viewed vs swiped away". Read the numbers off the image yourself.
- If the vidIQ / Windsor.ai connector tools are present in the session, use them for channel stats, outliers and trending
  videos in the niche (search "stick figure survival", "365 days survive", "imposters animation").

## 2. Run the analysis

```bash
python3 .claude/skills/youtube-viral-analyst/scripts/analyze_studio.py <zip|folder|csv ...> -o /tmp/report.md
python3 .claude/skills/youtube-viral-analyst/scripts/audit_video.py video.mp4 [--short]
```
`analyze_studio.py` splits Shorts vs long, compares each video to the channel median (views, CTR, % viewed, subs per
1k views), diagnoses each video, tests title patterns (numbers, questions, CAPS, "Part", "365") and finds retention
drop points and re-watch spikes. `audit_video.py` checks a finished file before upload: length, time to first word,
dead air, cuts per minute, static stretches, loudness.

Map retention drop timestamps back to the episode's script/timeline (`imposters-epN-SCRIPT.txt`, `impN_tl.json`) and
name the exact line that lost viewers.

## 3. How to read the numbers (benchmarks)

| Metric | Weak | OK | Strong |
|---|---|---|---|
| Long CTR | < 3 % | 4–7 % | > 8 % |
| Long avg % viewed (8–12 min) | < 30 % | 35–45 % | > 50 % |
| Retention at 30 s | < 55 % | 60–70 % | > 75 % |
| Shorts "stayed to watch" | < 60 % | 65–75 % | > 80 % |
| Shorts avg % viewed | < 70 % | 80–100 % | > 100 % (loops) |
| Subs per 1k views | < 2 | 3–8 | > 10 |

Diagnosis rules:
- **Low impressions** → YouTube didn't test it: topic/title too niche, or the first viewers didn't click. Fix the packaging.
- **Low CTR, good retention** → good video, bad thumbnail/title. Redo thumbnail (one huge emotional face, one threat,
  ≤ 3 words, high contrast) and title (curiosity gap + stakes, ≤ 50 chars). YouTube lets you A/B test thumbnails.
- **High CTR, low retention** → the title promised something the opening doesn't deliver fast. Show the promised moment
  in the first 5 s.
- **Cliff in first 30 s** → hook too slow / recap too long. Open on the most intense frame, cap the recap at ~15 s.
- **Mid-video slope** → a slow stretch (long fact, exposition). Cut it, add a camera punch, a sound sting, or a question.
- **Spikes** → re-watched moments: clip them as Shorts and use them as thumbnails.
- **Shorts swipe-away** → the first frame must already be mid-action with a text hook; no logo, no fade-in.
- **Low subs per view** → add the explicit "subscribe for Part N" CTA at the cliffhanger, and the end-screen to the next part.

## 4. Channel playbook to check every upload against

- Hook in the first 3–8 s: danger + a question ("Day 180. Two boys. Same face. Only one is real.").
- Recap ≤ 15 s, then straight into the previous cliffhanger.
- A camera move, cut, or sting at least every 8–10 s; a "mini-cliff" every 60–90 s.
- Mid-roll subscribe CTA right after a big reveal; end on a question + "subscribe for Part N".
- Series: same thumbnail template, number in title ("Part 5"), playlist, end screen → next part, pinned comment question.
- Shorts: flash-forward of the cliff in second 0, captions with keyword highlights, ≤ 25 s, loopable end, "full episode on
  my channel"; post 2–3 Shorts per long video, spaced 1–2 days apart, linked to the long video ("Related video").
- Post when the audience is online (Studio → Audience → "When your viewers are on YouTube"); default 2–4 pm US Eastern
  weekdays, 10 am–12 pm weekends.

## 5. Output format

1. Three-line verdict (what's working, what's hurting most).
2. Table of videos vs median (from the report).
3. Retention: exact timestamps and script lines that lost people.
4. **Next upload: 5–8 numbered, specific changes** (new title options, thumbnail idea, hook line, cuts to make,
   best Shorts moments, post time). Save the report to the repo as `analytics/YYYY-MM-DD-report.md`.
