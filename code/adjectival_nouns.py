#!/usr/bin/env python3
"""D3.6: the nouns of the adjectival class.

Usage: adjectival_nouns.py candidates -> build/work/adjectival/msgs/all.txt
       adjectival_nouns.py collect    -> judgements/adjectival-nouns.tsv

The candidates are the noun lemmas that end in -e, -er or -es
(build/paradigm-facts.tsv). One worker names the adjectival ones (prompt:
code/prompts/adjectival.md); a second one is given the candidates and that
answer and reports mistakes (code/prompts/adjectival-check.md; its message
is the candidates, a line `----`, and the first answer). `collect` writes
one row per noun: the title of the entry, the lemma as S2.2 writes it (the
form after the definite article), the forms, the note, and what the check
said.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build/work/adjectival"

if sys.argv[1:] == ["candidates"]:
    rows = csv.DictReader(open(ROOT / "build/paradigm-facts.tsv"),
                          delimiter="\t")
    c = sorted({r["lemma"] for r in rows if r["pos"] == "Substantiv"
                and re.search(r"(e|er|es)$", r["lemma"])})
    (WORK / "msgs").mkdir(parents=True, exist_ok=True)
    (WORK / "msgs/all.txt").write_text("\n".join(c) + "\n")
    print(len(c), "candidates")
elif sys.argv[1:] == ["collect"]:
    check = {}
    for line in (WORK / "check-out/all.txt").read_text().splitlines():
        p = line.split("\t")
        if len(p) >= 3:
            check[p[0]] = p[1] + ": " + p[2]
    out = ["title\tlemma\tforms\tnote\tcheck"]
    for line in (WORK / "out/all.txt").read_text().splitlines():
        p = line.split("\t")
        if len(p) < 3:
            continue
        lemma = re.sub(r"e[rs]$", "e", p[0])
        out.append("\t".join([p[0], lemma, p[1], p[2],
                              check.pop(p[0], "agree")]))
    for k, v in check.items():
        out.append("\t".join([k, "", "", "", v]))
    (ROOT / "judgements/adjectival-nouns.tsv").write_text(
        "\n".join(out) + "\n")
    print(len(out) - 1, "rows")
else:
    sys.exit(__doc__)
