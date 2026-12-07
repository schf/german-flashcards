#!/usr/bin/env python3
"""D4: decide the paradigm values that the sources leave unsettled.

Usage: sense_paradigm_judge.py messages        -> build/work/sense-paradigm/msgs/
       sense_paradigm_judge.py validate        (for run_agents.py --check)
       sense_paradigm_judge.py check-messages  -> .../check-msgs/
       sense_paradigm_judge.py check-validate  (for run_agents.py --check)
       sense_paradigm_judge.py collect         -> judgements/sense-paradigms.tsv

For every lemma of build/paradigm-candidates.tsv, a worker decides the
listed properties for each sense that data/sense-forms/ does not settle
(system prompt: build/work/sense-paradigm/write.md, made from
code/prompts/sense-paradigm.md and sense-paradigm-rules.md). A second worker
is given the answers and reports the wrong ones (check.md, from
sense-paradigm-check.md). `collect` writes one row per answer; where the
second worker differs, `final` is empty until
judgements/sense-paradigms-resolution.tsv (`lemma`, `pos`, `sense`,
`property`, `values`, `reason`) holds the decision.
"""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import patterns  # noqa: E402
import sense_paradigms as sp  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build/work/sense-paradigm"
P = ROOT / "code/prompts"
LIMIT = (9000, 10)


def prompts():
    WORK.mkdir(parents=True, exist_ok=True)
    rules = (P / "sense-paradigm-rules.md").read_text()
    for name, stem in (("write", "sense-paradigm"),
                       ("check", "sense-paradigm-check")):
        (WORK / f"{name}.md").write_text(
            (P / f"{stem}.md").read_text().replace("__RULES__\n", rules))


def blocks(extra=None):
    table, cand = sp.compute()
    facts = sp.entry_facts()
    words = patterns.senses(tuple(sp.PROPS))
    srcs = sp.senses()
    units = []
    for (lemma, pos), why in cand.items():
        key = f"{lemma} | {pos}"
        lines = [f"## {key}"]
        ents = sorted({e for ss in srcs[(lemma, pos)].values()
                       for e, _ in ss})
        for e in ents:
            if e in facts:
                lines.append(f"ENTRY {e}: " + "; ".join(
                    f"{p} {facts[e][p] or '(nothing)'}" for p in why))
        asked = []
        for n, ws in words[(lemma, pos)].items():
            es = sorted({e for e, _ in srcs[(lemma, pos)][n]})
            lines.append(f"{n}. (from {', '.join(es) or 'no entry'})")
            lines += ["  " + w[:220] for w in ws[:3]]
            for p in why:
                vals, frm = table[(lemma, pos, n, p)]
                if frm == "data":
                    lines.append(f"  FIXED {p}: " + (" | ".join(vals) or "-"))
                else:
                    a = f"  ASK {p}"
                    if extra:
                        a += "  ANSWER: " + extra[(key, f"{n}:{p}")]
                    lines.append(a)
                    asked.append(f"{n}:{p}")
        if asked:
            units.append((pos, "\n".join(lines), [key, asked]))
    return units


def messages():
    prompts()
    patterns.write_batches(WORK / "msgs", blocks(), lambda pos: LIMIT)


def lines_of(text, need, allow_none):
    want = {(k, n) for k, ns in need for n in ns}
    got = {}
    for line in text.splitlines():
        if not line.strip() or (allow_none and line.strip() == "no mistakes"):
            continue
        p = [x.strip() for x in line.split("\t")]
        if len(p) < 5 or (p[0], f"{p[1]}:{p[2]}") not in want or not p[3]:
            return None, "line not understood: " + line[:80]
        got[(p[0], f"{p[1]}:{p[2]}")] = (p[3], p[4])
    if not allow_none and len(got) != len(want):
        m = sorted(want - set(got))[0]
        return None, f"no line for {m[0]} {m[1]}"
    return got, None


def validate(allow_none=False):
    _, err = lines_of(open(os.environ["AGENT_REPLY"]).read(),
                      patterns.need_of(), allow_none)
    if err:
        sys.exit(err)


def answers(sub, src, allow_none):
    out = {}
    for f in sorted((WORK / src).glob("*.txt")):
        got, err = lines_of((WORK / sub / f.name).read_text(),
                            json.loads(f.with_suffix(".need").read_text()),
                            allow_none)
        if err:
            sys.exit(f"{sub}/{f.name}: {err}")
        out.update(got)
    return out


def check_messages():
    a = answers("out", "msgs", False)
    patterns.write_batches(WORK / "check-msgs",
                           blocks({k: v[0] for k, v in a.items()}),
                           lambda pos: LIMIT)


def norm(v):
    return sorted(x.strip() for x in v.split(" | ") if x.strip() != "-")


def collect():
    a = answers("out", "msgs", False)
    c = answers("check-out", "check-msgs", True)
    res = {}
    rp = ROOT / "judgements/sense-paradigms-resolution.tsv"
    if rp.exists():
        for r in csv.DictReader(open(rp), delimiter="\t"):
            res[(f"{r['lemma']} | {r['pos']}",
                 f"{r['sense']}:{r['property']}")] = r
    out = ["lemma\tpos\tsense\tproperty\tfirst\treason\tcheck\tcheck_reason"
           "\tfinal\tfinal_reason"]
    n = open_ = 0
    for (key, sp_), (v, why) in a.items():
        lemma, pos = key.split(" | ")
        s, p = sp_.split(":")
        ch = c.get((key, sp_))
        if ch and norm(ch[0]) != norm(v):
            n += 1
            r = res.get((key, sp_))
            if not r:
                open_ += 1
            out.append("\t".join([lemma, pos, s, p, v, why, ch[0], ch[1],
                                  r["values"] if r else "",
                                  r["reason"] if r else ""]))
        else:
            out.append("\t".join([lemma, pos, s, p, v, why, "agree", "", v,
                                  ""]))
    (ROOT / "judgements/sense-paradigms.tsv").write_text(
        "\n".join(out) + "\n")
    print(len(a), "answers,", n, "where the check differs,", open_,
          "not decided")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = {"messages": messages, "validate": validate,
          "check-messages": check_messages,
          "check-validate": lambda: validate(True),
          "collect": collect}.get(cmd)
    if not fn:
        sys.exit(__doc__)
    fn()
