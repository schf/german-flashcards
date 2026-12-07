#!/usr/bin/env python3
"""For run_agents.py --check: the reply must have, for every label of the
message, exactly one line that starts with the label and a tab, and at least
MIN fields (default 3)."""
import os
import sys

need = int(sys.argv[1]) if len(sys.argv) > 1 else 3
want = [x.strip() for x in
        open(os.path.splitext(os.environ["AGENT_MESSAGE"])[0] + ".items")
        if x.strip()]
got = {}
for line in open(os.environ["AGENT_REPLY"]).read().splitlines():
    p = line.split("\t")
    if len(p) >= need:
        got[p[0].strip()] = got.get(p[0].strip(), 0) + 1
bad = [w for w in want if got.get(w) != 1]
if bad:
    sys.exit("lines missing or doubled: " + ", ".join(bad[:10]))
