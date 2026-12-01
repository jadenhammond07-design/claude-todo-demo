---
name: prizepicks-props
description: Analyze PrizePicks (or Underdog / any DFS pick'em / sportsbook) NBA and NFL player props - last 15 games and hit rates vs the line, history vs tonight's opponent, opponent defensive ranks (defensive rating, points allowed, pace, rebounds/assists/3s allowed, stat allowed to the player's position, adjusted defense-vs-position), how the player performs vs top/middle/bottom defenses, home/away, back-to-backs, Vegas total/spread game script, injuries (player, teammates out with with/without splits, opponent players out), position counterparts and key opposing defenders - then projects each prop, estimates P(over), grades it and suggests entries. Use when the user sends a PrizePicks board/slip screenshot or a list of props, names a player + stat + line, or asks which picks to play tonight.
---

# PrizePicks Props Analyst (NBA + NFL)

Talk in plain English. No technical questions. The user wants a straight answer: which props, which side, how
confident, and why, in a few lines per prop.

## 1. Get the board

1. If the user sent a **screenshot** of the PrizePicks board or a slip, read every prop off the image: player, stat, line,
   opponent, and whether it's a standard, goblin (green, lower line, over only) or demon (red, higher line, over only).
2. Otherwise run `python3 scripts/props.py board nba` (or `nfl`). PrizePicks' own API is blocked in this cloud network,
   so it automatically falls back to a public GitHub mirror of PrizePicks' feed
   (`raw.githubusercontent.com/enkday/prizepicks-data-mirror`, refreshed every morning ~6 AM Central, standard lines only,
   no goblins/demons, no combo stats like PRA). `props.py mirror nba --date YYYY-MM-DD` picks a specific day.
   If the mirror hasn't posted today's board yet, or the user wants goblins/demons/combos, ask for a screenshot.
   Save every board you analyze to `picks/board-YYYY-MM-DD.csv` so it can be graded later.
3. Write the props to a CSV: `league,player,stat,line,opp,type` (opp may be blank: the script finds the next game).

Stat names follow PrizePicks: Points, Rebounds, Assists, Pts+Rebs+Asts, Pts+Rebs, Pts+Asts, Rebs+Asts, 3-PT Made,
Blocked Shots, Steals, Blks+Stls, Turnovers, Free Throws Made, FG Attempted, Two Pointers Made, Offensive/Defensive
Rebounds, Personal Fouls, Fantasy Score · NFL: Pass Yards, Pass Attempts, Pass Completions, Pass TDs, INT, Rush Yards,
Rush Attempts, Receiving Yards, Receptions, Targets, Rush+Rec Yds, Pass+Rush Yds, Rush+Rec TDs, Fantasy Score,
Tackles+Ast, Sacks, FG Made, Kicking Points.

## 2. Get today's injuries (do this every time)

The script already knows: NFL official weekly injury report (Out/Doubtful/Questionable) and NBA players who missed
their team's last 2 games. That is not enough for NBA game day. Use WebSearch (it works here) for
"NBA injury report today <date>" / "<team> injury report" / "<player> status tonight" (and for NFL, Sunday-morning
inactives) and write `inj.csv`: `league,team,player,status`. Include every star/starter on both teams who is Out,
Doubtful or Questionable, plus late scratches and rest days.

## 3. Run

```bash
cd .claude/skills/prizepicks-props/scripts
python3 props.py update                                   # refresh data (auto when older than 6 h)
python3 props.py analyze board.csv --injuries inj.csv -o report.md
python3 props.py one nba "Luka Doncic" "Pts+Rebs+Asts" 49.5 --opp NO --out "Austin Reaves"
```
Data: NBA ESPN box scores via sportsdataverse (this + last season, updated daily), NFL nflverse weekly stats, injury
reports and schedule with Vegas spread/total (this + last season). Both download from GitHub releases, which this
network allows. A full slate runs in ~5 s.

What it computes per prop:
- **Form:** each of the last 15 games played with ✓/✗ vs the line, L15 average/median/hit rate, L5, season, minutes
  trend (NBA) or opportunity trend (targets + carries + attempts, NFL).
- **Vs opponent:** every past game vs tonight's team (2 seasons).
- **Opponent profile:** NBA defensive rating, points allowed, pace, opponent FG%, rebounds/assists/3PM allowed with
  ranks. NFL points/pass yds/rush yds allowed, sacks.
- **Defense vs position:** the stat allowed per game to the player's position with a rank, and an adjusted factor
  (how much players at that position beat their own average vs this team).
- **Type of team:** the player's average vs top-third, middle and bottom-third defenses, and which tier tonight's opponent is.
- **Context:** home/away split, back-to-back (NBA), Vegas implied team total and blowout script (NFL).
- **Injuries:** the player's own status, teammates out (with a with/without split from this season), opponent players
  out. Pass extra scratches with `--out "Name;Name"`.
- **Playing time & rotation (top of each league section, per team on the slate):** who is OUT/questionable and how
  much they normally play; in games without them, which teammates gained minutes (NBA) or snap share (NFL, real
  nflverse snap counts) and shots/targets; if there are no such games yet, who is next up at that position; and whose
  role is rising or falling lately (NBA last 5 vs prior 10 games, NFL last 3 vs prior). Per prop it also shows the
  player's own minutes or snap-share trend. Use this to find value lines on backups stepping into bigger roles.
- **Matchups:** NBA position counterparts on the other team (steals/blocks/fouls/minutes). NFL key opposing defenders
  for that position (CB/S for WR/TE, front seven for RB/QB) and whether they're injured.
- **Projection:** weighted L15/L5/season/vs-opponent average × pace × DvP × defense tier × game total × injury usage,
  each shrunk toward 1 by sample size, capped 0.75–1.3. P(over) blends a normal/Poisson model (65%) with the L15 hit
  rate (35%), then is shrunk toward 50% by `CAL` (calibrated by backtest). Whole-number lines exclude pushes.
  Grades: A ≥ 60%, B ≥ 57.5%, C ≥ 55%, else PASS. Goblins/demons are over-only.

## Backtest (keeps the percentages honest)

`python3 scripts/backtest.py nba 10 40` replays past dates with only the data available before each game (proxy line =
player's last-10 average). Nov 2026, 1,663 NBA props: raw 70%+ picks won 65%, raw 64%+ won 61%, all picks ≥ 54% won 57%;
the raw model was overconfident, so `CAL = 0.55`. Points/rebounds/assists alone are close to coin flips (51–54%);
the edge is in 3-PT Made (60%), PRA (56%) and the matchup/injury spots. Re-run monthly and update CAL.
`python3 scripts/backtest.py grade picks/board-YYYY-MM-DD.csv YYYY-MM-DD` grades a real saved board once results are in.
Stat types outside the backtest (fouls, free throws, two-pointers) are less proven; prefer core stats when grades tie.

## 4. Check before answering (judgment the script can't do)

- Minutes/role changes: a new starter, a return from injury (minutes restriction), a trade.
- If a star teammate is out with fewer than 2 "without" games, say the usage bump is a guess.
- Blowout risk: NBA spread 12+ → starters may sit the 4th quarter (hurts overs). NFL wind 15+ mph → passing/kicking unders.
- Lines that look too good often mean news you haven't seen: search the player's name before recommending.
- Correlation: QB pass yards + his WR receiving yards go together; two players from one team on overs compete for the
  same shots. Prefer legs from different games unless the correlation is intended.

## 5. Answer format

1. **Top plays** table: player, prop, line, pick, confidence, grade, one-line reason (e.g. "NO allows the 3rd most
   points to guards, he's hit 9 of last 15, Reaves out").
2. **Suggested entries:** a 2-pick power play and a 3–6-pick flex from A/B grades, mostly from different games.
3. **Avoid / fades:** props graded PASS that look tempting, with why.
4. Offer the full report (`report.md`, saved to `picks/YYYY-MM-DD.md` in the repo).
5. One short line: these are estimates, not guarantees; only play what you can afford to lose.
