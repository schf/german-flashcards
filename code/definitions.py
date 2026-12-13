#!/usr/bin/env python3
"""D7: a definition in simple German for every sense of the deck (S5.1,
S5.2). The English helper (S5.3) is the English gloss of the sense, as
checked in the alternative source, with `(colloquial)` or `(formal)` before
it where the sense has that register. The usage helper (S6.3) is read from
judgements/alt/usage.tsv, which the reader of the source wrote.

Usage: definitions.py vocabulary       -> build/simple-german.txt
       definitions.py prompt           -> build/work/alt-def/write.md
       definitions.py messages N       -> build/work/alt-def/rN/msgs/
       definitions.py validate         (for run_agents.py --check)
       definitions.py problems         -> build/definition-problems.tsv
       definitions.py collect          -> judgements/definitions.tsv,
                                          judgements/exceptions.tsv,
                                          judgements/synonym-groups.tsv

Round 1 gives every sense (code/alt_units.py) to a worker, 20 to a message,
in the order of the deck (S3.2). A program then checks every line
(`problems`): the words of the definition against simple German (S1), the
length, the lemma and words that look built on its stem, digits. A later
round N gives the senses that have a problem back to a worker, each with its
line and its problems; the line of the latest round counts. Last, the
definitions are read one by one, and a line of
judgements/alt/definition-fixes.tsv (`key`, `definition`, `note`) replaces
the worker's line; its round is `reader`. A line of
judgements/alt/definition-accepted.tsv (`key`, `definition`, `note`) says
that the reader keeps this very text although the program marks a word as
built on the stem of the lemma (a false alarm, or a word that cannot be
avoided) or as outside simple German, or although a check of
code/definition_checks.py has a finding on it (a false alarm, or a synonym
that S5.4 settles); such a text is not given back to a worker. The words outside simple German that are left are the exceptions
(S5.2).

Simple German (`vocabulary`): the words of the word list, their lemmas,
every form that the kaikki entries of a lemma list, in any part of speech
(code/forms.py), the declined forms of the participles, of the comparison
and of the ordinal numbers by rule, the contractions of S1, and the
infinitive of a verb written with a capital (`das Essen`). A word with a
capital is also accepted when it is in the list with a small first letter:
the start of a text, and an adjective used as a noun (`etwas Neues`). Of the
forms of the lemma, those of up to three letters (`an` of `rufe an`, `zu`)
do not count as the word itself.

What counts as built on the same stem (S5.1): a program marks a word of the
definition when the lemma or its stem (without the ending of the infinitive
and without a verb prefix; at least four letters, umlauts aside) is part of
the word, or the stem of the word is part of the lemma; the writer then
replaces the word or says that the two are unrelated, and the check of the
German (code/definition_checks.py) reads every definition for this rule
again.

Synonyms (S5.4): `collect` reads judgements/synonyms.tsv
(code/definition_checks.py) and then judgements/alt/synonym-fixes.tsv (`a`,
`b`, `verdict`, `note`), in which the reader of the definitions overrules a
verdict. A group of synonyms is a set of senses of
different lemmas in which every two are joined by a verdict `synonym`: in
the order of the deck, a sense joins the first group of which it is a
synonym of every member, or starts a group. A chain (a with b, b with c, but
not a with c) therefore does not make one group. The group shares the
definition written for it (judgements/synonym-shared-definitions.tsv,
code/shared_definitions.py), or else the definition of its first member, in
the order of the deck, that holds neither the lemma of any member nor a word
that the program marks as built on one of their stems; the members take the
synonym numbers 1, 2, ... in the order of the deck.
judgements/synonym-groups.tsv lists every group.
"""
import csv
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forms  # noqa: E402
import alt_units  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/alt-def"
J = ROOT / "judgements"
PER, MAX_CHARS = 20, 12000
LETTER = {"de": "D", "en": "E", "written": "W", "written-new": "W"}
CONTRACTIONS = "am ans aufs beim im ins vom zum zur".split()
PREFIX = ("zurück", "zusammen", "entgegen", "herunter", "hinunter", "herein",
          "hinein", "heraus", "hinaus", "herauf", "hinauf", "vorbei", "weiter",
          "wieder", "unter", "über", "durch", "nach", "fest", "fort", "her",
          "hin", "auf", "aus", "ein", "mit", "vor", "weg", "bei", "los",
          "ab", "an", "um", "zu", "be", "ent", "er", "ge", "ver", "zer", "emp",
          "miss")
REGISTER = {"colloquial": "(colloquial) ", "formal": "(formal) "}
DECLINED = {"nominative", "genitive", "dative", "accusative", "strong",
            "weak", "mixed"}
WORD = re.compile(r"[A-Za-zÄÖÜäöüßéèàç]+(?:-[A-Za-zÄÖÜäöüßéèàç]+)*")


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t"))


# ---------------------------------------------------------------- vocabulary

def build_vocabulary():
    rows = tsv(BUILD / "word-lemmas.tsv")
    lem = {r["lemma"] for r in rows if r["lemma"]}
    vocab = set(CONTRACTIONS)
    own = defaultdict(set)                  # lemma -> its forms
    for r in rows:
        for w in (r["word"], r["lemma"]):
            vocab.update(WORD.findall(w))
    for line in open(BUILD / "items.jsonl"):
        it = json.loads(line)
        if not it["source"].endswith("kaikki") or it["title"] not in lem:
            continue
        d = json.loads(it["text"])
        fs = {f for f, _ in forms.entry_forms(d)}
        verb = d.get("pos") == "verb" and d["word"].endswith("n") \
            and not all(x.get("form_of") for x in d.get("senses", [{}]))
        if verb:
            fs |= set(forms.declined(d["word"] + "d")) | {d["word"] + "d",
                                                         d["word"].capitalize()}
        for f, tags in forms.entry_forms(d):
            if set(tags.split()) & DECLINED:
                continue                    # a form that is declined already
            if verb and "participle" in tags \
                    and " " not in f and f != d["word"]:
                fs |= set(forms.declined(f))
            if d.get("pos") in ("adj", "adv") and (
                    "comparative" in tags or "superlative" in tags) \
                    and " " not in f:
                fs |= set(forms.declined(f.removesuffix("en")
                                         if "superlative" in tags else f))
        for f in fs:
            ws = WORD.findall(f)
            vocab.update(ws)
            own[it["title"]].update(ws)
    for line in open(J / "no-entry-words.jsonl"):
        d = json.loads(line)
        for k in ("word", "lemma", "genitive", "plural"):
            if isinstance(d.get(k), str):
                ws = WORD.findall(d[k])
                vocab.update(ws)
                own[d["lemma"]].update(ws)
        if d.get("pos") == "Adjektiv":
            fs = forms.declined(d["lemma"].removesuffix("e"))
            vocab.update(fs)
            own[d["lemma"]].update(fs)
    (BUILD / "simple-german.txt").write_text("\n".join(sorted(vocab)) + "\n")
    (BUILD / "lemma-forms.json").write_text(json.dumps(
        {k: sorted(v) for k, v in own.items()}, ensure_ascii=False))
    print(len(vocab), "words of simple German")


def vocabulary():
    """Simple German and the forms of each lemma. The lemmas of the deck and
    the forms that the alternative source gives them are added here, and the
    declined forms of the ordinal numbers (`erst`, `zweit`, ...), which no
    entry lists. A single letter is no word to learn, so a definition may
    name one („a“, „b“). The tables of some verbs hold the forms of an
    auxiliary and the reflexive pronouns; those are not forms of the verb."""
    vocab = set((BUILD / "simple-german.txt").read_text().split())
    vocab.update("abcdefghijklmnopqrstuvwxyzäöüß")
    own = {k: set(v) for k, v in
           json.loads((BUILD / "lemma-forms.json").read_text()).items()}
    aux = (own.get("sein", set()) | own.get("werden", set())
           | own.get("haben", set())
           | set("sich mich dich uns euch mir dir Sie Höflichkeitsform".split()))
    for k in own:
        if not k.endswith(("sein", "werden", "haben")):
            own[k] -= aux
    for r in alt_units.tsv(alt_units.ALT / "senses-checked.tsv"):
        if r["pos"] == "Numerale" and r["lemma"].endswith("t") \
                and r["lemma"] != "hundert":
            vocab.update(r["lemma"] + e for e in ("e", "er", "es", "en", "em"))
    for r in alt_units.tsv(alt_units.ALT / "forms-checked.tsv"):
        ws = set(WORD.findall(r["lemma"]))
        if r["property"] in ("plural", "genitive", "present", "preterite",
                             "participle", "comparative", "superlative"):
            ws |= {w for w in WORD.findall(r["value"]) if len(w) > 3}
        if r["property"] == "class" and r["value"] == "adjectival":
            ws |= {r["lemma"] + e for e in ("r", "n", "m", "s")}
        vocab.update(ws)
        own.setdefault(r["lemma"], set()).update(ws)
    return vocab, {k: sorted(v) for k, v in own.items()}


def outside(text, vocab):
    """The words of a text that simple German does not hold."""
    bad = []
    for m in WORD.finditer(text):
        w = m.group()
        if w in vocab or (w[0].isupper() and w[0].lower() + w[1:] in vocab):
            continue
        if w not in bad:
            bad.append(w)
    return bad


def fold(w):
    w = w.lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss")):
        w = w.replace(a, b)
    return w


def stem(w):
    w = fold(w)
    for end in ("en", "n", "e"):
        if w.endswith(end) and len(w) - len(end) >= 3:
            w = w[:-len(end)]
            break
    return w


def base(w):
    """The stem without a verb prefix, if at least four letters remain."""
    s = stem(w)
    for p in PREFIX:
        if s.startswith(p) and len(s) - len(p) >= 4:
            return s[len(p):]
    return s


def same_stem(lemma, pos, text):
    out = []
    ls = {stem(x) for x in lemma.split()} | {fold(x) for x in lemma.split()}
    if pos == "Verb":
        ls.add(base(lemma))
    ls = {x for x in ls if len(x) >= 4}
    fl = fold(lemma)
    for w in WORD.findall(text):
        f, s = fold(w), stem(w)
        if any(x in f for x in ls) or (len(s) >= 4 and s in fl):
            if w not in out:
                out.append(w)
    return out


# ------------------------------------------------------------------- senses

def chosen():
    """The senses of the deck, in its order (S3.2)."""
    out = []
    for r in alt_units.senses():
        out.append({
            "key": r["key"], "title": r["lemma"], "sense": r["sense"],
            "unit": {"unit": r["unit"], "lemma": r["lemma"], "pos": r["pos"],
                     "pattern": r["pattern"], "paradigm": r["paradigm"],
                     "notation": r["notation"], "n": r["n"]},
            "n": int(r["n"]), "unit_rank": 0, "rank": int(r["rank"]),
            "english": r["english"], "german": r["german"],
            "example": r["example"], "par": r["par"],
            "words": [("E", r["english"]), ("D", r["german"])],
            "grouped": []})
    by = defaultdict(list)
    for c in out:
        by[c["unit"]["lemma"]].append(c)
    for c in out:
        c["others"] = [o for o in by[c["unit"]["lemma"]] if o is not c]
    return out


def first_en(ws):
    for l, t in ws:
        if l == "E":
            return t
    return ws[0][1]


def block(c, before=None, probs=()):
    u = c["unit"]
    lines = [f"## {c['key']}", f"UNIT: {u['notation']}",
             f"SENSE: {c['english']}", f"GLOSS: {c['german']}",
             f"EXAMPLE: {c['example']}"]
    if c["others"]:
        lines.append("OTHER CARDS OF THE LEMMA: " + "; ".join(
            f"{o['unit']['notation']}: {o['english'][:70]}"
            for o in c["others"][:8]))
    if before:
        lines.append("BEFORE: " + before)
        lines += ["PROBLEM: " + p for p in probs]
    return "\n".join(lines)


# ----------------------------------------------------------------- messages

def prompt():
    WORK.mkdir(parents=True, exist_ok=True)
    ws = [r["word"] for r in tsv(ROOT / "data/word-list/word-list.tsv")]
    extra = sorted(({r["lemma"] for r in tsv(BUILD / "word-lemmas.tsv")
                     if r["lemma"]} | {c["unit"]["lemma"] for c in chosen()})
                   - set(ws))
    (WORK / "write.md").write_text(
        (ROOT / "code/prompts/definitions-head.md").read_text()
        + ", ".join(ws + extra) + "\n")


def write_messages(n, blocks):
    out = WORK / f"r{n}/msgs"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    k, batch, size = 0, [], 0

    def flush():
        nonlocal k, batch, size
        if batch:
            k += 1
            (out / f"{k:04d}.txt").write_text(
                "\n\n".join(b for _, b in batch) + "\n")
            (out / f"{k:04d}.need").write_text(json.dumps(
                [key for key, _ in batch], ensure_ascii=False))
            batch, size = [], 0

    for key, b in blocks:
        if batch and (len(batch) >= PER or size + len(b) > MAX_CHARS):
            flush()
        batch.append((key, b))
        size += len(b)
    flush()
    print(k, "messages,", len(blocks), "senses")


def read_lines(text, need):
    """{key: definition}"""
    got = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        p = [x.strip() for x in line.split("\t")]
        p[0] = p[0].removeprefix("## ")
        if len(p) != 2 or p[0] not in need or p[0] in got or not p[1]:
            return None, "line not understood or doubled: " + line[:80]
        got[p[0]] = p[1].rstrip(".")
    if len(got) != len(need):
        return None, "no line for " + sorted(set(need) - set(got))[0]
    return got, None


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    _, err = read_lines(open(os.environ["AGENT_REPLY"]).read(),
                        json.loads(msg.with_suffix(".need").read_text()))
    if err:
        sys.exit(err)


def usage_helpers():
    """{key: usage helper} (S6.3), from the reader's table."""
    return {f"{r['word']} | {r['pos']} | {r['sense']}": r["text"]
            for r in tsv(J / "alt/usage.tsv")}


def latest():
    """{key: (definition, helper, usage, round)}; the helper is the English
    gloss of the sense, the usage helper `-` where there is none."""
    english = {r["key"]: REGISTER.get(r["register"], "") + r["english"]
               for r in alt_units.senses()}
    usage = usage_helpers()
    stray = set(usage) - set(english)
    if stray:
        sys.exit(f"usage helper for a sense that is not there: {stray}")
    out = {}
    for d in sorted(WORK.glob("r[0-9]*"), key=lambda p: int(p.name[1:])):
        for f in sorted((d / "msgs").glob("*.txt")):
            rf = d / "out" / f.name
            if not rf.exists():
                continue
            got, err = read_lines(
                rf.read_text(), json.loads(f.with_suffix(".need").read_text()))
            if err:
                sys.exit(f"{rf}: {err}")
            for k, v in got.items():
                if k in english:
                    out[k] = (v, english[k], usage.get(k, "-"), d.name)
    fp = J / "alt/definition-fixes.tsv"
    for r in tsv(fp) if fp.exists() else []:
        if r["key"] not in english:
            sys.exit(f"{fp.name}: no sense {r['key']}")
        out[r["key"]] = (r["definition"], english[r["key"]],
                         usage.get(r["key"], "-"), "reader")
    return out


def find_problems(cs=None, defs=None):
    """{key: [problem]} and {key: [outside words]}."""
    vocab, own = vocabulary()
    cs = cs or chosen()
    defs = defs or latest()
    probs, out = defaultdict(list), {}
    ap = J / "alt/definition-accepted.tsv"
    accepted = {(r["key"], r["definition"])
                for r in (tsv(ap) if ap.exists() else [])}
    for c in cs:
        if c["key"] not in defs:
            continue
        d, h, us, _ = defs[c["key"]]
        kept = (c["key"], d) in accepted
        lemma, pos = c["unit"]["lemma"], c["unit"]["pos"]
        n = len(WORD.findall(d))
        if n > 15:
            probs[c["key"]].append(f"the definition has {n} words; the "
                                   "limit is 15")
        if re.search(r"\d", d):
            probs[c["key"]].append("the definition has a digit")
        mine = {w for w in set(own.get(c["title"], []))
                | set(own.get(lemma, [])) if len(w) > 3} | set(lemma.split())
        used = [w for w in WORD.findall(d) if w in mine
                or w.lower() in {m.lower() for m in mine if len(m) > 3}]
        if used:
            probs[c["key"]].append("the definition uses the word itself: "
                                   + ", ".join(dict.fromkeys(used)))
        st = [w for w in same_stem(lemma, pos, d) if w not in used]
        if st and not kept:
            probs[c["key"]].append(
                "is this built on the same stem as the lemma, or does it "
                "contain it? " + ", ".join(st))
        bad = outside(d, vocab)
        if bad and not kept:
            probs[c["key"]].append("words that are not in the list: "
                                   + ", ".join(bad))
        out[c["key"]] = (bad, st)
    ep = BUILD / "definition-extra-problems.tsv"
    if ep.exists():                 # findings of code/definition_checks.py,
        shown = card_texts(cs, defs, own)       # on the text the card shows
        for r in tsv(ep):
            if r["key"] in shown and shown[r["key"]][0] == r["definition"] \
                    and (r["key"], r["definition"]) not in accepted:
                probs[r["key"]].append(r["problem"])
    return probs, out


def messages(n):
    cs = chosen()
    if n == 1:
        write_messages(1, [(c["key"], block(c)) for c in cs])
        return
    defs = latest()
    probs, _ = find_problems(cs, defs)
    blocks = []
    for c in cs:
        if probs.get(c["key"]):
            d = defs[c["key"]]
            blocks.append((c["key"], block(c, d[0], probs[c["key"]])))
    write_messages(n, blocks)


def problems():
    cs = chosen()
    defs = latest()
    probs, _ = find_problems(cs, defs)
    with open(BUILD / "definition-problems.tsv", "w") as f:
        f.write("key\tround\tdefinition\tproblem\n")
        for k, ps in probs.items():
            for p in ps:
                f.write("\t".join([k, defs[k][3], defs[k][0], p]) + "\n")
    kinds = defaultdict(int)
    for ps in probs.values():
        for p in ps:
            kinds[p.split(":")[0].split("?")[0][:40]] += 1
    print(len(defs), "of", len(cs), "senses have a line;", len(probs),
          "have a problem:", dict(kinds))


def own_problem(c, d, own):
    """Whether definition d holds the lemma of c or a word on its stem."""
    lemma, pos = c["unit"]["lemma"], c["unit"]["pos"]
    mine = {w for w in set(own.get(c["title"], []))
            | set(own.get(lemma, [])) if len(w) > 3} | set(lemma.split())
    low = {m.lower() for m in mine if len(m) > 3}
    return any(w in mine or w.lower() in low for w in WORD.findall(d)) \
        or bool(same_stem(lemma, pos, d))


def synonym_groups(cs, defs, own):
    """{key: (number, shared definition)} and the rows of the table."""
    sp = J / "synonyms.tsv"
    if not sp.exists():
        return {}, []
    by = {c["key"]: c for c in cs if c["key"] in defs}
    verdict = {}
    fp = J / "alt/synonym-fixes.tsv"
    for r in tsv(sp) + (tsv(fp) if fp.exists() else []):
        if r["verdict"] == "synonym" or r["b"] in by:
            verdict[frozenset((r["a"], r["b"]))] = r["verdict"]
    edge = defaultdict(set)
    for pair, v in verdict.items():
        if v == "synonym" and len(pair) == 2:
            a, b = sorted(pair)
            if a in by and b in by \
                    and by[a]["unit"]["lemma"] != by[b]["unit"]["lemma"]:
                edge[a].add(b)
                edge[b].add(a)
    wp = J / "synonym-shared-definitions.tsv"   # code/shared_definitions.py
    written = {r["members"]: r["definition"] for r in tsv(wp)} \
        if wp.exists() else {}
    groups, of = {}, {}
    for k in by:                            # the order of the deck
        if k in of or not edge[k]:
            continue
        for g in dict.fromkeys(of[o] for o in by if o in edge[k]
                               and o in of):
            if all(m in edge[k] for m in groups[g]):
                groups[g].append(k)
                of[k] = g
                break
        else:
            groups[k] = [k]
            of[k] = k
    out, rows = {}, []
    g = 0
    for members in groups.values():
        if len(members) < 2:
            continue
        g += 1
        shared = next((d for d in [written.get(" ;; ".join(members), "")]
                       + [defs[k][0] for k in members] if d and not any(
            own_problem(by[m], d, own) for m in members)), "")
        for n, k in enumerate(members, 1):
            if shared:
                out[k] = (str(n), shared)
            rows.append("\t".join([str(g), k, str(n) if shared else "",
                                   defs[k][0], shared]))
    return out, rows


def card_texts(cs, defs, own):
    """{key: (the definition that the card shows, its synonym number, the
    keys of the senses that share it)}: the shared definition where the
    sense is in a group of synonyms (S5.4), else its own."""
    syn, rows = synonym_groups(cs, defs, own)
    group = defaultdict(list)
    for r in rows:
        g, k = r.split("\t")[:2]
        if k in syn:
            group[g].append(k)
    of = {k: ks for ks in group.values() for k in ks}
    return {c["key"]: (syn[c["key"]][1], syn[c["key"]][0], of[c["key"]])
            if c["key"] in syn else (defs[c["key"]][0], "", [c["key"]])
            for c in cs if c["key"] in defs}


def collect():
    cs = chosen()
    defs = latest()
    probs, det = find_problems(cs, defs)
    vocab, own = vocabulary()
    syn, syn_rows = synonym_groups(cs, defs, own)
    out = ["key\tlemma\tpos\tsense\trank\tnotation\tdefinition"
           "\tsynonym_number\thelper\tusage\tround\topen_problems"]
    exc = ["lemma\tsense\tword\tdefinition"]
    for c in cs:
        if c["key"] not in defs:
            continue
        d, h, us, rnd = defs[c["key"]]
        number, d = syn.get(c["key"], ("", d))
        u = c["unit"]
        out.append("\t".join([
            c["key"], u["lemma"], u["pos"], c["sense"], str(c["rank"]),
            u["notation"], d, number, h, "" if us == "-" else us, rnd,
            " ;; ".join(p for p in probs.get(c["key"], [])
                        if not p.startswith("words that are not"))]))
        for w in outside(d, vocab):     # of the text that the card shows
            exc.append("\t".join([u["lemma"], c["sense"], w, d]))
    (J / "definitions.tsv").write_text("\n".join(out) + "\n")
    (J / "exceptions.tsv").write_text("\n".join(exc) + "\n")
    (J / "synonym-groups.tsv").write_text("\n".join(
        ["group\tkey\tsynonym_number\tdefinition\tshared_definition"]
        + syn_rows) + "\n")
    print(len(out) - 1, "definitions,", len(exc) - 1, "exceptions,",
          len({r.split("\t")[0] for r in syn_rows}), "groups of synonyms,",
          len(syn), "senses with a shared definition")


if __name__ == "__main__":
    cmd = sys.argv[1:] or [""]
    if cmd[0] == "messages":
        messages(int(cmd[1]))
    else:
        fn = {"vocabulary": build_vocabulary, "prompt": prompt,
              "validate": validate, "problems": problems,
              "collect": collect}.get(cmd[0])
        if not fn:
            sys.exit(__doc__)
        fn()
