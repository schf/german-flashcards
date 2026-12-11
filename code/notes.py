#!/usr/bin/env python3
"""D8 to D10: the numbering table, the sense notes and the inflection notes.

Usage: notes.py  -> build/numbering.tsv, build/sense-notes.tsv,
                    build/inflection-notes.tsv, build/deck-order.tsv

Reads judgements/definitions.tsv (one row per chosen sense, in the order of
the deck, S3.2), build/lexical-units.tsv, build/forms.tsv and
judgements/adjectival-nouns.tsv.

Numbers (S6.4): the sense notes of one lemma take 1, 2, 3, ... in the order
of the deck. Ids: `S` and a running number for a chosen sense, `U` for a
lexical unit, `F` for an inflection note; they are assigned in the order of
the deck and may change until the table is locked.

An inflection note (S7.3) covers the lexical units of one lemma with the
same part of speech and paradigm; it exists where code/inflection.py gives a
line. Two paradigms of a lemma that give the same line (they differ in a
property that the line does not show) share one note; its `paradigm` is the
first of them. The genitive of a weak noun is taken from the forms table (the forms
tagged genitive singular that are not the lemma with -s or -es); the form
after *ein* of an adjectival noun from judgements/adjectival-nouns.tsv.

build/deck-order.tsv lists the notes in the order of the deck: `kind`
(`sense` or `inflection`) and `id`; an inflection note stands directly after
the first sense note it covers.
"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forms  # noqa: E402
import lexical_units  # noqa: E402
import inflection  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
J = ROOT / "judgements"


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t"))


def out(path, head, rows):
    with open(path, "w") as f:
        f.write("\t".join(head) + "\n")
        for r in rows:
            f.write("\t".join(r) + "\n")


def genitives():
    g = defaultdict(list)
    for r in tsv(BUILD / "forms.tsv"):
        if r["pos"] == "Substantiv" and "genitive singular" in r["tags"]:
            lemma = r["lemma"]
            if r["form"] not in (lemma, lemma + "s", lemma + "es"):
                g[(lemma, r["paradigm"])].append(r["form"])
    return g


def ein_forms():
    e = {}
    for r in tsv(J / "adjectival-nouns.tsv"):
        m = re.search(r"\bein (\w+)", r["forms"])
        f = re.search(r"\beine (\w+)", r["forms"])
        e[r["lemma"]] = {"m": "ein " + m.group(1) if m else "",
                         "f": "eine " + f.group(1) if f else "",
                         "n": "ein " + r["lemma"] + "s"}
    return e


def main():
    units = {u["unit"]: u for u in tsv(BUILD / "lexical-units.tsv")}
    defs = tsv(J / "definitions.tsv")
    gen, ein = genitives(), ein_forms()
    # the card shows the pattern written for the sense alone; the joined
    # pattern of the unit can hold parts that this sense does not take
    own = {(r["lemma"], r["pos"], r["sense"]): r["pattern"]
           for r in tsv(J / "pattern-frames.tsv")}
    title = {(r["unit"], r["sense"]): r["lemma"]
             for r in tsv(BUILD / "unit-senses.tsv")}
    number = defaultdict(int)
    unit_id, infl = {}, {}          # unit -> id; (lemma, pos, paradigm) -> row
    by_line = {}
    numbering, senses, order = [], [], []
    for i, d in enumerate(defs, 1):
        u = units[d["unit"]]
        lemma = u["lemma"]
        number[lemma] += 1
        n = str(number[lemma])
        sid = f"S{i:05d}"
        uid = unit_id.setdefault(d["unit"], f"U{len(unit_id) + 1:05d}")
        key = (lemma, u["pos"], u["paradigm"])
        order.append(("sense", sid))
        if key not in infl:
            par = forms.paradigm_dict(u["paradigm"])
            e = ""
            if par.get("class") == ["adjectival"]:
                par["plural"] = [lemma + "n"]
                e = "/".join(dict.fromkeys(
                    x for x in (ein.get(lemma, {}).get(g, "")
                                for g in par.get("gender", [])) if x))
            line = inflection.line(
                lemma, u["pos"], par,
                "/".join(dict.fromkeys(gen.get((lemma, u["paradigm"]), []))),
                e)
            same = by_line.get((lemma, u["pos"], line)) if line else None
            if same:
                infl[key] = same
            else:
                infl[key] = {"id": f"F{len(by_line) + 1:05d}" if line
                             else "", "line": line, "numbers": [],
                             "key": key}
                if line:
                    by_line[(lemma, u["pos"], line)] = infl[key]
                    order.append(("inflection", infl[key]["id"]))
        infl[key]["numbers"].append(n)
        fid = infl[key]["id"]
        numbering.append([sid, uid, fid, lemma, u["notation"], n])
        t = title[(d["unit"], d["sense"])]
        pat = own.get((t, u["pos"], d["sense"]))
        shown = lexical_units.notation(
            lemma, u["pos"], pat, forms.paradigm_dict(u["paradigm"])) \
            if pat else u["notation"]
        senses.append([sid, f"{lemma} - {n}", f"{shown} - {n}",
                       d["definition"], d["synonym_number"], d["helper"],
                       d["usage"]])
    out(BUILD / "numbering.tsv",
        ["id", "unit_id", "inflection_id", "lemma", "lexical_unit", "number"],
        numbering)
    out(BUILD / "sense-notes.tsv",
        ["id", "numbered_lemma", "numbered_unit", "definition",
         "synonym_number", "helper", "usage"], senses)
    rows = [[v["id"], v["key"][0], v["key"][1], v["key"][2],
             f"{v['key'][0]} - {', '.join(v['numbers'])}", v["line"]]
            for v in by_line.values()]
    out(BUILD / "inflection-notes.tsv",
        ["inflection_id", "lemma", "pos", "paradigm", "lemma_with_numbers",
         "inflection_line"], rows)
    out(BUILD / "deck-order.tsv", ["kind", "id"], order)
    print(len(senses), "sense notes,", len(rows), "inflection notes")


if __name__ == "__main__":
    main()
