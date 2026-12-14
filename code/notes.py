#!/usr/bin/env python3
"""The numbering table, the sense notes and the inflection notes.

    notes.py       -> build/numbering.tsv, build/sense-notes.tsv,
                      build/inflection-notes.tsv, build/deck-order.tsv
    notes.py lock  -> .work/incoming/numbering/numbering.tsv

Ids and numbers (S6.4). The locked numbering table,
`data/numbering/numbering.tsv`, holds every sense that a released deck has
had, by its key, with its id (`S` and a running number), the id of its
lexical unit (`U`), the id of its inflection note (`F`) and its number within
the lemma. A sense that is in the locked table keeps its id and its number. A
sense that is not takes the next id that no row of the table has, and the
next number above every number that its lemma has in the table. A lexical
unit and an inflection note keep the id that the first of their senses, in
the order of the deck, has in the table, unless another unit or note of this
build holds that id already. Without a locked table the ids run in the order
of the deck.

`lock` writes the next version of the locked table: the rows of this build
and the rows of the locked table whose senses are gone. The file is moved to
`data/numbering/` by hand; while it waits, it is the locked table. `lock` is
run when a deck is released, after the build.

An inflection note (S7.3) covers the senses of one lemma with the same part
of speech and paradigm that have an inflection line. Two paradigms of a lemma
that give the same line share one note; its `paradigm` is the first of them.

`build/deck-order.tsv` lists the notes in the order of the deck (S3.2):
`kind` (`sense` or `inflection`) and `id`.
"""

import sys
from collections import defaultdict
from dataclasses import dataclass, field

import tables
import units

NUMBERING = [
    "id",
    "unit_id",
    "inflection_id",
    "key",
    "lemma",
    "lexical_unit",
    "number",
]
SENSE_NOTES = [
    "id",
    "numbered_lemma",
    "numbered_unit",
    "definition",
    "synonym_number",
    "helper",
    "usage",
    "example",
    "example_english",
]
INFLECTION_NOTES = [
    "inflection_id",
    "lemma",
    "pos",
    "paradigm",
    "lemma_with_numbers",
    "inflection_line",
]


class Ids:
    """Ids of one kind (`S`, `U` or `F`): those of the locked table are
    never given to something new."""

    def __init__(self, letter: str, taken: list[str]) -> None:
        self.letter = letter
        self.last = max((int(i[1:]) for i in taken if i), default=0)
        self.used: set[str] = set()  # ids held by something in this build

    def new(self) -> str:
        self.last += 1
        return self.keep(f"{self.letter}{self.last:05d}")

    def keep(self, i: str) -> str:
        self.used.add(i)
        return i


@dataclass
class Group:
    """A lexical unit or an inflection note: what shares one id."""

    id: str = ""
    was: list[str] = field(default_factory=list)  # ids of its locked senses
    lemma: str = ""
    pos: str = ""
    paradigm: str = ""
    line: str = ""
    numbers: list[str] = field(default_factory=list)


@dataclass
class Tables:
    """The four tables of a build, as rows."""

    numbering: list[list[str]] = field(default_factory=list)
    senses: list[list[str]] = field(default_factory=list)
    inflections: list[list[str]] = field(default_factory=list)
    order: list[list[str]] = field(default_factory=list)


def locked_rows() -> list[tables.Row]:
    """The rows of the locked numbering table, or []."""
    for path in (tables.WAITING, tables.LOCKED):
        if path.exists():
            return tables.read(path)
    return []


def give_ids(kind: Ids, groups: list[Group]) -> None:
    """Each group keeps the id of its first locked sense, if that id is
    free; the others take new ids."""
    for g in groups:
        was = next((i for i in g.was if i and i not in kind.used), "")
        g.id = kind.keep(was) if was else ""
    for g in groups:
        g.id = g.id or kind.new()


def number(senses: list[units.Sense], locked: list[tables.Row]) -> Tables:
    """The tables of a build from the senses, in the order of the deck, and
    the rows of the locked numbering table."""
    lock = {r["key"]: r for r in locked}
    sense_ids = Ids("S", [r["id"] for r in locked])
    top: dict[str, int] = defaultdict(int)  # lemma -> its highest locked number
    for r in locked:
        top[r["lemma"]] = max(top[r["lemma"]], int(r["number"]))
    for s in senses:  # the locked senses hold their ids
        if s.key in lock:
            sense_ids.keep(lock[s.key]["id"])
    unit_of: dict[str, Group] = {}
    note_of: dict[tuple[str, str, str], Group] = {}  # by paradigm
    by_line: dict[tuple[str, str, str], Group] = {}
    placed = []
    for s in senses:
        old = lock.get(s.key)
        if old:
            sid, n = old["id"], old["number"]
        else:
            top[s.lemma] += 1
            sid, n = sense_ids.new(), str(top[s.lemma])
        unit = unit_of.setdefault(s.unit, Group())
        key = (s.lemma, s.pos, s.paradigm)
        first = False
        if key not in note_of:
            line = s.line
            same = by_line.get((s.lemma, s.pos, line)) if line else None
            note_of[key] = same or Group(
                lemma=s.lemma, pos=s.pos, paradigm=s.paradigm, line=line
            )
            if line and not same:
                by_line[(s.lemma, s.pos, line)] = note_of[key]
                first = True
        note = note_of[key]
        note.numbers.append(n)
        if old:
            unit.was.append(old["unit_id"])
            note.was.append(old["inflection_id"])
        placed.append((s, sid, n, unit, note, first))
    give_ids(Ids("U", [r["unit_id"] for r in locked]), list(unit_of.values()))
    give_ids(Ids("F", [r["inflection_id"] for r in locked]), list(by_line.values()))
    out = Tables()
    for s, sid, n, unit, note, first in placed:
        out.numbering.append([sid, unit.id, note.id, s.key, s.lemma, s.notation, n])
        out.senses.append(
            [
                sid,
                f"{s.lemma} - {n}",
                f"{s.notation} - {n}",
                s.definition,
                s.synonym_number,
                s.helper,
                s.usage,
                s.example,
                s.example_english,
            ]
        )
        out.order.append(["sense", sid])
        if first:
            out.order.append(["inflection", note.id])
    for g in by_line.values():
        numbers = ", ".join(sorted(g.numbers, key=int))
        out.inflections.append(
            [g.id, g.lemma, g.pos, g.paradigm, f"{g.lemma} - {numbers}", g.line]
        )
    return out


def main() -> None:
    locked = locked_rows()
    out = number(units.senses(), locked)
    build = tables.BUILD
    tables.write(build / "numbering.tsv", NUMBERING, out.numbering)
    tables.write(build / "sense-notes.tsv", SENSE_NOTES, out.senses)
    tables.write(build / "inflection-notes.tsv", INFLECTION_NOTES, out.inflections)
    tables.write(build / "deck-order.tsv", ["kind", "id"], out.order)
    held = {r["key"] for r in locked}
    old = sum(r[3] in held for r in out.numbering)
    print(
        f"{len(out.senses)} sense notes, {len(out.inflections)} inflection "
        f"notes; {old} senses of the locked table, "
        f"{len(out.numbering) - old} new"
    )


def lock() -> None:
    now = tables.read(tables.BUILD / "numbering.tsv")
    keys = {r["key"] for r in now}
    gone = [r for r in locked_rows() if r["key"] not in keys]
    rows = sorted(now + gone, key=lambda r: r["id"])
    if len({r["id"] for r in rows}) != len(rows):
        sys.exit("an id stands twice")
    tables.write(tables.WAITING, NUMBERING, [[r[h] for h in NUMBERING] for r in rows])
    print(
        f"{len(rows)} rows ({len(gone)} of senses that are gone) in "
        f"{tables.WAITING.relative_to(tables.ROOT)}"
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        lock()
    elif not sys.argv[1:]:
        main()
    else:
        sys.exit(__doc__)
