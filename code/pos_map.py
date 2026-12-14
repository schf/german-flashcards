"""The parts of speech of the spec (S2.3) for the entries of the two sources
(S9.4).

`code/pos-map.tsv` holds one row per tag: `source` (`de` or `en`), `tag` (the
German Wiktionary's own name of the class, or the `pos` of the English
extract), `pos` (one of the thirteen names, `-` for a tag that gives no part
of speech, `?` for a tag that is decided for each entry), `rule`.

The three tags with `?` are decided so:
- a name of the English Wiktionary is `Eigenname`, or `-` when every sense
  of the entry is a family name or a given name;
- a conjunction of the English Wiktionary takes the tag that the German
  Wiktionary gives the same title (`Konjunktion` or `Subjunktion`) when it
  gives exactly one of the two, else the row of `code/pos-entries.tsv`;
- an abbreviation of the German Wiktionary takes the row of
  `code/pos-entries.tsv` (`source`, `title`, `tag`, `pos`, `reason`).
`conjunction_tags` must be filled from the German entries before an English
conjunction is asked for (`load_conjunctions`).
"""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
POS = ("Verb", "Substantiv", "Adjektiv", "Adverb", "Präposition",
       "Konjunktion", "Subjunktion", "Artikel", "Pronomen", "Numerale",
       "Partikel", "Interjektion", "Eigenname")
MAP = {(r["source"], r["tag"]): r["pos"] for r in csv.DictReader(
    open(HERE / "pos-map.tsv"), delimiter="\t")}
ENTRIES = {(r["source"], r["title"], r["tag"]): r["pos"]
           for r in csv.DictReader(open(HERE / "pos-entries.tsv"),
                                   delimiter="\t")}
PERSON_NAME = re.compile(r"\b(surname|given name)\b")
conjunction_tags = {}  # title -> set of German conjunction tags


def load_conjunctions(items=HERE.parent / "build/items.jsonl"):
    for line in open(items):
        it = json.loads(line)
        if it["source"] == "de-kaikki":
            t = json.loads(it["text"]).get("pos_title")
            if t in ("Konjunktion", "Subjunktion"):
                conjunction_tags.setdefault(it["title"], set()).add(t)


def tag(source, entry):
    """The tag of a kaikki entry that the tables are keyed by."""
    return entry.get("pos_title") if source == "de" else entry.get("pos")


def pos(source, entry):
    """One of POS, or `-`. An unknown tag or entry raises KeyError."""
    t = tag(source, entry)
    p = MAP[(source, t)]
    if p != "?":
        return p
    title = entry["word"]
    if (source, t) == ("en", "name"):
        glosses = [(s.get("glosses") or [""])[-1]
                   for s in entry.get("senses", [])
                   if not s.get("form_of")]
        person = glosses and all(PERSON_NAME.search(g) for g in glosses)
        return "-" if person else "Eigenname"
    if (source, t) == ("en", "conj"):
        if not conjunction_tags:
            load_conjunctions()
        de = conjunction_tags.get(title, set())
        if len(de) == 1:
            return next(iter(de))
    return ENTRIES[(source, title, t)]
