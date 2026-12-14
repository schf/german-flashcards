#!/usr/bin/env python3
"""Tools of the reader of the definitions (D7): look at a lemma, try a
wording, and put a definition written by hand into the tables.

    python3 code/definition_fix.py show LEMMA ...
    python3 code/definition_fix.py check "TEXT" ...
    python3 code/definition_fix.py own FILE [KEY ...]
    python3 code/definition_fix.py shared FILE [write]
    python3 code/definition_fix.py mutual

`show` prints every sense of the lemmas: key, notation, English helper, the
sense's own definition with its round and, where the card shows a shared
definition, that one with the synonym number.

`check` prints for each text `OK` or `OUT` with the words outside simple
German (S1), `DIGIT` where the text holds a digit, and the number of words
(the limit of S5.1 is 15).

`own` reads lines `key<TAB>definition<TAB>note` and puts them into
judgements/alt/definition-fixes.tsv, one row a key; a new row replaces the
old one of its key. A text over 15 words or with a digit is refused, and so
is one with a word outside simple German, unless its key is named after the
file (such a word becomes an exception, S5.2).

`shared` reads lines `key of one member<TAB>shared definition`, finds the
group of the key in judgements/synonym-groups.tsv and tests the text for
every member (15 words, simple German, no digit, no lemma of a member and no
word on its stem). With `write`, and only if every line passes, the texts go
into judgements/synonym-shared-definitions.tsv (`members`: the keys of the
group joined by ` ;; `, in the order of the deck; `definition`), one row a
group.

`mutual` lists the pairs of senses of two lemmas whose card texts name each
other's lemma, senses of one group of synonyms left out. A pair is no error
by itself (S5.4 says which pairs may stay); the list is what the reader goes
through. Function words and the particles of separable verbs are not
counted as naming a lemma.

After `own` or `shared`: `python3 code/definitions.py collect`, then
`problems`; the checks of code/definition_checks.py read a changed text in
their next pass, and code/definition_read.py lists it as unread.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import definitions as D  # noqa: E402

FIXES = D.J / "alt/definition-fixes.tsv"
SHARED = D.J / "synonym-shared-definitions.tsv"
STOP = set("""sein haben werden der die das ein eine und oder nicht man etwas
jemand zu in an auf mit von für bei so wie als dass es sich er sie ich du wir
ihr kein viel sehr gut groß klein machen tun können müssen wollen sollen
dürfen gehen kommen geben nehmen ander Mensch Person Sache Ding Zeit Ort
Beispiel zum bestimmt wenn was wer wo mehr auch nur noch schon aus nach über
um vor durch gegen ohne bis zwischen""".split())
PART = set("""sie zu sich ab an auf aus bei ein mit nach vor weg los fest her
hin um zurück zusammen weiter vorbei durch über unter wieder teil statt fern
frei hoch da dar zurecht kennen spazieren stehen sitzen liegen bleiben lassen
gehen lernen nieder entgegen heraus herein hinaus hinein herum hinter
gegenüber voraus vorher nachher dabei dazu davon daran darauf herunter
hinunter rauf runter raus rein rüber mal bekannt gut tot kaputt sauber schwer
leicht""".split())


def words(text):
    return len(D.WORD.findall(text))


def short(key):
    lemma, _, sense = key.split(" | ")
    return f"{lemma} {sense}"


def show(lemmas):
    cs, defs = D.chosen(), D.latest()
    vocab, own = D.vocabulary()
    card = D.card_texts(cs, defs, own)
    for c in cs:
        k = c["key"]
        if c["unit"]["lemma"] not in lemmas:
            continue
        d = defs.get(k)
        print(f"{k}\t{c['unit']['notation']}\t{d[1] if d else c['english']}")
        if not d:
            print("    (no definition)")
            continue
        print(f"    {d[0]}   [{d[3]}]")
        text, number, keys = card[k]
        if number:
            print(f"    card: {text} - {number}   (with "
                  + ", ".join(short(x) for x in keys if x != k) + ")")


def check(texts):
    vocab, _ = D.vocabulary()
    for t in texts:
        bad = D.outside(t, vocab)
        print(("OUT " + ", ".join(bad) if bad else "OK")
              + (" DIGIT" if re.search(r"\d", t) else "")
              + f" [{words(t)}] " + t)


def read_rows(path, n):
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        p = line.split("\t")
        if len(p) != n:
            sys.exit(f"{n} fields wanted: {line}")
        rows.append(p)
    return rows


def own(path, allow):
    vocab, _ = D.vocabulary()
    keys = {c["key"] for c in D.chosen()}
    new = read_rows(path, 3)
    for k, t, _ in new:
        if k not in keys:
            sys.exit(f"no sense {k}")
        bad, n = D.outside(t, vocab), words(t)
        if (bad and k not in allow) or n > 15 or re.search(r"\d", t):
            sys.exit(f"refused: {k}: outside {bad}, {n} words: {t}")
    if len({k for k, _, _ in new}) != len(new):
        sys.exit("a key stands twice in the file")
    lines = FIXES.read_text(encoding="utf-8").splitlines()
    head, old = lines[0], [x.split("\t") for x in lines[1:]]
    names = {k for k, _, _ in new}
    for r in old:
        if r[0] in names:
            print("replaced:", r[0], "|", r[1])
    rows = [r for r in old if r[0] not in names] + new
    FIXES.write_text("\n".join([head] + ["\t".join(r) for r in rows]) + "\n",
                     encoding="utf-8")
    print(len(new), "rows merged;", len(rows), "rows in the table")


def problem(members, d, vocab, forms):
    """What keeps text d from being the definition of all the members."""
    n = words(d)
    if n > 15:
        return f"{n} words; the limit is 15"
    if re.search(r"\d", d):
        return "a digit"
    bad = D.outside(d, vocab)
    if bad:
        return "words outside simple German: " + ", ".join(bad)
    for c in members:
        if D.own_problem(c, d, forms):
            st = D.same_stem(c["unit"]["lemma"], c["unit"]["pos"], d)
            return f"uses {c['unit']['lemma']} or a word on its stem" + (
                ": " + ", ".join(st) if st else "")
    return ""


def shared(path, write):
    vocab, forms = D.vocabulary()
    cs = {c["key"]: c for c in D.chosen()}
    by = defaultdict(list)
    for r in D.tsv(D.J / "synonym-groups.tsv"):
        by[r["group"]].append(r["key"])
    of = {k: g for g, ks in by.items() for k in ks}
    rows, bad = [], 0
    for k, d in read_rows(path, 2):
        if k not in of:
            print("NOT IN A GROUP:", k)
            bad += 1
            continue
        ks = by[of[k]]
        p = problem([cs[x] for x in ks], d, vocab, forms)
        print(("BAD " if p else "ok  ") + f"[{words(d)}] "
              + " / ".join(short(x) for x in ks) + f": {d}"
              + (f"   <-- {p}" if p else ""))
        bad += bool(p)
        rows.append((" ;; ".join(ks), d))
    if not write:
        return
    if bad:
        sys.exit("not written")
    old = [x.split("\t") for x in
           SHARED.read_text(encoding="utf-8").splitlines()[1:]] \
        if SHARED.exists() else []
    new = dict(rows)
    keep = [o for o in old if o[0] not in new]
    SHARED.write_text("\n".join(
        ["members\tdefinition"] + ["\t".join(o) for o in keep]
        + [f"{m}\t{d}" for m, d in rows]) + "\n", encoding="utf-8")
    print(len(rows), "written;", len(keep) + len(rows), "rows in the table")


def mutual():
    cs = D.chosen()
    text = {r["key"]: r["definition"] for r in D.tsv(D.J / "definitions.tsv")}
    group = {r["key"]: r["group"]
             for r in D.tsv(D.J / "synonym-groups.tsv")}
    forms = json.loads((D.BUILD / "lemma-forms.json").read_text())
    lemma_of = defaultdict(set)         # a written word -> the lemmas it is
    for lemma, fs in forms.items():
        if lemma in STOP:
            continue
        for f in list(fs) + [lemma]:
            if f != lemma and f.lower() in PART:
                continue
            lemma_of[f].add(lemma)
            lemma_of[f.lower()].add(lemma)
    by, names = defaultdict(list), {}
    for c in cs:
        k = c["key"]
        if k not in text:
            continue
        by[c["unit"]["lemma"]].append(k)
        found = set()
        for w in D.WORD.findall(text[k]):
            found |= lemma_of.get(w, set()) | lemma_of.get(w.lower(), set())
        found.discard(c["unit"]["lemma"])
        names[k] = found
    seen = set()
    for c in cs:
        k, lemma = c["key"], c["unit"]["lemma"]
        for other in sorted(names.get(k, ())):
            for k2 in by.get(other, []):
                if lemma in names[k2] and (k2, k) not in seen and not (
                        group.get(k) and group.get(k) == group.get(k2)):
                    seen.add((k, k2))
                    print(f"{k}\t{text[k]}\n    {k2}\t{text[k2]}")
    print(len(seen), "pairs", file=sys.stderr)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "show":
        show(set(a[1:]))
    elif len(a) >= 2 and a[0] == "check":
        check(a[1:])
    elif len(a) >= 2 and a[0] == "own":
        own(a[1], set(a[2:]))
    elif len(a) in (2, 3) and a[0] == "shared" and a[2:] in ([], ["write"]):
        shared(a[1], bool(a[2:]))
    elif a == ["mutual"]:
        mutual()
    else:
        sys.exit(__doc__)
