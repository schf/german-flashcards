#!/usr/bin/env python3
"""D6: which senses of each lexical unit are taught (S4.3, S4.4, S4.5).

Usage: sense_choice.py messages  -> build/work/sense-choice/msgs/
       sense_choice.py validate  (for run_agents.py --check)
       sense_choice.py collect   -> judgements/sense-choice.tsv

A worker is given all the lexical units of a lemma (build/lexical-units.tsv,
build/unit-senses.tsv) with the wordings of their senses
(judgements/wordings.tsv) and decides for each sense: out of scope (S4.3),
chosen, grouped under a chosen sense, or discarded (S4.4); it numbers the
chosen senses of the lemma by importance, which gives the order of the
chosen senses within a unit and the rank of the units (S4.5: by the first
chosen sense of each). Prompt: code/prompts/sense-choice.md. A sense is
labelled a, b, c, ... within its lemma; build/work/sense-choice/msgs/*.need
maps the labels to unit and sense.

judgements/sense-choice.tsv: `unit`, `lemma`, `pos`, `pattern`, `sense`,
`decision` (`sense out of scope`, `chosen`, `grouped`, `discarded`),
`group` (the sense number of the chosen sense that a grouped sense belongs
to), `rank` (of a chosen sense within its unit, from 1), `unit_rank` (of the
unit within its lemma, from 1; empty for a unit without chosen sense),
`importance` (the number the worker gave), `reason`.
"""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/sense-choice"
MAX_CHARS, MAX_LEMMAS = 9000, 12
LETTER = {"de": "D", "en": "E", "written": "W", "written-new": "W"}


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t"))


def label(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(97 + r) + s
    return s


def lemmas():
    """[(lemma, text, {label: (unit, sense)})] in the order of the word
    list."""
    src = {}
    for line in open(BUILD / "source-senses.jsonl"):
        r = json.loads(line)
        src[(r["entry"], r["sense"])] = r
    words = defaultdict(list)
    for r in tsv(ROOT / "judgements/wordings.tsv"):
        t = LETTER[r["origin"]] + " " + r["text"][:240]
        s = src.get((r["entry"], r["source_sense"]))
        if s and s["labels"]:
            t += "  {" + ", ".join(x[:40] for x in s["labels"][:6]) + "}"
        words[(r["lemma"], r["pos"], r["sense"])].append(t)
    members = defaultdict(list)
    for r in tsv(BUILD / "unit-senses.tsv"):
        members[r["unit"]].append((r["lemma"], r["pos"], r["sense"]))
    by = defaultdict(list)
    for u in tsv(BUILD / "lexical-units.tsv"):
        by[u["lemma"]].append(u)
    order = sorted(by, key=lambda l: min(int(u["n"] or 10**6) for u in by[l]))
    out = []
    for lemma in order:
        lines, need, i = [f"## {lemma}"], {}, 0
        for u in by[lemma]:
            head = f"UNIT {u['notation']}  ({u['pos']}"
            if u["paradigm"]:
                head += "; " + u["paradigm"]
            lines.append(head + ")")
            for k in members[u["unit"]]:
                lab = label(i)
                i += 1
                need[lab] = [u["unit"], k[2]]
                ws = words[k]
                # every source wording, and one written one if there is room
                show = [w for w in ws if w[0] != "W"][:4]
                show += [w for w in ws if w[0] == "W"][:max(1, 3 - len(show))]
                lines.append(f"  {lab}. " + show[0])
                lines += ["     " + w for w in show[1:]]
        out.append((lemma, "\n".join(lines), need))
    return out


def messages():
    out = WORK / "msgs"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    batch, size, n = [], 0, 0

    def flush():
        nonlocal batch, size, n
        if batch:
            n += 1
            (out / f"{n:04d}.txt").write_text(
                "\n\n".join(t for _, t, _ in batch) + "\n")
            (out / f"{n:04d}.need").write_text(json.dumps(
                {lemma: need for lemma, _, need in batch},
                ensure_ascii=False))
            batch, size = [], 0

    for lemma, text, need in lemmas():
        if batch and (size + len(text) > MAX_CHARS
                      or len(batch) >= MAX_LEMMAS):
            flush()
        batch.append((lemma, text, need))
        size += len(text)
    flush()
    print(n, "messages")


def parse(reply, need):
    """{lemma: {label: (decision, ref, reason)}}, or an error text."""
    got = defaultdict(dict)
    for line in reply.splitlines():
        if not line.strip():
            continue
        p = [x.strip() for x in line.split("\t")]
        if len(p) < 5:
            return None, "line not understood: " + line[:80]
        lemma, lab = p[0].removeprefix("## "), p[1].rstrip(".")
        if lemma not in need or lab not in need[lemma] or lab in got[lemma]:
            return None, "sense unknown or doubled: " + line[:60]
        if p[2] not in ("out", "chosen", "grouped", "discarded"):
            return None, "decision not understood: " + line[:60]
        got[lemma][lab] = (p[2], p[3], p[4])
    for lemma, labs in need.items():
        g = got[lemma]
        if set(g) != set(labs):
            return None, f"{lemma}: a sense has no line"
        chosen = {l: v for l, v in g.items() if v[0] == "chosen"}
        nums = sorted(v[1] for v in chosen.values())
        if nums != sorted(str(i) for i in range(1, len(chosen) + 1)):
            return None, f"{lemma}: the numbers of importance of the " \
                "chosen senses must be 1 to n, each once"
        per = defaultdict(list)
        for l, v in g.items():
            unit = labs[l][0]
            per[unit].append((l, v))
            if v[0] == "grouped":
                if v[1] not in chosen or labs[v[1]][0] != unit:
                    return None, f"{lemma} {l}: grouped under a sense that " \
                        "is not a chosen sense of the same unit"
        for unit, vs in per.items():
            ch = [v for _, v in vs if v[0] == "chosen"]
            rest = [v for _, v in vs if v[0] == "discarded"]
            if not ch and any(v[0] in ("grouped", "discarded")
                              for _, v in vs):
                return None, f"{lemma}: a unit has senses that are not " \
                    "out, and none is chosen"
            if rest and len(ch) < 3:
                return None, f"{lemma}: a sense is discarded although " \
                    "fewer than three senses of its unit are chosen"
    return got, None


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    need = json.loads(msg.with_suffix(".need").read_text())
    _, err = parse(open(os.environ["AGENT_REPLY"]).read(), need)
    if err:
        sys.exit(err)


def collect():
    units = {u["unit"]: u for u in tsv(BUILD / "lexical-units.tsv")}
    out = ["unit\tlemma\tpos\tpattern\tsense\tdecision\tgroup\trank"
           "\tunit_rank\timportance\treason"]
    c = defaultdict(int)
    for f in sorted((WORK / "msgs").glob("*.txt")):
        rf = WORK / "out" / f.name
        if not rf.exists():
            continue
        need = json.loads(f.with_suffix(".need").read_text())
        got, err = parse(rf.read_text(), need)
        if err:
            sys.exit(f"{rf}: {err}")
        for lemma, labs in need.items():
            g = got[lemma]
            first = {}                       # unit -> its chosen, by number
            for l, v in g.items():
                if v[0] == "chosen":
                    first.setdefault(labs[l][0], []).append((int(v[1]), l))
            for v in first.values():
                v.sort()
            urank = {u: i for i, u in enumerate(
                sorted(first, key=lambda u: first[u][0]), 1)}
            for l, (unit, sense) in labs.items():
                d, ref, why = g[l]
                u = units[unit]
                rank = group = imp = ""
                if d == "chosen":
                    imp = ref
                    rank = str([x for _, x in first[unit]].index(l) + 1)
                elif d == "grouped":
                    group = labs[ref][1]
                c[d] += 1
                out.append("\t".join([
                    unit, u["lemma"], u["pos"], u["pattern"], sense,
                    "sense out of scope" if d == "out" else d, group, rank,
                    str(urank.get(unit, "")), imp, why]))
    (ROOT / "judgements/sense-choice.tsv").write_text("\n".join(out) + "\n")
    print(dict(c))


if __name__ == "__main__":
    fn = {"messages": messages, "validate": validate,
          "collect": collect}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if not fn:
        sys.exit(__doc__)
    fn()
