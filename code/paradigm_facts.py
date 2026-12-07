#!/usr/bin/env python3
"""D3.6, paradigm half, and D3.5, the data half of the closed list.

For every kaikki entry titled with a word and holding a sense of its own:
gender, plurals, auxiliaries, preterites, past participles, comparatives, as
the entry gives them (the sources give forms per entry). Writes
build/paradigm-facts.tsv (one row per entry) and build/closed-list.tsv (the
entries where one of these holds more than one value).
"""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
ART = re.compile(r"^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|"
                 r"eines|ich|du|er/sie/es|wir|ihr|sie|am) ")
GENDER = {"masculine": "m", "feminine": "f", "neuter": "n"}
SKIP = {"table-tags", "inflection-template", "class", "variant",
        "alternative", "multiword-construction", "error-unrecognized-form"}
MARK = {"rare", "archaic", "obsolete", "dated", "regional", "colloquial",
        "Austria", "Switzerland", "Southern-Germany", "uncommon", "outdated",
        "Austrian German", "Swiss Standard German", "South-German",
        "North German", "poetic", "nonstandard", "dialectal", "proscribed",
        "Liechtenstein", "Bavarian", "informal", "literary", "humorous"}


CASES = {"nominative", "genitive", "dative", "accusative", "definite",
         "indefinite", "strong", "weak", "mixed", "singular", "feminine",
         "masculine", "neuter", "diminutive", "subjunctive", "present",
         "imperative", "first-person", "second-person", "third-person",
         "superlative", "predicative"}
CORE = {"plural", "auxiliary", "participle", "past", "comparative"}


def clean(form):
    form = ART.sub("", form.strip())
    return form.strip("!").strip()


def facts(src, d):
    f = defaultdict(dict)   # property -> value -> set of marks

    def add(prop, value, tags=()):
        value = clean(value)
        if value and value not in ("-", "—", "–"):
            f[prop].setdefault(value, set()).update(
                set(tags) & MARK if src == "de" else set(tags))

    forms = d.get("forms", [])
    if src == "de":
        for t in d.get("tags", []):
            if t in GENDER:
                add("gender", GENDER[t])
        for fo in forms:
            tags = set(fo.get("tags", []))
            if tags & SKIP or fo.get("source", "").startswith("Flexion:"):
                continue
            form = fo["form"]
            if {"nominative", "plural"} <= tags:
                add("plural", form, tags)
            elif tags >= {"auxiliary", "perfect"} and len(tags) <= 3:
                add("auxiliary", form, tags)
            elif "participle-2" in tags:
                add("participle", form, tags)
            elif tags >= {"past"} and not tags & {"subjunctive-ii",
                                                  "participle"} and \
                    fo.get("pronouns") in (None, ["ich"]) and \
                    "Präteritum_ich" in " ".join(fo.get("raw_tags", [])
                                                 ) + "Präteritum_ich":
                add("preterite", form, tags)
            elif tags == {"comparative"} or tags == {"comparative", "rare"}:
                add("comparative", form, tags)
    else:
        exp = " ".join(h.get("expansion", "")
                       for h in d.get("head_templates", []))
        m = re.match(r"\S.*? ((?:[mfn](?: pl)?(?:, | or )?)+)(?: |$)\(?", exp)
        if d.get("pos") in ("noun", "name") and m:
            for g in re.findall(r"\b([mfn])\b", m.group(1)):
                add("gender", g)
        for fo in forms:
            tags = set(fo.get("tags", []))
            if tags & SKIP or fo.get("source"):
                continue
            if tags & CASES:
                continue
            core = tags & CORE
            marks = tags - CORE
            form = fo["form"]
            if core == {"plural"}:
                add("plural", form, marks)
            elif core == {"auxiliary"}:
                for a in re.split(r" or |, ", form):
                    add("auxiliary", a, marks)
            elif core == {"participle", "past"}:
                add("participle", form, marks)
            elif core == {"past"}:
                add("preterite", form, marks)
            elif core == {"comparative"}:
                add("comparative", form, marks)
    return f


def main():
    words = {r["word"] for r in csv.DictReader(
        open(ROOT / "data/word-list/word-list.tsv"), delimiter="\t")}
    props = ("gender", "plural", "auxiliary", "preterite", "participle",
             "comparative")
    kinds = Counter()
    listed = defaultdict(set)
    nonname = set()
    with open(BUILD / "paradigm-facts.tsv", "w") as out, \
            open(BUILD / "closed-list.tsv", "w") as cl:
        out.write("word\tsource\titem\tpos\tsenses\t" + "\t".join(props) + "\n")
        cl.write("word\tsource\titem\tpos\tsenses\tvaries\t"
                 + "\t".join(props) + "\n")
        for line in open(BUILD / "items.jsonl"):
            it = json.loads(line)
            if not it["source"].endswith("kaikki") or it["title"] not in words:
                continue
            src = it["source"][:2]
            d = json.loads(it["text"])
            senses = [s for s in d.get("senses", [])
                      if not s.get("form_of") and "form-of" not in
                      s.get("tags", []) and s.get("glosses")]
            if not senses:
                continue
            f = facts(src, d)
            if d.get("pos") != "verb":
                for p in ("auxiliary", "preterite", "participle"):
                    f.pop(p, None)
            if d.get("pos") not in ("noun", "name"):
                f.pop("gender", None)
                f.pop("plural", None)
            cols = []
            for p in props:
                cols.append(" | ".join(
                    v + (" [" + ",".join(sorted(m)) + "]" if m else "")
                    for v, m in f.get(p, {}).items()))
            pos = d.get("pos_title") or d.get("pos")
            row = [it["title"], src, it["item"], pos, str(len(senses))]
            out.write("\t".join(row + cols) + "\n")
            varies = [p for p in props if len(f.get(p, {})) > 1]
            if varies:
                cl.write("\t".join(row + [",".join(varies)] + cols) + "\n")
                for p in varies:
                    kinds[(src, p)] += 1
                kinds[(src, "any")] += 1
                if d.get("pos") != "name":
                    kinds[(src, "any, names left out")] += 1
                    nonname.add(it["title"])
                if len(senses) > 1:
                    kinds[(src, "any, more than one sense")] += 1
                listed[it["title"]].add(src)
    for k in sorted(kinds):
        print(k, kinds[k])
    print("words on the list, names left out:", len(nonname))
    print("words on the list:", len(listed), "in both sources:",
          sum(1 for v in listed.values() if len(v) == 2))


if __name__ == "__main__":
    main()
