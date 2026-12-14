#!/usr/bin/env python3
"""Markdown views of the deck for a person.

    python3 code/review.py  -> build/review/notes.md,
                               build/review/synonym-groups.md

`notes.md` holds every note in the order of the deck, one field per line.
`synonym-groups.md` holds every group of synonyms (S5.4): the definition
that the cards of the group show, and for each member its synonym number,
its lexical unit, the definition written for it alone and its English
helper. The helpers of this file (`rec`, `fence`, `write`, `wrap`) are also
used by `code/alt.py review`.
"""
import csv
import textwrap
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
J = ROOT / "judgements"
OUT = BUILD / "review"


def tsv(path):
    rows = list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))
    head = list(rows[0]) if rows else []
    # some tables are several tables put end to end, each with its heading
    return [r for r in rows if [r[h] for h in head] != head]


WIDTH = 110
LABEL = 10


def wrap(text, first, rest=None):
    """A text after a prefix, broken at WIDTH with a hanging indent."""
    rest = " " * len(first) if rest is None else rest
    return textwrap.wrap(text, WIDTH, initial_indent=first,
                         subsequent_indent=rest, break_long_words=False,
                         break_on_hyphens=False) or [first.rstrip()]


def rec(head, fields, indent=2):
    """A record: a head line, then `label  text` lines under it."""
    out = [head] if head else []
    for label, text in fields:
        if text:
            out += wrap(text, " " * indent + label.ljust(LABEL))
    return out


def fence(records):
    """Records in one block of fixed-width text, an empty line between."""
    out = ["```text"]
    for i, r in enumerate(records):
        out += ([""] if i else []) + r
    return out + ["```"]


def write(name, title, intro, sections):
    """sections: [(heading, [lines])]"""
    lines = [f"# {title}", ""] + wrap(intro, "") + [
        "", f"Sections: {len(sections):,}.", ""]
    for head, body in sections:
        lines += [f"## {head}", ""] + body + [""]
    (OUT / name).write_text("\n".join(lines))
    print(f"{name}: {len(sections)} sections")


def main():
    OUT.mkdir(exist_ok=True)
    notes = {n["id"]: n for n in tsv(BUILD / "sense-notes.tsv")}
    infl = {r["inflection_id"]: r for r in tsv(BUILD / "inflection-notes.tsv")}
    names = {"Typ": "the note type (not a field)", "Lemma": "Lemma",
             "Einh.": "Lexikalische Einheit", "Def.": "Definition",
             "Syn.": "Synonymnummer", "Engl.": "Englische Hilfe",
             "Gebr.": "Gebrauchshinweis", "Beisp.": "Beispiel",
             "B. en.": "Beispiel Englisch",
             "Formen": "Formen"}
    body = ["# All notes in the order of the deck", ""] + wrap(
        "One field per line: a short name of the field, then its content "
        "from column 8. An empty field has only its name. An empty line "
        "stands between two notes.", "") + ["", "```text"]
    body += [f"{k:<7}{v}" for k, v in names.items()] + ["```", "", "```text"]
    count = 0
    for r in tsv(BUILD / "deck-order.tsv"):
        count += 1
        if r["kind"] == "sense":
            n = notes[r["id"]]
            fs = [("Typ", "Bedeutung"), ("Lemma", n["numbered_lemma"]),
                  ("Einh.", n["numbered_unit"]), ("Def.", n["definition"]),
                  ("Syn.", n["synonym_number"]), ("Engl.", n["helper"]),
                  ("Gebr.", n["usage"]), ("Beisp.", n["example"]),
                  ("B. en.", n["example_english"])]
        else:
            f = infl[r["id"]]
            fs = [("Typ", "Formen"), ("Lemma", f["lemma_with_numbers"]),
                  ("Formen", f["inflection_line"])]
        body += [f"{k:<7}{v}".rstrip() for k, v in fs] + [""]
    body[-1] = "```"
    (OUT / "notes.md").write_text("\n".join(body) + "\n")
    print("notes.md:", count, "notes")

    by_key = {}
    for d, n in zip(tsv(J / "definitions.tsv"), notes.values()):
        by_key[d["key"]] = n
    groups = defaultdict(list)
    for r in tsv(J / "synonym-groups.tsv"):
        groups[r["group"]].append(r)
    secs = []
    for g in groups.values():
        shared = g[0]["shared_definition"]
        b = wrap(shared or "none; every member keeps its own definition",
                 "**Shared definition:** ", "") + [""]
        b += fence(rec(f"{r['synonym_number'] or '-'}  "
                       f"{by_key[r['key']]['numbered_unit']}",
                       [("Own def.", r["definition"]),
                        ("Engl.", by_key[r["key"]]["helper"])], 3)
                   for r in g)
        secs.append((", ".join(by_key[r["key"]]["numbered_lemma"]
                               for r in g), b))
    write("synonym-groups.md", "Groups of synonyms",
          "In the order of the deck. The number before a member is its "
          "synonym number. `Own def.` is the definition written for that "
          "member alone; the cards of all members show the shared one.",
          secs)


if __name__ == "__main__":
    main()
