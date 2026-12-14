#!/usr/bin/env python3
"""The deck as a text for a person to read.

    review.py  -> build/review/notes.md

Every note in the order of the deck, one field per line. Reads the tables of
the build (code/notes.py).
"""

import textwrap

import tables

WIDTH = 110
NAMES = {
    "Typ": "the note type (not a field)",
    "Lemma": "Lemma",
    "Einh.": "Lexikalische Einheit",
    "Def.": "Definition",
    "Syn.": "Synonymnummer",
    "Engl.": "Englische Hilfe",
    "Gebr.": "Gebrauchshinweis",
    "Beisp.": "Beispiel",
    "B. en.": "Beispiel Englisch",
    "Formen": "Formen",
}
INTRO = (
    "One field per line: a short name of the field, then its content from "
    "column 8. An empty field has only its name. An empty line stands "
    "between two notes."
)


def main() -> None:
    build = tables.BUILD
    sense = {r["id"]: r for r in tables.read(build / "sense-notes.tsv")}
    infl = {r["inflection_id"]: r for r in tables.read(build / "inflection-notes.tsv")}
    lines = ["# All notes in the order of the deck", ""]
    lines += [*textwrap.wrap(INTRO, WIDTH), "", "```text"]
    lines += [f"{k:<7}{v}" for k, v in NAMES.items()] + ["```", "", "```text"]
    order = tables.read(build / "deck-order.tsv")
    for o in order:
        if o["kind"] == "sense":
            s = sense[o["id"]]
            fields = [
                ("Typ", "Bedeutung"),
                ("Lemma", s["numbered_lemma"]),
                ("Einh.", s["numbered_unit"]),
                ("Def.", s["definition"]),
                ("Syn.", s["synonym_number"]),
                ("Engl.", s["helper"]),
                ("Gebr.", s["usage"]),
                ("Beisp.", s["example"]),
                ("B. en.", s["example_english"]),
            ]
        else:
            f = infl[o["id"]]
            fields = [
                ("Typ", "Formen"),
                ("Lemma", f["lemma_with_numbers"]),
                ("Formen", f["inflection_line"]),
            ]
        lines += [f"{k:<7}{v}".rstrip() for k, v in fields] + [""]
    lines[-1] = "```"
    out = build / "review" / "notes.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{out.relative_to(tables.ROOT)}: {len(order)} notes")


if __name__ == "__main__":
    main()
