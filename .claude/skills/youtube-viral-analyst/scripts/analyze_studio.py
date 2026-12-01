#!/usr/bin/env python3
"""Analyze YouTube Studio exports (stdlib only).

usage:
  analyze_studio.py <export folder | zip | Table data.csv> [more files ...] [-o report.md]

Accepts:
  * Advanced-mode exports ("Table data.csv", "Chart data.csv", "Totals.csv", or the .zip)
  * Audience-retention exports for one video (columns like "Video position", "Audience retention")
Column names vary by language/version, so they are matched loosely.
Writes a Markdown report: channel averages, winners vs losers, Shorts vs long,
title patterns that over/under-perform, retention drop points, and concrete fixes.
"""
import csv, io, os, re, sys, zipfile, statistics as st

ALIASES = {
    "title": ["video title", "title", "content title"],
    "id": ["content", "video id", "video"],
    "published": ["video publish time", "publish time", "published"],
    "duration": ["duration", "length"],
    "views": ["views"],
    "watch_h": ["watch time (hours)", "watch time"],
    "subs": ["subscribers", "subscribers gained"],
    "impr": ["impressions"],
    "ctr": ["impressions click-through rate", "click-through rate", "ctr"],
    "avd": ["average view duration", "avg view duration"],
    "avp": ["average percentage viewed", "avg percentage viewed"],
    "likes": ["likes"],
    "comments": ["comments added", "comments"],
    "shares": ["shares"],
    "swiped": ["stayed to watch", "viewed vs. swiped away", "viewed (%)"],
}
RET_POS = ["video position", "position", "elapsed video time", "time"]
RET_VAL = ["absolute audience retention", "audience retention", "retention"]


def num(x):
    if x is None: return None
    s = str(x).strip().replace(",", "").replace("%", "")
    if not s: return None
    if ":" in s:  # h:mm:ss or m:ss
        try:
            p = [float(v) for v in s.split(":")]
            t = 0.0
            for v in p: t = t * 60 + v
            return t
        except ValueError: return None
    try: return float(s)
    except ValueError: return None


def find(cols, names, exclude=()):
    low = {c: c.lower().strip() for c in cols}
    for n in names:
        for c, l in low.items():
            if l.startswith(n) and not any(e in l for e in exclude): return c
    for n in names:
        for c, l in low.items():
            if n in l and not any(e in l for e in exclude): return c
    return None


def read_tables(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if f.lower().endswith((".csv", ".zip")): out += read_tables([os.path.join(p, f)])
        elif p.lower().endswith(".zip"):
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    if n.lower().endswith(".csv"):
                        out.append((n, list(csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig")))))
        elif p.lower().endswith(".csv"):
            with open(p, encoding="utf-8-sig") as fh: out.append((p, list(csv.DictReader(fh))))
    return out


def is_short(r):
    d = r.get("duration")
    return d is not None and d <= 180  # Shorts can be up to 3 min


def fmt_t(s):
    if s is None: return "?"
    s = int(round(s)); return f"{s // 60}:{s % 60:02d}"


def title_feats(t):
    t0 = t or ""
    return {
        "has number": bool(re.search(r"\d", t0)),
        "has question": "?" in t0,
        "has ALL-CAPS word": bool(re.search(r"\b[A-Z]{3,}\b", t0)),
        "has 'part/ep'": bool(re.search(r"\b(part|ep|episode)\b", t0, re.I)),
        "has '365 days'": "365" in t0,
        "short title (<=45 chars)": len(t0) <= 45,
        "has emoji/!": bool(re.search(r"[!\U0001F300-\U0001FAFF]", t0)),
    }


def videos_from(table):
    name, rows = table
    if not rows: return []
    cols = list(rows[0].keys())
    m = {k: find(cols, v, exclude=("unique",) if k == "views" else ()) for k, v in ALIASES.items()}
    if not m["views"] or not (m["title"] or m["id"]): return []
    vids = []
    for r in rows:
        t = (r.get(m["title"]) if m["title"] else None) or r.get(m["id"], "")
        if not t or t.strip().lower() == "total": continue
        v = {"title": t.strip()}
        for k in ALIASES:
            if k in ("title", "id", "published"): continue
            v[k] = num(r.get(m[k])) if m[k] else None
        v["published"] = r.get(m["published"]) if m["published"] else ""
        if v["views"] is None: continue
        if v["avp"] is None and v["avd"] and v["duration"]: v["avp"] = 100 * v["avd"] / v["duration"]
        if v["views"]: v["subs_per_1k"] = 1000 * (v["subs"] or 0) / v["views"]
        vids.append(v)
    return vids


def retention_from(table):
    name, rows = table
    if not rows: return None
    cols = list(rows[0].keys())
    pc, vc = find(cols, RET_POS), find(cols, RET_VAL, exclude=("relative",))
    if not pc or not vc or find(cols, ["views"]): return None
    pts = [(num(r[pc]), num(r[vc])) for r in rows]
    pts = [(a, b) for a, b in pts if a is not None and b is not None]
    if len(pts) < 5: return None
    if max(b for _, b in pts) <= 1.5: pts = [(a, b * 100) for a, b in pts]
    if max(a for a, _ in pts) <= 1.5: pts = [(a * 100, b) for a, b in pts]
    return name, sorted(pts)


def retention_report(name, pts, dur=None):
    L = [f"### Retention: {os.path.basename(name)}"]
    def at(pos):
        best = min(pts, key=lambda p: abs(p[0] - pos)); return best[1]
    first = pts[0][1]
    L.append(f"- Start {first:.0f}% → 10% mark {at(10):.0f}% → 50% mark {at(50):.0f}% → end {pts[-1][1]:.0f}%")
    hook_loss = first - at(5 if dur is None or dur > 120 else 15)
    if hook_loss > 25: L.append(f"- **Hook problem:** {hook_loss:.0f} pts lost in the opening. Open on the scariest frame + a question, cut any slow intro.")
    drops = []
    for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
        if a1 - a0 <= 0: continue
        slope = (b0 - b1) / (a1 - a0)
        drops.append((slope, a0, b0 - b1))
    drops.sort(reverse=True)
    shown = 0
    for slope, a0, d in drops:
        if a0 < 3 or d < 1.5: continue
        when = f"{a0:.0f}%" + (f" (~{fmt_t(dur * a0 / 100)})" if dur else "")
        L.append(f"- Steep drop at {when}: −{d:.1f} pts. Check that moment: slow recap, a long explanation, or a 'fact' break? Tighten or add a cliff/question there.")
        shown += 1
        if shown == 4: break
    bumps = [(b1 - b0, a1) for (a0, b0), (a1, b1) in zip(pts, pts[1:]) if b1 - b0 > 1]
    for d, a in sorted(bumps, reverse=True)[:2]:
        L.append(f"- Re-watch spike at {a:.0f}%" + (f" (~{fmt_t(dur * a / 100)})" if dur else "") + ": this moment hooks people. Use it as a Short and as the next thumbnail.")
    if pts[-1][1] > first * 0.95 and pts[-1][1] > 70:
        L.append("- Viewers loop/re-watch the ending: great for Shorts, keep the loopable end card.")
    return L


def main(argv):
    out = "youtube-report.md"
    if "-o" in argv: i = argv.index("-o"); out = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    tables = read_tables(argv)
    vids, rets = [], []
    for t in tables:
        r = retention_from(t)
        if r: rets.append(r); continue
        vids += videos_from(t)
    seen = {}
    for v in vids: seen.setdefault(v["title"], v)
    vids = list(seen.values())
    L = ["# YouTube performance report", ""]
    if not vids and not rets:
        L.append("No usable data found. Export from YouTube Studio → Analytics → Advanced mode → Export (CSV)."); open(out, "w").write("\n".join(L)); print(out); return
    for label, grp in (("Shorts", [v for v in vids if is_short(v)]), ("Long videos", [v for v in vids if not is_short(v)])):
        if not grp: continue
        L += [f"## {label} ({len(grp)})", ""]
        def med(k):
            xs = [v[k] for v in grp if v.get(k) is not None]; return st.median(xs) if xs else None
        mv, mc, mp, ms = med("views"), med("ctr"), med("avp"), med("subs_per_1k")
        L.append(f"Median: views {mv:,.0f}" + (f" · CTR {mc:.1f}%" if mc is not None else "") + (f" · avg % viewed {mp:.0f}%" if mp is not None else "") + (f" · subs per 1k views {ms:.1f}" if ms is not None else ""))
        L.append("")
        L.append("| Video | Views | ×median | CTR | % viewed | Subs/1k |")
        L.append("|---|---:|---:|---:|---:|---:|")
        for v in sorted(grp, key=lambda v: -v["views"]):
            x = v["views"] / mv if mv else 0
            L.append(f"| {v['title'][:60]} | {v['views']:,.0f} | {x:.1f}× | {'' if v['ctr'] is None else f'{v['ctr']:.1f}%'} | {'' if v['avp'] is None else f'{v['avp']:.0f}%'} | {v.get('subs_per_1k', 0):.1f} |")
        L.append("")
        # diagnosis per video
        L.append("**Diagnosis**")
        for v in sorted(grp, key=lambda v: -v["views"]):
            notes = []
            if mc and v["ctr"] is not None:
                if v["ctr"] < 0.8 * mc: notes.append("low CTR → thumbnail/title isn't earning the click (bigger face/emotion, 3 words max, one clear threat)")
                elif v["ctr"] > 1.25 * mc: notes.append("strong CTR → reuse this thumbnail/title formula")
            if mp and v["avp"] is not None:
                if v["avp"] < 0.8 * mp: notes.append("viewers leave early → hook or pacing problem; check its retention graph")
                elif v["avp"] > 1.2 * mp: notes.append("great retention → YouTube will push it; make more like this")
            if v["impr"] and mv and v["impr"] < 3 * v["views"] and v["views"] < mv: notes.append("few impressions → YouTube barely tested it; improve CTR on the next upload, post at peak time")
            if label == "Shorts" and v["swiped"] is not None and v["swiped"] < 60: notes.append(f"only {v['swiped']:.0f}% stayed → first second must show motion + text hook")
            if notes: L.append(f"- *{v['title'][:50]}*: " + "; ".join(notes))
        L.append("")
        # title patterns
        if len(grp) >= 4:
            L.append("**Title patterns (median views with vs without)**")
            feats = {}
            for v in grp:
                for k, on in title_feats(v["title"]).items(): feats.setdefault(k, ([], []))[0 if on else 1].append(v["views"])
            for k, (a, b) in feats.items():
                if len(a) >= 2 and len(b) >= 2:
                    ma, mb = st.median(a), st.median(b)
                    tag = "✅ helps" if ma > 1.2 * mb else "❌ hurts" if ma < 0.8 * mb else "≈ neutral"
                    L.append(f"- {k}: {ma:,.0f} vs {mb:,.0f} → {tag}")
            L.append("")
    if rets:
        L += ["## Retention curves", ""]
        for name, pts in rets:
            dur = None
            for v in vids:
                if v["title"].lower()[:20] in name.lower(): dur = v["duration"]
            L += retention_report(name, pts, dur) + [""]
    open(out, "w").write("\n".join(L))
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
