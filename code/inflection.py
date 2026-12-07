#!/usr/bin/env python3
"""The inflection line of S7.2, put together from a paradigm.

`line(lemma, pos, par, genitive, ein)` gives the line, or "" where S7.2 has
nothing to show. `par` is the paradigm as a dict of lists
(code/forms.py, paradigm_dict); `genitive` is the genitive singular of a
noun of the weak class; `ein` is the form after *ein* of a noun of the
adjectival class.
"""
ART = {"m": "der", "f": "die", "n": "das", "pl": "die"}
GEN = {"m": "des", "n": "des", "f": "der"}
AUX = {"haben": "hat", "sein": "ist"}
GORDER = ("m", "f", "n", "pl")


def either(values):
    return "/".join(dict.fromkeys(values))


def present_differs(lemma, present):
    """Whether the stem of the third person differs from the infinitive's."""
    stem = lemma[:-2] if lemma.endswith("en") else lemma[:-1]
    words = present.split()
    joined = "".join(words[1:] + words[:1]) if len(words) > 1 else present
    return joined not in (stem + "t", stem + "et", stem)


def regular_comparison(lemma, comp):
    cands = {lemma + "er", lemma + "r"}
    for end in ("el", "er", "en"):
        if lemma.endswith(end):
            cands.add(lemma[:-2] + end[1] + "er")
    return comp in cands


def line(lemma, pos, par, genitive="", ein=""):
    if pos == "Verb":
        parts = [lemma]
        pres = par.get("present", [])
        if any(present_differs(lemma, p) for p in pres):
            parts.append(either(pres))
        if par.get("preterite"):
            parts.append(either(par["preterite"]))
        if par.get("participle"):
            aux = either(AUX.get(a, a) for a in par.get("auxiliary", []))
            parts.append((aux + " " + either(par["participle"])).strip())
        return ", ".join(parts)
    if pos == "Substantiv":
        g = sorted(par.get("gender", []), key=GORDER.index)
        if g == ["pl"]:
            return f"die {lemma} (nur Plural)"
        art = either(ART[x] for x in g)
        parts = [f"{art} {lemma}".strip()]
        cls = par.get("class", [])
        if cls == ["adjectival"]:
            if ein:
                parts.append(ein)
            parts.append("die " + either(par.get("plural") or [lemma + "n"]))
            return ", ".join(parts)
        if "weak" in cls and genitive:
            parts.append(either(GEN[x] for x in g if x in GEN) + " "
                         + genitive)
        if par.get("plural"):
            parts.append("die " + either(par["plural"]))
            return ", ".join(parts)
        return ", ".join(parts) + " (kein Plural)"
    if pos in ("Adjektiv", "Adverb"):
        comp = par.get("comparative", [])
        if not comp or all(regular_comparison(lemma, c) for c in comp):
            return ""
        parts = [lemma, either(comp)]
        if par.get("superlative"):
            parts.append("am " + either(par["superlative"]))
        return ", ".join(parts)
    return ""


if __name__ == "__main__":
    t = [("gehen", "Verb", dict(present=["geht"], preterite=["ging"],
                                participle=["gegangen"], auxiliary=["sein"])),
         ("sehen", "Verb", dict(present=["sieht"], preterite=["sah"],
                                participle=["gesehen"], auxiliary=["haben"])),
         ("anfangen", "Verb", dict(present=["fängt an"], preterite=["fing an"],
                                   participle=["angefangen"],
                                   auxiliary=["haben"])),
         ("schwimmen", "Verb", dict(present=["schwimmt"],
                                    preterite=["schwamm"],
                                    participle=["geschwommen"],
                                    auxiliary=["sein", "haben"])),
         ("Joghurt", "Substantiv", dict(gender=["m", "n"],
                                        plural=["Joghurts"],
                                        **{"class": ["strong"]})),
         ("Milch", "Substantiv", dict(gender=["f"], plural=[],
                                      **{"class": ["strong"]})),
         ("Eltern", "Substantiv", dict(gender=["pl"])),
         ("alt", "Adjektiv", dict(comparative=["älter"],
                                  superlative=["ältesten"])),
         ("dunkel", "Adjektiv", dict(comparative=["dunkler"],
                                     superlative=["dunkelsten"])),
         ("gern", "Adverb", dict(comparative=["lieber"],
                                 superlative=["liebsten"]))]
    for lemma, pos, par in t:
        print(line(lemma, pos, par))
    print(line("Student", "Substantiv", dict(
        gender=["m"], plural=["Studenten"], **{"class": ["weak"]}),
        "Studenten"))
    print(line("Angestellte", "Substantiv", dict(
        gender=["m", "f"], plural=["Angestellten"],
        **{"class": ["adjectival"]}), "", "ein Angestellter"))
