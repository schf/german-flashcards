#!/usr/bin/env python3
"""Write the messages for a second opinion on the kaikki findings of round 1.

Each message holds kaikki items (the whole line, left-out keys included; only
the translations into other languages than English are cut), what was parsed
from each, and the findings of the round 1 workers on it, numbered F0001...
Output: build/check/review/msgs/NNNN.txt, NNNN.items (the finding numbers), and
build/check/review/findings.tsv (number, item, finding)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
sys.path.insert(0, str(ROOT / "code"))
from make_check import item_text  # noqa: E402

LIMIT = 100_000
NO_KIND = re.compile(r"^(—|-|–|\?|n/a|none|\(.*\)|no finding|not reported|"
                     r"ok|)$", re.I)
NO_MISS = re.compile(r"no miss|not a miss|not missing|no finding|is kept|"
                     r"are kept|present[;.,)]|\bfine\b|withdrawn|no loss|"
                     r"not reportable|kein verlust|consistent", re.I)
found = {}
for f in sorted((BUILD / "check/round1/out").glob("*kaikki*.txt")):
    for line in f.read_text().splitlines():
        p = [x.strip() for x in line.split("\t")]
        if len(p) < 3 or p[1] == "OK" or "kaikki:" not in p[0]:
            continue
        kind = (p[4] if len(p) > 4 else "?").lower()
        if NO_KIND.match(kind) or NO_MISS.search(line):
            continue
        found.setdefault(p[0], []).append(" | ".join(p[1:]))
parsed = {}
for line in open(BUILD / "parsed.jsonl"):
    p = json.loads(line)
    if p["item"] in found:
        parsed[p["item"]] = json.dumps(p["entries"], ensure_ascii=False,
                                       separators=(",", ":"))
out = BUILD / "check/review/msgs"
out.mkdir(parents=True, exist_ok=True)
packs, n, table = [], 0, []
for line in open(BUILD / "items.jsonl"):
    item = json.loads(line)
    if item["item"] not in found or item["item"] not in parsed:
        continue
    ids = []
    fl = []
    for x in found[item["item"]]:
        n += 1
        ids.append(f"F{n:04d}")
        fl.append(f"F{n:04d}\t{x}")
        table.append(f"F{n:04d}\t{item['item']}\t{x}")
    block = (f"=== ITEM {item['item']} ===\n{item_text(item)}\n"
             f"=== PARSED {item['item']} ===\n{parsed[item['item']]}\n"
             f"=== FINDINGS {item['item']} ===\n" + "\n".join(fl) + "\n")
    if packs and packs[-1][2] + len(block) <= LIMIT:
        packs[-1][0] += ids
        packs[-1][1].append(block)
        packs[-1][2] += len(block)
    else:
        packs.append([ids, [block], len(block)])
for i, (ids, blocks, size) in enumerate(packs):
    (out / f"{i:04d}.txt").write_text("\n".join(blocks))
    (out / f"{i:04d}.items").write_text("\n".join(ids) + "\n")
(out.parent / "findings.tsv").write_text("\n".join(table) + "\n")
print(len(found), "items,", n, "findings,", len(packs), "messages,",
      sum(p[2] for p in packs), "characters")
