#!/usr/bin/env python3
"""D3.3: collect the replies of the rounds into
judgements/word-info-check.tsv, from build/check/roundR/out/
(round, word, item, finding) and print the kinds of finding per source.

A line that a worker wrote as a finding while saying in it that nothing is
missing ("no miss", "is kept", a kind such as "none" or "n/a") is counted as
withdrawn and left out of the table.

Usage: collect_check.py ROUND [ROUND ...]"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"

words_of = {}
for line in open(BUILD / "items.jsonl"):
    it = json.loads(line)
    words_of[it["item"]] = [w["word"] for w in it["words"]]
NO_KIND = re.compile(r"^(—|-|–|\?|n/a|none|\(.*\)|no finding|not reported|"
                     r"ok|)$", re.I)
NO_MISS = re.compile(r"no miss|not a miss|not missing|no finding|is kept|"
                     r"are kept|present[;.,)]|\bfine\b|withdrawn|no loss|"
                     r"not reportable|kein verlust|consistent", re.I)
rows = []
stats = defaultdict(Counter)
kinds = defaultdict(Counter)
example = {}
for rnd in sys.argv[1:]:
    for f in sorted((BUILD / "check" / f"round{rnd}" / "out").glob("*.txt")):
        for line in f.read_text().splitlines():
            p = [x.strip() for x in line.split("\t")]
            if len(p) < 2 or p[0] not in words_of:
                if line.strip():
                    stats[rnd]["lines not understood"] += 1
                continue
            src = p[0].split(":")[0]
            if p[1] == "OK":
                stats[rnd][f"{src} items OK"] += 1
                continue
            kind = (p[4] if len(p) > 4 else "?").lower()
            if NO_KIND.match(kind) or NO_MISS.search(line):
                stats[rnd][f"{src} withdrawn lines"] += 1
                continue
            stats[rnd][f"{src} findings"] += 1
            kinds[(rnd, src)][kind] += 1
            example.setdefault((rnd, src, kind), " | ".join(p[:4])[:260])
            for w in words_of[p[0]] or [""]:
                rows.append((rnd, w, p[0], " | ".join(p[1:])))
with open(ROOT / "judgements/word-info-check.tsv", "w") as out:
    out.write("round\tword\titem\tfinding\n")
    for r in rows:
        out.write("\t".join(r) + "\n")
for rnd in stats:
    print("round", rnd, dict(sorted(stats[rnd].items())))
for (rnd, src), c in sorted(kinds.items()):
    print(f"\n## round {rnd} {src}: {sum(c.values())} findings, "
          f"{len(c)} kinds")
    for k, n in c.most_common():
        print(f"{n}\t{k}\t{example[(rnd, src, k)]}")
