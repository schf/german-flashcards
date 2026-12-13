#!/usr/bin/env python3
"""The senses of the deck with their paradigms and notations, from the
checked alternative source.

    python3 code/alt_units.py  -> build/senses.tsv

Reads judgements/alt/senses-checked.tsv and judgements/alt/forms-checked.tsv
(code/alt_check.py apply). `senses()` gives one dict per sense, in the order
of the deck (S3.2): the position of the word in the word list, then the rank
of the sense within its word.

The paradigm of a sense (S2.5) holds the checked values of its forms. One
rule is applied on top of them: a sense in which a noun is not used in the
plural, or an adjective or adverb is not compared, while the other senses of
its lemma with the same gender and class all share one plural (or one
comparison), takes that plural (or comparison). So `(kein Plural)` stands
only on a noun that has no plural in any sense, and one inflection note
covers the countable and the uncountable sense of a noun.

The lexical unit of a sense (S2.1) is its lemma, part of speech, pattern
(the set of its variants) and paradigm; `unit` is a key for it.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inflection  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
ALT = ROOT / "judgements/alt"
ART = {"m": "der", "f": "die", "n": "das", "pl": "die"}
GORDER = ("m", "f", "n", "pl")
ORDER = {"Substantiv": ("gender", "plural", "class"),
         "Eigenname": ("gender", "article"),
         "Verb": ("present", "preterite", "participle", "auxiliary"),
         "Adjektiv": ("comparative", "superlative"),
         "Adverb": ("comparative", "superlative")}


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))


def values(text):
    return [v.strip() for v in text.split("|") if v.strip() not in ("", "-")]


def paradigm_text(pos, p):
    parts = []
    for prop in ORDER.get(pos, ()):
        v = p.get(prop, [])
        if prop == "gender":
            v = sorted(v, key=GORDER.index)
        parts.append(f"{prop}={' | '.join(v) or '-'}")
    return "; ".join(parts)


def bare(lemma, pos, p):
    """A noun used without article (Sonstiges as a heading on forms, Jura as
    a subject of study): its gender is `-`. It is shown without article and
    has no inflection line."""
    return pos == "Substantiv" and not p.get("gender")


def notation(lemma, pos, pattern, p):
    """S2.9: the pattern; a noun, and a name used with the article, with its
    article or articles; a noun used only in the plural with `(Pl.)`."""
    if bare(lemma, pos, p):
        return pattern
    if pos == "Substantiv" or (pos == "Eigenname"
                               and p.get("article") == ["yes"]):
        g = sorted(p.get("gender", []), key=GORDER.index)
        art = "/".join(dict.fromkeys(ART[x] for x in g))
        out = []
        for v in pattern.split(" | "):
            v = f"{art} {v}".strip()
            if g == ["pl"]:
                pl = (p.get("plural") or [lemma])[0]
                if pl != lemma:         # a plural-only use of a noun
                    v = " ".join(pl if w == lemma else w for w in v.split())
                v += " (Pl.)"
            out.append(v)
        return " | ".join(out)
    return pattern


def ein_form(lemma, genders):
    """The form after *ein* of a noun of the adjectival class (S7.2)."""
    base = lemma[:-1] if lemma.endswith(("er", "es")) and not \
        lemma.endswith("e") else lemma
    f = {"m": f"ein {base}r", "f": f"eine {base}", "n": f"ein {base}s"}
    return "/".join(dict.fromkeys(f[g] for g in genders if g in f))


def senses():
    par = defaultdict(dict)             # (word, pos, sense) -> {prop: [v]}
    firm = set()                        # senses known to have no plural
    for r in tsv(ALT / "forms-checked.tsv"):
        par[(r["word"], r["pos"], r["sense"])][r["property"]] = \
            values(r["value"])
        if r["property"] == "plural" and r["value"] == "-" \
                and r["basis"] in ("confirmed", "reader"):
            firm.add((r["word"], r["pos"], r["sense"]))
    rows = tsv(ALT / "senses-checked.tsv")
    by = defaultdict(list)
    for r in rows:
        r["par"] = par.get((r["word"], r["pos"], r["sense"]), {})
        by[(r["lemma"], r["pos"])].append(r)
    for (lemma, pos), rs in by.items():
        if pos == "Substantiv":
            for r in rs:
                p = r["par"]
                if p.get("plural") or p.get("gender") == ["pl"] \
                        or (r["word"], r["pos"], r["sense"]) in firm:
                    continue            # der Rat "advice" beside Räte
                same = {tuple(o["par"]["plural"]) for o in rs
                        if o["par"].get("plural")
                        and o["par"].get("gender") == p.get("gender")
                        and o["par"].get("class") == p.get("class")}
                if len(same) == 1:
                    o = next(o for o in rs if o["par"].get("plural")
                             and tuple(o["par"]["plural"]) in same
                             and o["par"].get("gender") == p.get("gender"))
                    p["plural"] = list(o["par"]["plural"])
                    p["genitive"] = list(o["par"].get("genitive", []))
        elif pos in ("Adjektiv", "Adverb"):
            comp = {(tuple(o["par"].get("comparative", [])),
                     tuple(o["par"].get("superlative", [])))
                    for o in rs if o["par"].get("comparative")}
            if len(comp) == 1:
                c, s = next(iter(comp))
                for r in rs:
                    if not r["par"].get("comparative"):
                        r["par"]["comparative"] = list(c)
                        r["par"]["superlative"] = list(s)
    for (lemma, pos), rs in by.items():
        # a sense used only in the plural, of a noun that has a singular in
        # another sense: its inflection is that of the other senses
        if pos == "Substantiv":
            for r in rs:
                r["plural_use"] = r["par"].get("gender") == ["pl"] and any(
                    o["par"].get("gender", ["pl"]) != ["pl"] for o in rs)
    out = []
    for r in rows:                      # the order of the deck
        lemma, pos, p = r["lemma"], r["pos"], r["par"]
        ptext = paradigm_text(pos, p)
        variants = " | ".join(sorted(r["pattern"].split(" | ")))
        r.update(key=f"{lemma} | {pos} | {r['sense']}",
                 paradigm=ptext,
                 notation=notation(lemma, pos, r["pattern"], p),
                 unit=f"{lemma}|{pos}|{variants}|{ptext}")
        out.append(r)
    keys = [r["key"] for r in out]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        sys.exit(f"a key is used twice: {sorted(dup)[:10]}")
    return out


def line(r):
    """The inflection line of a sense (S7.2), or ""."""
    p = r["par"]
    if bare(r["lemma"], r["pos"], p):
        return ""
    if p.get("class") == ["adjectival"]:
        g = sorted(p.get("gender", []), key=GORDER.index)
        head = "/".join(dict.fromkeys(ART[x] for x in g)) + " " + r["lemma"]
        if not p.get("plural"):         # das Deutsche, the language
            return head + " (kein Plural)"
        return ", ".join([head, ein_form(r["lemma"], g),
                          "die " + "/".join(p["plural"])])
    if r.get("plural_use"):
        return ""
    if p.get("gender") == ["pl"] and p.get("plural", [r["lemma"]])[0] \
            != r["lemma"]:              # die Unterlagen, lemma Unterlage
        return f"die {p['plural'][0]} (nur Plural)"
    return inflection.line(r["lemma"], r["pos"], p,
                           "/".join(p.get("genitive", [])))


def main():
    rs = senses()
    with open(BUILD / "senses.tsv", "w") as f:
        f.write("key\tn\tword\tlemma\tpos\tsense\trank\tnotation\tparadigm"
                "\tinflection_line\tenglish\n")
        for r in rs:
            f.write("\t".join([r["key"], r["n"], r["word"], r["lemma"],
                               r["pos"], r["sense"], r["rank"],
                               r["notation"], r["paradigm"], line(r),
                               r["english"]]) + "\n")
    print(len(rs), "senses,", len({r["lemma"] for r in rs}), "lemmas,",
          len({r["unit"] for r in rs}), "lexical units")


if __name__ == "__main__":
    main()
