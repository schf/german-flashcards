#!/usr/bin/env python3
"""A strong reader guesses the lemma from the text on the card.

    python3 code/guess_strong.py messages   -> build/work/def-guess-strong/
    python3 code/guess_strong.py validate   (for the runner)
    python3 code/guess_strong.py collect    -> judgements/guess-strong.tsv

Each distinct definition text of the deck is given once, in a mixed order,
with the list of all lemmas. The reader names three lemmas, the most likely
first. A text shared by a group of synonyms is right when any member is
named.
"""
import csv
import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W = ROOT / "build/work/def-guess-strong"
J = ROOT / "judgements"
PER = 60


def items():
    by = defaultdict(list)
    for r in csv.DictReader(open(J / "definitions.tsv"), delimiter="\t",
                            quoting=csv.QUOTE_NONE):
        by[r["definition"]].append(r)
    return sorted(by.items(),
                  key=lambda x: hashlib.md5(x[0].encode()).hexdigest()), by


def messages():
    its, _ = items()
    lemmas = sorted({r["lemma"] for _, rs in its for r in rs})
    (W / "msgs").mkdir(parents=True, exist_ok=True)
    for old in (W / "msgs").glob("*"):
        old.unlink()
    (W / "system.md").write_text(
        (ROOT / "code/prompts/def-guess.md").read_text()
        + ", ".join(lemmas) + "\n")
    for k in range(0, len(its), PER):
        part = its[k:k + PER]
        name = f"{k // PER + 1:04d}"
        (W / "msgs" / f"{name}.txt").write_text("".join(
            f"{k + i}\t{d}\n" for i, (d, _) in enumerate(part, 1)))
        (W / "msgs" / f"{name}.need").write_text(json.dumps(
            [[str(k + i), d] for i, (d, _) in enumerate(part, 1)],
            ensure_ascii=False))
    print(len(its), "texts,", -(-len(its) // PER), "messages")


def rows(text):
    return [p for p in ([x.strip() for x in l.split("\t")]
                        for l in text.splitlines() if l.strip())
            if len(p) == 4]


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    need = {n for n, _ in json.loads(msg.with_suffix(".need").read_text())}
    text = open(os.environ["AGENT_REPLY"]).read()
    got = [p[0] for p in rows(text)]
    if set(got) != need or len(got) != len(need):
        sys.exit("lines missing, doubled or not understood")


def collect():
    _, by = items()
    out, c = [], defaultdict(int)
    for f in sorted((W / "msgs").glob("*.txt")):
        rf = W / "out" / f.name
        if not rf.exists():
            continue
        need = dict(json.loads(f.with_suffix(".need").read_text()))
        for p in rows(rf.read_text()):
            d = need.get(p[0])
            if d not in by:
                continue
            lemmas = list(dict.fromkeys(r["lemma"] for r in by[d]))
            place = next((i for i, g in enumerate(p[1:4], 1)
                          if g in lemmas), 0)
            c[place] += 1
            out.append([" / ".join(lemmas), d, str(place or "-"),
                        ", ".join(p[1:4])])
    with open(J / "guess-strong.tsv", "w") as f:
        f.write("lemmas\tdefinition\tplace\tguesses\n")
        f.writelines("\t".join(r) + "\n" for r in out)
    print("texts read:", len(out), "first guess:", c[1], "second:", c[2],
          "third:", c[3], "not among three:", c[0])


if __name__ == "__main__":
    {"messages": messages, "validate": validate,
     "collect": collect}[sys.argv[1]]()
