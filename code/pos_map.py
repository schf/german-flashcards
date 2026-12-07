"""The parts of speech of the spec (S2.3) for the tags of the two sources.

`code/pos-map.tsv` holds one row per tag: `source` (`de` or `en`), `tag` (the
German Wiktionary's own name of the class, or the `pos` of the English
extract), `pos` (one of the thirteen names, `-` for a tag that gives no part
of speech, `?` for a tag that is decided for each entry), `rule`.
"""
import csv
from pathlib import Path

POS = ("Verb", "Substantiv", "Adjektiv", "Adverb", "Präposition",
       "Konjunktion", "Subjunktion", "Artikel", "Pronomen", "Numerale",
       "Partikel", "Interjektion", "Eigenname")
MAP = {(r["source"], r["tag"]): r["pos"] for r in csv.DictReader(
    open(Path(__file__).with_name("pos-map.tsv")), delimiter="\t")}


def tag(source, entry):
    """The tag of a parsed kaikki entry that the table is keyed by."""
    return entry.get("pos_title") if source == "de" else entry.get("pos")


def pos(source, entry):
    """One of POS, `-`, or `?`. An unknown tag raises KeyError."""
    return MAP[(source, tag(source, entry))]
