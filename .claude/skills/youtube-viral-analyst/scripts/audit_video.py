#!/usr/bin/env python3
"""Pre-upload viral audit of a finished video file (needs ffmpeg/ffprobe).

usage: audit_video.py video.mp4 [--short]

Measures what viewers feel in the first seconds and across the video:
  * length vs target (Shorts <= 25 s for this channel, long <= 12 min)
  * time to first spoken word (hook must start < 1 s)
  * dead air: silences > 0.6 s (kills Shorts) and > 1.5 s (kills long videos)
  * visual change rate: scene cuts / big motion per 10 s window, flags "static" stretches
  * loudness (target about -14 LUFS for YouTube)
Prints a pass/fail checklist with timestamps to fix.
"""
import json, re, subprocess, sys


def run(a): return subprocess.run(a, capture_output=True, text=True)


def main():
    path = sys.argv[1]; short = "--short" in sys.argv
    dur = float(json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path]).stdout)["format"]["duration"])
    if not short and dur <= 60: short = True
    # silences
    s = run(["ffmpeg", "-nostdin", "-i", path, "-af", "silencedetect=n=-38dB:d=0.35", "-f", "null", "-"]).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", s)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", s)]
    sil = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
    first_word = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    gap = 0.6 if short else 1.5
    long_sil = [(a, b) for a, b in sil if b - a > gap and a > 0.05 and b < dur - 2.5]
    # scene changes
    sc = run(["ffmpeg", "-nostdin", "-i", path, "-vf", "scale=320:-2,select='gt(scene,0.12)',showinfo", "-an", "-f", "null", "-"]).stderr
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", sc)]
    win = 5 if short else 15
    static = []
    t = 0.0
    while t < dur - win:
        n = sum(1 for c in cuts if t <= c < t + win)
        if n == 0: static.append(t)
        t += win
    # loudness
    ln = run(["ffmpeg", "-nostdin", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr
    m = re.search(r'"input_i"\s*:\s*"([-\d.]+)"', ln); lufs = float(m.group(1)) if m else None

    def ok(c): return "✅" if c else "❌"
    fm = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"
    lim = 25 if short else 12 * 60
    print(f"# Audit: {path}  ({'Short' if short else 'Long'}, {fm(dur)})\n")
    print(f"{ok(dur <= lim)} Length {fm(dur)} (target ≤ {fm(lim)})")
    print(f"{ok(first_word <= 1.0)} First word at {first_word:.2f}s (target < 1 s)")
    print(f"{ok(not long_sil)} Dead air > {gap}s: {len(long_sil)}" + ("" if not long_sil else " → " + ", ".join(f"{fm(a)} ({b - a:.1f}s)" for a, b in long_sil[:8])))
    rate = len(cuts) / dur * 60
    print(f"{ok(rate >= (20 if short else 6))} Visual changes: {rate:.0f}/min (target ≥ {20 if short else 6}/min)")
    print(f"{ok(not static)} Static stretches (no cut/zoom for {win}s): {len(static)}" + ("" if not static else " → " + ", ".join(fm(x) for x in static[:8])))
    if lufs is not None: print(f"{ok(-16.5 <= lufs <= -12.5)} Loudness {lufs:.1f} LUFS (target about -14)")
    hook_cuts = sum(1 for c in cuts if c < 3)
    print(f"{ok(hook_cuts >= 1 or short)} Cuts/zooms in first 3 s: {hook_cuts}")


if __name__ == "__main__":
    main()
