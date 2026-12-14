#!/usr/bin/env python3
"""Checks of the tables and of the Anki package.

    python3 code/check.py                     the tables and the package
    PYTHON code/check.py import [OLD.apkg]    import with the library of Anki
    PYTHON code/check.py render "LEMMA - N" ...

Without an argument, with the standard library alone, it tests what a
program can see of the rules of docs/SPEC.md, prints every kind of fault
with examples and ends with an error when there is one.

The tables: the words and their order against the word list, the ranks of
the senses of a word (S4.5), the parts of speech (S4.2), the registers, the
properties of the forms. The definitions (S5.1): only simple German, at most
15 words, no digit, no word built on the stem of the lemma. The examples
(S5.5): only simple German, at most 12 words, no digit, the end of a
sentence, a marked word, no preterite but that of sein, haben, werden and
the modal verbs, no sentence of the usage helper, no sentence that an
earlier card has, also not with only the marked word changed. A text of
`tables/accepted.tsv` is kept against the tests of the vocabulary, of the
stem and of the repeated sentence.

The package: every note is compared with the tables of the build
(code/notes.py) in the order of the deck, and every field is tested (S6, S7,
S8): the formats `lemma - number` and `lemma - numbers`, equal numbers in
the two numbered fields, numbers of a lemma without a gap, synonym numbers 1
to n on at least two notes with one definition, no definition on two notes
without a synonym number, no empty definition or helper, no stray spaces,
markup, ASCII quotation marks or three dots, balanced German quotation
marks, a gap (…) only inside them, one inflection note at most for a sense,
two cards for a sense note and one for an inflection note, the new cards due
in the order of the deck, a GUID that is the one of the permanent id.

`import` and `render` need the library of Anki (`make venv-anki`; PYTHON is
the interpreter of that environment). `import` imports the package into an
empty collection, prints the decks, the note types and the first cards as
Anki renders them, answers the first card, imports the package a second
time and requires that the counts and the review state of that card are
unchanged (S8). With OLD.apkg, an earlier release of the deck, it also
imports the old package into an empty collection, answers a card and
imports the new package over it, once for each setting of Anki's import
dialogue (`OPTIONS`). With the first setting it requires that no note or
card is added, that every note holds the fields of the new package and that
the review state of the answered card is unchanged; for the others it
prints what Anki did. `render` prints the cards of the notes whose field
`Lemma` is given.
"""

import html
import re
import shutil
import sqlite3
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import deck
import tables
import units

Faults = defaultdict[str, list[Any]]

WORD = re.compile(r"[A-Za-zÄÖÜäöüßéèàç]+(?:-[A-Za-zÄÖÜäöüßéèàç]+)*")
NUMBERED = re.compile(r"(.+) - ([1-9]\d*)")
GROUP = re.compile(r"(.+) - ([1-9]\d*(?:, [1-9]\d*)*)")
MARK = re.compile(r"\*([^*]+)\*")
END = re.compile(r"[.!?]“?$")
IN_SCOPE = {
    "Verb",
    "Substantiv",
    "Adjektiv",
    "Adverb",
    "Numerale",
    "Interjektion",
    "Eigenname",
}
PROPERTIES = {
    "Substantiv": {"gender", "genitive", "plural", "class"},
    "Eigenname": {"gender", "article"},
    "Verb": {"present", "preterite", "participle", "auxiliary"},
    "Adjektiv": {"comparative", "superlative"},
    "Adverb": {"comparative", "superlative"},
}
BASES = {"confirmed", "settled", "unconfirmed", "conflict", "reader"}
# verb prefixes, the longer ones first
PREFIXES = (
    *("zurück", "zusammen", "entgegen", "herunter", "hinunter", "herein"),
    *("hinein", "heraus", "hinaus", "herauf", "hinauf", "vorbei", "weiter"),
    *("wieder", "unter", "über", "durch", "nach", "fest", "fort", "her"),
    *("hin", "auf", "aus", "ein", "mit", "vor", "weg", "bei", "los", "ab"),
    *("an", "um", "zu", "be", "ent", "er", "ge", "ver", "zer", "emp", "miss"),
)
ARTICLES = {
    *("der", "die", "das", "den", "dem", "des"),
    *("ein", "eine", "einen", "einem", "einer", "eines"),
}
AGREE = re.compile(r"(mein|dein|sein|ihr|unser|kein|dies|jed|welch)e[nmrs]?$")
EUER = {"eure", "euren", "eurem", "eurer", "eures"}
TWIN = 3  # words beside the marked ones that make two sentences twins
# the verbs whose preterite an example may use (S5.5)
PRETERITE = {"sein", "haben", "werden"}
MODAL = {"können", "müssen", "dürfen", "sollen", "wollen", "mögen"}
PERSON = ("", "e", "st", "est", "t", "et", "n", "en")
DECLINED = ("e", "en", "er", "es", "em")
CITED = re.compile(r"„[^“ ]+“")


# ------------------------------------------------------------------ tables


def check_tables(senses: list[units.Sense], bad: Faults) -> None:
    words = {r["n"]: r["word"] for r in tables.read(tables.WORD_LIST)}
    ranks = defaultdict(list)
    last = 0
    for s in senses:
        if words.get(s.n) != s.word:
            bad["word that is not the one of the word list"].append(s.key)
        if int(s.n) < last:
            bad["sense out of the order of the word list"].append(s.key)
        last = int(s.n)
        ranks[s.n].append(int(s.rank))
        if s.pos not in IN_SCOPE:
            bad["part of speech out of scope"].append(s.key)
        if s.register not in ("neutral", "colloquial", "formal"):
            bad["register"].append(s.key)
        if set(s.par) - PROPERTIES.get(s.pos, set()):
            bad["property that the part of speech does not have"].append(s.key)
    for n, rs in ranks.items():
        if rs != list(range(1, len(rs) + 1)):
            bad["ranks of a word"].append((words.get(n), rs))
    lemma_at: dict[str, str] = {}
    for s in senses:
        if lemma_at.setdefault(s.lemma, s.n) != s.n:
            bad["lemma under two words"].append(s.lemma)
    for r in tables.read(tables.TABLES / "forms.tsv"):
        if r["basis"] not in BASES:
            bad["basis of a form"].append((r["word"], r["property"]))


# ------------------------------------------------------------------- texts


def vocabulary() -> set[str]:
    """Simple German (S1). A single letter is no word to learn."""
    path = tables.TABLES / "simple-german.txt"
    return set(path.read_text(encoding="utf-8").split()) | set(
        "abcdefghijklmnopqrstuvwxyzäöüß"
    )


def outside(text: str, vocab: set[str]) -> list[str]:
    """The words of a text that simple German does not hold. A word with a
    capital also counts when the list has it with a small first letter."""
    out = []
    for w in WORD.findall(text):
        if w not in vocab and w[0].lower() + w[1:] not in vocab and w not in out:
            out.append(w)
    return out


def fold(word: str) -> str:
    word = word.lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss")):
        word = word.replace(a, b)
    return word


def stem(word: str) -> str:
    word = fold(word)
    for end in ("en", "n", "e"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            return word[: -len(end)]
    return word


def base(word: str) -> str:
    """The stem without a verb prefix, if at least four letters remain."""
    s = stem(word)
    for p in PREFIXES:
        if s.startswith(p) and len(s) - len(p) >= 4:
            return s[len(p) :]
    return s


def same_stem(lemma: str, pos: str, text: str) -> list[str]:
    """The words of a definition that look built on the stem of the lemma
    (S5.1, rule 2)."""
    stems = {stem(x) for x in lemma.split()} | {fold(x) for x in lemma.split()}
    if pos == "Verb":
        stems.add(base(lemma))
    stems = {x for x in stems if len(x) >= 4}
    folded = fold(lemma)
    out = []
    for w in WORD.findall(text):
        f, s = fold(w), stem(w)
        hit = any(x in f for x in stems) or (len(s) >= 4 and s in folded)
        if hit and w not in out:
            out.append(w)
    return out


def frame(example: str) -> tuple[str, ...]:
    """The words of a sentence without the marked ones and without articles,
    in any order; mein, kein, dieser and their like without the ending,
    which changes with the marked word."""
    words = []
    for w in WORD.findall(MARK.sub(" ", example)):
        w = w.lower()
        if w in ARTICLES:
            continue
        m = AGREE.match(w)
        words.append(m.group(1) if m else "euer" if w in EUER else w)
    return tuple(sorted(words))


def preterites(senses: list[units.Sense]) -> dict[str, str]:
    """{form: lemma} for the preterite forms that an example may not use
    (S5.5): those of every verb but sein, haben, werden and the modal verbs.
    A form that is also a present, an infinitive or a participle, alone or
    declined (*bezahlten Urlaub*), is left out: a program cannot tell them
    apart."""
    forms: dict[str, str] = {}
    other = set()
    for s in senses:
        if s.pos != "Verb":
            continue
        other.add(s.lemma)
        other |= {v.split()[0] for v in s.par.get("present", [])}
        for v in s.par.get("participle", []):
            other |= {v + end for end in ("", *DECLINED)}
        for v in s.par.get("preterite", []):
            for end in PERSON:
                if s.lemma in PRETERITE | MODAL:
                    other.add(v.split()[0] + end)
                else:
                    forms.setdefault(v.split()[0] + end, s.lemma)
    return {form: lemma for form, lemma in forms.items() if form not in other}


def in_preterite(example: str, forms: dict[str, str]) -> list[str]:
    """The words of an example that are a preterite it may not use. A word
    with a capital inside the sentence is a noun; a cited word is no verb of
    the sentence."""
    words = WORD.findall(CITED.sub(" ", example.replace("*", "")))
    return [w for i, w in enumerate(words) if (w.lower() if i == 0 else w) in forms]


def check_texts(senses: list[units.Sense], bad: Faults) -> None:
    vocab = vocabulary()
    past = preterites(senses)
    accepted = {
        (r["key"], r["text"]) for r in tables.read(tables.TABLES / "accepted.tsv")
    }
    used = set()
    first: dict[str, str] = {}  # a sentence -> the first card with it
    twin: dict[tuple[str, ...], str] = {}  # its other words -> the first card
    for s in senses:
        plain = s.example.replace("*", "")
        first.setdefault(plain, s.key)
        if len(frame(s.example)) >= TWIN:
            twin.setdefault(frame(s.example), s.key)
    for s in senses:
        d, e = s.definition, s.example
        plain = e.replace("*", "")
        kept_d, kept_e = (s.key, d) in accepted, (s.key, e) in accepted
        used |= {(s.key, t) for t in (d, e) if (s.key, t) in accepted}
        if len(WORD.findall(d)) > 15:
            bad["definition over 15 words"].append(s.key)
        if re.search(r"\d", d):
            bad["digit in a definition"].append(s.key)
        if not kept_d and same_stem(s.lemma, s.pos, d):
            bad["definition with a word on the stem of the lemma"].append(
                (s.key, same_stem(s.lemma, s.pos, d))
            )
        if not kept_d and outside(d, vocab):
            bad["definition outside simple German"].append((s.key, outside(d, vocab)))
        if len(WORD.findall(plain)) > 12:
            bad["example over 12 words"].append(s.key)
        if re.search(r"\d", plain):
            bad["digit in an example"].append(s.key)
        if not END.search(plain):
            bad["example without the end of a sentence"].append(s.key)
        if e.count("*") % 2 or not MARK.search(e):
            bad["example without a marked word"].append(s.key)
        if s.example_english.count("*") % 2 or not s.example_english:
            bad["translation of the example"].append(s.key)
        if outside(plain, vocab):
            bad["example outside simple German"].append((s.key, outside(plain, vocab)))
        if in_preterite(e, past):
            bad["example in the preterite"].append((s.key, in_preterite(e, past)))
        if s.usage and plain.rstrip(".!?") in s.usage:
            bad["example that repeats the usage helper"].append(s.key)
        if first[plain] != s.key:
            bad["sentence of an earlier card"].append((s.key, first[plain]))
        elif not kept_e and twin.get(frame(e), s.key) != s.key:
            bad["sentence of an earlier card with another word"].append(
                (s.key, twin[frame(e)])
            )
    for key, _ in sorted(accepted - used):
        bad["accepted text that is not in the deck"].append(key)


# ----------------------------------------------------------------- package


def text_faults(name: str, t: str) -> list[str]:
    """Faults of any field."""
    out = []
    if t != t.strip():
        out.append("space at an end")
    if "  " in t:
        out.append("two spaces")
    if "\t" in t or "\n" in t:
        out.append("tab or line break")
    if "<" in t or ">" in t:
        out.append("markup")
    if "..." in t:
        out.append("three dots")
    if t.count("„") != t.count("“"):
        out.append("quotation marks not balanced")
    if t.count("(") != t.count(")"):
        out.append("parentheses not balanced")
    return [f"{x} in {name}" for x in out]


class Package:
    """What the check gathers while it reads the notes of the package."""

    def __init__(self) -> None:
        self.numbers: dict[str, list[int]] = defaultdict(list)
        self.groups: dict[str, list[int]] = defaultdict(list)
        self.plain: Counter[str] = Counter()
        self.covered: dict[tuple[str, int], list[str]] = defaultdict(list)
        self.senses = 0
        self.forms = 0


def check_sense_note(f: list[str], want: tables.Row, p: Package, bad: Faults) -> None:
    fields = [
        want["numbered_lemma"],
        want["numbered_unit"],
        want["definition"],
        want["synonym_number"],
        want["helper"],
        want["usage"],
        deck.bold(want["example"]),
        deck.bold(want["example_english"]),
    ]
    if f != fields:
        bad["sense note differs from the table"].append(want["id"])
        return
    lem, unit, de, syn, en, use, ex, exen = f
    if "<b>" not in ex:
        bad["example without a word in bold"].append(lem)
    ex, exen = (re.sub(r"</?b>", "", x) for x in (ex, exen))
    if not exen or exen != exen.strip() or re.search(r'[<>*"„\t]', exen):
        bad["translation of the example"].append(lem)
    a, b = NUMBERED.fullmatch(lem), NUMBERED.fullmatch(unit)
    if not a or not b:
        bad["numbered field"].append((lem, unit))
        return
    if a.group(2) != b.group(2):
        bad["numbers of the two fields differ"].append((lem, unit))
    p.numbers[a.group(1)].append(int(a.group(2)))
    german = {
        "Lemma": lem,
        "Lexikalische Einheit": unit,
        "Definition": de,
        "Gebrauchshinweis": use,
        "Beispiel": ex,
    }
    for name, t in {**german, "Englische Hilfe": en}.items():
        for x in text_faults(name, t):
            bad[x].append(lem)
    for name, t in german.items():
        if '"' in t or "'" in t:
            bad[f"ASCII quotation mark in {name}"].append(lem)
    if not de or not en:
        bad["empty definition or helper"].append(lem)
        return
    if de[-1] in ".,;:" or en[-1] in ".,;:":
        bad["final punctuation"].append(lem)
    if "…" in re.sub(r"„[^“]*“", "", de):
        bad["gap outside quotation marks"].append(lem)
    if re.search(r"[\d*]", ex):
        bad["digit or mark in an example"].append(lem)
    if not syn:
        p.plain[de] += 1
    elif re.fullmatch(r"[1-9]", syn):
        p.groups[de].append(int(syn))
    else:
        bad["synonym number"].append(lem)


def check_form_note(f: list[str], want: tables.Row, p: Package, bad: Faults) -> None:
    if f != [want["lemma_with_numbers"], want["inflection_line"]]:
        bad["inflection note differs from the table"].append(want["inflection_id"])
        return
    m = GROUP.fullmatch(f[0])
    if not m or not f[1]:
        bad["inflection note field"].append(f)
        return
    ns = [int(x) for x in m.group(2).split(", ")]
    if ns != sorted(set(ns)):
        bad["numbers of an inflection note"].append(f[0])
    for n in ns:
        p.covered[(m.group(1), n)].append(f[1])
    for name, t in (("Lemma", f[0]), ("Formen", f[1])):
        for x in text_faults(name, t):
            bad[x].append(f[0])


def check_package(bad: Faults) -> str:
    """Compare the package with the tables of the build; a line of counts."""
    tmp = Path(tempfile.mkdtemp(prefix="deckcheck"))
    with zipfile.ZipFile(deck.PACKAGE) as z:
        names = sorted(z.namelist())
        z.extractall(tmp)
    db = sqlite3.connect(tmp / "collection.anki2")
    notes = db.execute("select id, guid, mid, flds from notes order by id").fetchall()
    cards = db.execute("select nid, ord, due, did from cards order by due").fetchall()
    db.close()
    shutil.rmtree(tmp)
    if names != ["collection.anki2", "media"]:
        bad["files of the package"].append(names)
    sense = {r["id"]: r for r in tables.read(tables.BUILD / "sense-notes.tsv")}
    infl = {
        r["inflection_id"]: r
        for r in tables.read(tables.BUILD / "inflection-notes.tsv")
    }
    order = tables.read(tables.BUILD / "deck-order.tsv")
    if len(order) != len(notes):
        bad["number of notes"].append((len(order), len(notes)))
    p = Package()
    for o, (_, guid, mid, flds) in zip(order, notes, strict=False):
        f = [html.unescape(x) for x in flds.split("\x1f")]
        if guid != deck.guid(o["id"]):
            bad["GUID is not the one of the id"].append(o["id"])
        if o["kind"] == "sense":
            p.senses += 1
            if mid != deck.SENSE_MODEL:
                bad["note type of a sense note"].append(o["id"])
            check_sense_note(f, sense[o["id"]], p, bad)
        else:
            p.forms += 1
            if mid != deck.FORM_MODEL:
                bad["note type of an inflection note"].append(o["id"])
            check_form_note(f, infl[o["id"]], p, bad)
    for lemma, ns in p.numbers.items():
        if sorted(ns) != list(range(1, len(ns) + 1)):
            bad["numbers of a lemma"].append((lemma, sorted(ns)))
    for de, ns in p.groups.items():
        if len(ns) < 2 or sorted(ns) != list(range(1, len(ns) + 1)):
            bad["synonym numbers of a definition"].append((de, ns))
    for de, n in p.plain.items():
        if n > 1 or de in p.groups:
            bad["definition twice without synonym number"].append(de)
    for (lemma, n), lines in p.covered.items():
        if n not in p.numbers.get(lemma, ()):
            bad["inflection note for a sense that is not there"].append(lemma)
        if len(lines) > 1:
            bad["two inflection notes for one sense"].append((lemma, n))
    per = Counter(nid for nid, _, _, _ in cards)
    for nid, _, mid, flds in notes:
        if per[nid] != (2 if mid == deck.SENSE_MODEL else 1):
            bad["cards of a note"].append(flds.split("\x1f")[0])
    if [c[2] for c in cards] != list(range(1, len(cards) + 1)):
        bad["due numbers"].append("not 1 to n")
    if [c[0] for c in cards] != sorted(c[0] for c in cards):
        bad["order of the cards"].append("not the order of the notes")
    if {c[3] for c in cards} != {deck.DECK_ID}:
        bad["deck of a card"].append({c[3] for c in cards})
    if len({g for _, g, _, _ in notes}) != len(notes):
        bad["GUID twice"].append("")
    return (
        f"{len(notes)} notes ({p.senses} sense notes, {p.forms} inflection "
        f"notes), {len(cards)} cards; {len(p.groups)} shared definitions on "
        f"{sum(len(v) for v in p.groups.values())} notes; "
        f"{len(p.covered)} senses with an inflection note"
    )


def check() -> None:
    bad: Faults = defaultdict(list)
    senses = units.senses()
    check_tables(senses, bad)
    check_texts(senses, bad)
    print(
        f"{len(senses)} senses, {len({s.lemma for s in senses})} lemmas, "
        f"{len({s.unit for s in senses})} lexical units"
    )
    print(check_package(bad))
    for k, v in bad.items():
        print(f"FAULT {k}: {len(v)}", v[:5])
    if bad:
        sys.exit(1)
    print("no fault")


# ------------------------------------------------------ the library of Anki

# The settings of Anki's import dialogue that matter when a release changes
# a note type: (merge note types, update notes always, name). The first is
# the one that the import test requires to work.
OPTIONS = [
    (True, True, "merge note types, update notes: always"),
    (True, False, "merge note types, update notes: if newer"),
    (False, False, "Anki's defaults (no merge, if newer)"),
]
STATE = "select type, queue, due, ivl, reps from cards where id=?"


def open_collection(path: Path) -> Any:
    try:
        from anki.collection import Collection
    except ImportError:
        sys.exit("the library of Anki is needed: make venv-anki")
    return Collection(str(path))


def import_package(
    col: Any, path: Path | str, merge: bool = False, always: bool = False
) -> Any:
    """Import with the options of Anki's dialogue: "merge note types" and
    "update notes" (if newer, the default, or always). Gives the log."""
    from anki import import_export_pb2 as ie
    from anki.collection import ImportAnkiPackageRequest

    update = (
        ie.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_ALWAYS
        if always
        else ie.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER
    )
    options = ie.ImportAnkiPackageOptions(
        with_scheduling=True, merge_notetypes=merge, update_notes=update
    )
    request = ImportAnkiPackageRequest(package_path=str(path), options=options)
    return col.import_anki_package(request).log


def package_notes() -> dict[str, str]:
    """{guid: fields} of the package."""
    tmp = Path(tempfile.mkdtemp(prefix="deckcheck"))
    with zipfile.ZipFile(deck.PACKAGE) as z:
        z.extract("collection.anki2", tmp)
    db = sqlite3.connect(tmp / "collection.anki2")
    out = dict(db.execute("select guid, flds from notes"))
    db.close()
    shutil.rmtree(tmp)
    return out


def counts(col: Any) -> tuple[int, int]:
    return (
        col.db.scalar("select count() from notes"),
        col.db.scalar("select count() from cards"),
    )


def rendered(card: Any) -> tuple[str, str]:
    return (
        card.question().split("</style>")[-1],
        card.answer().split("</style>")[-1],
    )


def answer_first_card(col: Any) -> Any:
    col.decks.select(col.decks.id_for_name("Deutsch"))
    card = col.sched.getCard()
    col.sched.answerCard(card, 3)
    return card


def import_test(old: str | None) -> None:
    tmp = Path(tempfile.mkdtemp(prefix="deckimport"))
    col = open_collection(tmp / "c.anki2")
    log = import_package(col, deck.PACKAGE)
    print(
        f"first import: {counts(col)} new {len(log.new)} updated "
        f"{len(log.updated)} duplicate {len(log.duplicate)}"
    )
    print("decks:", [d.name for d in col.decks.all_names_and_ids()])
    for m in col.models.all_names_and_ids():
        if m.id in (deck.SENSE_MODEL, deck.FORM_MODEL):
            nt = col.models.get(m.id)
            names = [f["name"] for f in nt["flds"]], [t["name"] for t in nt["tmpls"]]
            print("note type:", m.name, *names)
    did = col.decks.id_for_name("Deutsch")
    seen = set()
    for cid in col.db.list("select id from cards where did=? order by due", did)[:40]:
        c = col.get_card(cid)
        name = c.template()["name"]
        if name not in seen:
            seen.add(name)
            q, a = rendered(c)
            print(f"[{name}]\n   Q: {q}\n   A: {a}")
    print("notes with an empty card:", len(col.get_empty_cards().notes))
    card = answer_first_card(col)
    print("first card:", card.note().fields[0], "|", card.template()["name"])
    before, state = counts(col), col.db.first(STATE, card.id)
    log = import_package(col, deck.PACKAGE)
    print(
        f"second import: {counts(col)} new {len(log.new)} updated "
        f"{len(log.updated)} duplicate {len(log.duplicate)}"
    )
    if counts(col) != before or col.db.first(STATE, card.id) != state:
        sys.exit("FAULT: the second import changed the collection")
    print("the second import left the counts and the review state unchanged")
    col.close()
    if old:
        import_over(old, tmp)
    shutil.rmtree(tmp)


def import_over(old: str, tmp: Path) -> None:
    """Import the package over an earlier release, once for each setting."""
    want = package_notes()
    for n, (merge, always, name) in enumerate(OPTIONS):
        col = open_collection(tmp / f"old-{n}.anki2")
        import_package(col, old)
        card = answer_first_card(col)
        before, state = counts(col), col.db.first(STATE, card.id)
        log = import_package(col, deck.PACKAGE, merge, always)
        types = dict(
            col.db.all(
                "select n.name, count() from notetypes n join fields f "
                "on f.ntid = n.id where n.name like 'Bedeutung%' "
                "or n.name like 'Formen%' group by n.id"
            )
        )
        have = dict(col.db.all("select guid, flds from notes"))
        equal = sum(have.get(g) == f for g, f in want.items())
        grown = (before[0] + len(log.new), counts(col)[1])  # with new notes
        same = counts(col) == grown and col.db.first(STATE, card.id) == state
        print(
            f"new over old, {name}:\n   new {len(log.new)} updated "
            f"{len(log.updated)} duplicate {len(log.duplicate)} conflicting "
            f"{len(log.conflicting)}\n   note types and their fields: {types}"
            f"\n   notes equal to those of the new package: {equal} of "
            f"{len(want)}\n   no note lost and review state unchanged: {same}"
        )
        fields = {
            "Bedeutung": len(deck.SENSE_FIELDS),
            "Formen": len(deck.FORM_FIELDS),
        }
        if n == 0 and not (
            same and equal == len(want) == len(have) and types == fields
        ):
            sys.exit("FAULT: the import over the old package")
        col.close()


def render(lemmas: list[str]) -> None:
    tmp = Path(tempfile.mkdtemp(prefix="deckrender"))
    col = open_collection(tmp / "c.anki2")
    import_package(col, deck.PACKAGE)
    for w in lemmas:
        for nid in col.find_notes(f'"Lemma:{w}"'):
            for c in col.get_note(nid).cards():
                q, a = rendered(c)
                print(f"[{c.template()['name']}]\n   Q: {q}\n   A: {a}")
    col.close()
    shutil.rmtree(tmp)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        check()
    elif args[0] == "import" and len(args) <= 2:
        import_test(args[1] if args[1:] else None)
    elif args[0] == "render" and args[1:]:
        render(args[1:])
    else:
        sys.exit(__doc__)
