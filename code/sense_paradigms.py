#!/usr/bin/env python3
"""D4: the values of the compared properties (S2.5, S9.2) for every sense.

Usage: sense_paradigms.py table  -> build/sense-paradigms.tsv,
                                    build/paradigm-candidates.tsv

A sense (judgements/wordings.tsv) collects the forms that its source senses
allow (S9.2). A source sense has the forms that data/sense-forms/ assigns to
it (where one source sense of a sense has such forms, they are the forms of
the sense) and, for every other property, the forms of its entry
(build/paradigm-facts.tsv) without the values that the extract marks as
rare, dated or regional; a word without entry has the forms written for it
(judgements/no-entry-words.jsonl). An empty value of one source sense says
nothing when another source sense of the sense has a value.

build/sense-paradigms.tsv has one row per sense and property: `lemma`,
`pos`, `sense`, `property`, `values` (joined by ` | `), `from` (`data` when
a row of sense-forms.tsv gave it, `entry` otherwise). The extracts disagree
with each other and are not complete, so the senses of one lemma can come
out with different values only because one of them has a wording from one
extract alone. build/paradigm-candidates.tsv lists every lemma and part of
speech in which a property that sense-forms.tsv does not settle differs
between two entries or two senses, or is empty although the part of speech
needs it (the gender and the class of a noun, every property of a verb), and
every noun of judgements/adjectival-nouns.tsv; a worker decides these
(code/sense_paradigm_judge.py).
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sense_forms  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
PROPS = {"Substantiv": ("gender", "plural", "class"),
         "Eigenname": ("gender",),
         "Verb": ("present", "preterite", "participle", "auxiliary",
                  "separable"),
         "Adjektiv": ("comparative", "superlative"),
         "Adverb": ("comparative", "superlative")}
MARK = re.compile(r" \[[^\]]*\]")


def unmarked(cell):
    return [MARK.sub("", v) for v in cell.split(" | ") if v and "[" not in v]


def entry_facts():
    out = {}
    for r in csv.DictReader(open(BUILD / "paradigm-facts.tsv"),
                            delimiter="\t"):
        out[r["item"]] = r
    return out


def data_rows():
    """{(entry, sense, slot): [forms]}, {(entry, slot): [forms]}."""
    by, ent = {}, defaultdict(list)
    for r in csv.DictReader(open(sense_forms.path()), delimiter="\t"):
        forms = [x.strip() for x in r["forms"].split(" | ")
                 if x.strip() and x.strip() != "-"]
        by[(r["entry"], r["sense"], r["slot"])] = forms
        for f in forms:
            if f not in ent[(r["entry"], r["slot"])]:
                ent[(r["entry"], r["slot"])].append(f)
    return by, ent


def written():
    out = {}
    for line in open(ROOT / "judgements/no-entry-words.jsonl"):
        d = json.loads(line)
        out["written:" + d["word"]] = d
    return out


def senses():
    """{(lemma, pos): {sense: [(entry, source_sense)]}}"""
    out = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(open(ROOT / "judgements/wordings.tsv"),
                            delimiter="\t"):
        s = out[(r["lemma"], r["pos"])][r["sense"]]
        if r["entry"]:
            s.append((r["entry"], r["source_sense"]))
    return out


def compute():
    facts, (by, ent), wr = entry_facts(), data_rows(), written()
    table = {}       # (lemma, pos, sense, prop) -> (values, from)
    adj = {r["title"] for r in csv.DictReader(
        open(ROOT / "judgements/adjectival-nouns.tsv"), delimiter="\t")}
    cand = {}
    for (lemma, pos), ss in senses().items():
        props = PROPS.get(pos, ())
        per_entry = defaultdict(set)
        for sense, srcs in ss.items():
            for p in props:
                vals, fixed = [], []
                for entry, n in srcs:
                    if (entry, n, p) in by:
                        fixed += [x for x in by[(entry, n, p)]
                                  if x not in fixed]
                        continue
                    if (entry, p) in ent:        # a line made for a heading
                        fixed += [x for x in ent[(entry, p)]
                                  if x not in fixed]
                        continue
                    if entry in facts:
                        v = unmarked(facts[entry][p])
                    elif entry in wr:
                        x = wr[entry].get(p)
                        v = [x] if isinstance(x, str) and x not in ("-", "") \
                            else (x or [])
                    else:
                        v = []
                    per_entry[p].add((entry, tuple(sorted(v))))
                    vals += [x for x in v if x not in vals]
                # the data file is taken as correct: where it speaks for a
                # sense, the entries of the other extract add nothing
                vals, frm = (fixed, "data") if fixed else (vals, "entry")
                table[(lemma, pos, sense, p)] = (vals, frm)
        why = []
        for p in props:
            if any(table[(lemma, pos, s, p)][1] == "data" for s in ss):
                # settled by the data, unless a sense has no row
                if all(table[(lemma, pos, s, p)][1] == "data" for s in ss):
                    continue
            sets = {v for _, v in per_entry[p] if v}
            if len(sets) > 1 or len(
                    {tuple(sorted(table[(lemma, pos, s, p)][0]))
                     for s in ss}) > 1:
                why.append(p)
        # what the sources leave empty although the part of speech needs
        # it, and the nouns that can be of the adjectival class (the
        # sources do not tag them, and a title can hold two nouns: der
        # Junge, das Junge)
        need = {"Substantiv": ("gender", "class"),
                "Verb": props}.get(pos, ())
        for p in need:
            if p not in why and any(not table[(lemma, pos, s, p)][0]
                                    for s in ss):
                why.append(p)
        if pos == "Substantiv" and lemma in adj:
            why = list(props)
        if why:
            cand[(lemma, pos)] = [p for p in props if p in why]
    return table, cand


def main():
    table, cand = compute()
    with open(BUILD / "sense-paradigms.tsv", "w") as f:
        f.write("lemma\tpos\tsense\tproperty\tvalues\tfrom\n")
        for (lemma, pos, s, p), (v, frm) in table.items():
            f.write("\t".join([lemma, pos, s, p, " | ".join(v), frm]) + "\n")
    with open(BUILD / "paradigm-candidates.tsv", "w") as f:
        f.write("lemma\tpos\tproperties\n")
        for (lemma, pos), why in cand.items():
            f.write("\t".join([lemma, pos, ",".join(why)]) + "\n")
    n = defaultdict(int)
    for (_, pos), why in cand.items():
        n[pos] += 1
    print(len(cand), "lemmas to decide:", dict(n))


if __name__ == "__main__":
    if sys.argv[1:] != ["table"]:
        sys.exit(__doc__)
    main()
