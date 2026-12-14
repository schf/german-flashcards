"""The senses of the deck with their paradigms, notations and inflection lines.

Reads `tables/senses.tsv` and `tables/forms.tsv`. `senses()` gives the senses
in the order of the deck (S3.2), which is the order of the rows of
`senses.tsv`.

The paradigm of a sense (S2.5) holds the values of `forms.tsv`. One rule is
applied on top of them: a sense in which a noun is not used in the plural, or
an adjective or adverb is not compared, takes the plural (or the comparison)
that the other senses of its lemma with the same gender and class share. A
noun keeps "no plural" where `forms.tsv` states it with the basis `confirmed`
or `reader`.
"""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field

import tables

Paradigm = dict[str, list[str]]

ART = {"m": "der", "f": "die", "n": "das", "pl": "die"}
GEN = {"m": "des", "n": "des", "f": "der"}
AUX = {"haben": "hat", "sein": "ist"}
GORDER = ("m", "f", "n", "pl")
REGISTER = {"colloquial": "(colloquial) ", "formal": "(formal) "}
# the properties that are compared, by part of speech, in the order in which
# the text of a paradigm names them (S2.5)
COMPARED = {
    "Substantiv": ("gender", "plural", "class"),
    "Eigenname": ("gender", "article"),
    "Verb": ("present", "preterite", "participle", "auxiliary"),
    "Adjektiv": ("comparative", "superlative"),
    "Adverb": ("comparative", "superlative"),
}


@dataclass
class Sense:
    """One row of `tables/senses.tsv` with its paradigm."""

    n: str
    word: str
    lemma: str
    pos: str
    sense: str
    rank: str
    pattern: str
    register: str
    english: str
    definition: str
    synonym_number: str
    usage: str
    example: str
    example_english: str
    par: Paradigm = field(default_factory=dict, init=False)
    plural_use: bool = field(default=False, init=False)

    @property
    def key(self) -> str:
        """The key of the sense (S1)."""
        return f"{self.lemma} | {self.pos} | {self.sense}"

    @property
    def source(self) -> tuple[str, str, str]:
        """What the rows of `forms.tsv` name a sense by."""
        return self.word, self.pos, self.sense

    @property
    def helper(self) -> str:
        """The English helper (S5.3)."""
        return REGISTER.get(self.register, "") + self.english

    @property
    def genders(self) -> list[str]:
        return sorted(self.par.get("gender", []), key=GORDER.index)

    @property
    def paradigm(self) -> str:
        """The compared values as one text; equal texts, equal paradigms."""
        parts = []
        for prop in COMPARED.get(self.pos, ()):
            values = self.genders if prop == "gender" else self.par.get(prop, [])
            parts.append(f"{prop}={' | '.join(values) or '-'}")
        return "; ".join(parts)

    @property
    def unit(self) -> str:
        """A key for the lexical unit of the sense (S2.1)."""
        variants = " | ".join(sorted(self.pattern.split(" | ")))
        return f"{self.lemma}|{self.pos}|{variants}|{self.paradigm}"

    @property
    def bare(self) -> bool:
        """A noun used without article (`Jura` as a subject of study)."""
        return self.pos == "Substantiv" and not self.par.get("gender")

    @property
    def notation(self) -> str:
        """The lexical unit as S2.9 writes it."""
        p = self.par
        with_article = self.pos == "Substantiv" or (
            self.pos == "Eigenname" and p.get("article") == ["yes"]
        )
        if self.bare or not with_article:
            return self.pattern
        genders = self.genders
        article = either(ART[g] for g in genders)
        out = []
        for variant in self.pattern.split(" | "):
            v = f"{article} {variant}".strip()
            if genders == ["pl"]:
                plural = (p.get("plural") or [self.lemma])[0]
                if plural != self.lemma:  # a plural-only use of a noun
                    words = [plural if w == self.lemma else w for w in v.split()]
                    v = " ".join(words)
                v += " (Pl.)"
            out.append(v)
        return " | ".join(out)

    @property
    def line(self) -> str:
        """The inflection line (S7.2), or "" where there is none."""
        if self.pos == "Verb":
            return verb_line(self.lemma, self.par)
        if self.pos == "Substantiv":
            return self.noun_line()
        if self.pos in ("Adjektiv", "Adverb"):
            return comparison_line(self.lemma, self.par)
        return ""

    def noun_line(self) -> str:
        p, genders = self.par, self.genders
        if self.bare:
            return ""
        head = f"{either(ART[g] for g in genders)} {self.lemma}"
        plural = p.get("plural", [])
        if p.get("class") == ["adjectival"]:
            if not plural:  # das Deutsche, the language
                return head + " (kein Plural)"
            return ", ".join(
                [head, ein_form(self.lemma, genders), "die " + "/".join(plural)]
            )
        if self.plural_use:
            return ""
        if genders == ["pl"]:  # die Eltern; die Unterlagen, lemma Unterlage
            return f"die {(plural or [self.lemma])[0]} (nur Plural)"
        parts = [head]
        genitive = "/".join(p.get("genitive", []))
        if "weak" in p.get("class", []) and genitive:
            parts.append(f"{either(GEN[g] for g in genders if g in GEN)} {genitive}")
        if not plural:
            return ", ".join(parts) + " (kein Plural)"
        return ", ".join([*parts, "die " + either(plural)])


def either(values: Iterable[str]) -> str:
    """Values of which either holds, joined by a slash (S7.2)."""
    return "/".join(dict.fromkeys(values))


def ein_form(lemma: str, genders: list[str]) -> str:
    """The form after *ein* of a noun of the adjectival class (S7.2)."""
    base = lemma if lemma.endswith("e") else lemma.removesuffix("r").removesuffix("s")
    forms = {"m": f"ein {base}r", "f": f"eine {base}", "n": f"ein {base}s"}
    return either(forms[g] for g in genders if g in forms)


def present_differs(lemma: str, present: str) -> bool:
    """Whether the stem of the third person differs from the infinitive's."""
    stem = lemma[:-2] if lemma.endswith("en") else lemma[:-1]
    words = present.split()
    joined = "".join(words[1:] + words[:1]) if len(words) > 1 else present
    return joined not in (stem + "t", stem + "et", stem)


def verb_line(lemma: str, p: Paradigm) -> str:
    parts = [lemma]
    present = p.get("present", [])
    if any(present_differs(lemma, form) for form in present):
        parts.append(either(present))
    if p.get("preterite"):
        parts.append(either(p["preterite"]))
    if p.get("participle"):
        aux = either(AUX.get(a, a) for a in p.get("auxiliary", []))
        parts.append(f"{aux} {either(p['participle'])}".strip())
    return ", ".join(parts)


def regular_comparison(lemma: str, comparative: str) -> bool:
    """A comparative in -er, also with the e that -el, -er and -en drop."""
    regular = {lemma + "er", lemma + "r"}
    for end in ("el", "er", "en"):
        if lemma.endswith(end):
            regular.add(lemma[:-2] + end[1] + "er")
    return comparative in regular


def comparison_line(lemma: str, p: Paradigm) -> str:
    comparative = p.get("comparative", [])
    if not comparative or all(regular_comparison(lemma, c) for c in comparative):
        return ""
    parts = [lemma, either(comparative)]
    if p.get("superlative"):
        parts.append("am " + either(p["superlative"]))
    return ", ".join(parts)


def values(text: str) -> list[str]:
    """The values of a property: `Joghurts | Joghurte`; `-` is none."""
    return [v.strip() for v in text.split("|") if v.strip() not in ("", "-")]


def share_plural(group: list[Sense], firm: set[tuple[str, str, str]]) -> None:
    """Give the senses of a noun without a plural the one that the others
    share (S2.5), and mark the senses used only in the plural beside a
    singular."""
    for s in group:
        p = s.par
        if p.get("plural") or p.get("gender") == ["pl"] or s.source in firm:
            continue  # der Rat "advice" keeps no plural beside Räte
        others = [
            o
            for o in group
            if o.par.get("plural") and o.par.get("gender") == p.get("gender")
        ]
        same_class = [o for o in others if o.par.get("class") == p.get("class")]
        plurals = {tuple(o.par["plural"]) for o in same_class}
        others = [o for o in others if tuple(o.par["plural"]) in plurals]
        if len(plurals) == 1:
            p["plural"] = list(others[0].par["plural"])
            p["genitive"] = list(others[0].par.get("genitive", []))
    singular = any(o.par.get("gender", ["pl"]) != ["pl"] for o in group)
    for s in group:
        s.plural_use = s.par.get("gender") == ["pl"] and singular


def share_comparison(group: list[Sense]) -> None:
    """Give the senses of an adjective or adverb that are not compared the
    comparison that the others share (S2.5)."""
    compared = {
        (tuple(o.par["comparative"]), tuple(o.par.get("superlative", [])))
        for o in group
        if o.par.get("comparative")
    }
    if len(compared) != 1:
        return
    comparative, superlative = next(iter(compared))
    for s in group:
        if not s.par.get("comparative"):
            s.par["comparative"] = list(comparative)
            s.par["superlative"] = list(superlative)


def senses() -> list[Sense]:
    """The senses of the deck, in its order."""
    out = [Sense(**row) for row in tables.read(tables.TABLES / "senses.tsv")]
    by_source = {s.source: s for s in out}
    if len(by_source) != len(out) or len({s.key for s in out}) != len(out):
        raise SystemExit("senses.tsv: a sense stands twice")
    firm = set()  # senses known to have no plural
    for r in tables.read(tables.TABLES / "forms.tsv"):
        source = (r["word"], r["pos"], r["sense"])
        if source not in by_source:
            raise SystemExit(f"forms.tsv: no sense {source}")
        by_source[source].par[r["property"]] = values(r["value"])
        firm_basis = r["basis"] in ("confirmed", "reader")
        if r["property"] == "plural" and r["value"] == "-" and firm_basis:
            firm.add(source)
    groups = defaultdict(list)
    for s in out:
        groups[(s.lemma, s.pos)].append(s)
    for (_, pos), group in groups.items():
        if pos == "Substantiv":
            share_plural(group, firm)
        elif pos in ("Adjektiv", "Adverb"):
            share_comparison(group)
    return out
