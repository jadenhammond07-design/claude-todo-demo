#!/usr/bin/env python3
"""Voice a tagged script with the Midnight Static cast (free, offline Kokoro).

usage:
  cast_tts.py script.txt outdir/            # every section -> outdir/<nn_name>.wav + lines.json
  cast_tts.py --line TAG "text" out.wav     # one line in one voice (with its effect)
  cast_tts.py --list                        # show the cast

Script format (same as shutdown-epN-SCRIPT.txt): sections split by
  =====\nPART n: NAME\n=====  ; narration is plain text; characters use <v TAG>"..."</v>;
  pauses use <break time="0.4s" />.
Run with /root/.tts-venv/bin/python (kokoro-onnx, soundfile, numpy) and ffmpeg (rubberband) on PATH.
"""
import json, re, subprocess, sys, tempfile, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

SR = 24000
BOY = "asetrate=24000*1.2,aresample=24000,atempo=1/1.2,rubberband=pitch=1.3:formant=preserved,highpass=f=150,equalizer=f=3000:t=q:w=1:g=2"
NOVA2 = "rubberband=pitch=0.84:formant=shifted,aecho=0.6:0.35:6|10:0.2|0.14,lowpass=f=6500"
NOVA3 = ("asplit=2[a][b];[a]rubberband=pitch=0.6:formant=shifted[a1];[b]rubberband=pitch=0.42:formant=shifted,volume=0.65[b1];"
         "[a1][b1]amix=inputs=2:normalize=0,aecho=0.8:0.6:4|9|14:0.35|0.25|0.18,tremolo=f=30:d=0.14,aecho=0.8:0.4:80|130:0.25|0.15,lowpass=f=5000")
ARTIFICIAL = ("asplit=2[a][b];[a]rubberband=pitch=0.74:formant=shifted[a1];[b]rubberband=pitch=0.5:formant=shifted,volume=0.35[b1];"
              "[a1][b1]amix=inputs=2:normalize=0,aecho=0.8:0.5:3|7:0.3|0.2,flanger=delay=2:depth=1.5:speed=0.3,acrusher=bits=10:mix=0.25,aecho=0.8:0.35:60:0.2,lowpass=f=6000")
# TAG: (kokoro voice, speed, lang, effect or None, what it is)
CAST = {
    "N":     ("am_michael", 0.95, "en-us", None,  "narrator: natural, deeper, no effects"),
    "NOVA":  ("af_heart",   0.90, "en-us", None,  "NOVA warm"),
    "NOVA2": ("af_heart",   0.88, "en-us", NOVA2, "NOVA uneasy"),
    "NOVA3": ("af_heart",   0.86, "en-us", NOVA3, "NOVA deep robotic: threats (suspense, not a monster)"),
    "NOVAX": ("af_heart",   0.90, "en-us", ARTIFICIAL, "NOVA artificial punch-line (warm setup, switch only the punch words)"),
    "ELI":   ("am_liam",    1.05, "en-us", None,  "Eli, older brother (Part 3 on)"),
    "LEO":   ("am_eric",    1.00, "en-us", BOY,   "Leo, little boy (~255 Hz). Never a female voice for a boy"),
    "VIC":   ("bm_george",  0.90, "en-gb", None,  "Victor"),
    "RAO":   ("af_sarah",   0.95, "en-us", None,  "Agent Rao"),
    "ADAM":  ("am_adam",    1.00, "en-us", None,  "Adam: Shorts/explainer narrator the user picked"),
}

def fx(a, chain):
    if not chain: return a
    with tempfile.TemporaryDirectory() as d:
        i, o = os.path.join(d, "i.wav"), os.path.join(d, "o.wav"); sf.write(i, a, SR)
        g = f"[0:a]{chain}[o]" if "[" in chain else f"[0:a]{chain}[o]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", i, "-filter_complex", g, "-map", "[o]", "-ar", str(SR), "-ac", "1", o], check=True)
        b, _ = sf.read(o, dtype="float32")
    b = b[:len(a)] if len(b) >= len(a) else np.pad(b, (0, len(a) - len(b)))
    return b / max(1e-6, np.abs(b).max()) * max(1e-6, np.abs(a).max())

def say(k, text, tag):
    v, sp, lang, eff, _ = CAST[tag]
    out = []
    for j, s in enumerate(x for x in re.split(r'(?<=[.!?"])\s+(?=[A-Z"])', text.replace("NOVA", "Nova")) if x.strip()):
        n = len(s.split()); a, _ = k.create(s, voice=v, speed=sp if n > 4 else sp - 0.03, lang=lang); a = a.astype(np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 240):nz[-1] + 480]
        if j: out.append(np.zeros(int(SR * (0.45 if n <= 4 else 0.32)), np.float32))
        out.append(a / max(1e-6, np.abs(a).max()) * 0.9)
    a = np.concatenate(out) if out else np.zeros(1, np.float32)
    return fx(np.concatenate([a, np.zeros(int(SR * 0.4), np.float32)]), eff)[: len(a) + int(SR * 0.4)]

def main():
    if "--list" in sys.argv:
        for t, c in CAST.items(): print(f"{t:6} {c[0]:11} speed {c[1]}  {c[4]}")
        return
    k = Kokoro("/root/.tts-models/kokoro-v1.0.onnx", "/root/.tts-models/voices-v1.0.bin")
    if sys.argv[1] == "--line":
        tag, text, out = sys.argv[2], sys.argv[3], sys.argv[4]; sf.write(out, say(k, text, tag), SR); print(out); return
    src, outdir = sys.argv[1], sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    parts = re.split(r'=+\nPART \d+: ([^\n]+)\n=+\n', open(src).read())[1:]
    meta = {}
    for i in range(0, len(parts), 2):
        name = f"{i // 2:02d}_" + re.sub(r"[^a-z0-9]+", "_", parts[i].lower()).strip("_")[:24]
        tag, out, lines = "N", [], []
        for tk in re.split(r'(<v \w+>|</v>|<break time="[0-9.]+s" />)', parts[i + 1].strip()):
            m = re.match(r"<v (\w+)>", tk or "")
            if m: tag = m.group(1); continue
            if tk == "</v>": tag = "N"; continue
            m = re.match(r'<break time="([0-9.]+)s" />', tk or "")
            if m: out.append(np.zeros(int(SR * float(m.group(1)) * 0.9), np.float32)); continue
            t = re.sub(r"\s+", " ", tk or "").strip()
            if not t: continue
            if tag not in CAST: sys.exit(f"unknown voice tag {tag}; add it to CAST")
            st = sum(len(x) for x in out) / SR; a = say(k, t, tag); out.append(a)
            lines.append({"tag": tag, "text": t, "start": round(st, 3), "end": round(st + len(a) / SR, 3)})
        w = np.concatenate(out + [np.zeros(int(SR * 0.5), np.float32)]); w = w / np.abs(w).max() * 0.95
        sf.write(f"{outdir}/{name}.wav", w, SR); meta[name] = lines; print(name, round(len(w) / SR, 1), "s", len(lines), "lines")
    json.dump(meta, open(f"{outdir}/lines.json", "w"), indent=1)

if __name__ == "__main__":
    main()
