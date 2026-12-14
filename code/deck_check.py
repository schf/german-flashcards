#!/usr/bin/env python3
"""D12: checks of the Anki package build/german-v1.apkg.

    python3 code/deck_check.py                  the package against the tables
    PYTHON code/deck_check.py import [OLD.apkg] import with the library of Anki
    PYTHON code/deck_check.py render "LEMMA - N" ...

Without an argument, with the standard library alone: every note of the
package is compared with the tables of the build (code/notes.py) in the
order of the deck, and every field is tested for what a program can see
(S5.1, S6, S7, S8): the number of fields, the formats `lemma - number` and
`lemma - numbers`, equal numbers in the two numbered fields, numbers of a
lemma without a gap, synonym numbers 1 to n on at least two notes with one
definition, no definition on two notes without a synonym number, no empty
definition or helper, no stray spaces, tabs, markup, ASCII quotation marks,
three dots, digits or final punctuation in a definition, balanced German
quotation marks, a gap (…) only inside them, at most 15 words, an example
that is a sentence of at most 12 words without a digit, with a word in bold
and with a translation, one
inflection note at most for a sense, two cards for a sense note and one for
an inflection note, the new cards due in the order of the deck, a GUID that
is the one of the permanent id. It prints every kind of fault with examples
and ends with an error when there is one.

`import` and `render` need the library of Anki (`pip install anki` in a
virtual environment; PYTHON is the interpreter of that environment).
`import` imports the package into an empty collection, prints the decks, the
note types and the first cards as Anki renders them, answers the first card,
imports the package a second time and requires that the counts and the
review state of that card are unchanged (S8). With OLD.apkg, an earlier
release of the deck, it also imports the old package into an empty
collection, answers a card and imports the new package over it, once for
each setting of Anki's import dialogue (`OPTIONS`). With "merge note types"
on and "update notes: always" it requires that no note or card is added,
that every note holds the fields of the new package and that the review
state of the answered card is unchanged; for the other settings it prints
what Anki did, so that what the reader must set is found, not assumed.
`render` prints the cards of the notes whose field `Lemma` is given.
"""
import csv
import hashlib
import html
import re
import shutil
import sqlite3
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
PACKAGE = BUILD / "german-v1.apkg"
WORD = re.compile(r"[A-Za-zÄÖÜäöüßéèàç]+(?:-[A-Za-zÄÖÜäöüßéèàç]+)*")
NUMBERED = re.compile(r"(.+) - ([1-9]\d*)")
GROUP = re.compile(r"(.+) - ([1-9]\d*(?:, [1-9]\d*)*)")


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))


def text_faults(name, t):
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


def check():
    tmp = Path(tempfile.mkdtemp(prefix="deckcheck"))
    with zipfile.ZipFile(PACKAGE) as z:
        names = sorted(z.namelist())
        z.extractall(tmp)
    db = sqlite3.connect(tmp / "collection.anki2")
    notes = db.execute(
        "select id, guid, mid, flds from notes order by id").fetchall()
    cards = db.execute("select nid, ord, due, did from cards order by due"
                       ).fetchall()
    bad = defaultdict(list)
    if names != ["collection.anki2", "media"]:
        bad["files of the package"].append(names)
    sense = {r["id"]: r for r in tsv(BUILD / "sense-notes.tsv")}
    infl = {r["inflection_id"]: r
            for r in tsv(BUILD / "inflection-notes.tsv")}
    order = tsv(BUILD / "deck-order.tsv")
    if len(order) != len(notes):
        bad["number of notes"].append((len(order), len(notes)))
    numbers, groups, plain = defaultdict(list), defaultdict(list), Counter()
    covered = defaultdict(list)
    n_sense = n_form = 0
    for o, (nid, guid, mid, flds) in zip(order, notes):
        f = [html.unescape(x) for x in flds.split("\x1f")]
        if guid != K.guid(o["id"]):
            bad["GUID is not the one of the id"].append(o["id"])
        if o["kind"] == "sense":
            n_sense += 1
            s = sense[o["id"]]
            want = [s["numbered_lemma"], s["numbered_unit"], s["definition"],
                    s["synonym_number"], s["helper"], s["usage"],
                    K.bold(s["example"]), K.bold(s["example_english"])]
            if mid != K.SENSE_MODEL or f != want:
                bad["sense note differs from the table"].append(o["id"])
                continue
            lem, unit, de, syn, en, use, ex, exen = f
            if "<b>" not in ex:
                bad["example without a word in bold"].append(lem)
            ex, exen = (re.sub(r"</?b>", "", x) for x in (ex, exen))
            if (not exen or exen != exen.strip() or re.search(r'[<>*"„\t]',
                                                              exen)):
                bad["translation of the example"].append(lem)
            a, b = NUMBERED.fullmatch(lem), NUMBERED.fullmatch(unit)
            if not a or not b:
                bad["numbered field"].append((lem, unit))
                continue
            if a.group(2) != b.group(2):
                bad["numbers of the two fields differ"].append((lem, unit))
            numbers[a.group(1)].append(int(a.group(2)))
            for name, t in (("Lemma", lem), ("Lexikalische Einheit", unit),
                            ("Definition", de), ("Englische Hilfe", en),
                            ("Gebrauchshinweis", use), ("Beispiel", ex)):
                for x in text_faults(name, t):
                    bad[x].append(lem)
            for name, t in (("Lemma", lem), ("Lexikalische Einheit", unit),
                            ("Definition", de), ("Gebrauchshinweis", use),
                            ("Beispiel", ex)):
                if '"' in t or "'" in t:
                    bad[f"ASCII quotation mark in {name}"].append(lem)
            if not de or not en:
                bad["empty definition or helper"].append(lem)
                continue
            if de[-1] in ".,;:" or en[-1] in ".,;:":
                bad["final punctuation"].append(lem)
            if re.search(r"\d", de):
                bad["digit in a definition"].append(lem)
            if "…" in re.sub(r"„[^“]*“", "", de):
                bad["gap outside quotation marks"].append(lem)
            if len(WORD.findall(de)) > 15:
                bad["definition over 15 words"].append(lem)
            if not re.search(r"[.!?]“?$", ex):
                bad["example without the end of a sentence"].append(lem)
            if len(WORD.findall(ex)) > 12:
                bad["example over 12 words"].append(lem)
            if re.search(r"[\d*]", ex):
                bad["digit or mark in an example"].append(lem)
            if syn:
                if not re.fullmatch(r"[1-9]", syn):
                    bad["synonym number"].append(lem)
                else:
                    groups[de].append(int(syn))
            else:
                plain[de] += 1
        else:
            n_form += 1
            i = infl[o["id"]]
            if mid != K.FORM_MODEL or f != [i["lemma_with_numbers"],
                                            i["inflection_line"]]:
                bad["inflection note differs from the table"].append(o["id"])
                continue
            m = GROUP.fullmatch(f[0])
            if not m or not f[1]:
                bad["inflection note field"].append(f)
                continue
            ns = [int(x) for x in m.group(2).split(", ")]
            if ns != sorted(set(ns)):
                bad["numbers of an inflection note"].append(f[0])
            for n in ns:
                covered[(m.group(1), n)].append(f[1])
            for name, t in (("Lemma", f[0]), ("Formen", f[1])):
                for x in text_faults(name, t):
                    bad[x].append(f[0])
    for lemma, ns in numbers.items():
        if sorted(ns) != list(range(1, len(ns) + 1)):
            bad["numbers of a lemma"].append((lemma, sorted(ns)))
    for de, ns in groups.items():
        if len(ns) < 2 or sorted(ns) != list(range(1, len(ns) + 1)):
            bad["synonym numbers of a definition"].append((de, ns))
    for de, n in plain.items():
        if n > 1 or de in groups:
            bad["definition twice without synonym number"].append(de)
    for (lemma, n), lines in covered.items():
        if n not in numbers.get(lemma, ()):
            bad["inflection note for a sense that is not there"].append(lemma)
        if len(lines) > 1:
            bad["two inflection notes for one sense"].append((lemma, n))
    per = Counter(nid for nid, _, _, _ in cards)
    for nid, guid, mid, flds in notes:
        if per[nid] != (2 if mid == K.SENSE_MODEL else 1):
            bad["cards of a note"].append(flds.split("\x1f")[0])
    if [c[2] for c in cards] != list(range(1, len(cards) + 1)):
        bad["due numbers"].append("not 1 to n")
    if [c[0] for c in cards] != sorted(c[0] for c in cards):
        bad["order of the cards"].append("not the order of the notes")
    if {c[3] for c in cards} != {K.DECK_ID}:
        bad["deck of a card"].append({c[3] for c in cards})
    if len({g for _, g, _, _ in notes}) != len(notes):
        bad["GUID twice"].append("")
    db.close()
    shutil.rmtree(tmp)
    print(f"{len(notes)} notes ({n_sense} sense notes, {n_form} inflection "
          f"notes), {len(cards)} cards; {len(groups)} shared definitions on "
          f"{sum(len(v) for v in groups.values())} notes; "
          f"{len(covered)} senses with an inflection note")
    for k, v in bad.items():
        print(f"FAULT {k}: {len(v)}", v[:5])
    if bad:
        sys.exit(1)
    print("no fault")


def anki():
    try:
        from anki.collection import Collection, ImportAnkiPackageRequest
        from anki import import_export_pb2 as ie
    except ImportError:
        sys.exit("the library of Anki is needed: pip install anki")

    def imp(col, path, merge=False, always=False):
        """Import with the options of Anki's dialogue: "merge note types"
        and "update notes" (if newer, the default, or always)."""
        opt = ie.ImportAnkiPackageOptions(
            with_scheduling=True, merge_notetypes=merge,
            update_notes=(ie.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_ALWAYS
                          if always else
                          ie.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER))
        return col.import_anki_package(
            ImportAnkiPackageRequest(package_path=str(path), options=opt))
    return Collection, imp


# The settings of Anki's import dialogue that matter when a release changes
# a note type: (merge note types, update notes always, name). The first is
# the one the reader must use; the import test requires that it works.
OPTIONS = [(True, True, "merge note types, update notes: always"),
           (True, False, "merge note types, update notes: if newer"),
           (False, False, "Anki's defaults (no merge, if newer)")]


def package_notes():
    """{guid: fields} of the package."""
    tmp = Path(tempfile.mkdtemp(prefix="deckcheck"))
    with zipfile.ZipFile(PACKAGE) as z:
        z.extract("collection.anki2", tmp)
    db = sqlite3.connect(tmp / "collection.anki2")
    out = dict(db.execute("select guid, flds from notes"))
    db.close()
    shutil.rmtree(tmp)
    return out


def counts(col):
    return (col.db.scalar("select count() from notes"),
            col.db.scalar("select count() from cards"))


def rendered(card):
    return (card.question().split("</style>")[-1],
            card.answer().split("</style>")[-1])


def import_test(old):
    Collection, imp = anki()
    state = "select type, queue, due, ivl, reps from cards where id=?"
    tmp = Path(tempfile.mkdtemp(prefix="deckimport"))
    col = Collection(str(tmp / "c.anki2"))
    log = imp(col, PACKAGE).log
    print("first import:", counts(col), "new", len(log.new), "updated",
          len(log.updated), "duplicate", len(log.duplicate))
    print("decks:", [d.name for d in col.decks.all_names_and_ids()])
    for m in col.models.all_names_and_ids():
        if m.id in (K.SENSE_MODEL, K.FORM_MODEL):
            nt = col.models.get(m.id)
            print("note type:", m.name, [f["name"] for f in nt["flds"]],
                  [t["name"] for t in nt["tmpls"]])
    did = col.decks.id_for_name("Deutsch")
    cids = col.db.list("select id from cards where did=? order by due", did)
    seen = set()
    for cid in cids[:40]:
        c = col.get_card(cid)
        name = c.template()["name"]
        if name not in seen:
            seen.add(name)
            q, a = rendered(c)
            print(f"[{name}]\n   Q: {q}\n   A: {a}")
    print("notes with an empty card:", len(col.get_empty_cards().notes))
    col.decks.select(did)
    card = col.sched.getCard()
    print("first card:", card.note().fields[0], "|", card.template()["name"])
    col.sched.answerCard(card, 3)
    before, st = counts(col), col.db.first(state, card.id)
    log = imp(col, PACKAGE).log
    print("second import:", counts(col), "new", len(log.new), "updated",
          len(log.updated), "duplicate", len(log.duplicate))
    if counts(col) != before or col.db.first(state, card.id) != st:
        sys.exit("FAULT: the second import changed the collection")
    print("the second import left the counts and the review state unchanged")
    col.close()
    want = package_notes() if old else {}
    for n, (merge, always, name) in enumerate(OPTIONS if old else ()):
        col = Collection(str(tmp / f"old-{n}.anki2"))
        imp(col, old)
        col.decks.select(col.decks.id_for_name("Deutsch"))
        card = col.sched.getCard()
        col.sched.answerCard(card, 3)
        before, st = counts(col), col.db.first(state, card.id)
        log = imp(col, PACKAGE, merge, always).log
        types = dict(col.db.all(
            "select n.name, count() from notetypes n join fields f "
            "on f.ntid = n.id where n.name like 'Bedeutung%' "
            "or n.name like 'Formen%' group by n.id"))
        have = dict(col.db.all("select guid, flds from notes"))
        equal = sum(have.get(g) == f for g, f in want.items())
        same = counts(col) == before and col.db.first(state, card.id) == st
        print(f"new over old, {name}:\n   new", len(log.new), "updated",
              len(log.updated), "duplicate", len(log.duplicate),
              "conflicting", len(log.conflicting),
              f"\n   note types and their fields: {types}"
              f"\n   notes equal to those of the new package: {equal} of "
              f"{len(want)}\n   counts and review state unchanged: {same}")
        if n == 0 and not (same and equal == len(want) == len(have)
                           and types == {"Bedeutung": len(K.SENSE_FIELDS),
                                         "Formen": len(K.FORM_FIELDS)}):
            sys.exit("FAULT: the import over the old package")
        col.close()
    shutil.rmtree(tmp)


def render(lemmas):
    Collection, imp = anki()
    tmp = Path(tempfile.mkdtemp(prefix="deckrender"))
    col = Collection(str(tmp / "c.anki2"))
    imp(col, PACKAGE)
    for w in lemmas:
        for nid in col.find_notes(f'"Lemma:{w}"'):
            for c in col.get_note(nid).cards():
                q, a = rendered(c)
                print(f"[{c.template()['name']}]\n   Q: {q}\n   A: {a}")
    col.close()
    shutil.rmtree(tmp)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        check()
    elif a[0] == "import" and len(a) <= 2:
        import_test(a[1] if a[1:] else None)
    elif a[0] == "render" and a[1:]:
        render(a[1:])
    else:
        sys.exit(__doc__)
