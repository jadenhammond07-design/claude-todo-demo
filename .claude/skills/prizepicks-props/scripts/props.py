#!/usr/bin/env python3
"""PrizePicks NBA/NFL player-prop analyzer (Python stdlib only).

Data (free, updated daily, reachable through GitHub release downloads):
  NBA  sportsdataverse ESPN player box scores + schedule (current + last season)
  NFL  nflverse weekly player stats, official injury reports, schedule with Vegas spread/total

Commands
  props.py update                     download / refresh the data cache
  props.py board  [nba|nfl]           try to pull today's PrizePicks board -> board.csv (needs api.prizepicks.com)
  props.py analyze board.csv [-o report.md] [--injuries inj.csv] [--date YYYY-MM-DD]
  props.py one nba "Player Name" points 24.5 [--opp BOS] [--out "Name A;Name B"]

board.csv columns: league,player,stat,line[,opp][,type]   (type = standard|goblin|demon, optional)
inj.csv  columns: league,team,player,status                (Out / Doubtful / Questionable / Probable / Active)

For every prop it reports: last-15 games (each value, avg, median, hit rate), last 5, season,
history vs this opponent, opponent ranks (points allowed, defensive rating, pace, the stat allowed to the
player's position, adjusted defense-vs-position factor), how the player does vs top/middle/bottom defenses,
home/away, rest / back-to-back, injuries (player, teammates out with with/without splits, opponent players out),
position counterparts on the other team, a projection, P(over) and a grade.
"""
import csv, io, json, math, os, re, statistics as st, sys, unicodedata, urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

CACHE = os.environ.get("PROPS_CACHE", "/tmp/props-cache")
SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
NFLV = "https://github.com/nflverse/nflverse-data/releases/download"
TODAY = date.today()
BREAKEVEN = 0.542  # per-leg break-even on a 5/6-pick flex; power plays need ~0.577

# ---------------------------------------------------------------- helpers
def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z ]", "", s.replace("-", " "))
    return " ".join(w for w in s.split() if w not in ("jr", "sr", "ii", "iii", "iv", "v"))

def f(x):
    try: return float(str(x).replace("+", "")) if str(x).strip() not in ("", "NA", "None", "nan") else 0.0
    except ValueError: return 0.0

def phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))

CAL = 0.55  # confidence shrink toward 50%, fitted by backtest.py on 1,663 NBA props (Nov 2026): raw 70%+ picks won ~65%

def p_over(mu, sd, line, discrete):
    """P(over | not a push). Whole-number lines can push (refunded), so they're excluded from both sides."""
    if mu <= 0: return 0.0
    lo, hi = math.floor(line), math.ceil(line)
    if line == lo: hi = lo  # integer line: over = X >= line+1, under = X <= line-1
    if discrete and mu < 4:  # Poisson for low counts (3PM, blocks, TDs, sacks...)
        cdf = lambda k: sum(math.exp(-mu) * mu ** i / math.factorial(i) for i in range(int(k) + 1)) if k >= 0 else 0.0
        over = 1 - cdf(lo if line != lo else lo)
        under = cdf(hi - 1) if line == lo else cdf(lo)
    else:
        sd = max(sd, 0.18 * mu, 0.8)
        if discrete:
            over = 1 - phi((lo + 0.5 - mu) / sd)
            under = phi((((hi - 0.5) if line == lo else (lo + 0.5)) - mu) / sd)
        else:
            over = 1 - phi((line - mu) / sd); under = 1 - over
    return over / max(1e-9, over + under)

def fetch(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r, open(path + ".part", "wb") as o: o.write(r.read())
    os.replace(path + ".part", path)

def rows(path): return list(csv.DictReader(open(path, encoding="utf-8-sig")))

def shrink(x, w): return 1 + w * (x - 1)

# ---------------------------------------------------------------- seasons / download
def nba_seasons(d=TODAY):
    cur = d.year + 1 if d.month >= 9 else d.year
    return [cur - 1, cur]

def nfl_seasons(d=TODAY):
    cur = d.year if d.month >= 8 else d.year - 1
    return [cur - 1, cur]

def update():
    jobs = []
    for s in nba_seasons():
        jobs.append((f"{SDV}/espn_nba_player_boxscores/player_box_{s}.csv", f"{CACHE}/nba_box_{s}.csv"))
    jobs.append((f"{SDV}/espn_nba_schedules/nba_schedule_{nba_seasons()[1]}.csv", f"{CACHE}/nba_sched.csv"))
    for s in nfl_seasons():
        jobs.append((f"{NFLV}/stats_player/stats_player_week_{s}.csv", f"{CACHE}/nfl_wk_{s}.csv"))
        jobs.append((f"{NFLV}/injuries/injuries_{s}.csv", f"{CACHE}/nfl_inj_{s}.csv"))
        jobs.append((f"{NFLV}/snap_counts/snap_counts_{s}.csv", f"{CACHE}/nfl_snaps_{s}.csv"))
    jobs.append((f"{NFLV}/schedules/games.csv", f"{CACHE}/nfl_games.csv"))
    for u, p in jobs:
        try: fetch(u, p); print("ok  ", os.path.basename(p), os.path.getsize(p) // 1024, "KB")
        except Exception as e: print("FAIL", u, e)

def need(path):
    if not os.path.exists(path) or (datetime.now().timestamp() - os.path.getmtime(path)) > 6 * 3600: update()

# ---------------------------------------------------------------- stat definitions (PrizePicks names)
NBA_STATS = {
    "points": lambda s: s["pts"], "rebounds": lambda s: s["reb"], "assists": lambda s: s["ast"],
    "pts+rebs+asts": lambda s: s["pts"] + s["reb"] + s["ast"], "pts+rebs": lambda s: s["pts"] + s["reb"],
    "pts+asts": lambda s: s["pts"] + s["ast"], "rebs+asts": lambda s: s["reb"] + s["ast"],
    "3-pt made": lambda s: s["fg3m"], "3-pt attempted": lambda s: s["fg3a"], "blocked shots": lambda s: s["blk"],
    "steals": lambda s: s["stl"], "blks+stls": lambda s: s["blk"] + s["stl"], "turnovers": lambda s: s["to"],
    "free throws made": lambda s: s["ftm"], "free throws attempted": lambda s: s["fta"],
    "fg attempted": lambda s: s["fga"], "fg made": lambda s: s["fgm"], "two pointers made": lambda s: s["fgm"] - s["fg3m"],
    "two pointers attempted": lambda s: s["fga"] - s["fg3a"],
    "offensive rebounds": lambda s: s["oreb"], "defensive rebounds": lambda s: s["dreb"], "personal fouls": lambda s: s["pf"],
    "fantasy score": lambda s: s["pts"] + 1.2 * s["reb"] + 1.5 * s["ast"] + 3 * s["blk"] + 3 * s["stl"] - s["to"],
    "minutes": lambda s: s["min"],
}
NBA_ALIAS = {"pts": "points", "rebs": "rebounds", "reb": "rebounds", "asts": "assists", "ast": "assists", "pra": "pts+rebs+asts",
             "3pm": "3-pt made", "threes": "3-pt made", "3-pointers made": "3-pt made", "blocks": "blocked shots", "blk": "blocked shots",
             "stl": "steals", "stocks": "blks+stls", "fantasy": "fantasy score", "fs": "fantasy score", "pr": "pts+rebs", "pa": "pts+asts", "ra": "rebs+asts"}
NBA_DISCRETE_LOW = {"3-pt made", "blocked shots", "steals", "blks+stls", "turnovers", "free throws made", "offensive rebounds", "personal fouls"}

NFL_STATS = {
    "pass yards": lambda s: s["passing_yards"], "pass attempts": lambda s: s["attempts"], "pass completions": lambda s: s["completions"],
    "pass tds": lambda s: s["passing_tds"], "int": lambda s: s["passing_interceptions"], "interceptions": lambda s: s["passing_interceptions"],
    "rush yards": lambda s: s["rushing_yards"], "rush attempts": lambda s: s["carries"], "receiving yards": lambda s: s["receiving_yards"],
    "receptions": lambda s: s["receptions"], "targets": lambda s: s["targets"],
    "rush+rec yds": lambda s: s["rushing_yards"] + s["receiving_yards"], "pass+rush yds": lambda s: s["passing_yards"] + s["rushing_yards"],
    "rush+rec tds": lambda s: s["rushing_tds"] + s["receiving_tds"],
    "fantasy score": lambda s: 0.04 * s["passing_yards"] + 4 * s["passing_tds"] - s["passing_interceptions"] + 0.1 * s["rushing_yards"] + 6 * s["rushing_tds"]
                               + s["receptions"] + 0.1 * s["receiving_yards"] + 6 * s["receiving_tds"] - s["fumbles_lost_total"],
    "tackles+ast": lambda s: s["def_tackles_solo"] + s["def_tackle_assists"], "sacks": lambda s: s["def_sacks"],
    "fg made": lambda s: s["fg_made"], "kicking points": lambda s: 3 * s["fg_made"] + s["pat_made"],
}
NFL_ALIAS = {"passing yards": "pass yards", "rushing yards": "rush yards", "rec yards": "receiving yards", "rec yds": "receiving yards",
             "recs": "receptions", "rush+rec yards": "rush+rec yds", "pass+rush yards": "pass+rush yds", "rush attempts": "rush attempts",
             "carries": "rush attempts", "completions": "pass completions", "attempts": "pass attempts", "passing tds": "pass tds", "tackles": "tackles+ast",
             "rec targets": "targets", "anytime tds": "rush+rec tds", "rush+rec tds": "rush+rec tds"}
NFL_DISCRETE_LOW = {"pass tds", "int", "interceptions", "rush+rec tds", "sacks", "fg made"}

NBA_TEAM_ALIAS = {"GSW": "GS", "NYK": "NY", "SAS": "SA", "NOP": "NO", "UTA": "UTAH", "WAS": "WSH", "PHO": "PHX", "BRK": "BKN", "CHO": "CHA"}
NFL_TEAM_ALIAS = {"LAR": "LA", "JAC": "JAX", "WSH": "WAS", "OAK": "LV", "SD": "LAC", "STL": "LA"}

def stat_key(league, name):
    n = name.lower().strip().replace(" + ", "+").replace("three pointers made", "3-pt made")
    if league == "nba": n = NBA_ALIAS.get(n, n); return n if n in NBA_STATS else None
    n = NFL_ALIAS.get(n, n); return n if n in NFL_STATS else None

# ---------------------------------------------------------------- NBA data model
NBA_COLS = {"pts": "points", "reb": "rebounds", "ast": "assists", "stl": "steals", "blk": "blocks", "to": "turnovers",
            "fg3m": "three_point_field_goals_made", "fg3a": "three_point_field_goals_attempted", "fgm": "field_goals_made",
            "fga": "field_goals_attempted", "ftm": "free_throws_made", "fta": "free_throws_attempted",
            "oreb": "offensive_rebounds", "dreb": "defensive_rebounds", "pf": "fouls", "min": "minutes"}

def pos_bucket_nba(p):
    p = (p or "").upper()
    return "C" if p == "C" else "G" if p in ("PG", "SG", "G") else "F" if p in ("SF", "PF", "F", "FC", "GF") else "F"

def load_nba():
    for s in nba_seasons(): need(f"{CACHE}/nba_box_{s}.csv")
    G = []
    for s in nba_seasons():
        p = f"{CACHE}/nba_box_{s}.csv"
        if not os.path.exists(p): continue
        for r in rows(p):
            if r.get("season_type") not in ("2", "3"): continue
            st_ = {k: f(r.get(c)) for k, c in NBA_COLS.items()}
            G.append(dict(league="nba", season=int(r["season"]), gid=r["game_id"], date=r["game_date"][:10], pid=r["athlete_id"],
                          name=r["athlete_display_name"], key=norm(r["athlete_display_name"]), team=r["team_abbreviation"],
                          opp=r["opponent_team_abbreviation"], home=r["home_away"] == "home", pos=r["athlete_position_abbreviation"],
                          bucket=pos_bucket_nba(r["athlete_position_abbreviation"]), starter=r["starter"] == "true",
                          played=r["did_not_play"] != "true" and st_["min"] > 0, reason=r.get("reason", ""), s=st_,
                          team_pts=f(r["team_score"]), opp_pts=f(r["opponent_team_score"])))
    return G

def load_nfl():
    for s in nfl_seasons(): need(f"{CACHE}/nfl_wk_{s}.csv")
    G = []
    games = {r["game_id"]: r for r in rows(f"{CACHE}/nfl_games.csv")} if os.path.exists(f"{CACHE}/nfl_games.csv") else {}
    snaps = {}
    for s in nfl_seasons():
        p = f"{CACHE}/nfl_snaps_{s}.csv"
        if not os.path.exists(p): update()
        if os.path.exists(p):
            for r in rows(p): snaps[(r["game_id"], norm(r["player"]))] = f(r["offense_pct"]) or None
    for s in nfl_seasons():
        p = f"{CACHE}/nfl_wk_{s}.csv"
        if not os.path.exists(p): continue
        for r in rows(p):
            if not r["player_id"]: continue
            g = games.get(r["game_id"], {})
            st_ = {k: f(v) for k, v in r.items() if k not in ("player_id", "player_name", "player_display_name", "position", "position_group",
                                                                 "headshot_url", "season", "week", "season_type", "game_id", "team", "opponent_team")}
            home = g.get("home_team") == r["team"]
            G.append(dict(league="nfl", season=int(r["season"]), gid=r["game_id"], date=g.get("gameday", f"{r['season']}-{int(r['week']):02d}"),
                          week=int(r["week"]), pid=r["player_id"], name=r["player_display_name"], key=norm(r["player_display_name"]),
                          team=r["team"], opp=r["opponent_team"], home=home, pos=r["position"], bucket=r["position"] if r["position"] in ("QB", "RB", "WR", "TE") else r["position_group"],
                          starter=True, played=True, reason="", s=st_, snap=snaps.get((r["game_id"], norm(r["player_display_name"]))),
                          team_pts=f(g.get("home_score" if home else "away_score")), opp_pts=f(g.get("away_score" if home else "home_score"))))
    G.sort(key=lambda x: (x["date"], x["gid"]))
    return G, games

# ---------------------------------------------------------------- team context
def team_context(G, league):
    """Per team (current season): defensive rating / points allowed, pace, stat allowed per position, adjusted DvP factors."""
    cur = max(g["season"] for g in G)
    cg = [g for g in G if g["season"] == cur and g["played"]]
    # team totals per game
    tot = defaultdict(lambda: defaultdict(float))
    meta = {}
    for g in cg:
        t = tot[(g["gid"], g["team"])]
        for k, v in g["s"].items(): t[k] += v
        meta[(g["gid"], g["team"])] = (g["opp"], g["team_pts"], g["opp_pts"], g["date"])
    T = defaultdict(lambda: dict(gp=0, pa=0.0, pf=0.0, poss=0.0, opp_poss=0.0, allowed=defaultdict(float)))
    for (gid, team), t in tot.items():
        opp, pf, pa, _ = meta[(gid, team)]
        o = tot.get((gid, opp))
        x = T[team]; x["gp"] += 1; x["pf"] += pf; x["pa"] += pa
        if league == "nba":
            poss = t["fga"] - t["oreb"] + t["to"] + 0.44 * t["fta"]; x["poss"] += poss
            if o: x["opp_poss"] += o["fga"] - o["oreb"] + o["to"] + 0.44 * o["fta"]
        if o:
            for k, v in o.items(): x["allowed"][k] += v
    # player season averages (for adjusted DvP)
    avg = defaultdict(lambda: defaultdict(float)); cnt = defaultdict(int)
    for g in cg:
        cnt[g["pid"]] += 1
        for k, v in g["s"].items(): avg[g["pid"]][k] += v
    for pid in avg:
        for k in avg[pid]: avg[pid][k] /= cnt[pid]
    statf = NBA_STATS if league == "nba" else NFL_STATS
    dvp_raw = defaultdict(lambda: defaultdict(list))   # (team allowing, bucket) -> stat -> per-game totals
    dvp_adj = defaultdict(lambda: defaultdict(list))   # ratio actual / player's average
    per_game_bucket = defaultdict(lambda: defaultdict(float))
    for g in cg:
        if cnt[g["pid"]] < 3: continue
        for sk, fn in statf.items():
            v = fn(g["s"]); a = fn(avg[g["pid"]])
            per_game_bucket[(g["opp"], g["bucket"], g["gid"])][sk] += v
            if a >= (2 if league == "nba" else 5) and (league == "nfl" or g["s"]["min"] >= 12):
                dvp_adj[(g["opp"], g["bucket"])][sk].append(v / a)
    for (team, b, gid), d in per_game_bucket.items():
        for sk, v in d.items(): dvp_raw[(team, b)][sk].append(v)
    out = {}
    for team, x in T.items():
        n = max(1, x["gp"])
        d = dict(gp=x["gp"], pa=x["pa"] / n, pf=x["pf"] / n)
        if league == "nba":
            d["pace"] = (x["poss"] + x["opp_poss"]) / (2 * n)
            d["drtg"] = 100 * x["pa"] / max(1, x["opp_poss"]); d["ortg"] = 100 * x["pf"] / max(1, x["poss"])
            for k in ("reb", "ast", "fg3m", "blk", "stl", "to"): d[f"allow_{k}"] = x["allowed"][k] / n
            d["allow_fgpct"] = 100 * x["allowed"]["fgm"] / max(1, x["allowed"]["fga"])
        else:
            for k in ("passing_yards", "rushing_yards", "receiving_yards", "receptions", "passing_tds", "rushing_tds", "def_sacks"):
                d[f"allow_{k}"] = x["allowed"][k] / n
            d["sacks_made"] = 0.0
        out[team] = d
    if league == "nfl":  # sacks made by a defense = sacks suffered by the opposing QB
        for team in out: out[team]["sacks_made"] = out[team].get("allow_def_sacks", 0)
    return out, dvp_raw, dvp_adj, cur

def rank(ctx, key, team, low_is_good=True):
    """1 = best defense (allows the least) when low_is_good."""
    vals = sorted(((v[key], t) for t, v in ctx.items() if key in v), reverse=not low_is_good)
    for i, (_, t) in enumerate(vals, 1):
        if t == team: return i, len(vals)
    return None, len(vals)

# ---------------------------------------------------------------- injuries
def injuries(league, G, extra_path=None):
    """name-key -> (status, note). Sources: user/websearch list, NFL official report, NBA recent DNPs."""
    inj = {}
    if league == "nfl":
        p = f"{CACHE}/nfl_inj_{nfl_seasons()[1]}.csv"
        if os.path.exists(p):
            R = rows(p); wk = max((int(r["week"]) for r in R if r["week"].isdigit()), default=0)
            for r in R:
                if r["week"].isdigit() and int(r["week"]) == wk and r["report_status"]:
                    inj[norm(r["full_name"])] = (r["report_status"], f"wk{wk} {r['report_primary_injury']} ({r['practice_status']})")
    else:
        cur = max(g["season"] for g in G)
        byteam = defaultdict(list)
        for g in G:
            if g["season"] == cur: byteam[g["team"]].append(g)
        for team, gs in byteam.items():
            dates = sorted({g["date"] for g in gs})[-2:]
            last = defaultdict(list)
            for g in gs:
                if g["date"] in dates: last[g["key"]].append(g)
            for k, lst in last.items():
                if len(lst) == len(dates) and not any(x["played"] for x in lst):
                    rs = lst[-1]["reason"] or "DNP"
                    if "COACH" not in rs.upper():
                        inj[k] = ("Out?", f"missed last {len(dates)} ({rs.title()})")
    if extra_path and os.path.exists(extra_path):
        for r in rows(extra_path):
            if r.get("league", league).lower() == league: inj[norm(r["player"])] = (r["status"], "injury report")
    return inj

def is_out(status): return status and status.lower().startswith(("out", "doubt", "ir", "susp"))

# ---------------------------------------------------------------- schedule / next game
def next_game(league, team, on=None, games=None):
    on = on or TODAY.isoformat()
    if league == "nba":
        p = f"{CACHE}/nba_sched.csv"
        if not os.path.exists(p): return None
        best = None
        for r in rows(p):
            if r["season_type"] not in ("2", "3") or r["game_date"] < on: continue
            if team in (r["home_abbreviation"], r["away_abbreviation"]):
                if not best or r["game_date"] < best["game_date"]: best = r
        if not best: return None
        home = best["home_abbreviation"] == team
        return dict(date=best["game_date"], opp=best["away_abbreviation"] if home else best["home_abbreviation"], home=home, spread=None, total=None)
    best = None
    for r in (games or {}).values():
        if r["gameday"] < on or r["home_score"]: continue
        if team in (r["home_team"], r["away_team"]) and (not best or r["gameday"] < best["gameday"]): best = r
    if not best: return None
    home = best["home_team"] == team
    sp = f(best["spread_line"]) if best["spread_line"] else None; tl = f(best["total_line"]) if best["total_line"] else None
    return dict(date=best["gameday"], opp=best["away_team"] if home else best["home_team"], home=home, spread=sp, total=tl,
                roof=best["roof"], wind=best["wind"], temp=best["temp"])

# ---------------------------------------------------------------- core analysis
def analyze_prop(league, G, ctx, dvp_raw, dvp_adj, inj, prop, games=None, on=None, extra_out=()):
    statf = NBA_STATS if league == "nba" else NFL_STATS
    sk = stat_key(league, prop["stat"])
    L = []
    if not sk: return None, [f"### {prop['player']} – {prop['stat']} {prop['line']}", f"- Stat type not supported yet: {prop['stat']}"]
    key = norm(prop["player"]); line = float(prop["line"])
    IX = index(G)
    mine = IX["key"].get(key, [])
    if not mine:  # loose match on last name + first initial
        parts = key.split()
        mine = [g for k, gs in IX["key"].items() if k.split()[-1:] == parts[-1:] and k[:1] == key[:1] for g in gs]
    if not mine: return None, [f"### {prop['player']} – {prop['stat']} {line}", "- Player not found in data."]
    pid = mine[-1]["pid"]; mine = IX["pid"][pid]
    me = mine[-1]; team = me["team"]; bucket = me["bucket"]; cur = max(g["season"] for g in G)
    played = [g for g in mine if g["played"]]
    fn = statf[sk]
    nxt = next_game(league, team, on, games) or {}
    opp = (prop.get("opp") or "").upper()
    opp = (NBA_TEAM_ALIAS if league == "nba" else NFL_TEAM_ALIAS).get(opp, opp) or nxt.get("opp", "")
    home = nxt.get("home") if nxt.get("opp") == opp else None
    vals15 = [(g, fn(g["s"])) for g in played[-15:]]
    v15 = [v for _, v in vals15]; v5 = v15[-5:]
    season = [fn(g["s"]) for g in played if g["season"] == cur]
    vs = [(g, fn(g["s"])) for g in played if g["opp"] == opp]
    hit = lambda xs: sum(1 for v in xs if v > line)
    a15 = st.mean(v15) if v15 else 0; a5 = st.mean(v5) if v5 else 0; aS = st.mean(season) if season else a15
    sd = st.pstdev(v15) if len(v15) > 2 else max(1, 0.3 * a15)
    tag = f" ({prop.get('type')})" if prop.get("type") and prop["type"] != "standard" else ""
    L.append(f"### {me['name']} ({team}, {me['pos']}) – {sk.upper()} {line}{tag} vs {opp or '?'}" + (f" · {'home' if home else 'away'} {nxt.get('date','')}" if home is not None else ""))
    # status
    my_inj = inj.get(me["key"])
    if my_inj: L.append(f"- ⚠️ **Player status: {my_inj[0]}** – {my_inj[1]}")
    # recent form
    L.append(f"- Last {len(v15)}: " + " ".join(f"{v:g}" + ("✓" if v > line else "✗") for v in v15))
    L.append(f"- L15 avg **{a15:.1f}** (median {st.median(v15) if v15 else 0:g}) · hit **{hit(v15)}/{len(v15)}** · L5 avg {a5:.1f} hit {hit(v5)}/{len(v5)} · season avg {aS:.1f} ({len(season)} g)")
    if league == "nba":
        m15 = [g["s"]["min"] for g, _ in vals15]; m5 = m15[-5:]
        if m15: L.append(f"- Minutes: L15 {st.mean(m15):.1f} · L5 {st.mean(m5):.1f}" + ("  ↑ role growing" if st.mean(m5) > st.mean(m15) + 2.5 else "  ↓ minutes dropping" if st.mean(m5) < st.mean(m15) - 2.5 else ""))
    else:
        vol = lambda g: g["s"]["targets"] + g["s"]["carries"] + g["s"]["attempts"]
        o15 = [vol(g) for g, _ in vals15]
        if o15: L.append(f"- Opportunities (targets+carries+attempts): L15 {st.mean(o15):.1f} · L5 {st.mean(o15[-5:]):.1f}")
        sn = [g["snap"] for g, _ in vals15 if g.get("snap")]
        if sn:
            a, b = st.mean(sn), st.mean(sn[-3:])
            L.append(f"- Snap share: L15 {a:.0%} · last 3 {b:.0%}" + ("  ↑ role growing" if b > a + 0.08 else "  ↓ snaps dropping" if b < a - 0.08 else ""))
    # vs opponent
    if vs:
        L.append(f"- Vs {opp} ({len(vs)} g): " + ", ".join(f"{g['date'][2:]} {v:g}" for g, v in vs[-6:]) + f" → avg {st.mean(v for _, v in vs):.1f}, hit {hit([v for _, v in vs])}/{len(vs)}")
    else: L.append(f"- No previous games vs {opp} in the data.")
    # home / away
    hv = [fn(g["s"]) for g in played if g["season"] == cur and g["home"]]; av = [fn(g["s"]) for g in played if g["season"] == cur and not g["home"]]
    if hv and av: L.append(f"- Home {st.mean(hv):.1f} ({len(hv)} g) / Away {st.mean(av):.1f} ({len(av)} g)")
    # opponent profile
    oc = ctx.get(opp, {})
    factor = 1.0; notes = []
    if oc:
        if league == "nba":
            r1, n = rank(ctx, "drtg", opp); r2, _ = rank(ctx, "pace", opp, low_is_good=False); r3, _ = rank(ctx, "pa", opp)
            L.append(f"- {opp} defense: def rating {oc['drtg']:.1f} (#{r1}/{n}, 1 = best) · pts allowed {oc['pa']:.1f} (#{r3}) · pace {oc['pace']:.1f} (#{r2} fastest) · opp FG% {oc['allow_fgpct']:.1f}"
                     f" · reb allowed {oc['allow_reb']:.1f} (#{rank(ctx,'allow_reb',opp)[0]}) · ast allowed {oc['allow_ast']:.1f} (#{rank(ctx,'allow_ast',opp)[0]}) · 3PM allowed {oc['allow_fg3m']:.1f} (#{rank(ctx,'allow_fg3m',opp)[0]})")
            mc = ctx.get(team, {})
            lg_pace = st.mean(v["pace"] for v in ctx.values())
            if mc:
                pf_ = ((mc["pace"] + oc["pace"]) / 2) / lg_pace; factor *= shrink(pf_, 0.8)
                notes.append(f"pace x{pf_:.3f}")
        else:
            r1, n = rank(ctx, "pa", opp); rp, _ = rank(ctx, "allow_passing_yards", opp); rr, _ = rank(ctx, "allow_rushing_yards", opp)
            L.append(f"- {opp} defense: pts allowed {oc['pa']:.1f} (#{r1}/{n}, 1 = best) · pass yds allowed {oc['allow_passing_yards']:.0f} (#{rp}) · rush yds allowed {oc['allow_rushing_yards']:.0f} (#{rr})"
                     f" · receptions allowed {oc['allow_receptions']:.1f} · sacks {oc['sacks_made']:.1f}/g")
        # defense vs position
        raw = dvp_raw.get((opp, bucket), {}).get(sk)
        if raw:
            allteams = sorted((st.mean(d[sk]), t) for (t, b), d in dvp_raw.items() if b == bucket and sk in d and d[sk])
            rk = next((i for i, (_, t) in enumerate(allteams, 1) if t == opp), None)
            L.append(f"- {opp} allows {st.mean(raw):.1f} {sk} per game to {bucket}s (#{rk}/{len(allteams)}, 1 = allows least)")
        adj = dvp_adj.get((opp, bucket), {}).get(sk, [])
        if len(adj) >= 4:
            dv = st.mean(adj); w = min(0.7, len(adj) / 40)
            factor *= shrink(dv, w); notes.append(f"DvP x{dv:.2f} (n={len(adj)})")
            L.append(f"- Adjusted matchup: {bucket}s score **{(dv - 1) * 100:+.0f}%** vs their own average against {opp} ({len(adj)} player-games)")
        # tier split: how the player does vs good / average / bad defenses
        dkey = "drtg" if league == "nba" else "pa"
        order = [t for _, t in sorted((v[dkey], t) for t, v in ctx.items() if dkey in v)]
        if order:
            nT = len(order); tier = lambda t: ("top" if order.index(t) < nT // 3 else "bottom" if order.index(t) >= nT - nT // 3 else "mid") if t in order else None
            tiers = defaultdict(list)
            for g in played:
                if g["season"] == cur: tiers[tier(g["opp"])].append(fn(g["s"]))
            ot = tier(opp)
            L.append(f"- Vs top-third defenses {st.mean(tiers['top']):.1f} ({len(tiers['top'])} g) · middle {st.mean(tiers['mid']) if tiers['mid'] else 0:.1f} ({len(tiers['mid'])}) · bottom-third {st.mean(tiers['bottom']) if tiers['bottom'] else 0:.1f} ({len(tiers['bottom'])}) → {opp} is a **{ot}**-third defense"
                     if tiers.get("top") else f"- {opp} is a {ot}-third defense")
            if ot and len(tiers[ot]) >= 4 and aS:
                tf = max(0.85, min(1.15, st.mean(tiers[ot]) / aS)); factor *= shrink(tf, 0.3); notes.append(f"tier x{tf:.2f}")
    # rest / back-to-back (NBA)
    if league == "nba" and nxt.get("date") and played:
        rest = (date.fromisoformat(nxt["date"]) - date.fromisoformat(mine[-1]["date"])).days
        if rest == 1: factor *= 0.97; notes.append("B2B x0.97"); L.append("- 🔁 Second night of a back-to-back.")
    # NFL game script
    if league == "nfl" and nxt.get("total"):
        sp = nxt["spread"]; tt = nxt["total"]
        my_total = tt / 2 + (sp / 2 if nxt["home"] else -sp / 2) if sp is not None else tt / 2
        L.append(f"- Vegas: total {tt:g}, spread {sp:+g} (home), implied {team} points ≈ {my_total:.1f}" + (f" · {nxt.get('roof')}, wind {nxt.get('wind') or '?'}" if nxt.get("roof") else ""))
        tp = [g["team_pts"] for g in played[-15:] if g["team_pts"]]
        if tp:
            gs = max(0.85, min(1.15, my_total / st.mean(tp))); factor *= shrink(gs, 0.5); notes.append(f"game total x{gs:.2f}")
        if sp is not None:
            fav = (sp > 0) == nxt["home"]
            if bucket == "RB" and fav and abs(sp) >= 6: L.append("- Big favorite → more late rushing for RBs.")
            if bucket in ("QB", "WR", "TE") and not fav and abs(sp) >= 6: L.append("- Big underdog → likely passing more from behind.")
    # injuries: teammates & opponents
    out_names = {norm(x) for x in extra_out}
    team_recent = IX["team"].get((team, cur), [])
    opp_recent = IX["team"].get((opp, cur), [])
    def key_players(gs, n, offense=True):
        sc = defaultdict(float); nm = {}; ct = defaultdict(int); bk = {}
        for g in gs:
            if not g["played"]: continue
            if league == "nfl" and (g["pos"] in ("QB", "RB", "WR", "TE", "FB")) != offense: continue
            u = (g["s"]["min"] + g["s"]["fga"] + g["s"]["ast"]) if league == "nba" else (g["s"]["targets"] + g["s"]["carries"] + g["s"]["attempts"] + g["s"]["def_tackles_solo"])
            sc[g["key"]] += u; ct[g["key"]] += 1; nm[g["key"]] = g["name"]; bk[g["key"]] = g["pos"]
        best = sorted(sc, key=lambda k: -sc[k] / max(1, len(set(x["gid"] for x in gs))))
        return [(k, nm[k], bk[k], sc[k] / ct[k]) for k in best[:n]]
    tm_keys = [k for k in key_players(team_recent, 9) if k[0] != me["key"]]
    out_tm = [(k, n, p) for k, n, p, _ in tm_keys if k in out_names or is_out((inj.get(k) or ("", ""))[0])]
    q_tm = [(k, n, p) for k, n, p, _ in tm_keys if (inj.get(k) or ("", ""))[0].lower().startswith("quest")]
    if out_tm or q_tm:
        L.append("- Teammates: " + ", ".join(f"{n} ({p}) **OUT**" for _, n, p in out_tm) + (", " if out_tm and q_tm else "") + ", ".join(f"{n} ({p}) questionable" for _, n, p in q_tm))
    my_games = {g["gid"]: fn(g["s"]) for g in played if g["season"] == cur}
    team_gids = {g["gid"] for g in team_recent}
    for k, n, p in out_tm + q_tm:
        tm_played = {g["gid"] for g in team_recent if g["key"] == k and g["played"]}
        tm_seen = {g["gid"] for g in team_recent if g["key"] == k}
        without = [v for gid, v in my_games.items() if gid not in tm_played and (gid in tm_seen or league == "nfl")]
        with_ = [v for gid, v in my_games.items() if gid in tm_played]
        if without and with_:
            L.append(f"  - {me['name']} with {n}: {st.mean(with_):.1f} ({len(with_)} g) · without: **{st.mean(without):.1f}** ({len(without)} g)")
            if (k, n, p) in out_tm and len(without) >= 2:
                wf = st.mean(without) / max(0.5, st.mean(with_)); w = min(0.6, len(without) / 8)
                factor *= shrink(wf, w); notes.append(f"w/o {n.split()[-1]} x{wf:.2f}")
        elif (k, n, p) in out_tm:
            L.append(f"  - No games without {n} this season – expect more usage/volume, but it's unproven."); factor *= 1.03; notes.append("usage bump x1.03")
    op_keys = key_players(opp_recent, 10, offense=(league == "nba"))
    op_out = [(n, p, inj[k][0]) for k, n, p, _ in op_keys if k in inj and not inj[k][0].lower().startswith(("prob", "act"))] + [(n, p, "Out") for k, n, p, _ in op_keys if k in out_names]
    if op_out: L.append(f"- {opp} injuries: " + ", ".join(f"{n} ({p}) {s}" for n, p, s in op_out))
    # matchup with opposing players
    if league == "nba":
        same = [(n, p, u) for k, n, p, u in op_keys if pos_bucket_nba(p) == bucket][:2]
        if same:
            L.append(f"- Position counterparts on {opp}: " + ", ".join(f"{n} ({p})" + (" – OUT" if k_out(n, inj, out_names) else "") for n, p, _ in same))
            dfn = [g for g in opp_recent if g["name"] == same[0][0] and g["played"]]
            if dfn:
                L.append(f"  - {same[0][0]}: {st.mean(g['s']['stl'] for g in dfn):.1f} stl, {st.mean(g['s']['blk'] for g in dfn):.1f} blk, {st.mean(g['s']['pf'] for g in dfn):.1f} fouls, {st.mean(g['s']['min'] for g in dfn):.0f} min per game")
    else:
        dpos = {"WR": ("CB", "S", "DB"), "TE": ("S", "LB", "DB", "CB"), "RB": ("LB", "DT", "DE", "DL"), "QB": ("DE", "OLB", "DT", "EDGE", "DL", "LB")}.get(bucket, ())
        defs = [g for g in opp_recent if g["pos"] in dpos]
        sc = defaultdict(lambda: [0.0, 0.0, 0.0, 0]); nm = {}
        for g in defs:
            x = sc[g["key"]]; x[0] += g["s"]["def_pass_defended"]; x[1] += g["s"]["def_interceptions"]; x[2] += g["s"]["def_sacks"] + g["s"]["def_tackles_for_loss"]; x[3] += 1; nm[g["key"]] = (g["name"], g["pos"])
        top = sorted(sc, key=lambda k: -(sc[k][0] * 2 + sc[k][1] * 3 + sc[k][2]))[:3]
        if top:
            L.append(f"- Key {opp} defenders vs {bucket}s: " + ", ".join(
                f"{nm[k][0]} ({nm[k][1]}: {sc[k][0]:.0f} PD, {sc[k][1]:.0f} INT, {sc[k][2]:.1f} sk+TFL)" + (f" – {inj[k][0]}" if k in inj else "") for k in top))
            for k in top:
                if k in inj and is_out(inj[k][0]): factor *= 1.03; notes.append(f"{nm[k][0].split()[-1]} out x1.03")
    # projection
    w = [(a15, 0.35), (a5, 0.25), (aS, 0.25)]
    if len(vs) >= 2: w.append((st.mean(v for _, v in vs[-5:]), 0.15))
    base = sum(a * b for a, b in w) / sum(b for _, b in w)
    factor = max(0.75, min(1.3, factor)); proj = base * factor
    discrete = sk != "fantasy score"
    pm = p_over(proj, sd, line, discrete)
    push = sum(1 for v in v15 if v == line)
    emp = (hit(v15) + 1) / (len(v15) - push + 2)
    p = 0.5 + CAL * (0.65 * pm + 0.35 * emp - 0.5)
    if my_inj and is_out(my_inj[0]): p = float("nan")
    side = "OVER" if p >= 0.5 else "UNDER"; conf = p if p >= 0.5 else 1 - p
    if prop.get("type") in ("goblin", "demon"): side = "OVER"; conf = p  # PrizePicks goblins/demons are over-only
    grade = "A" if conf >= 0.60 else "B" if conf >= 0.575 else "C" if conf >= 0.55 else "PASS"
    if math.isnan(p): grade, side, conf = "VOID", "-", 0
    # market check: PrizePicks sets lines near the expected outcome. A line far from recent form usually means news
    # the box scores don't show yet (role change, teammate out, minutes limit) -> don't trust the model there.
    gap = (line - a15) / max(a15, 1.0)
    if grade != "VOID" and len(v15) >= 5 and abs(gap) > 0.25 and ((gap > 0 and side == "UNDER") or (gap < 0 and side == "OVER")):
        L.append(f"- ⚠️ **Line is {abs(gap):.0%} {'above' if gap > 0 else 'below'} his recent average.** The market likely knows something (bigger role, teammate out, minutes limit). Model says {side}, but treat as a trap → PASS.")
        grade = "PASS"
    if grade in ("A", "B") and len(v15) < 8:
        L.append(f"- ⚠️ Only {len(v15)} recent games (just back from injury or new role?) — capped at C until there's more data; a low line can mean a minutes limit.")
        grade = "C"
    L.append(f"- Projection **{proj:.1f}** vs line {line} (base {base:.1f}; " + (", ".join(notes) or "no adjustments") + f") · model P(over) {pm:.0%}, L15 hit-rate {emp:.0%}")
    L.append(f"- **Pick: {side} · {conf:.0%} · grade {grade}**")
    res = dict(player=me["name"], team=team, opp=opp, stat=sk, line=line, proj=proj, side=side, conf=conf, grade=grade,
               hit=f"{hit(v15)}/{len(v15)}", gid=nxt.get("date", "") + opp + team, league=league)
    return res, L

def k_out(name, inj, out_names):
    k = norm(name); return k in out_names or is_out((inj.get(k) or ("", ""))[0])

_IX = {}
def index(G):
    if id(G) not in _IX:
        ix = dict(key=defaultdict(list), pid=defaultdict(list), team=defaultdict(list))
        for g in G:
            ix["key"][g["key"]].append(g); ix["pid"][g["pid"]].append(g); ix["team"][(g["team"], g["season"])].append(g)
        _IX.clear(); _IX[id(G)] = ix
    return _IX[id(G)]

# ---------------------------------------------------------------- PrizePicks board
MIRROR = "https://raw.githubusercontent.com/enkday/prizepicks-data-mirror/main/data"

def board_mirror(league="nba", out="board.csv", day=None):
    """Public GitHub mirror of PrizePicks' own projections feed (refreshed each morning ~6 AM CT; standard lines only)."""
    day = day or (datetime.now(timezone.utc) - timedelta(hours=6)).date().isoformat()  # Central time date
    files = [f"prizepicks-{league}-today.json", f"prizepicks-{league}-tomorrow.json", f"prizepicks-{league}.json"]
    props, seen, stamp = [], set(), ""
    for fn in files:
        try:
            req = urllib.request.Request(f"{MIRROR}/{fn}", headers={"User-Agent": "Mozilla/5.0"})
            d = json.load(urllib.request.urlopen(req, timeout=60))
        except Exception: continue
        stamp = stamp or d.get("scrapedAt", "")
        for p in d.get("props", []):
            dt = p.get("startDateCST") or (p.get("startTimeIso") or "")[:10]
            k = p.get("projectionId")
            if k in seen or not dt or dt < day or (league == "nba" and dt != day): continue
            seen.add(k); props.append(p)
    if not props:
        print(f"Mirror has no {league.upper()} props for {day} yet (last scrape {stamp}). It refreshes around 6 AM Central;"
              " otherwise send a screenshot of the board."); return 0
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["league", "player", "stat", "line", "opp", "type", "team", "start"])
        for p in props:
            w.writerow([league, p["player"], p["stat"], p["line"], p.get("opponentCode", ""), p.get("oddsType", "standard"), p.get("teamCode", ""), p.get("startTimeCST", "")])
    print(f"wrote {out}: {len(props)} {league.upper()} props for {day}+ (scraped {stamp})"); return len(props)
def board(league="nba", out="board.csv"):
    lid = {"nba": 7, "nfl": 9}[league]
    url = f"https://api.prizepicks.com/projections?league_id={lid}&per_page=1000&single_stat=true"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        d = json.load(urllib.request.urlopen(req, timeout=40))
    except Exception as e:
        print(f"PrizePicks API blocked ({str(e)[:60]}...) -> using the public GitHub mirror of the PrizePicks feed")
        return board_mirror(league, out)
    players = {x["id"]: x["attributes"] for x in d.get("included", []) if x["type"] in ("new_player", "player")}
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["league", "player", "stat", "line", "opp", "type"])
        for p in d.get("data", []):
            a = p["attributes"]; rel = p["relationships"].get("new_player", {}).get("data") or {}
            pl = players.get(rel.get("id"), {})
            w.writerow([league, pl.get("name") or pl.get("display_name"), a.get("stat_type"), a.get("line_score"), a.get("description", ""), a.get("odds_type", "standard")])
    print("wrote", out)

# ---------------------------------------------------------------- playing time / rotation
def rotation_report(league, G, props, inj, out_names, games=None, on=None):
    """Per team on the slate: who's out, who gains minutes/snaps without them, whose role is rising or falling."""
    IX = index(G); cur = max(g["season"] for g in G)
    pt = (lambda g: g["s"]["min"]) if league == "nba" else (lambda g: g.get("snap") or 0)
    vol = (lambda g: g["s"]["fga"] + 0.44 * g["s"]["fta"] + g["s"]["ast"]) if league == "nba" else (lambda g: g["s"]["targets"] + g["s"]["carries"])
    fmt = (lambda x: f"{x:.0f} min") if league == "nba" else (lambda x: f"{x:.0%} snaps")
    big = 4.0 if league == "nba" else 0.12
    teams = set()
    for p in props:
        gs = IX["key"].get(norm(p["player"]))
        if gs:
            teams.add(gs[-1]["team"])
            nx = next_game(league, gs[-1]["team"], on, games)
            if nx: teams.add(nx["opp"])
    L = ["### Playing time & rotation", ""]
    for team in sorted(teams):
        tg = [g for g in IX["team"].get((team, cur), []) if league == "nba" or g["pos"] in ("QB", "RB", "WR", "TE")]
        if not tg: continue
        gids = sorted({g["gid"] for g in tg}, key=lambda x: next(g["date"] for g in tg if g["gid"] == x))
        by = defaultdict(dict); nm = {}; pos = {}
        for g in tg:
            nm[g["key"]] = g["name"]; pos[g["key"]] = g["pos"]
            if g["played"] and pt(g) > 0: by[g["key"]][g["gid"]] = g
        seen = defaultdict(set)
        for g in tg: seen[g["key"]].add(g["gid"])
        avg_pt = {k: st.mean(pt(g) for g in v.values()) for k, v in by.items() if v}
        lines = []
        # who is out
        outs = [k for k in by if (k in out_names or is_out((inj.get(k) or ("", ""))[0])) and avg_pt.get(k, 0) >= (18 if league == "nba" else 0.45)]
        quest = [k for k in by if (inj.get(k) or ("", ""))[0].lower().startswith("quest") and avg_pt.get(k, 0) >= (18 if league == "nba" else 0.45)]
        for k in sorted(outs, key=lambda k: -avg_pt[k]):
            first_g = gids.index(min(by[k], key=gids.index)) if by[k] else 0
            window = gids[first_g:]
            without = [x for x in window if x not in by[k] and (league == "nfl" or x in seen[k])]
            withg = [x for x in window if x in by[k]]
            src = (inj.get(k) or ("Out", ""))
            line = f"- **{nm[k]} ({pos[k]}) OUT** ({src[1] or src[0]}) – normally {fmt(avg_pt[k])}."
            gains = []
            if without:
                for t, gm in by.items():
                    if t == k: continue
                    w = [pt(gm[x]) for x in withg if x in gm]; wo = [pt(gm[x]) for x in without if x in gm]
                    if len(w) >= 2 and wo:
                        vw = [vol(gm[x]) for x in withg if x in gm]; vwo = [vol(gm[x]) for x in without if x in gm]
                        gains.append((st.mean(wo) - st.mean(w), t, st.mean(w), st.mean(wo), st.mean(vw), st.mean(vwo), len(wo)))
                gains.sort(reverse=True)
                gl = [x for x in gains if x[0] > (1.5 if league == "nba" else 0.04)][:4]
                if gl:
                    line += f" In {len(without)} game(s) without him: " + "; ".join(
                        f"{nm[t]} {fmt(a)}→**{fmt(b)}** ({'shots+ast' if league == 'nba' else 'tgt+car'} {c:.1f}→{d:.1f})" for _, t, a, b, c, d, n in gl)
                else: line += f" {len(without)} game(s) without him, no clear minutes winner."
            else:
                same = sorted((t for t in by if t != k and (pos_bucket_nba(pos[t]) == pos_bucket_nba(pos[k]) if league == "nba" else pos[t] == pos[k])
                               and t not in outs), key=lambda t: -avg_pt.get(t, 0))[:3]
                line += " No games without him yet – next up at his spot: " + ", ".join(f"{nm[t]} ({fmt(avg_pt[t])})" for t in same)
            lines.append(line)
        for k in quest: lines.append(f"- {nm[k]} ({pos[k]}) **questionable** – normally {fmt(avg_pt[k])}; check status before lock.")
        # rising / falling roles
        ch = []
        for k, gm in by.items():
            if k in outs or len(gm) < 6: continue
            seq = [gm[x] for x in gids if x in gm]
            if gids[-1] not in gm and (len(gids) < 2 or gids[-2] not in gm): continue
            recent = st.mean(pt(g) for g in seq[-(5 if league == "nba" else 3):]); before = st.mean(pt(g) for g in seq[-15:-(5 if league == "nba" else 3)] or seq)
            if abs(recent - before) >= big: ch.append((recent - before, k, before, recent))
        up = sorted([c for c in ch if c[0] > 0], reverse=True)[:3]; dn = sorted([c for c in ch if c[0] < 0])[:3]
        if up: lines.append("- ↑ More playing time lately: " + ", ".join(f"{nm[k]} {fmt(a)}→**{fmt(b)}**" for _, k, a, b in up))
        if dn: lines.append("- ↓ Less playing time lately: " + ", ".join(f"{nm[k]} {fmt(a)}→**{fmt(b)}**" for _, k, a, b in dn))
        if lines: L += [f"**{team}**"] + lines + [""]
    return L

# ---------------------------------------------------------------- main
def run(props, injp=None, on=None, extra_out=(), out=None):
    rep = [f"# PrizePicks prop analysis · {on or TODAY.isoformat()}", "",
           "_Data: ESPN box scores (NBA) / nflverse (NFL), injury reports, Vegas lines where available. Probabilities are estimates, not guarantees._", ""]
    results = []
    for lg in ("nba", "nfl"):
        lp = [p for p in props if p["league"].lower() == lg]
        if not lp: continue
        if lg == "nba": G = load_nba(); games = None
        else: G, games = load_nfl()
        if on: G = [g for g in G if g["date"] < on]  # no peeking at results on/after the slate date
        ctx, dr, da, _ = team_context(G, lg)
        inj = injuries(lg, G, injp)
        rep += [f"## {lg.upper()}", ""]
        rep += rotation_report(lg, G, lp, inj, {norm(x) for x in extra_out}, games, on)
        for p in lp:
            r, L = analyze_prop(lg, G, ctx, dr, da, inj, p, games, on, extra_out)
            rep += L + [""]
            if r: results.append(r)
    results.sort(key=lambda r: -r["conf"])
    summ = ["## Best plays (ranked)", "", "| # | Player | Prop | Line | Proj | Pick | Conf | L15 hit | Grade |", "|---|---|---|---:|---:|---|---:|---|---|"]
    for i, r in enumerate(results, 1):
        summ.append(f"| {i} | {r['player']} ({r['team']} vs {r['opp']}) | {r['stat']} | {r['line']:g} | {r['proj']:.1f} | {r['side']} | {r['conf']:.0%} | {r['hit']} | {r['grade']} |")
    CORE = {"points", "rebounds", "assists", "3-pt made", "pts+rebs+asts", "pts+rebs", "pts+asts", "rebs+asts", "receiving yards", "receptions", "rush yards", "pass yards", "rush+rec yds"}
    good = [r for r in results if r["grade"] in ("A", "B") and r["stat"] in CORE]
    if len(good) >= 2:
        summ += ["", "**Suggested entries** (backtested stat types only; different games first, to keep legs independent):"]
        picked, used = [], set()
        for r in good:
            if r["gid"] not in used or len(picked) >= 4: picked.append(r); used.add(r["gid"])
            if len(picked) == 6: break
        if len(picked) >= 2: summ.append("- 2-pick power: " + " + ".join(f"{r['player']} {r['side'].lower()} {r['line']:g} {r['stat']}" for r in picked[:2]))
        if len(picked) >= 3: summ.append("- 3-pick: " + " + ".join(f"{r['player']} {r['side'].lower()} {r['line']:g} {r['stat']}" for r in picked[:3]))
        if len(picked) >= 5: summ.append(f"- {len(picked)}-pick flex: " + " + ".join(f"{r['player']} {r['side'].lower()} {r['line']:g}" for r in picked))
    summ += ["", f"Break-even per pick ≈ {BREAKEVEN:.0%} (flex) / 58% (power). Grade A ≥ 60%, B ≥ 57.5%, C ≥ 55% (calibrated: in backtests A picks hit ~65%). Bet only what you can afford to lose.", ""]
    text = "\n".join(rep[:4] + summ + rep[4:])
    if out: open(out, "w").write(text); print(out)
    else: print(text)
    return results

def main(a):
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if a[0] == "update": update(); return
    if a[0] == "board": board(a[1] if len(a) > 1 else "nba", opt("-o", "board.csv")); return
    if a[0] == "mirror": board_mirror(a[1] if len(a) > 1 else "nba", opt("-o", "board.csv"), opt("--date")); return
    out_list = [x for x in (opt("--out") or "").split(";") if x.strip()]
    if a[0] == "analyze":
        props = [r for r in rows(a[1]) if r.get("player")]
        run(props, opt("--injuries"), opt("--date"), out_list, opt("-o")); return
    if a[0] == "one":
        run([dict(league=a[1], player=a[2], stat=a[3], line=a[4], opp=opt("--opp", ""))], opt("--injuries"), opt("--date"), out_list, opt("-o")); return
    print(__doc__)

if __name__ == "__main__":
    main(sys.argv[1:])
