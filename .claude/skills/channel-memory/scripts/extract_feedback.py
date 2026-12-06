#!/usr/bin/env python3
"""Pull every message the user typed out of the Claude Code session records, oldest first.
usage: python3 extract_feedback.py [out.txt] [--grep word]
Session records live in ~/.claude/projects/<project>/*.jsonl (this container only; they vanish with it)."""
import glob, json, os, sys
out = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "/tmp/user_feedback.txt"
g = sys.argv[sys.argv.index("--grep") + 1].lower() if "--grep" in sys.argv else None
rows = []
for f in sorted(glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl")), key=os.path.getmtime):
    for line in open(f, errors="ignore"):
        try: d = json.loads(line)
        except Exception: continue
        if d.get("type") != "user": continue
        c = d.get("message", {}).get("content")
        t = c if isinstance(c, str) else " ".join(x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text")
        t = t.strip()
        if not t or t.startswith(("<", "Stop hook", "This session", "[Image", "[Request")): continue
        if g and g not in t.lower(): continue
        rows.append(f"[{d.get('timestamp', '')[:10]}] " + t.replace("\n", " "))
open(out, "w").write("\n".join(rows)); print(len(rows), "messages ->", out)
