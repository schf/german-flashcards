#!/usr/bin/env python3
"""The check of the alternative source (judgements/alt) and its outcome.

    python3 code/alt_check.py forms    -> judgements/alt/forms-status.tsv
    python3 code/alt_check.py batch N  -> prints batch N for the reader
    python3 code/alt_check.py apply    -> judgements/alt/senses-checked.tsv,
                                          judgements/alt/forms-checked.tsv

`forms` puts every value of the two drafts of the forms (forms.tsv) beside
what the references hold for the lemma: the paradigms taken from Wiktionary
(W: build/lexical-units.tsv, build/forms.tsv), the word lists of the
Goethe-Institut (G), the Ding dictionary (D) and the valency dictionary of
the IDS (E) (code/reference.py). The state of a value:

  confirmed    the drafts agree and a reference holds every value
  unconfirmed  the drafts agree and no reference says anything
  conflict     the drafts agree and no reference that says something holds
               the value
  settled      the drafts differ, or one is unsure, and exactly one of them
               is held by the references: that one is taken
  open         the drafts differ and the references do not settle it

`batch` prints the words of one batch with everything known about them:
senses, forms with their state, the findings of the check against
Wiktionary, the doubts of the decider, what the third draft holds besides,
the findings of the audit, and the readings of the valency dictionary.

`apply` reads judgements/alt/fixes.tsv, the decisions of the reader, and
writes the checked tables. A row of the fixes: `word`, `pos`, `sense`,
`field`, `value`, `note`. `field` is a column of the senses (`pattern`,
`register`, `english`, `german`, `example`, `rank`, `lemma`, `pos`);
`delete` (the sense is dropped); `add` (a new sense: `value` holds `rank ;;
pattern ;; register ;; english ;; german ;; example`, and `lemma=...` may
stand in the note's place when it differs from the word); or
`form:property` (the value of a property of the forms of that sense, also
for a sense that was added); or `word` (the sense moves under another word
of the list, which S3.1 makes the first word that leads to its lemma). Where
a word holds the same part of speech and number under two lemmas, `sense` is
written `number@lemma`. Ranks are made 1 to n again for each word, in
the order of the given ranks; a rank such as `1.5` puts a sense between two.
"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
REF = BUILD / "reference"
J = ROOT / "judgements"
ALT = J / "alt"
PER_BATCH = 110
PROPS = {"Substantiv": ("gender", "genitive", "plural", "class"),
         "Verb": ("present", "preterite", "participle", "auxiliary",
                  "separable"),
         "Adjektiv": ("comparative", "superlative", "declines", "use"),
         "Adverb": ("comparative", "superlative"),
         "Eigenname": ("gender", "article"), "Numerale": (),
         "Interjektion": ()}
ART = {"der": "m", "die": "f", "das": "n"}


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))


def vals(text):
    return {v.strip().rstrip("?") for v in text.split("|") if v.strip()}


# ---------------------------------------------------------------- references

def stem_parts(text):
    """(present, preterite, participle, auxiliary) sets from `versteht -
    verstand - hat verstanden`."""
    p = [x.strip() for x in re.split(r"\s+[-–]\s+|\s+[-–]$", text.strip())
         if x.strip()]
    if len(p) != 3:
        return None
    clean = lambda t: {re.sub(r"\bsich\b", "", v).strip()
                       for v in re.split(r"\s*/\s*|\s*,\s*", t) if v.strip()}
    m = re.match(r"^((?:hat|ist)(?:\s*/\s*(?:hat|ist))?)\s+(.*)$", p[2])
    if not m:
        return None
    aux = {"haben" if a.strip() == "hat" else "sein"
           for a in m.group(1).split("/")}
    return clean(p[0]), clean(p[1]), clean(m.group(2)), aux


def references():
    """{(lemma, pos, property): {source letter: set of values}}"""
    ref = defaultdict(lambda: defaultdict(set))
    for u in tsv(BUILD / "lexical-units.tsv"):
        for part in u["paradigm"].split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                ref[(u["lemma"], u["pos"], k.strip())]["W"] |= vals(v)
    for r in tsv(BUILD / "forms.tsv"):
        if r["pos"] == "Substantiv" and "genitive singular" in r["tags"]:
            ref[(r["lemma"], "Substantiv", "genitive")]["W"].add(r["form"])
    gp = REF / "goethe.tsv"
    for r in tsv(gp) if gp.exists() else []:
        l = r["lemma"]
        if r["pos"] == "Substantiv":
            for pos in ("Substantiv", "Eigenname"):
                if r["c"] in ("Pl.", "nur Pl."):
                    ref[(l, pos, "gender")]["G"].add("pl")
                    continue
                ref[(l, pos, "gender")]["G"] |= {ART[a] for a in
                                                 r["a"].split("/")}
                if r["b"]:
                    ref[(l, pos, "plural")]["G"].add(r["b"])
                elif r["c"] in ("Sg.", "nur Sg."):
                    ref[(l, pos, "plural")]["G"].add("-")
        else:
            m = re.match(r"^((?:hat|ist)(?:/(?:hat|ist))?)(?: sich)? (.+)$",
                         r["d"])
            if not m:
                continue
            ref[(l, "Verb", "present")]["G"].add(r["b"].replace(" sich", ""))
            ref[(l, "Verb", "preterite")]["G"].add(r["c"].replace(" sich",
                                                                  ""))
            ref[(l, "Verb", "participle")]["G"] |= set(m.group(2).split("/"))
            ref[(l, "Verb", "auxiliary")]["G"] |= {
                "haben" if a == "hat" else "sein"
                for a in m.group(1).split("/")}
    dp = REF / "ding.tsv"
    for r in tsv(dp) if dp.exists() else []:
        l = r["lemma"]
        if r["pos"] == "Substantiv":
            for pos in ("Substantiv", "Eigenname"):
                ref[(l, pos, "gender")]["D"] |= vals(r["a"])
                ref[(l, pos, "plural")]["D"] |= vals(r["b"])
        else:
            for prop, col in (("present", "a"), ("preterite", "b"),
                              ("participle", "c"), ("auxiliary", "d")):
                ref[(l, "Verb", prop)]["D"] |= vals(r[col])
    ep = REF / "evalbu.tsv"
    for r in tsv(ep) if ep.exists() else []:
        if r["reading"] != "0":
            continue
        sp = stem_parts(r["structure"])
        if sp:
            for prop, v in zip(("present", "preterite", "participle",
                                "auxiliary"), sp):
                ref[(r["lemma"], "Verb", prop)]["E"] |= v
    return ref


def gen_key(v):
    return re.sub(r"e?s$", "", v)


def forms_status():
    ref = references()
    rows, count = [], defaultdict(int)
    for r in tsv(ALT / "forms.tsv"):
        k = (r["lemma"], r["pos"], r["property"])
        a, b = vals(r["sonnet"]), vals(r["opus"])
        prop = r["property"]
        srcs = {s: v for s, v in ref.get(k, {}).items() if v}
        if prop == "separable":         # follows from the present form
            srcs = {}
        held = set().union(*srcs.values()) if srcs else set()
        if prop == "genitive":
            norm = lambda s: {gen_key(x) for x in s}
            a_n, b_n, held_n = norm(a), norm(b), norm(held)
        else:
            a_n, b_n, held_n = a, b, held
        unsure = "?" in r["sonnet"] + r["opus"]
        if a_n == b_n or not a or not b:
            value = r["opus"].rstrip("?") or r["sonnet"].rstrip("?")
            cand = b_n or a_n
            state = "unconfirmed" if not srcs else \
                "confirmed" if cand <= held_n else "conflict"
            if unsure and state == "unconfirmed":
                state = "open"
        else:
            ina, inb = bool(srcs) and a_n <= held_n, \
                bool(srcs) and b_n <= held_n
            if ina != inb:
                value = (r["sonnet"] if ina else r["opus"]).rstrip("?")
                state = "settled"
            else:
                value, state = "", "open"
        count[state] += 1
        rows.append([r["lemma"], r["pos"], r["sense"], prop, r["sonnet"],
                     r["opus"], value, state,
                     "; ".join(f"{s}:{'|'.join(sorted(v))}"
                              for s, v in sorted(srcs.items()))])
    with open(ALT / "forms-status.tsv", "w") as f:
        f.write("lemma\tpos\tsense\tproperty\tsonnet\topus\tvalue\tstate"
                "\treferences\n")
        f.writelines("\t".join(r) + "\n" for r in rows)
    print(len(rows), "values:", dict(count))


# --------------------------------------------------------------------- batch

SHOWN = {"Substantiv": ("gender", "genitive", "plural", "class"),
         "Verb": ("present", "preterite", "participle", "auxiliary"),
         "Adjektiv": ("comparative", "superlative"),
         "Adverb": ("comparative", "superlative"),
         "Eigenname": ("gender", "article")}


def irregular(lemma, values):
    """Whether a comparative is not the lemma with -er (S7.2)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import inflection
    return any(v != "-" and not inflection.regular_comparison(lemma, v)
               for v in values)


def forms_view(lemma, pos, st, plurals):
    """The values that reach a card, each with a mark of its state: none
    when a reference confirms it, `?` when no reference speaks, `~` when the
    references settled a difference between the drafts, `!...!` when it is
    for the reader to decide."""
    bits = []
    for prop in SHOWN.get(pos, ()):
        x = st.get(prop)
        if not x:
            continue
        s, v = x["state"], x["value"]
        both = vals(x["sonnet"]) | vals(x["opus"])
        refs = {t for part in x["references"].split("; ") if part
                for t in part.split(":", 1)[1].split("|")}
        if prop in ("comparative", "superlative"):
            c = st.get("comparative", x)
            crefs = {t for part in c["references"].split("; ") if part
                     for t in part.split(":", 1)[1].split("|")}
            if not irregular(lemma, vals(c["sonnet"]) | vals(c["opus"])
                             | crefs):
                continue                # regular: nothing reaches a card
        if prop == "plural" and s in ("conflict", "open", "settled") \
                and both - {"-"} <= refs and "-" in both \
                and plurals.get((lemma, pos)):
            bits.append("|".join(sorted(both - {"-"})) or "-(other sense: "
                        + "|".join(sorted(plurals[(lemma, pos)])) + ")")
            continue
        if prop == "genitive" and s == "confirmed" and all(
                g in (lemma, lemma + "s", lemma + "es") for g in vals(v)):
            continue
        if prop == "class" and s == "confirmed" and v == "strong":
            continue
        if s == "confirmed":
            bits.append(v)
        elif s == "unconfirmed":
            bits.append(v + "?")
        elif s == "settled":
            bits.append(f"{v}~(S:{x['sonnet']} O:{x['opus']})")
        elif s == "conflict":
            bits.append(f"!{prop}={v} REF {x['references']}!")
        else:
            bits.append(f"!{prop} OPEN S:{x['sonnet']} O:{x['opus']} "
                        f"REF {x['references']}!")
    return ", ".join(bits)


def load_status():
    d = defaultdict(dict)
    p = ALT / "forms-status.tsv"
    for r in tsv(p) if p.exists() else []:
        d[(r["lemma"], r["pos"], r["sense"])][r["property"]] = r
    return d


def words_in_order():
    by = defaultdict(list)
    for r in tsv(ALT / "senses-final.tsv"):
        by[(int(r["n"]), r["word"])].append(r)
    return sorted(by.items())


def short(t, n=260):
    return t if len(t) <= n else t[:n - 1] + "…"


def batch(k, out=sys.stdout):
    ws = words_in_order()
    part = ws[(k - 1) * PER_BATCH:k * PER_BATCH]
    status = load_status()
    flags, doubts, audit = (defaultdict(list) for _ in range(3))
    for r in tsv(ALT / "wiktionary-flags.tsv"):
        flags[r["word"]].append(r)
    for r in tsv(ALT / "doubts.tsv"):
        doubts[r["word"]].append(r["question"])
    ap = ALT / "audit.tsv"
    for r in tsv(ap) if ap.exists() else []:
        audit[r["word"]].append(r)
    third = defaultdict(list)
    for r in tsv(ALT / "senses.tsv"):
        if r["set"] == "fable" and r["pos"] != "-":
            third[r["word"]].append(r)
    ev = defaultdict(list)
    ep = REF / "evalbu.tsv"
    for r in tsv(ep) if ep.exists() else []:
        if r["reading"] != "0":
            ev[r["lemma"]].append(r)
    go = defaultdict(list)
    gp = REF / "goethe.tsv"
    for r in tsv(gp) if gp.exists() else []:
        go[(r["lemma"], r["pos"])].append(r)
    ref = references()
    same = defaultdict(set)
    for (_, w2), rs2 in ws:
        for r in rs2:
            if r["pos"] != "-":
                same[(r["lemma"], r["pos"])].add(w2)
    print(f"=== batch {k}: words {(k - 1) * PER_BATCH + 1} to "
          f"{(k - 1) * PER_BATCH + len(part)} of {len(ws)}", file=out)
    for (n, w), rs in part:
        if rs[0]["pos"] == "-":
            print(f"\n#{n} {w}: (no sense)", file=out)
        else:
            print(f"\n#{n} {w} [{rs[0]['how']}]", file=out)
        shapes = {(r["pos"], r["pattern"]) for r in rs}
        tshapes = {(r["pos"], r["pattern"]) for r in third.get(w, [])}
        lemmas = []
        plurals = defaultdict(set)      # (lemma, pos) -> plurals of any sense
        for r in rs:
            x = status.get((r["lemma"], r["pos"], r["sense"]), {}).get(
                "plural")
            if x:
                plurals[(r["lemma"], r["pos"])] |= (
                    vals(x["sonnet"]) | vals(x["opus"])) - {"-"}
        for r in sorted(rs, key=lambda r: int(r["rank"])
                        if r["rank"].isdigit() else 0):
            if r["pos"] == "-":
                continue
            if r["lemma"] not in lemmas:
                lemmas.append(r["lemma"])
            mark = "" if (r["pos"], r["pattern"]) in tshapes \
                or w not in third else "°"
            print(f" {r['pos'][:3]}{r['sense']} r{r['rank']}{mark}"
                  + (f" [{r['register']}]" if r["register"] != "neutral"
                     else "")
                  + (f" <lemma {r['lemma']}>" if r["lemma"] != w else "")
                  + f" | {r['pattern']} | {r['english']} | {r['german']} | "
                  f"{r['example']}", file=out)
            st = status.get((r["lemma"], r["pos"], r["sense"]), {})
            line = forms_view(r["lemma"], r["pos"], st, plurals)
            if not st and SHOWN.get(r["pos"]):
                line = "MISSING; REF " + " / ".join(
                    f"{prop} " + "; ".join(
                        f"{s_}:{'|'.join(sorted(v))}" for s_, v in sorted(
                            ref.get((r["lemma"], r["pos"], prop),
                                    {}).items()) if v)
                    for prop in SHOWN[r["pos"]])
            if line:
                print("    f: " + line, file=out)
            for o in sorted(same.get((r["lemma"], r["pos"]), set()) - {w}):
                print(f"    same lemma under the word: {o}", file=out)
        for r in third.get(w, []):
            if (r["pos"], r["pattern"]) not in shapes:
                print(f"  third: {r['pos'][:3]} | {r['pattern']} | "
                      f"{short(r['english'], 90)} | "
                      f"{short(r['example'], 90)}", file=out)
        for r in flags.get(w, []):
            print(f"  wikt {r['kind']} [{r['sense']}]: "
                  f"{short(r['what_to_check'])}", file=out)
        for q in doubts.get(w, []):
            print(f"  doubt: {short(q)}", file=out)
        for r in audit.get(w, []):
            print(f"  AUDIT {r['kind']} [{r['where']}]: {short(r['what'])} "
                  f"=> {short(r['correction'], 200)}", file=out)
        for l in lemmas:
            for r in ev.get(l, []):
                print(f"  evalbu {r['name']} {r['reading']}: "
                      f"{short(r['structure'], 90)} = "
                      f"{short(r['sense'], 80)}"
                      + (f" {{{r['prepositions']}}}" if r["prepositions"]
                         else ""), file=out)
            g = go.get((l, "Verb"), [])[:1]
            for r in g:
                print(f"  goethe: {r['a']} {l}, {r['b']}, {r['c']}, "
                      f"{r['d']}".replace("  ", " "), file=out)


# --------------------------------------------------------------------- apply

SENSE_COLS = ("lemma", "pos", "sense", "rank", "pattern", "register",
              "english", "german", "example")


def apply():
    fixes = tsv(ALT / "fixes.tsv")
    senses = defaultdict(list)          # word -> [row dict], list order
    order = {}
    for r in tsv(ALT / "senses-final.tsv"):
        order[r["word"]] = int(r["n"])
        if r["pos"] != "-":
            r["rank"] = float(r["rank"])
            r["changed"] = ""
            senses[r["word"]].append(r)
    status = load_status()
    for rs in senses.values():          # the forms travel with the sense
        for r in rs:
            st = status.get((r["lemma"], r["pos"], r["sense"]), {})
            r["forms"] = {prop: st[prop]["value"] if prop in st else ""
                          for prop in PROPS[r["pos"]]}
            r["basis"] = {prop: st[prop]["state"] if prop in st
                          else "missing" for prop in PROPS[r["pos"]]}
    n_fix = defaultdict(int)
    for f in fixes:
        w, pos, sense, field, value = (f["word"], f["pos"], f["sense"],
                                       f["field"], f["value"])
        n_fix[field.split(":")[0]] += 1
        if field == "add":
            p = [x.strip() for x in value.split(";;")]
            if len(p) != 6:
                sys.exit(f"add needs six parts: {w} {pos} {sense}")
            lemma = w
            m = re.search(r"lemma=(\S.*?)(?:;|$)", f["note"])
            if m:
                lemma = m.group(1).strip()
            if any(r["pos"] == pos and r["sense"] == sense
                   for r in senses[w]):
                sys.exit(f"add: the sense exists: {w} {pos} {sense}")
            if w not in order:
                sys.exit(f"add: unknown word {w}")
            senses[w].append({
                "n": str(order[w]), "word": w, "how": "reader",
                "lemma": lemma, "pos": pos, "sense": sense,
                "rank": float(p[0]), "pattern": p[1], "register": p[2],
                "english": p[3], "german": p[4], "example": p[5],
                "changed": "added",
                "forms": {prop: "" for prop in PROPS[pos]},
                "basis": {prop: "missing" for prop in PROPS[pos]}})
            continue
        lemma = None
        if "@" in sense:                # two lemmas under one word
            sense, lemma = sense.split("@", 1)
        hit = [r for r in senses.get(w, [])
               if r["pos"] == pos and r["sense"] == sense
               and lemma in (None, r["lemma"])]
        if len(hit) != 1:
            sys.exit(f"fix names no sense, or several: {w} {pos} {sense} "
                     f"{field}")
        r = hit[0]
        if field == "delete":
            senses[w].remove(r)
        elif field.startswith("form:"):
            prop = field[5:]
            if prop not in PROPS[r["pos"]]:
                sys.exit(f"no such property: {w} {pos} {sense} {prop}")
            r["forms"][prop] = value
            r["basis"][prop] = "reader"
        elif field == "word":
            if value not in order:
                sys.exit(f"word: unknown word {value}")
            if any(x["pos"] == pos and x["sense"] == sense
                   for x in senses[value]):
                sys.exit(f"word: the target exists: {value} {pos} {sense}")
            senses[w].remove(r)
            r["word"], r["n"] = value, str(order[value])
            r["changed"] = (r["changed"] + " word").strip()
            senses[value].append(r)
        elif field in SENSE_COLS:
            if field == "pos":
                if any(x["pos"] == value and x["sense"] == sense
                       for x in senses[w]):
                    sys.exit(f"pos: the target exists: {w} {value} {sense}")
                r["forms"] = {prop: r["forms"].get(prop, "")
                              for prop in PROPS[value]}
                r["basis"] = {prop: r["basis"].get(prop, "missing")
                              for prop in PROPS[value]}
            r[field] = float(value) if field == "rank" else value
            r["changed"] = (r["changed"] + " " + field).strip()
        else:
            sys.exit(f"field not understood: {field}")
    out_s, out_f, undecided = [], [], []
    for w in sorted(senses, key=lambda w: order[w]):
        rs = sorted(senses[w], key=lambda r: r["rank"])
        keys = [(r["pos"], r["sense"]) for r in rs]
        if len(set(keys)) != len(keys):
            undecided.append((w, "two senses share part of speech and "
                              "number", "", "", ""))
        for i, r in enumerate(rs, 1):
            out_s.append([r["n"], w, r["how"], r["lemma"], r["pos"],
                          r["sense"], str(i), r["pattern"], r["register"],
                          r["english"], r["german"], r["example"],
                          r["changed"]])
            for prop in PROPS[r["pos"]]:
                v, b = r["forms"].get(prop, ""), r["basis"].get(prop,
                                                                "missing")
                if (not v or b in ("open", "missing")) \
                        and prop in SHOWN.get(r["pos"], ()):
                    undecided.append((w, r["pos"], r["sense"], prop, b))
                out_f.append([w, r["lemma"], r["pos"], r["sense"], prop, v,
                              b])
    with open(ALT / "senses-checked.tsv", "w") as f:
        f.write("n\tword\thow\tlemma\tpos\tsense\trank\tpattern\tregister"
                "\tenglish\tgerman\texample\tchanged\n")
        f.writelines("\t".join(r) + "\n" for r in out_s)
    with open(ALT / "forms-checked.tsv", "w") as f:
        f.write("word\tlemma\tpos\tsense\tproperty\tvalue\tbasis\n")
        f.writelines("\t".join(r) + "\n" for r in out_f)
    print(len(out_s), "senses of", len({r[1] for r in out_s}), "words;",
          len(out_f), "form values;", dict(n_fix), "fixes;",
          len(undecided), "points not decided")
    for u in undecided[:40]:
        print("  not decided:", *u)


if __name__ == "__main__":
    a = sys.argv[1:] + [""]
    if a[0] == "forms":
        forms_status()
    elif a[0] == "batch":
        batch(int(a[1]))
    elif a[0] == "apply":
        apply()
    else:
        sys.exit(__doc__)
