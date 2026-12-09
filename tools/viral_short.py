#!/usr/bin/env python3
"""Viral Short builder: flash-forward hook, dead-air jump cuts, 1.07x pace, bigger vertical frame,
keyword-highlight captions, progress bar, whoosh/riser/boom SFX, short loopable end card.
usage: viral_short.py config.json"""
import json, subprocess, sys
cfg = json.load(open(sys.argv[1]))
d = json.load(open(cfg["timeline"])); ws = d["words"]
SRC, SFX, OUTDIR, TAG, CTA2 = cfg["src"], cfg["sfx"], cfg["outdir"], cfg["tag"], cfg["sub"]
SPEED, FF = 1.07, 1.4
END = cfg.get("end", 2.2)
DRY = "--dry" in sys.argv
STOP = set("the a an and or but of to in on at for with is are was were be been it its it's this that his her he she they them you your i my me we our as by from if so not no do does did just then there their what when who how all".split())
norm = lambda x: ''.join(ch for ch in x.lower() if ch.isalnum() or ch == "'")
def W(sec, ph, end=False):
    ps = [norm(p) for p in ph.split()]
    for i, w in enumerate(ws):
        if w["sec"] == sec and all(i + j < len(ws) and ws[i + j]["sec"] == sec and norm(ws[i + j]["w"]) == p for j, p in enumerate(ps)):
            return ws[i + len(ps) - 1]["e"] if end else w["s"]
    raise SystemExit(f"missing {sec} {ph}")
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f"{h}:{m:02d}:{s:05.2f}"
for c in cfg["clips"]:
    NOFF = c.get("noff", False); FF = 0.0 if NOFF else 1.4; SPEED = c.get("speed", 1.07); GAP = c.get("gap", 0.22)
    a = W(*c["start"]); b = W(*c["end"], True); cl0 = W(*c["cliff"])
    toks = [w for w in ws if w["s"] >= a - 0.05 and w["e"] <= b + 0.1]
    # speech segments with dead air removed
    segs = []
    for w in toks:
        s0, e0 = w["s"] - 0.07, w["e"] + 0.07
        if segs and s0 - segs[-1][1] < GAP: segs[-1][1] = e0
        else: segs.append([s0, e0])
    segs[-1][1] = b + 0.45
    # flash-forward = the cliffhanger line
    ffs, ffe = max(cl0 - 0.15, b - FF), b + 0.35
    def remap(t):  # original time -> output time (after FF prefix, cuts and speed)
        acc = 0.0
        for s0, e0 in segs:
            if t < s0: return FF + acc / SPEED
            if t <= e0: return FF + (acc + t - s0) / SPEED
            acc += e0 - s0
        return FF + acc / SPEED
    main = sum(e - s for s, e in segs) / SPEED; tot = FF + main + END
    if DRY: print(c["name"], "total", round(tot, 1), "main", round(main, 1)); continue
    if tot > c.get("maxlen", 25.0):
        raise SystemExit(f"{c['name']} too long: {tot:.1f}s")
    # captions
    groups = []; cur = []
    for j, x in enumerate(toks):
        cur.append(x); nxt = toks[j + 1] if j + 1 < len(toks) else None
        if len(cur) >= 3 or not nxt or nxt["s"] - x["e"] > 0.3 or x["w"][-1:] in ".?!": groups.append(cur); cur = []
    def fmt(g, cliff):
        out = []
        for x in g:
            t = x["w"].upper().strip('".,…!?').replace('"', '')
            k = norm(x["w"]); hl = cliff or (len(k) >= 5 and k not in STOP) or k in set(cfg.get("hot", []))
            col = "&H003A3AFF&" if cliff else "&H0000E5FF&" if hl else "&H00FFFFFF&"
            out.append(f"{{\\c{col}}}{t}")
        return " ".join(out)
    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Tag,Inter Black,38,&H00FFFFFF,&H00FFFFFF,&H003A3AE5,&H003A3AE5,1,0,0,0,100,100,1,0,3,12,0,8,40,40,130,1",
           "Style: Hook,Inter Black,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,9,4,8,40,40,230,1",
           "Style: Cap,Inter Black,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,10,5,2,40,40,360,1",
           "Style: Big,Inter Black,120,&H003A3AFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,10,4,5,40,40,0,1",
           "Style: Cta,Inter Black,56,&H00000000,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,1,0,0,0,100,100,0,0,3,20,0,5,60,60,0,1",
           "Style: Sub,Inter Black,60,&H0000D7FF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,5,40,40,0,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
           f"Dialogue: 0,{ts(0)},{ts(FF + main)},Tag,,0,0,0,,{c.get("tag", TAG)}",
           f"Dialogue: 0,{ts(0)},{ts(FF)},Hook,,0,0,0,,{{\\fscx115\\fscy115\\t(0,150,\\fscx100\\fscy100)}}{c['ffhook']}",
           f"Dialogue: 0,{ts(FF)},{ts(FF + main)},Hook,,0,0,0,,{{\\fad(120,0)}}{c['hook']}",
           f"Dialogue: 3,{ts(FF + main + 0.05)},{ts(tot)},Big,,0,0,0,,{{\\fad(100,0)\\pos(540,640)}}{c['q']}",
           f"Dialogue: 3,{ts(FF + main + 0.3)},{ts(tot)},Cta,,0,0,0,,{{\\fad(100,0)\\pos(540,1040)}}{cfg.get('cta', 'FULL EPISODE ON MY CHANNEL')}",
           f"Dialogue: 3,{ts(FF + main + 0.55)},{ts(tot)},Sub,,0,0,0,,{{\\fad(100,0)\\pos(540,1210)}}{c.get("sub", CTA2)}"]
    for gi, g in enumerate(groups):
        cliff = g[-1]["e"] > cl0 - 0.01 and g[0]["s"] >= cl0 - 0.6
        s = remap(g[0]["s"]); e = remap(g[-1]["e"]) + 0.18
        if gi + 1 < len(groups): e = min(e, remap(groups[gi + 1][0]["s"]) - 0.02)
        rot = -2 if gi % 2 else 2
        ass.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\frz{rot}\\fscx70\\fscy70\\t(0,80,\\fscx108\\fscy108)\\t(80,140,\\fscx100\\fscy100)}}{fmt(g, cliff)}")
        # flash-forward caption of the same line
    ffwords = [x for x in toks if x["s"] >= ffs - 0.02]
    if ffwords: ass.append(f"Dialogue: 1,{ts(0.05)},{ts(FF - 0.05)},Cap,,0,0,0,,{fmt(ffwords[-c.get("ffn", 3):], True)}")
    import re as _re
    NUM = {"FIFTY": "5", "FORTY": "4"}; DIG = {"SEVEN": "7", "EIGHT": "8", "NINE": "9", "FIVE": "5"}
    txt_ = "\n".join(ass)
    txt_ = _re.sub(r"\{\\c&H[0-9A-F]+&\}ELEVEN \{(\\c&H[0-9A-F]+&)\}(FIFTY|FORTY) \{\\c&H[0-9A-F]+&\}(SEVEN|EIGHT|NINE|FIVE)", lambda m: "{" + m.group(1) + "}11:" + NUM[m.group(2)] + DIG[m.group(3)], txt_)
    open(f"{c['name']}.ass", "w").write(txt_)
    # filter graph
    parts = []; vlab = []; alab = []
    def seg(i, s0, e0):
        parts.append(f"[0:v]trim={s0:.3f}:{e0:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s0:.3f}:{e0:.3f},asetpts=PTS-STARTPTS[a{i}]"); vlab.append(f"[v{i}]"); alab.append(f"[a{i}]")
    if not NOFF: seg(0, ffs, ffe)
    for i, (s0, e0) in enumerate(segs, 1): seg(i, s0, e0)
    n = len(vlab)
    parts.append("".join(v + a for v, a in zip(vlab, alab)) + f"concat=n={n}:v=1:a=1[cv][ca]")
    # FF part is not sped up; simple approach: speed everything after FF by splitting
    if NOFF:
        parts.append(f"[cv]setpts=(PTS-STARTPTS)/{SPEED},tpad=stop_mode=clone:stop_duration={END}[vv]"); parts.append(f"[ca]asetpts=PTS-STARTPTS,atempo={SPEED},apad[va]")
    else:
     parts.append(f"[cv]split=2[cvf][cvm];[cvf]trim=0:{ffe - ffs:.3f},setpts=PTS-STARTPTS[ffv];[cvm]trim={ffe - ffs:.3f},setpts=(PTS-STARTPTS)/{SPEED}[mv];[ffv][mv]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop_duration={END}[vv]")
     parts.append(f"[ca]asplit=2[caf][cam];[caf]atrim=0:{ffe - ffs:.3f},asetpts=PTS-STARTPTS[ffa];[cam]atrim={ffe - ffs:.3f},asetpts=PTS-STARTPTS,atempo={SPEED}[ma];[ffa][ma]concat=n=2:v=0:a=1,apad[va]")
    FW = c.get("fgw", cfg.get("fgw", 1600)); FH = min(900, int(FW * 1080 / 1920) // 2 * 2); X = c.get("x", FW // 2)
    parts.append(f"[vv]split=2[p][q];[p]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=26:2,eq=brightness=-0.25[bg];[q]scale={FW}:-2,crop=1080:{FH}:{X - 540}:0[fg];[bg][fg]overlay=0:{470 + (900 - FH) // 2},drawbox=x=0:y=0:w=iw:h=ih:color=black@{cfg.get('enddim', 0.62)}:t=fill:enable='gte(t,{FF + main:.2f})'[base]")
    parts.append(f"color=c=0xE5233A:s=1080x14:d={tot:.2f}[bar];[base][bar]overlay=x='-W+W*t/{FF + main:.2f}':y=H-14:enable='lte(t,{FF + main:.2f})',ass={c['name']}.ass[v]")
    # sfx: whoosh into rewind, riser to cliff, boom on cliff, ding on end card
    sfx = [("whoosh", FF - 0.25, -4), ("riser", remap(cl0) - 2.2, -10), ("impact", remap(cl0), -2), ("impact", 0.05, -6), ("pop", FF + main + 0.05, -8)] if not NOFF else [("impact", 0.02, -8), ("pop", FF + main + 0.05, -8)]
    ins = []; mixl = []
    if c.get("qvoice"): sfx.append((c["qvoice"], FF + main + 0.2, 2))
    for k, (nm, t0, db) in enumerate(sfx, 1):
        ins += ["-i", nm if nm.endswith(".wav") and "/" in nm else f"{SFX}/{nm}.wav"]; ms = max(0, int(t0 * 1000))
        parts.append(f"[{k}:a]volume={db}dB,adelay={ms}|{ms}[s{k}]"); mixl.append(f"[s{k}]")
    parts.append(f"[va]" + "".join(mixl) + f"amix=inputs={len(mixl) + 1}:normalize=0,atrim=0:{tot:.2f},afade=t=out:st={tot - 0.4:.2f}:d=0.4,alimiter=limit=0.95[au]")
    out = f"{OUTDIR}/short-{c['name']}.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC, *ins, "-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-crf", "19", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-r", "30", "-t", f"{tot:.2f}", out], capture_output=True, text=True)
    print(c["name"], round(tot, 1), r.returncode, r.stderr[-400:])
