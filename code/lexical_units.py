#!/usr/bin/env python3
"""D4: the lexical units of the reference (S9.2, step 2) and their notation
(S2.9).

Usage: lexical_units.py  -> build/lexical-units.tsv, build/unit-senses.tsv

Reads the senses (judgements/wordings.tsv), their patterns
(the joined ones of judgements/pattern-frames.tsv, see code/patterns.py; the
lemma alone for the parts of speech that have
none), and their paradigms: build/sense-paradigms.tsv as
code/sense_paradigms.py computes it, with the values that workers decided
(judgements/sense-paradigms.tsv) in place of the computed ones, and what
judgements/paradigm-extra.tsv adds for adjectives and names. Senses of one
lemma and part of speech with the same set of pattern variants and the same
values of every property form one lexical unit.

A sense of the adjectival class takes the lemma of S2.2, the form after the
definite article (`Beamter` -> `Beamte`).

build/lexical-units.tsv: `unit` (lemma, part of speech and a number, valid
within one build), `n` and `word` (the first word of the word list that
leads to the lemma), `lemma`, `pos`, `pattern`, `paradigm` (the properties
in a fixed order, `property=values`, joined by `; `), `notation`.
build/unit-senses.tsv: `unit`, `sense` (the number of the sense in
judgements/wordings.tsv), `lemma`, `pos`.
"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sense_paradigms as sp  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
J = ROOT / "judgements"
ART = {"m": "der", "f": "die", "n": "das", "pl": "die"}
GORDER = ("m", "f", "n", "pl")


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t"))


def load():
    table, _ = sp.compute()
    par = defaultdict(dict)        # (lemma, pos, sense) -> {prop: [values]}
    for (lemma, pos, s, p), (v, _) in table.items():
        par[(lemma, pos, s)][p] = list(v)
    missing = []
    for r in tsv(J / "sense-paradigms.tsv"):
        if not r["final"]:
            missing.append((r["lemma"], r["sense"], r["property"]))
            continue
        par[(r["lemma"], r["pos"], r["sense"])][r["property"]] = [
            x.strip() for x in r["final"].split(" | ") if x.strip() != "-"]
    for r in tsv(J / "paradigm-extra.tsv"):
        k = (r["lemma"], r["pos"], r["sense"])
        if not r["final_first"]:
            missing.append((r["lemma"], r["sense"], "extra"))
            continue
        if r["pos"] == "Adjektiv":
            par[k]["declines"] = [r["final_first"]]
            par[k]["use"] = [r["final_second"]]
        else:
            par[k]["article"] = [r["final_first"]]
    if missing:
        sys.exit(f"{len(missing)} values not decided, e.g. {missing[:5]}")
    pat = {}
    for r in tsv(J / "pattern-frames.tsv"):
        if not r["frame"]:
            sys.exit(f"no pattern decided: {r['lemma']} {r['sense']}")
        pat[(r["lemma"], r["pos"], r["sense"])] = r["frame"]
    return par, pat


ORDER = {"Substantiv": ("gender", "plural", "class"),
         "Eigenname": ("gender", "article"),
         "Verb": ("present", "preterite", "participle", "auxiliary",
                  "separable"),
         "Adjektiv": ("comparative", "superlative", "declines", "use"),
         "Adverb": ("comparative", "superlative")}


def paradigm_text(pos, p):
    parts = []
    for prop in ORDER.get(pos, ()):
        v = p.get(prop, [])
        if prop == "gender":
            v = sorted(v, key=GORDER.index)
        parts.append(f"{prop}={' | '.join(v) or '-'}")
    return "; ".join(parts)


def key_of(pos, p):
    return tuple(tuple(sorted(p.get(prop, []))) for prop in ORDER.get(pos, ()))


def notation(lemma, pos, pattern, p):
    """S2.9: the pattern, a noun with its article or articles."""
    if pos == "Substantiv" or (pos == "Eigenname"
                               and p.get("article") == ["yes"]):
        g = sorted(p.get("gender", []), key=GORDER.index)
        art = "/".join(dict.fromkeys(ART[x] for x in g))
        out = []
        for v in pattern.split(" | "):
            v = f"{art} {v}".strip()
            if g == ["pl"]:
                pl = p.get("plural", [lemma])[0]
                if pl != lemma:         # a plural-only use of a noun
                    v = " ".join(pl if w == lemma else w for w in v.split())
                v += " (Pl.)"
            out.append(v)
        return " | ".join(out)
    return pattern


def main():
    par, pat = load()
    first = {}
    for r in tsv(BUILD / "word-lemmas.tsv"):
        if r["lemma"] and r["lemma"] not in first:
            first[r["lemma"]] = (int(r["n"]), r["word"])
    senses = defaultdict(list)
    for r in tsv(J / "wordings.tsv"):
        k = (r["lemma"], r["pos"])
        if r["sense"] not in senses[k]:
            senses[k].append(r["sense"])
    adj_lemma = {r["title"]: r["lemma"]
                 for r in tsv(J / "adjectival-nouns.tsv") if r["lemma"]}
    units, rows = [], []
    for (title, pos), ss in senses.items():
        groups = {}
        for s in ss:
            p = par.get((title, pos, s), {})
            lemma = title
            pattern = pat.get((title, pos, s), title)
            if p.get("class") == ["adjectival"] and title in adj_lemma:
                lemma = adj_lemma[title]
                pattern = re.sub(rf"\b{re.escape(title)}\b", lemma, pattern)
            variants = " | ".join(sorted(pattern.split(" | ")))
            k = (lemma, variants, key_of(pos, p))
            groups.setdefault(k, (lemma, pattern, p, []))[3].append(s)
        count = defaultdict(int)
        for lemma, pattern, p, members in groups.values():
            count[lemma] += 1
            unit = f"{lemma}|{pos}|{count[lemma]}"
            n, word = first.get(title, ("", ""))
            units.append([unit, str(n), word, lemma, pos, pattern,
                          paradigm_text(pos, p),
                          notation(lemma, pos, pattern, p)])
            rows += [[unit, s, title, pos] for s in members]
    with open(BUILD / "lexical-units.tsv", "w") as f:
        f.write("unit\tn\tword\tlemma\tpos\tpattern\tparadigm\tnotation\n")
        f.writelines("\t".join(u) + "\n" for u in units)
    with open(BUILD / "unit-senses.tsv", "w") as f:
        f.write("unit\tsense\tlemma\tpos\n")
        f.writelines("\t".join(r) + "\n" for r in rows)
    per = defaultdict(int)
    for u in units:
        per[(u[3], u[4])] += 1
    print(len(units), "lexical units,", len(rows), "senses,",
          sum(1 for v in per.values() if v > 1),
          "pairs of lemma and part of speech with more than one unit")


if __name__ == "__main__":
    main()
