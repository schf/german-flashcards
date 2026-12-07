#!/usr/bin/env python3
"""Print lines of an item's text that match a pattern, and of its parse.
Usage: show.py ITEM REGEX [CONTEXT]"""
import json, re, sys
want, pat = sys.argv[1], re.compile(sys.argv[2])
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
B = __import__("pathlib").Path(__file__).resolve().parents[1] / "build"
for f in ("items.jsonl", "parsed.jsonl"):
    for line in open(B / f):
        if '"item": "%s"' % want in line[:300]:
            d = json.loads(line)
            if f == "items.jsonl":
                ls = d["text"].split("\n")
                for i, l in enumerate(ls):
                    if pat.search(l):
                        print("I>", "\n   ".join(x[:400] for x in ls[max(0, i-ctx):i+ctx+1]))
            else:
                s = json.dumps(d["entries"], ensure_ascii=False)
                for m in pat.finditer(s):
                    print("P>", s[max(0, m.start()-150):m.end()+150])
            break
