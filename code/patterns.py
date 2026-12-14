#!/usr/bin/env python3
"""D3.6 / D4: the pattern of every sense (S2.4, notation of S2.9).

Usage: patterns.py prompts          -> build/work/patterns/{write,judge,decide}.md
       patterns.py messages [POS..] -> build/work/patterns/msgs/
       patterns.py validate         (for run_agents.py --check)
       patterns.py judge-messages   -> build/work/patterns/judge-msgs/
       patterns.py judge-validate   (for run_agents.py --check)
       patterns.py decide-messages  -> build/work/patterns/decide-msgs/
       patterns.py decide-validate  (for run_agents.py --check)
       patterns.py collect          -> judgements/patterns.tsv
       patterns.py join-messages    -> build/work/patterns/join-msgs/
       patterns.py join-validate    (for run_agents.py --check)
       patterns.py join-collect     -> judgements/pattern-frames.tsv

Patterns are written for the senses of judgements/wordings.tsv, for verbs,
nouns and adjectives; the other parts of speech in scope have the lemma
alone. A sense is shown by its wordings, with the labels and one example of
each source sense, so that what a source states about the grammar is used. A
second worker judges every pattern without being told where it comes from.
Where it calls a pattern wrong, a third worker at high effort decides. The
system prompts are put together from code/prompts/patterns-*.md; the
rules and the notation (patterns-rules.md) are the same text in all of them.

The patterns are written one sense at a time, so one construction of a lemma
comes out written in several ways (an object optional here and obligatory
there). `join-messages` gives every lemma that has more than one pattern to
a worker, which joins the patterns that are one construction
(patterns-join-head.md); judgements/pattern-frames.tsv then holds, for every
sense, its own pattern and the joined one. The lexical units of the
reference are built on the joined pattern (S9.2).
"""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/patterns"
P = ROOT / "code/prompts"
WITH_PATTERN = ("Verb", "Substantiv", "Adjektiv")
LIMIT = {"Verb": (7000, 8), "Substantiv": (7000, 25), "Adjektiv": (7000, 20)}
LETTER = {"de": "D", "en": "E", "written": "W", "written-new": "W"}


def prompts():
    WORK.mkdir(parents=True, exist_ok=True)
    rules = (P / "patterns-rules.md").read_text()
    for name, stem in (("write", "patterns"), ("judge", "patterns-judge"),
                       ("decide", "patterns-decide"),
                       ("join", "patterns-join")):
        (WORK / f"{name}.md").write_text(
            (P / f"{stem}-head.md").read_text() + rules
            + (P / f"{stem}-tail.md").read_text())


def senses(poses=WITH_PATTERN):
    """{(lemma, pos): {sense: [line of text]}} in the order of the table."""
    src = {}
    for line in open(BUILD / "source-senses.jsonl"):
        r = json.loads(line)
        src[(r["entry"], r["sense"])] = r
    out = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(open(ROOT / "judgements/wordings.tsv"),
                            delimiter="\t"):
        if r["pos"] not in poses:
            continue
        t = LETTER[r["origin"]] + " " + r["text"][:300]
        s = src.get((r["entry"], r["source_sense"]))
        if s:
            if s.get("heading"):
                t += f"  (under the heading “{s['heading'][:80]}”)"
            if s["labels"]:
                t += "  {" + ", ".join(x[:60] for x in s["labels"][:6]) + "}"
            if s["examples"]:
                t += "  ex: " + s["examples"][0][:140]
        out[(r["lemma"], r["pos"])][r["sense"]].append(t)
    return out


def block(lemma, pos, ss, extra=None):
    lines = [f"## {lemma} | {pos}"]
    for n, ws in ss.items():
        lines.append(f"{n}.")
        lines += ["  " + w for w in ws]
        if extra:
            lines.append("  PATTERN: " + extra[(f"{lemma} | {pos}", n)])
    return "\n".join(lines)


def write_batches(out, units, limit):
    """units: [(pos, text, need)]; one message holds one part of speech."""
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    n = 0
    batch, size, cur = [], 0, None

    def flush():
        nonlocal batch, size, n
        if batch:
            n += 1
            (out / f"{n:04d}.txt").write_text(
                "\n\n".join(b for b, _ in batch) + "\n")
            (out / f"{n:04d}.need").write_text(json.dumps(
                [nd for _, nd in batch], ensure_ascii=False))
            batch, size = [], 0

    for pos, text, need in units:
        chars, most = limit(pos)
        if batch and (pos != cur or size + len(text) > chars
                      or len(batch) >= most):
            flush()
        cur = pos
        batch.append((text, need))
        size += len(text)
    flush()
    print(n, "messages in", out.name)


def messages(poses):
    units = []
    data = senses(poses)
    for pos in poses:
        for (lemma, p), ss in data.items():
            if p == pos:
                units.append((pos, block(lemma, pos, ss),
                              [f"{lemma} | {pos}", list(ss)]))
    write_batches(WORK / "msgs", units, lambda pos: LIMIT[pos])


def read(reply, need, fields):
    """{(key, sense): [fields after the second]}, or an error text."""
    want = {(k, n) for k, ns in need for n in ns}
    got = {}
    for line in reply.splitlines():
        p = [x.strip() for x in line.split("\t")]
        if len(p) < fields:
            if line.strip():
                return None, "line not understood: " + line[:80]
            continue
        key = (p[0], p[1])
        if key not in want or key in got:
            return None, "sense unknown or doubled: " + line[:80]
        got[key] = p[2:]
    if len(got) != len(want):
        miss = sorted(want - set(got))[0]
        return None, f"no line for {miss[0]} {miss[1]}"
    return got, None


def need_of():
    msg = Path(os.environ["AGENT_MESSAGE"])
    return json.loads(msg.with_suffix(".need").read_text())


def validate():
    got, err = read(open(os.environ["AGENT_REPLY"]).read(), need_of(), 4)
    if err:
        sys.exit(err)
    for (key, n), f in got.items():
        lemma = key.split(" | ")[0]
        for v in f[0].split(" | "):
            if lemma not in v:
                sys.exit(f"{key} {n}: a variant does not hold the lemma")


def judge_validate():
    got, err = read(open(os.environ["AGENT_REPLY"]).read(), need_of(), 4)
    if err:
        sys.exit(err)
    for k, f in got.items():
        if f[0] not in ("ok", "wrong") or (f[0] == "wrong"
                                           and " ;; " not in f[1]):
            sys.exit(f"{k}: verdict not understood")


def answers(sub, src, fields):
    out = {}
    for f in sorted((WORK / src).glob("*.txt")):
        rf = WORK / sub / f.name
        if not rf.exists():
            continue
        got, err = read(rf.read_text(),
                        json.loads(f.with_suffix(".need").read_text()),
                        fields)
        if err:
            sys.exit(f"{rf}: {err}")
        out.update(got)
    return out


def judge_messages():
    first = answers("out", "msgs", 4)
    extra = {k: v[0] for k, v in first.items()}
    data = senses()
    units = []
    for (lemma, pos), ss in data.items():
        key = f"{lemma} | {pos}"
        if all((key, n) in extra for n in ss):
            units.append((pos, block(lemma, pos, ss, extra),
                          [key, list(ss)]))
    units.sort(key=lambda u: WITH_PATTERN.index(u[0]))
    write_batches(WORK / "judge-msgs", units, lambda pos: LIMIT[pos])


def decide_messages():
    first = answers("out", "msgs", 4)
    judge = answers("judge-out", "judge-msgs", 4)
    data = senses()
    units = []
    for (key, n), v in judge.items():
        if v[0] != "wrong":
            continue
        lemma, pos = key.split(" | ")
        second, why = v[1].split(" ;; ", 1)
        text = "\n".join(
            [f"## {key} | {n}"] + ["  " + w for w in data[(lemma, pos)][n]]
            + [f"FIRST: {first[(key, n)][0]}",
               f"SECOND: {second.strip()} ;; {why.strip()}"])
        units.append(("x", text, [f"{key} | {n}", ["-"]]))
    write_batches(WORK / "decide-msgs", units, lambda pos: (9000, 12))
    print(len(units), "of", len(judge), "patterns called wrong")


def decided():
    out = {}
    for f in sorted((WORK / "decide-msgs").glob("*.txt")):
        rf = WORK / "decide-out" / f.name
        if not rf.exists():
            continue
        for line in rf.read_text().splitlines():
            p = [x.strip() for x in line.split("\t")]
            if len(p) >= 3:
                k = p[0].rsplit(" | ", 1)
                out[(k[0], k[1])] = (p[1], p[2])
    return out


def decide_validate():
    want = {k for k, _ in need_of()}
    got = set()
    for line in open(os.environ["AGENT_REPLY"]).read().splitlines():
        p = [x.strip() for x in line.split("\t")]
        if len(p) >= 3 and p[0] in want:
            lemma = p[0].split(" | ")[0]
            if any(lemma not in v for v in p[1].split(" | ")):
                sys.exit(p[0] + ": a variant does not hold the lemma")
            got.add(p[0])
    if got != want:
        sys.exit("no line for " + sorted(want - got)[0])


def collect():
    first = answers("out", "msgs", 4)
    judge = answers("judge-out", "judge-msgs", 4)
    dec = decided()
    out = ["lemma\tpos\tsense\tpattern\tfirst\tnote\tjudge\tjudge_pattern"
           "\tjudge_reason\tdecide_reason"]
    c = defaultdict(int)
    for (key, n), f in first.items():
        lemma, pos = key.split(" | ")
        j = judge.get((key, n), ["", ""])
        jp, jr = ("", "")
        final, dr = f[0], ""
        if j[0] == "wrong":
            jp, jr = [x.strip() for x in j[1].split(" ;; ", 1)]
            if (key, n) in dec:
                final, dr = dec[(key, n)]
            else:
                final, dr = "", "not decided yet"
        c[j[0] or "not judged"] += 1
        if j[0] == "wrong" and final:
            c["decided: first" if final == f[0] else
              "decided: second" if final == jp else "decided: third"] += 1
        out.append("\t".join([lemma, pos, n, final, f[0], f[1], j[0], jp,
                              jr, dr]))
    (ROOT / "judgements/patterns.tsv").write_text("\n".join(out) + "\n")
    print(dict(c))


def final_patterns():
    return {(r["lemma"], r["pos"], r["sense"]): r["pattern"]
            for r in csv.DictReader(open(ROOT / "judgements/patterns.tsv"),
                                    delimiter="\t")}


def norm(p):
    return " | ".join(sorted(x.strip() for x in p.split(" | ")))


def join_messages():
    prompts()
    fin = final_patterns()
    if not all(fin.values()):
        sys.exit("a pattern is not decided yet")
    data = senses()
    units = []
    for (lemma, pos), ss in data.items():
        if len({norm(fin[(lemma, pos, n)]) for n in ss}) < 2:
            continue
        key = f"{lemma} | {pos}"
        short = {n: ws[:3] for n, ws in ss.items()}
        extra = {(key, n): fin[(lemma, pos, n)] for n in ss}
        units.append((pos, block(lemma, pos, short, extra), [key, list(ss)]))
    units.sort(key=lambda u: WITH_PATTERN.index(u[0]))
    write_batches(WORK / "join-msgs", units, lambda pos: (6000, 10))


def join_validate():
    got, err = read(open(os.environ["AGENT_REPLY"]).read(), need_of(), 3)
    if err:
        sys.exit(err)
    for (key, n), f in got.items():
        lemma = key.split(" | ")[0]
        if any(lemma not in v for v in f[0].split(" | ")):
            sys.exit(f"{key} {n}: a variant does not hold the lemma")


def join_collect():
    fin = final_patterns()
    got = answers("join-out", "join-msgs", 3)
    out = ["lemma\tpos\tsense\tpattern\tframe"]
    before, after = defaultdict(set), defaultdict(set)
    for (lemma, pos, n), p in fin.items():
        f = got.get((f"{lemma} | {pos}", n), [p])[0]
        out.append("\t".join([lemma, pos, n, p, f]))
        before[pos].add((lemma, norm(p)))
        after[pos].add((lemma, norm(f)))
    (ROOT / "judgements/pattern-frames.tsv").write_text("\n".join(out) + "\n")
    for pos in before:
        print(pos, len(before[pos]), "patterns ->", len(after[pos]))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "messages":
        messages(tuple(sys.argv[2:]) or WITH_PATTERN)
    else:
        fn = {"prompts": prompts, "validate": validate,
              "judge-messages": judge_messages,
              "judge-validate": judge_validate,
              "decide-messages": decide_messages,
              "decide-validate": decide_validate,
              "collect": collect, "join-messages": join_messages,
              "join-validate": join_validate,
              "join-collect": join_collect}.get(cmd)
        if not fn:
            sys.exit(__doc__)
        fn()
