#!/usr/bin/env python3
"""Backtest / calibrate props.py on past games without peeking.

usage: backtest.py nba [n_dates] [players_per_date]
       backtest.py grade board.csv YYYY-MM-DD   (grade a real saved PrizePicks board once that night's results are in the data)

Proxy lines: for each sampled player-game the "line" is the player's last-10 average rounded to .5
(PrizePicks lines are close to the market's projection; real lines are sharper, so real accuracy is a bit lower).
Prints hit rate by confidence bucket, Brier score, and the best confidence shrink CAL for props.py.
"""
import math, random, sys, os
from collections import defaultdict
import props as P

STATS = ["points", "rebounds", "assists", "3-pt made", "pts+rebs+asts"]

def grade(path, D):
    rows = [r for r in P.rows(path) if r.get("player")]
    lg = rows[0]["league"].lower()
    if lg == "nba": GA = P.load_nba(); games = None
    else: GA, games = P.load_nfl()
    G = [g for g in GA if g["date"] < D]
    ctx, dr, da, _ = P.team_context(G, lg); inj = P.injuries(lg, G)
    res = {(g["key"], g["date"]): g for g in GA if g["date"] >= D and g["played"]}
    rec = []
    for r in rows:
        out, _ = P.analyze_prop(lg, G, ctx, dr, da, inj, r, games, D)
        if not out or out["side"] == "-": continue
        g = next((v for (k, d), v in res.items() if k == P.norm(out["player"]) and d <= (P.next_game(lg, out["team"], D, games) or {}).get("date", D)), None)
        if not g: continue
        a = (P.NBA_STATS if lg == "nba" else P.NFL_STATS)[out["stat"]](g["s"])
        if a == out["line"]: continue  # push
        rec.append((out["conf"] if out["side"] == "OVER" else 1 - out["conf"], 1 if a > out["line"] else 0, out["stat"]))
    report(rec)

def main():
    if sys.argv[1] == "grade": return grade(sys.argv[2], sys.argv[3])
    lg = sys.argv[1] if len(sys.argv) > 1 else "nba"
    nd = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    npl = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    random.seed(1)
    if lg == "nba": GA = P.load_nba(); games = None
    else: GA, games = P.load_nfl()
    cur = max(g["season"] for g in GA)
    dates = sorted({g["date"] for g in GA if g["season"] == cur})
    dates = dates[len(dates) // 3:]  # need some history this season
    test = sorted(random.sample(dates, min(nd, len(dates))))
    rec = []
    for D in test:
        G = [g for g in GA if g["date"] < D]
        P._IX.clear()
        ctx, dr, da, _ = P.team_context(G, lg)
        inj = P.injuries(lg, G)
        today = [g for g in GA if g["date"] == D and g["played"] and g["s"]["min" if lg == "nba" else "targets"] >= (15 if lg == "nba" else 3)]
        random.shuffle(today)
        for g in today[:npl]:
            prev = [x for x in P.index(G)["pid"].get(g["pid"], []) if x["played"]]
            if len(prev) < 10: continue
            for sk in STATS:
                fn = P.NBA_STATS[sk]
                m = sum(fn(x["s"]) for x in prev[-10:]) / 10
                if m < 1: continue
                line = math.floor(m) + 0.5
                r, _ = P.analyze_prop(lg, G, ctx, dr, da, inj, dict(player=g["name"], stat=sk, line=line, opp=g["opp"]), games, D)
                if not r or r["side"] == "-": continue
                actual = fn(g["s"])
                p_over = r["conf"] if r["side"] == "OVER" else 1 - r["conf"]
                rec.append((p_over, 1 if actual > line else 0, sk))
        print(D, len(rec), file=sys.stderr)
    report(rec)

def report(rec):
    n = len(rec)
    print(f"\n{n} props backtested")
    bins = defaultdict(lambda: [0, 0])
    for p, y, _ in rec:
        conf = max(p, 1 - p); win = y if p >= 0.5 else 1 - y
        b = min(0.80, math.floor(conf * 20) / 20); bins[b][0] += 1; bins[b][1] += win
    print("confidence  n     actual win%")
    for b in sorted(bins): print(f"  {b:.2f}+   {bins[b][0]:5d}   {bins[b][1] / bins[b][0]:.1%}")
    for th in (0.542, 0.59, 0.64):
        sel = [(p, y) for p, y, _ in rec if max(p, 1 - p) >= th]
        if sel: print(f"picks with conf >= {th:.0%}: {len(sel)}  win {sum((y if p >= .5 else 1 - y) for p, y in sel) / len(sel):.1%}")
    brier = sum((p - y) ** 2 for p, y, _ in rec) / n
    best = min((sum(-math.log(max(1e-6, (0.5 + k * (p - 0.5)) if y else 1 - (0.5 + k * (p - 0.5)))) for p, y, _ in rec), k) for k in [i / 20 for i in range(2, 31)])
    print(f"Brier {brier:.4f} (coin flip 0.25) · best CAL multiplier on top of current = {best[1]:.2f}")
    by = defaultdict(list)
    for p, y, sk in rec: by[sk].append((y if p >= .5 else 1 - y))
    print("win% by stat: " + ", ".join(f"{k} {sum(v) / len(v):.0%} ({len(v)})" for k, v in by.items()))

if __name__ == "__main__":
    main()
