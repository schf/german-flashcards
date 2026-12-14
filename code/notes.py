"""D8 to D10: the numbering table, the sense notes and the inflection notes.

Usage: notes.py       -> build/numbering.tsv, build/sense-notes.tsv,
                         build/inflection-notes.tsv, build/deck-order.tsv
       notes.py lock  -> .work/incoming/numbering/numbering.tsv

Reads judgements/definitions.tsv (one row per sense, in the order of the
deck, S3.2), judgements/examples.tsv (code/examples.py), judgements/
example-translations.tsv (code/example_translations.py; both sentences keep
their marks, which the deck shows as bold) and the senses with their paradigms
(code/alt_units.py).

Ids and numbers (S6.4). A sense is known by its key (`lemma | part of speech
| number of the sense in the source tables`). The locked numbering table
holds every sense that a released deck has had, with its id (`S` and a
running number), the id of its lexical unit (`U`), the id of its inflection
note (`F`) and its number within the lemma. A sense that is in the locked
table keeps all four. A sense that is not takes the next id that no row of
the locked table has, and the next number above every number that its lemma
has in the locked table; so an id or a number is never used again, also not
the ones of a sense that is gone. A lexical unit and an inflection note keep
the id that the first of their senses, in the order of the deck, has in the
locked table, unless another unit or note of this build holds that id
already. Without a locked table the ids run in the order of the deck, and
the sense notes of a lemma take 1, 2, 3, ...

The locked table is data/numbering/numbering.tsv. `lock` writes its next
version, the rows of this build and the rows of the locked table that are
gone from the deck, to .work/incoming/numbering/numbering.tsv, to be moved
to data/numbering/ by the user; while a file waits there, it is the locked
table. `lock` is run when a deck is released, after the build.

An inflection note (S7.3) covers the senses of one lemma with the same part
of speech and paradigm; it exists where code/alt_units.py gives a line. Two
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
LOCKED = ROOT / "data/numbering/numbering.tsv"
WAITING = ROOT / ".work/incoming/numbering/numbering.tsv"
HEAD = ["id", "unit_id", "inflection_id", "key", "lemma", "lexical_unit",
        "number"]


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))


def out(path, head, rows):
    with open(path, "w") as f:
        f.write("\t".join(head) + "\n")
        for r in rows:
            f.write("\t".join(r) + "\n")


def locked_rows():
    """The rows of the locked numbering table, or []."""
    for p in (WAITING, LOCKED):
        if p.exists():
            return tsv(p)
    return []


class Ids:
    """Ids of one kind (`S`, `U` or `F`): those of the locked table are
    never given to something new."""

    def __init__(self, letter, taken):
        self.letter = letter
        self.last = max((int(x[1:]) for x in taken if x), default=0)
        self.used = set()               # ids held by something in this build

    def new(self):
        self.last += 1
        return self.keep(f"{self.letter}{self.last:05d}")

    def keep(self, i):
        self.used.add(i)
        return i


def number(defs, rs, locked, examples):
    """The four tables of a build. defs: the rows of the definitions, in the
    order of the deck; rs: {key: sense} (alt_units.senses); locked: the rows
    of the locked numbering table; examples: {key: (sentence, its
    translation)}."""
    lock = {r["key"]: r for r in locked}
    sid = Ids("S", [r["id"] for r in locked])
    uid = Ids("U", [r["unit_id"] for r in locked])
    fid = Ids("F", [r["inflection_id"] for r in locked])
    top = defaultdict(int)              # lemma -> its highest locked number
    for r in locked:
        top[r["lemma"]] = max(top[r["lemma"]], int(r["number"]))
    for d in defs:                      # the locked senses hold their ids
        if d["key"] in lock:
            sid.keep(lock[d["key"]]["id"])
    # first the senses, the units and the inflection notes with their senses
    rows, units, infl, by_line = [], {}, {}, {}
    for d in defs:
        r, old = rs[d["key"]], lock.get(d["key"])
        lemma = r["lemma"]
        if old:
            s, n = old["id"], old["number"]
        else:
            top[lemma] += 1
            s, n = sid.new(), str(top[lemma])
        unit = units.setdefault(r["unit"], {"id": "", "was": []})
        key = (lemma, r["pos"], r["paradigm"])
        first = False
        if key not in infl:
            line = alt_units.line(r)
            same = by_line.get((lemma, r["pos"], line)) if line else None
            infl[key] = same or {"id": "", "line": line, "numbers": [],
                                 "key": key, "was": []}
            if line and not same:
                by_line[(lemma, r["pos"], line)] = infl[key]
                first = True
        note = infl[key]
        note["numbers"].append(n)
        if old:
            unit["was"].append(old["unit_id"])
            note["was"].append(old["inflection_id"])
        rows.append((d, r, s, n, unit, note, first))
    # then their ids: the one of the first locked sense, if it is free
    for kind, things in ((uid, units.values()), (fid, by_line.values())):
        for t in things:
            was = next((i for i in t["was"] if i and i not in kind.used), "")
            t["id"] = kind.keep(was) if was else ""
        for t in things:
            t["id"] = t["id"] or kind.new()
    numbering, senses, order = [], [], []
    for d, r, s, n, unit, note, first in rows:
        numbering.append([s, unit["id"], note["id"], d["key"], r["lemma"],
                          r["notation"], n])
        senses.append([s, f"{r['lemma']} - {n}", f"{r['notation']} - {n}",
                       d["definition"], d["synonym_number"], d["helper"],
                       d["usage"], *examples[d["key"]]])
        order.append(("sense", s))
        if first:
            order.append(("inflection", note["id"]))
    notes = [[v["id"], v["key"][0], v["key"][1], v["key"][2],
              f"{v['key'][0]} - "
              + ", ".join(sorted(v["numbers"], key=int)), v["line"]]
             for v in by_line.values()]
    return numbering, senses, notes, order


def main():
    rs = {r["key"]: r for r in alt_units.senses()}
    defs = tsv(J / "definitions.tsv")
    locked = locked_rows()
    english = {r["key"]: r["english"]
               for r in tsv(J / "example-translations.tsv")
               if r["example"]}
    examples = {r["key"]: (r["example"], english.get(r["key"], ""))
                for r in tsv(J / "examples.tsv")}
    stale = {r["key"] for r in tsv(J / "example-translations.tsv")
             if examples.get(r["key"], ("",))[0] != r["example"]}
    missing = [d["key"] for d in defs
               if not all(examples.get(d["key"], ("", "")))
               or d["key"] in stale]
    if missing:
        sys.exit(f"{len(missing)} senses without an example or without a "
                 f"translation of it: {missing[:5]}")
    numbering, senses, notes, order = number(defs, rs, locked, examples)
    out(BUILD / "numbering.tsv", HEAD, numbering)
    out(BUILD / "sense-notes.tsv",
        ["id", "numbered_lemma", "numbered_unit", "definition",
         "synonym_number", "helper", "usage", "example",
         "example_english"], senses)
    out(BUILD / "inflection-notes.tsv",
        ["inflection_id", "lemma", "pos", "paradigm", "lemma_with_numbers",
         "inflection_line"], notes)
    out(BUILD / "deck-order.tsv", ["kind", "id"], order)
    held = {r["key"] for r in locked}
    print(len(senses), "sense notes,", len(notes), "inflection notes;",
          f"{sum(r[3] in held for r in numbering)} senses of the locked "
          f"table, {sum(r[3] not in held for r in numbering)} new"
          if locked else "no locked numbering table: ids by position")


def lock():
    now = tsv(BUILD / "numbering.tsv")
    keys = {r["key"] for r in now}
    gone = [r for r in locked_rows() if r["key"] not in keys]
    rows = sorted(now + gone, key=lambda r: r["id"])
    if len({r["id"] for r in rows}) != len(rows):
        sys.exit("an id stands twice")
    WAITING.parent.mkdir(parents=True, exist_ok=True)
    out(WAITING, HEAD, [[r[h] for h in HEAD] for r in rows])
    print(f"{len(rows)} rows ({len(gone)} of senses that are gone) in "
          f"{WAITING.relative_to(ROOT)}")


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        lock()
    elif not sys.argv[1:]:
        main()
    else:
        sys.exit(__doc__)
