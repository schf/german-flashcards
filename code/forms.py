#!/usr/bin/env python3
"""D5: the inflected forms of every lexical unit.

Usage: forms.py  -> build/forms.tsv

For every lexical unit (build/lexical-units.tsv), the forms that the kaikki
entries of its senses list, from both extracts: `lemma`, `pos`, `paradigm`,
`form`, `tags`, `on_note`. A form is one word, or the words of a verb form
whose prefix stands apart (`fängt an`); pronouns and articles that the
tables print with a form are taken off. Left out: forms that a source marks
as rare, dated or regional (S4.3); forms put together with an auxiliary
(perfect, future, passive), whose words are forms of their own lemmas;
diminutives, abbreviations and variant spellings, which are other words;
and a plural form of a noun that does not belong to a plural of the
paradigm of the unit. A word without entry has the forms written for it; a
sense of the adjectival class has the endings of an adjective.

`tags` are the tags of the source, sorted, the two extracts joined by ` / `.
`on_note` is `yes` for the forms of the inflection line (S7.2); the line
itself is put together from the paradigm (code/inflection.py).

Beyond the tables, `allowed()` gives the forms that simple German (S1)
allows for a lemma that is an adjective or a verb: the declined forms of
the comparative and the superlative and of the two participles, by rule.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
DROP = {"abbreviation", "diminutive", "variant", "alternative",
        "table-tags", "inflection-template", "class", "auxiliary",
        "multiword-construction", "error-unrecognized-form",
        "perfect", "pluperfect", "future-i", "future-ii", "future",
        "processual-passive", "statal-passive", "romanization",
        "feminine-form", "masculine-form", "augmentative", "symbol",
        "physics", "error-unknown-tag", "affective", "also"}
MARK = {"rare", "archaic", "obsolete", "dated", "regional", "colloquial",
        "Austria", "Switzerland", "Southern-Germany", "uncommon", "outdated",
        "Austrian German", "Swiss Standard German", "South-German",
        "North German", "poetic", "nonstandard", "dialectal", "proscribed",
        "Liechtenstein", "Bavarian", "informal", "literary", "humorous",
        "Northwest-German", "Alemannic", "formal", "jargon", "casual",
        "Swiss"}
LEAD = {"ich", "du", "er", "sie", "es", "er/sie/es", "wir", "ihr", "der",
        "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem",
        "einer", "eines", "kein", "keine", "keinen", "keinem", "keiner",
        "keines", "am", "ist", "sind", "dass", "(des)", "(dem)", "(den)",
        "(der)", "(die)", "(das)"}
ENDINGS = ("e", "em", "en", "er", "es")


def entry_forms(d):
    """[(form, tags)] of one kaikki entry."""
    out = []
    for fo in d.get("forms", []):
        tags = set(fo.get("tags", []))
        if tags & DROP or tags & MARK:
            continue
        if d.get("pos") == "noun" and tags and tags <= {
                "feminine", "masculine", "neuter"}:
            continue                # another word (Hündin), not a form
        words = fo["form"].strip().strip("!").split()
        while len(words) > 1 and words[0] in LEAD:
            words = words[1:]
        form = " ".join(words)
        if not form or form in ("-", "—", "–") or "…" in form \
                or not re.fullmatch(r"[^\W\d_]+([ -][^\W\d_]+)*", form):
            continue
        if len(words) > 2 or (len(words) == 2 and d.get("pos") != "verb"
                              and " " not in d["word"]):
            continue
        out.append((form, " ".join(sorted(tags))))
    out.append((d["word"], "lemma"))
    return out


def declined(stem):
    return [stem + e for e in ENDINGS]


def allowed(lemma, pos, forms, par):
    """Further forms of simple German, by rule (S1)."""
    out = set()
    if pos == "Adjektiv":
        for c in par.get("comparative", []):
            out.update(declined(c))
        for s in par.get("superlative", []):
            out.update(declined(s.removesuffix("en")))
    if pos == "Verb":
        for p in par.get("participle", []):
            out.update(declined(p))
        out.update(declined(lemma + "d"))
        out.add(lemma + "d")
    return out


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t"))


def paradigm_dict(text):
    out = {}
    for part in text.split("; "):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k] = [x for x in v.split(" | ") if x != "-"]
    return out


def main():
    entries = {}
    for line in open(BUILD / "items.jsonl"):
        it = json.loads(line)
        if it["source"].endswith("kaikki"):
            entries[it["item"]] = json.loads(it["text"])
    srcs = defaultdict(set)          # (lemma, pos, sense) -> entries
    for r in tsv(ROOT / "judgements/wordings.tsv"):
        if r["entry"]:
            srcs[(r["lemma"], r["pos"], r["sense"])].add(r["entry"])
    written = {}
    for line in open(ROOT / "judgements/no-entry-words.jsonl"):
        d = json.loads(line)
        written["written:" + d["word"]] = d
    members = defaultdict(set)
    for r in tsv(BUILD / "unit-senses.tsv"):
        members[r["unit"]] |= srcs[(r["lemma"], r["pos"], r["sense"])]
    rows, seen = [], set()
    for u in tsv(BUILD / "lexical-units.tsv"):
        par = paradigm_dict(u["paradigm"])
        got = defaultdict(set)
        for e in sorted(members[u["unit"]]):
            if e in entries:
                for form, tags in entry_forms(entries[e]):
                    got[form].add(tags)
            elif e in written:
                w = written[e]
                for k in ("word", "genitive", "plural", "comparative",
                          "superlative"):
                    if isinstance(w.get(k), str) and w[k] not in ("", "-"):
                        got[w[k].removeprefix("am ")].add(k)
        plurals = par.get("plural", [])
        if par.get("class") == ["adjectival"]:
            stem = u["lemma"].removesuffix("e")
            got = defaultdict(set, {f: {"adjectival"}
                                    for f in declined(stem)})
        line = set(par.get("plural", []) + par.get("present", [])
                   + par.get("preterite", []) + par.get("participle", [])
                   + par.get("comparative", []) + par.get("superlative", [])
                   + [u["lemma"]])
        for form, tags in sorted(got.items()):
            tg = " / ".join(sorted(tags))
            if u["pos"] == "Substantiv" and plurals and "plural" in tg \
                    and "singular" not in tg and \
                    not any(form.startswith(p) for p in plurals):
                continue
            key = (u["lemma"], u["pos"], u["paradigm"], form)
            if key in seen:
                continue
            seen.add(key)
            rows.append([u["lemma"], u["pos"], u["paradigm"], form, tg,
                         "yes" if form in line else ""])
    with open(BUILD / "forms.tsv", "w") as f:
        f.write("lemma\tpos\tparadigm\tform\ttags\ton_note\n")
        f.writelines("\t".join(r) + "\n" for r in rows)
    print(len(rows), "forms of", len({tuple(r[:3]) for r in rows}),
          "paradigms")


if __name__ == "__main__":
    main()
