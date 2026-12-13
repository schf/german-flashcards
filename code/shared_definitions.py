#!/usr/bin/env python3
"""One definition for a group of synonyms where no member's own definition
can be shared (S5.4).

    python3 code/shared_definitions.py messages N
                                        -> build/work/alt-def-shared/rN/
    python3 code/shared_definitions.py validate  (for the runner)
    python3 code/shared_definitions.py collect
        -> judgements/synonym-shared-definitions.tsv

`messages` writes a block for every group of judgements/synonym-groups.tsv
that has no shared definition, with what a program found wrong in earlier
replies. `collect` takes for each group the first definition of the replies
that passes the mechanical check: only words of simple German, at most 15
words, no digit, no lemma or stem of a member. `code/definitions.py collect`
then uses the table.
"""
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

import definitions as D

ROOT = Path(__file__).resolve().parents[1]
W = ROOT / "build/work/alt-def-shared"
J = ROOT / "judgements"
TABLE = J / "synonym-shared-definitions.tsv"
PER = 12


def groups():
    """[(members, [chosen sense])] of the groups without a shared
    definition."""
    cs = {c["key"]: c for c in D.chosen()}
    by = defaultdict(list)
    for r in D.tsv(J / "synonym-groups.tsv"):
        by[r["group"]].append(r)
    return [(" ;; ".join(r["key"] for r in rs),
             [dict(cs[r["key"]], own=r["definition"]) for r in rs])
            for rs in by.values() if not rs[0]["shared_definition"]]


def problem(members, d, vocab, own):
    n = len(D.WORD.findall(d))
    if n > 15:
        return f"{n} words; the limit is 15"
    if re.search(r"\d", d):
        return "a digit"
    bad = D.outside(d, vocab)
    if bad:
        return "words that are not in the list: " + ", ".join(bad)
    for c in members:
        if D.own_problem(c, d, own):
            st = D.same_stem(c["unit"]["lemma"], c["unit"]["pos"], d)
            return f"uses {c['unit']['lemma']} or a word on its stem" + (
                ": " + ", ".join(st) if st else "")
    return ""


def candidates():
    """{group key: [definition]} from every round of replies, in order."""
    out = defaultdict(list)
    for rd in sorted(W.glob("r[0-9]*"), key=lambda p: int(p.name[1:])):
        for f in sorted((rd / "msgs").glob("*.txt")):
            rf = rd / "out" / f.name
            if not rf.exists():
                continue
            need = json.loads(f.with_suffix(".need").read_text())
            for line in rf.read_text().splitlines():
                p = [x.strip() for x in line.split("\t")]
                if len(p) == 2 and p[0].removeprefix("## ") in need:
                    out[need[p[0].removeprefix("## ")]].append(p[1])
    return out


def messages(n):
    vocab, own = D.vocabulary()
    cand = candidates()
    blocks = []
    for key, members in groups():
        if any(not problem(members, d, vocab, own) for d in cand[key]):
            continue
        t = [f"{c['unit']['lemma']} ({c['unit']['pos']}): "
             f"{D.first_en(c['words'])[:120]} — {c['own']}" for c in members]
        t += [f"REJECTED: {d} — {problem(members, d, vocab, own)}"
              for d in dict.fromkeys(cand[key])]
        blocks.append((key, t))
    out = W / f"r{n}/msgs"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    D.prompt()
    lst = (D.WORK / "write.md").read_text().split("## The list\n", 1)[1]
    (W / "system.md").write_text(
        (ROOT / "code/prompts/shared-definition.md").read_text() + lst)
    for k in range(0, len(blocks), PER):
        part = blocks[k:k + PER]
        name = f"{k // PER + 1:04d}"
        (out / f"{name}.txt").write_text("\n\n".join(
            "\n".join([f"## {i}"] + t) for i, (_, t) in enumerate(part, 1))
            + "\n")
        (out / f"{name}.need").write_text(json.dumps(
            {str(i): key for i, (key, _) in enumerate(part, 1)},
            ensure_ascii=False))
    print(len(blocks), "groups,", -(-len(blocks) // PER), "messages")


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    need = json.loads(msg.with_suffix(".need").read_text())
    got = defaultdict(int)
    for line in open(os.environ["AGENT_REPLY"]).read().splitlines():
        if not line.strip():
            continue
        p = [x.strip() for x in line.split("\t")]
        if len(p) != 2 or p[0].removeprefix("## ") not in need or not p[1]:
            sys.exit("line not understood: " + line[:80])
        got[p[0].removeprefix("## ")] += 1
    if set(got) != set(need):
        sys.exit("a block has no line")


def collect():
    vocab, own = D.vocabulary()
    cand = candidates()
    rows, left = [], 0
    for key, members in groups():
        d = next((d for d in cand[key]
                  if not problem(members, d, vocab, own)), "")
        if d:
            rows.append(f"{key}\t{d}")
        else:
            left += 1
    old = [l for l in TABLE.read_text().splitlines()[1:]] \
        if TABLE.exists() else []
    keep = [l for l in old if l.split("\t")[0] not in
            {r.split("\t")[0] for r in rows}]
    TABLE.write_text("\n".join(["members\tdefinition"] + keep + rows) + "\n")
    print(len(rows), "groups given a definition,", left, "left")


if __name__ == "__main__":
    cmd = sys.argv[1:]
    if cmd[0] == "messages":
        messages(int(cmd[1]))
    else:
        {"validate": validate, "collect": collect}[cmd[0]]()
