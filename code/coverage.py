#!/usr/bin/env python3
"""Which facts that the later deliverables use are absent from the word
information, per lemma and part of speech, with both kaikki extracts taken
together. Writes build/coverage.md."""
import json
from collections import defaultdict
from pathlib import Path

B = Path(__file__).resolve().parents[1] / "build"
POS = {"noun": "noun", "verb": "verb", "adj": "adj", "adv": "adv"}


def own(s):
    return not (s.get("form_of") or "form-of" in s.get("tags", []))


def facts(src, e):
    f = set()
    forms = e.get("forms", [])
    tags_e = set(e.get("tags", []))
    stags = set()
    for s in e["senses"]:
        stags |= set(s.get("tags", []))
    head = " ".join(h.get("expansion", "") for h in e.get("head_templates", []))
    if any(own(s) and s.get("glosses") for s in e["senses"]):
        f.add("gloss")
    if any(s.get("examples") for s in e["senses"]):
        f.add("example")
    for fo in forms:
        t = set(fo.get("tags", []))
        if t & {"table-tags", "inflection-template", "variant", "alternative"}:
            if "class" not in t:
                continue
        v = fo.get("form", "")
        if not v or v in ("-", "—", "–"):
            if "plural" in t and (src == "de" and "nominative" in t):
                f.add("no_plural")
            if "singular" in t and "nominative" in t:
                f.add("no_singular")
            continue
        if "plural" in t and ("nominative" in t or t == {"plural"}):
            f.add("plural")
        if "genitive" in t and ("singular" in t or t == {"genitive"}):
            f.add("genitive")
        if "nominative" in t and "singular" in t:
            f.add("singular")
        if "auxiliary" in t and v in ("haben", "sein"):
            f.add("auxiliary")
        if "past" in t and not t & {"participle", "subjunctive",
                                    "subjunctive-ii"}:
            f.add("preterite")
        if ("participle" in t and "past" in t) or "participle-2" in t:
            f.add("participle")
        if "present" in t and (
                "third-person" in t and "singular" in t
                and "subjunctive" not in t and "subjunctive-i" not in t
                or "er" in fo.get("pronouns", [])):
            f.add("present3")
        if "comparative" in t:
            f.add("comparative")
        if "superlative" in t:
            f.add("superlative")
        if "class" in t:
            f.add("verb_class")
        if len(t & {"nominative", "genitive", "dative", "accusative"}) == 1 \
                and t & {"singular", "plural"}:
            f.add("case_form")
        if t & {"first-person", "second-person"} or set(
                fo.get("pronouns", [])) & {"du", "wir", "ihr"}:
            f.add("person_form")
        if t & {"strong", "weak", "mixed"} and t & {
                "nominative", "genitive", "dative", "accusative"}:
            f.add("adj_decl")
    g = (tags_e | stags) & {"masculine", "feminine", "neuter"}
    if g:
        f.add("gender")
    if (tags_e | stags) & {"plural-only", "plural"} and src == "en" \
            or "plural-only" in tags_e | stags or "nur Plural" in json.dumps(
                e.get("notes", ""), ensure_ascii=False):
        f.add("plural_only")
    if "no plural" in head or "uncountable" in stags | tags_e \
            or "no-plural" in stags | tags_e or "singular-only" in stags | tags_e:
        f.add("no_plural")
    if "not-comparable" in stags or "not comparable" in head \
            or "no-comparative" in stags | tags_e:
        f.add("not_comparable")
    if stags & {"strong", "weak", "mixed", "irregular", "preterite-present"}:
        f.add("verb_class")
    if stags & {"transitive", "intransitive", "reflexive", "ditransitive",
                "impersonal", "ambitransitive"}:
        f.add("valency_tag")
    if "indeclinable" in stags | tags_e:
        f.add("indeclinable")
    return f


NEED = {
    "noun": ["gloss", "gender", "plural|no_plural|plural_only",
             "genitive|plural_only", "case_form"],
    "verb": ["gloss", "present3", "preterite", "participle", "auxiliary",
             "verb_class", "person_form", "valency_tag"],
    "adj": ["gloss", "comparative|not_comparable", "superlative|not_comparable",
            "adj_decl|indeclinable"],
    "adv": ["gloss"],
    "other": ["gloss"],
}

have = defaultdict(lambda: defaultdict(set))   # (lemma,pos) -> src -> facts
words = defaultdict(set)
noentry = []
for line in open(B / "word-info.jsonl"):
    d = json.loads(line)
    seen = False
    for lemma, es in d["lemmas"].items():
        for e in es:
            if not e["source"].endswith("kaikki"):
                continue
            if e.get("word", lemma) != lemma and e["item"].split(":")[1].split("#")[0] != lemma:
                pass
            if not any(own(s) for s in e.get("senses", [])):
                continue
            if e.get("pos") == "name":
                continue
            seen = True
            title = e["item"].split(":", 1)[1].rsplit("#", 1)[0]
            pos = POS.get(e.get("pos"), "other")
            src = e["source"][:2]
            have[(title, pos)][src] |= facts(src, e)
            words[(title, pos)].add(d["word"])
    if not seen:
        noentry.append(d["word"])

out = ["# Coverage of the facts that D4 to D10 use", "",
       "Per lemma and part of speech, kaikki entries with a sense of their "
       "own, names left out. A fact counts as present when either extract "
       "has it.", ""]
out.append("Words with no such entry: %d: %s" % (len(noentry), ", ".join(noentry)))
out.append("")
for pos in ("noun", "verb", "adj", "adv", "other"):
    keys = [k for k in have if k[1] == pos]
    out.append("## %s: %d lemmas" % (pos, len(keys)))
    for need in NEED[pos]:
        alts = need.split("|")
        miss = sorted(k[0] for k in keys if not any(
            a in have[k]["de"] | have[k]["en"] for a in alts))
        only = {s: sum(1 for k in keys if any(a in have[k][s] for a in alts))
                for s in ("de", "en")}
        out.append("- %s: absent in both for %d (German extract has it for "
                   "%d, English for %d)%s" % (
                       need, len(miss), only["de"], only["en"],
                       ": " + ", ".join(miss[:80]) if miss else ""))
    out.append("")
(B / "coverage.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
