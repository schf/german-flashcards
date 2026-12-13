"""D8 to D10: the numbering table, the sense notes and the inflection notes.

Usage: notes.py  -> build/numbering.tsv, build/sense-notes.tsv,
                    build/inflection-notes.tsv, build/deck-order.tsv

Reads judgements/definitions.tsv (one row per sense, in the order of the
deck, S3.2) and the senses with their paradigms (code/alt_units.py).

Numbers (S6.4): the sense notes of one lemma take 1, 2, 3, ... in the order
of the deck. Ids: `S` and a running number for a sense, `U` for a lexical
unit, `F` for an inflection note; they are assigned in the order of the deck
and may change until the table is locked.

An inflection note (S7.3) covers the senses of one lemma with the same part
of speech and paradigm; it exists where code/inflection.py gives a line. Two
paradigms of a lemma that give the same line (they differ in a property that
the line does not show) share one note; its `paradigm` is the first of them.

build/deck-order.tsv lists the notes in the order of the deck: `kind`
(`sense` or `inflection`) and `id`; an inflection note stands directly after
the first sense note it covers.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alt_units  # noqa: E402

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


def main():
    rs = {r["key"]: r for r in alt_units.senses()}
    defs = tsv(J / "definitions.tsv")
    number = defaultdict(int)
    unit_id, infl = {}, {}          # unit -> id; (lemma, pos, paradigm) -> row
    by_line = {}
    numbering, senses, order = [], [], []
    for i, d in enumerate(defs, 1):
        r = rs[d["key"]]
        lemma = r["lemma"]
        number[lemma] += 1
        n = str(number[lemma])
        sid = f"S{i:05d}"
        uid = unit_id.setdefault(r["unit"], f"U{len(unit_id) + 1:05d}")
        key = (lemma, r["pos"], r["paradigm"])
        order.append(("sense", sid))
        if key not in infl:
            line = alt_units.line(r)
            same = by_line.get((lemma, r["pos"], line)) if line else None
            if same:
                infl[key] = same
            else:
                infl[key] = {"id": f"F{len(by_line) + 1:05d}" if line
                             else "", "line": line, "numbers": [],
                             "key": key}
                if line:
                    by_line[(lemma, r["pos"], line)] = infl[key]
                    order.append(("inflection", infl[key]["id"]))
        infl[key]["numbers"].append(n)
        fid = infl[key]["id"]
        numbering.append([sid, uid, fid, lemma, r["notation"], n])
        senses.append([sid, f"{lemma} - {n}", f"{r['notation']} - {n}",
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
