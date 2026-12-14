#!/usr/bin/env python3
"""D3.6: what the sources do not give of a paradigm (S2.5, S9.2).

Usage: paradigm_extra.py messages        -> build/work/paradigm-extra/msgs/
       paradigm_extra.py validate        (for run_agents.py --check)
       paradigm_extra.py check-messages  -> build/work/paradigm-extra/check-msgs/
       paradigm_extra.py check-validate  (for run_agents.py --check)
       paradigm_extra.py collect         -> judgements/paradigm-extra.tsv

For every sense (judgements/wordings.tsv) of an adjective: whether it
declines, and whether it is restricted to predicative or to attributive
use. For every sense of a name: whether it is used with the article. A
worker answers (code/prompts/paradigm-extra.md), with what the extracts
state as a hint; a second worker is given the answers and reports the wrong
ones (paradigm-extra-check.md). `collect` writes one row per sense with both;
where the two differ, `final` is empty until
judgements/paradigm-extra-resolution.tsv (lemma, pos, sense, first, second,
reason) holds the decision.
"""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import patterns

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/paradigm-extra"
POSES = ("Adjektiv", "Eigenname")
HINT = ("indeclinable", "predicative", "attributive", "no-predicative-form",
        "only-predicative", "definite", "usually")


def hints():
    """{(lemma, pos): text} from the extracts."""
    lem = {r["lemma"] for r in csv.DictReader(
        open(BUILD / "word-lemmas.tsv"), delimiter="\t")}
    out = defaultdict(set)
    for line in open(BUILD / "items.jsonl"):
        it = json.loads(line)
        if not it["source"].endswith("kaikki") or it["title"] not in lem:
            continue
        d = json.loads(it["text"])
        pos = {"adj": "Adjektiv", "name": "Eigenname"}.get(d.get("pos"))
        if not pos:
            continue
        src = it["source"][:2]
        tags = set(d.get("tags", []))
        for s in d.get("senses", []):
            tags |= set(s.get("tags", []))
        for t in sorted(tags & set(HINT)):
            out[(it["title"], pos)].add(f"{src}: {t}")
        if pos == "Eigenname":
            for h in d.get("head_templates", []):
                if h.get("expansion"):
                    out[(it["title"], pos)].add(
                        f"{src}: {h['expansion'][:120]}")
    return out


def blocks(extra=None):
    hint = hints()
    units = []
    data = patterns.senses(POSES)
    for pos in POSES:
        for (lemma, p), ss in data.items():
            if p != pos:
                continue
            key = f"{lemma} | {pos}"
            lines = [f"## {key}"]
            if hint.get((lemma, pos)):
                lines.append("SOURCES: " + "; ".join(sorted(hint[(lemma,
                                                                  pos)])))
            for n, ws in ss.items():
                lines.append(f"{n}.")
                lines += ["  " + w[:200] for w in ws[:3]]
                if extra:
                    lines.append("  ANSWER: " + extra[(key, n)])
            units.append((pos, "\n".join(lines), [key, list(ss)]))
    return units


def messages():
    patterns.write_batches(WORK / "msgs", blocks(), lambda pos: (9000, 40))


def good(pos, f):
    if pos == "Adjektiv":
        return f[0] in ("yes", "no") and f[1] in ("both", "predicative",
                                                  "attributive")
    return f[0] in ("yes", "no")


def validate():
    got, err = patterns.read(open(os.environ["AGENT_REPLY"]).read(),
                             patterns.need_of(), 5)
    if err:
        sys.exit(err)
    for (key, n), f in got.items():
        if not good(key.split(" | ")[1], f):
            sys.exit(f"{key} {n}: answer not understood")


def first():
    out = {}
    for f in sorted((WORK / "msgs").glob("*.txt")):
        got, err = patterns.read(
            (WORK / "out" / f.name).read_text(),
            json.loads(f.with_suffix(".need").read_text()), 5)
        if err:
            sys.exit(f"{f.name}: {err}")
        out.update(got)
    return out


def check_messages():
    a = first()
    extra = {k: (f"declines {v[0]}; use {v[1]}"
                 if k[0].endswith("Adjektiv") else f"with article {v[0]}")
             for k, v in a.items()}
    patterns.write_batches(WORK / "check-msgs", blocks(extra),
                           lambda pos: (9000, 40))


def check_lines(text, need):
    want = {(k, n) for k, ns in need for n in ns}
    out = {}
    for line in text.splitlines():
        p = [x.strip() for x in line.split("\t")]
        if line.strip() == "no mistakes" or not line.strip():
            continue
        if len(p) < 5 or (p[0], p[1]) not in want or \
                not good(p[0].split(" | ")[1], p[2:]):
            return None, "line not understood: " + line[:80]
        out[(p[0], p[1])] = p[2:5]
    return out, None


def check_validate():
    _, err = check_lines(open(os.environ["AGENT_REPLY"]).read(),
                         patterns.need_of())
    if err:
        sys.exit(err)


def collect():
    a = first()
    second = {}
    for f in sorted((WORK / "check-msgs").glob("*.txt")):
        got, err = check_lines(
            (WORK / "check-out" / f.name).read_text(),
            json.loads(f.with_suffix(".need").read_text()))
        if err:
            sys.exit(f"{f.name}: {err}")
        second.update(got)
    res = {}
    rp = ROOT / "judgements/paradigm-extra-resolution.tsv"
    if rp.exists():
        for r in csv.DictReader(open(rp), delimiter="\t"):
            res[(f"{r['lemma']} | {r['pos']}", r["sense"])] = r
    out = ["lemma\tpos\tsense\tfirst\tsecond\tnote\tcheck\tcheck_first"
           "\tcheck_second\tcheck_reason\tfinal_first\tfinal_second"
           "\tfinal_reason"]
    n = 0
    for (key, s), f in a.items():
        lemma, pos = key.split(" | ")
        c = second.get((key, s))
        if c and (c[0], c[1] if pos == "Adjektiv" else "-") != \
                (f[0], f[1] if pos == "Adjektiv" else "-"):
            n += 1
            r = res.get((key, s))
            fin = [r["first"], r["second"], r["reason"]] if r else ["", "", ""]
            out.append("\t".join([lemma, pos, s, f[0], f[1], f[2], "differs",
                                  c[0], c[1], c[2]] + fin))
        else:
            out.append("\t".join([lemma, pos, s, f[0], f[1], f[2], "agree",
                                  "", "", "", f[0], f[1], ""]))
    (ROOT / "judgements/paradigm-extra.tsv").write_text("\n".join(out) + "\n")
    print(len(a), "senses,", n, "where the check differs,",
          sum(1 for k in res), "decided")


if __name__ == "__main__":
    fn = {"messages": messages, "validate": validate,
          "check-messages": check_messages, "check-validate": check_validate,
          "collect": collect}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if not fn:
        sys.exit(__doc__)
    fn()
