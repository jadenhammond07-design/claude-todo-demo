#!/usr/bin/env python3
"""Tiny procedural horror score for the 365-Days videos.
usage: score.py cues.json duration_seconds out.wav
cues.json = [{"s":start,"e":end,"m":"dread|pulse|eerie|sad|riser|hit","db":-6}, ...]
Moods:
  dread  low dissonant drone + faint high shimmer (unsettling, under scary scenes)
  pulse  dread + slow heartbeat-like low thump that speeds up a little (chases, tension)
  eerie  thin high detuned pad + quiet low drone (strange places, mysteries)
  sad    soft warm minor chord pad Am-F-C-G (grief, reunions, emotional beats)
  stab   sharp dissonant orchestra-style hit (dramatic reveal stinger)
  riser  rising tone + noise swell over the cue (right before a reveal)
  hit    one deep boom at "s" (the reveal itself)
Everything fades in/out over 1.5 s so cues blend. Output is 48 kHz mono, peak ~ -6 dBFS; mix it far under the voice."""
import sys, json, numpy as np, soundfile as sf
SR = 48000
cues = json.load(open(sys.argv[1])); DUR = float(sys.argv[2]); OUT = sys.argv[3]
out = np.zeros(int(SR * DUR) + SR, dtype=np.float64)
rng = np.random.default_rng(7)

def env(n, fade):
    e = np.ones(n); f = min(int(fade * SR), n // 2)
    if f > 0: r = np.linspace(0, 1, f); e[:f] = r * r; e[-f:] = (r * r)[::-1]
    return e

def lowpass(x, a):  # one-pole
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y

def dread(n, t0):
    t = (np.arange(n) + t0) / SR
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
    x = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.4 * t) + 0.45 * np.sin(2 * np.pi * 58.3 * t + 1) + 0.25 * np.sin(2 * np.pi * 110.3 * t)) * lfo
    sh = (np.sin(2 * np.pi * 1318.5 * t) + np.sin(2 * np.pi * 1396.9 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t)) * 0.035
    return x * 0.22 + sh

def pulse(n, t0):
    x = dread(n, t0) * 0.8; t = np.arange(n) / SR; bpm0, bpm1 = 62, 84
    beat = 0.0; k = 0
    while True:
        bpm = bpm0 + (bpm1 - bpm0) * min(1, beat / max(1e-3, n / SR)); pos = int(beat * SR)
        for off, amp in ((0, 1.0), (int(0.22 * SR), 0.6)):
            p = pos + off
            if p >= n: break
            L = min(int(0.35 * SR), n - p); tt = np.arange(L) / SR
            x[p:p + L] += amp * 0.55 * np.sin(2 * np.pi * (48 + 30 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 11)
        beat += 60.0 / bpm; k += 1
        if int(beat * SR) >= n: break
    return x

def eerie(n, t0):
    t = (np.arange(n) + t0) / SR
    pad = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((659.3, 698.5, 661.0, 987.8))) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t))
    return pad * 0.05 + dread(n, t0) * 0.35

def sad(n, t0):
    t = (np.arange(n) + t0) / SR
    chords = [(110.0, 130.8, 164.8), (87.3, 110.0, 130.8), (130.8, 164.8, 196.0), (98.0, 123.5, 146.8)]
    seg = 4.0 * SR; x = np.zeros(n)
    for i in range(n // int(seg) + 1):
        a = i * int(seg); b = min(n, a + int(seg) + int(SR)); L = b - a
        if L <= 0: break
        tt = (np.arange(L) + a + t0) / SR; c = chords[i % 4]
        tone = sum(np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt + 0.5) + 0.12 * np.sin(2 * np.pi * 3 * f * tt) for f in c)
        tone += sum(0.5 * np.sin(2 * np.pi * f * 1.003 * tt) for f in c)
        x[a:b] += tone * env(L, 1.4) * 0.07
    return x

def riser(n, t0):
    t = np.arange(n) / SR; T = n / SR; f = 180 * (6 ** (t / T)); ph = 2 * np.pi * np.cumsum(f) / SR
    noise = lowpass(rng.standard_normal(n), 0.08)
    return (np.sin(ph) * 0.25 + noise * 0.35) * (t / T) ** 2

def hit(n, t0):
    L = min(n, int(3.5 * SR)); tt = np.arange(L) / SR; x = np.zeros(n)
    x[:L] = np.sin(2 * np.pi * (38 + 40 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 1.3) * 0.9 + lowpass(rng.standard_normal(L), 0.05) * np.exp(-tt * 4) * 0.6
    return x

def stab(n, t0):
    L = min(n, int(2.2 * SR)); tt = np.arange(L) / SR; x = np.zeros(n)
    ch = sum(sum(np.sin(2 * np.pi * f * k * tt + k) / k for k in (1, 2, 3, 4, 5)) for f in (110.0, 116.5, 164.8, 233.1, 311.1))
    x[:L] = ch * np.exp(-tt * 2.6) * 0.16 + np.sin(2 * np.pi * (42 + 30 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 2.0) * 0.7
    return x

def warm(n, t0):
    # hopeful major pad C-G-Am-F with a soft plucked arpeggio
    chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    seg = int(3.0 * SR); x = np.zeros(n)
    for i in range(n // seg + 1):
        a = i * seg; b = min(n, a + seg + SR // 2); L = b - a
        if L <= 0: break
        tt = (np.arange(L) + a + t0) / SR; c = chords[i % 4]
        x[a:b] += sum(np.sin(2 * np.pi * f * tt) * 0.5 + 0.2 * np.sin(2 * np.pi * 2 * f * tt) for f in c) * env(L, 0.8) * 0.05
        for j in range(6):
            p = a + j * seg // 6
            if p >= n: break
            Lp = min(int(0.9 * SR), n - p); tp = np.arange(Lp) / SR; f = c[j % 3] * 2
            x[p:p + Lp] += np.sin(2 * np.pi * f * tp) * np.exp(-tp * 5) * 0.07
    return x

GEN = {"dread": dread, "pulse": pulse, "eerie": eerie, "sad": sad, "riser": riser, "hit": hit, "stab": stab, "warm": warm}
for c in cues:
    a = int(c["s"] * SR); b = int(c.get("e", c["s"] + 3.5) * SR); n = max(1, b - a)
    seg = GEN[c["m"]](n, a) * (10 ** (c.get("db", 0) / 20))
    fade = 0.03 if c["m"] in ("hit", "stab") else (0.3 if c["m"] == "riser" else 1.5)
    out[a:a + n] += seg * env(n, fade) if c["m"] != "riser" else seg * env(n, 0.05)
peak = np.max(np.abs(out)) or 1
out = out / peak * 0.5
sf.write(OUT, out[: int(SR * DUR)].astype(np.float32), SR)
print("score", OUT, round(DUR, 1), "s,", len(cues), "cues")
