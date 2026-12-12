#!/bin/bash
# wait for chunk 0 to finish, then help chunks 1 and 2 from their far ends
cd "$(dirname "$0")"
N=10579; A1=$((N*2/3-900)); B1=$((N*2/3)); A2=$((N-900)); B2=$N
while pgrep -f "rbs6.js frames.json fr 0 " >/dev/null || pgrep -f "rbs6.js frames.json fr 0$" >/dev/null; do sleep 20; done
for r in "$A1 $B1" "$A2 $B2"; do set -- $r
  for k in 1 2 3 4 5 6; do node ../track/rbs6.js frames.json fr $1 $2 q >> log_h.txt 2>&1; done
done
