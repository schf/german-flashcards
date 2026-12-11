#!/usr/bin/env python3
"""Markdown views of the deck for review by a person.

    python3 code/review.py        -> build/review/*.md

Every file shows the same notes sorted or grouped another way, so that one
kind of decision can be looked at on its own.
"""
import csv
import textwrap
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
J = ROOT / "judgements"
OUT = BUILD / "review"


def tsv(path):
    rows = list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))
    head = list(rows[0]) if rows else []
    # some tables are several tables put end to end, each with its heading
    return [r for r in rows if [r[h] for h in head] != head]


WIDTH = 110
LABEL = 10


def wrap(text, first, rest=None):
    """A text after a prefix, broken at WIDTH with a hanging indent."""
    rest = " " * len(first) if rest is None else rest
    return textwrap.wrap(text, WIDTH, initial_indent=first,
                         subsequent_indent=rest, break_long_words=False,
                         break_on_hyphens=False) or [first.rstrip()]


def rec(head, fields, indent=2):
    """A record: a head line, then `label  text` lines under it."""
    out = [head] if head else []
    for label, text in fields:
        if text:
            out += wrap(text, " " * indent + label.ljust(LABEL))
    return out


def fence(records):
    """Records in one block of fixed-width text, an empty line between."""
    out = ["```text"]
    for i, r in enumerate(records):
        out += ([""] if i else []) + r
    return out + ["```"]


def write(name, title, intro, sections):
    """sections: [(heading, [lines])]"""
    lines = [f"# {title}", ""] + wrap(intro, "") + [
        "", f"Sections: {len(sections):,}.", ""]
    for head, body in sections:
        lines += [f"## {head}", ""] + body + [""]
    (OUT / name).write_text("\n".join(lines))
    print(f"{name}: {len(sections)} sections")


def main():
    OUT.mkdir(exist_ok=True)
    units = {u["unit"]: u for u in tsv(BUILD / "lexical-units.tsv")}
    defs = tsv(J / "definitions.tsv")
    notes = tsv(BUILD / "sense-notes.tsv")
    infl = {r["inflection_id"]: r for r in tsv(BUILD / "inflection-notes.tsv")}
    by_id = {n["id"]: n for n in notes}
    pos_of, note_of, def_of = {}, {}, {}
    for position, (d, n) in enumerate(zip(defs, notes)):
        u = units[d["unit"]]
        key = f"{u['lemma']} | {u['pos']} | {d['sense']}"
        n.update(key=key, unit=d["unit"], sense=d["sense"], round=d["round"],
                 position=position, lemma=u["lemma"], pos=u["pos"],
                 own=d["definition"])
        note_of[key] = n
        note_of[(d["unit"], d["sense"])] = n
        def_of[key] = d
        pos_of[key] = position
    for r in tsv(J / "synonym-groups.tsv"):   # the text before sharing
        note_of[r["key"]]["own"] = r["definition"]

    def card(n, more=(), head=None, own=False):
        """One note as a record."""
        return rec(head or f"{n['id']}  {n['numbered_unit']}", [
            ("Def.", n["own"] if own else n["definition"]),
            ("Engl.", n["helper"]), ("Usage", n["usage"]),
            ("Synonym", n["synonym_number"] and "number "
             + n["synonym_number"])] + list(more))

    legend = ("A note is shown as its permanent id and its lexical unit "
              "with the number of the sense, then `Def.` (the definition "
              "on the card), `Engl.` (the English helper), `Usage` (the "
              "usage helper, if any) and `Synonym` (the synonym number, if "
              "any).")

    # 1. every note, in the order of the deck
    names = {"Typ": "the note type (not a field)", "Lemma": "Lemma",
             "Einh.": "Lexikalische Einheit", "Def.": "Definition",
             "Syn.": "Synonymnummer", "Engl.": "Englische Hilfe",
             "Gebr.": "Gebrauchshinweis", "Formen": "Formen"}
    body = ["# All notes in the order of the deck", ""] + wrap(
        "One field per line: a short name of the field, then its content "
        "from column 8. An empty field has only its name. An empty line "
        "stands between two notes.", "") + ["", "```text"]
    body += [f"{k:<7}{v}" for k, v in names.items()] + ["```", "", "```text"]
    count = 0
    for r in tsv(BUILD / "deck-order.tsv"):
        count += 1
        if r["kind"] == "sense":
            n = by_id[r["id"]]
            fs = [("Typ", "Bedeutung"), ("Lemma", n["numbered_lemma"]),
                  ("Einh.", n["numbered_unit"]), ("Def.", n["definition"]),
                  ("Syn.", n["synonym_number"]), ("Engl.", n["helper"]),
                  ("Gebr.", n["usage"])]
        else:
            f = infl[r["id"]]
            fs = [("Typ", "Formen"), ("Lemma", f["lemma_with_numbers"]),
                  ("Formen", f["inflection_line"])]
        body += [f"{k:<7}{v}".rstrip() for k, v in fs] + [""]
    body[-1] = "```"
    (OUT / "notes.md").write_text("\n".join(body) + "\n")
    print("notes.md:", count, "notes;", sum(len(l) > WIDTH for l in body),
          "lines over", WIDTH)

    # 2. groups of synonyms
    groups = defaultdict(list)
    for r in tsv(J / "synonym-groups.tsv"):
        groups[r["group"]].append(r)
    ordered = sorted(groups.values(), key=lambda g: (
        -len(g), min(pos_of[r["key"]] for r in g)))
    wp = J / "synonym-shared-definitions.tsv"
    written = {r["definition"] for r in tsv(wp)} if wp.exists() else set()
    secs, none = [], []
    for g in ordered:
        names = ", ".join(note_of[r["key"]]["numbered_lemma"] for r in g)
        shared = g[0]["shared_definition"]
        b = wrap(shared or "none; every member keeps its own definition",
                 "**Shared definition:** ", "") + [""]
        b += fence(rec(f"{r['synonym_number'] or '-'}  "
                       f"{note_of[r['key']]['id']}  "
                       f"{note_of[r['key']]['numbered_unit']}",
                       [("Own def.", r["definition"]),
                        ("Engl.", note_of[r["key"]]["helper"])], 3)
                   for r in g)
        secs.append((f"{len(g)} words: {names}", b))
        if shared in written:
            none.append(secs[-1])
    write("synonym-groups.md", "Groups of synonyms",
          "Largest group first; among groups of one size, the group whose "
          "earliest word comes first in the deck. The number before a member "
          "is its synonym number. `Own def.` is the definition written for "
          "that member alone; where the group has a shared definition, the "
          "cards of all members show the shared one.", secs)
    write("decision-shared-definitions-written.md",
          "Shared definitions written for a whole group",
          "Decision shown: where every member's own definition holds the "
          "lemma or stem of another member, a worker wrote one definition "
          "for the group, and the first of its three proposals that passed "
          "the mechanical check was taken. No reader has checked these "
          "definitions.", none)

    # 3. verdicts "synonym" that ended in no common group
    member = {r["key"]: g for g, rs in groups.items() for r in rs}
    lost = defaultdict(list)
    for r in tsv(J / "synonyms.tsv"):
        a, b = r["a"], r["b"]
        if r["verdict"] != "synonym" or a not in note_of or b not in note_of:
            continue
        if note_of[a]["lemma"] == note_of[b]["lemma"]:
            continue
        if member.get(a) is None or member.get(a) != member.get(b):
            first, second = sorted((a, b), key=pos_of.get)
            lost[first].append((second, r["reason"]))
    secs = []
    for a in sorted(lost, key=pos_of.get):
        recs, seen = [card(note_of[a])], set()
        for k, reason in sorted(lost[a], key=lambda x: pos_of[x[0]]):
            if k not in seen:
                seen.add(k)
                recs.append(card(note_of[k], [("Decider", reason)],
                                 head=f"not with  {note_of[k]['id']}  "
                                 f"{note_of[k]['numbered_unit']}"))
        secs.append((note_of[a]["numbered_lemma"], fence(recs)))
    write("decision-synonym-pairs-left-out.md",
          "Synonym verdicts that did not make a group",
          "Decision shown: a group holds only senses that are each a synonym "
          "of every other member, and a sense joins the first group in deck "
          "order that takes it. A pair called synonyms is therefore left "
          "apart when one of the two does not fit the other's group. One "
          "section per sense, in the order of the deck: first the sense, "
          "then every sense it was called a synonym of without sharing a "
          "group, with the decider's reason. " + legend, secs)

    # 4. patterns joined into one
    frames = defaultdict(lambda: defaultdict(list))
    for r in tsv(J / "pattern-frames.tsv"):
        frames[(r["lemma"], r["pos"])][r["frame"]].append(r)
    secs = []
    for (lemma, pos), fs in frames.items():
        for frame, rs in fs.items():
            pats = list(dict.fromkeys(r["pattern"] for r in rs))
            if len(pats) < 2 and pats[0] == frame:
                continue
            b = wrap(f"`{frame}`", "**Joined pattern:** ", "") + [""]
            recs = []
            for r in rs:
                n = note_of.get(f"{lemma} | {pos} | {r['sense']}")
                head = f"sense {r['sense']:<3} {r['pattern']}"
                recs.append(card(n, head=head + f"   -> {n['id']}") if n
                            else [head + "   (no note)"])
            secs.append((len(pats), f"{lemma} ({pos}): {len(pats)} patterns "
                         "written, one joined", b + fence(recs)))
    secs.sort(key=lambda s: -s[0])
    write("decision-joined-patterns.md", "Patterns joined into one",
          "Decision shown: the senses of a lemma whose patterns are one "
          "pattern with optional parts were given one joined pattern, so "
          "that they fall into one lexical unit. One section per joined "
          "pattern that differs from what was written for a single sense; "
          "the most patterns first. Each line gives a sense and the pattern "
          "written for it alone. A sense with a note shows the note; the "
          "others were not chosen for the deck.", [s[1:] for s in secs])

    # 5. units that differ only in the paradigm
    same = defaultdict(list)
    for u in units.values():
        same[(u["lemma"], u["pos"], u["pattern"])].append(u)
    per_unit = defaultdict(list)
    for n in notes:
        per_unit[n["unit"]].append(n)
    secs = []
    for (lemma, pos, pattern), us in same.items():
        us = [u for u in us if per_unit[u["unit"]]]
        if len(us) < 2:
            continue
        total = sum(len(per_unit[u["unit"]]) for u in us)
        b = []
        for u in us:
            b += wrap(f"`{u['paradigm']}`", "**Paradigm:** ", "") + [""]
            b += fence(card(n) for n in per_unit[u["unit"]]) + [""]
        first = min(n["position"] for u in us for n in per_unit[u["unit"]])
        secs.append((-total, first, f"{lemma} ({pos}): {len(us)} units, "
                     f"{total} notes", wrap(f"`{pattern}`", "**Pattern:** ",
                                            "") + [""] + b[:-1]))
    secs.sort()
    write("decision-units-differing-only-in-paradigm.md",
          "Lexical units with one pattern and different paradigms",
          "Decision shown: up to three senses are chosen per lexical unit, "
          "and a unit is the lemma, the pattern and the paradigm. Units that "
          "differ only in the paradigm (for example the auxiliary, or the "
          "plural) each get their own up to three notes, which can be close "
          "to each other. Most notes first. " + legend,
          [s[2:] for s in secs])

    # 6. choice of senses
    wording = defaultdict(list)
    for r in tsv(J / "wordings.tsv"):
        wording[(r["lemma"], r["pos"], r["sense"])].append(
            (r["origin"], r["text"]))
    by_lemma = defaultdict(list)
    for r in tsv(J / "sense-choice.tsv"):
        by_lemma[r["lemma"]].append(r)
    first = {}
    for n in notes:
        first.setdefault(n["lemma"], n["position"])
    short = {"chosen": "CHOSEN", "grouped": "grouped",
             "sense out of scope": "out of scope", "discarded": "discarded"}
    secs = []
    for lemma in sorted(by_lemma, key=lambda l: first.get(l, 10**9)):
        b, recs, last = [], [], None
        counts = defaultdict(int)
        for r in by_lemma[lemma]:
            if r["unit"] != last:
                if recs:
                    b += fence(recs) + [""]
                    recs = []
                last = r["unit"]
                u = units[r["unit"]]
                b += wrap(f"`{u['notation']}` ({u['pos']}"
                          + (f"; {u['paradigm']}" if u["paradigm"] else "")
                          + ")", "**Unit:** ", "") + [""]
            counts[short[r["decision"]].lower()] += 1
            ws = wording[(r["lemma"], r["pos"], r["sense"])]
            w = next((t for o, t in ws if o == "en"), ws[0][1] if ws else "")
            head = f"sense {r['sense']:<3} {short[r['decision']]}"
            fs = [("Source", w[:300]), ("Reason", r["reason"])]
            if r["decision"] == "grouped":
                head += f" with sense {r['group']}"
            if r["decision"] == "chosen":
                n = note_of[(r["unit"], r["sense"])]
                head += f"   -> {n['id']}  {n['numbered_lemma']}"
                fs.append(("Def.", n["definition"]))
            recs.append(rec(head, fs))
        b += fence(recs)
        head = ", ".join(f"{v} {k}" for k, v in counts.items())
        secs.append((f"{lemma} ({head})", b))
    write("decision-choice-of-senses.md", "Choice of senses",
          "Decision shown: which senses of each lexical unit became notes. "
          "`CHOSEN` is a note; `grouped` is covered by the note of another "
          "sense; `out of scope` is dated, regional, technical and the "
          "like; `discarded` is a sense beyond the three per unit. One "
          "section per lemma, in the order of the deck; lemmas without a "
          "note come last. `Source` is the wording of the sense in "
          "Wiktionary, the English one where there is one; `Reason` is the "
          "worker's; `Def.` is the definition on the card.", secs)

    # 7. findings of the checks that are still open
    kinds = {"guess": "The lemma was not among three guesses from the "
                      "definition",
             "match": "A reader took the definition for another sense of "
                      "the lemma",
             "german": "The German of the definition",
             "meaning": "The definition does not give the meaning",
             "stem": "The definition uses a word of the lemma's stem",
             "mechanical": "Marks of the mechanical check"}
    found = defaultdict(list)
    for r in tsv(J / "definition-checks.tsv"):
        n = note_of.get(r["key"])
        if not n:
            continue
        same_text = r["definition"] == n["own"]
        found[r["check"]].append((n["position"], card(n, [
            ("Finding", r["finding"]),
            ("Proposal", "" if r["proposal"] in ("", "-") else r["proposal"]),
            ("Checked", "" if same_text else r["definition"]),
            ("State", "unchanged since the check" if same_text else
             "rewritten since the check and not read again")])))
    for d, n in zip(defs, notes):
        if d["open_problems"]:
            found["mechanical"].append(
                (n["position"], card(n, [("Mark", d["open_problems"])])))
    secs = [(f"{kinds[k]} ({len(found[k])})",
             fence(t for _, t in sorted(found[k], key=lambda x: x[0])))
            for k in kinds if found[k]]
    write("decision-open-findings.md", "Definitions with an open finding",
          "Decision shown: the deck was built with these findings open. The "
          "readers checked the third round of the definitions; the fourth "
          "round rewrote 185 of them and was not read again. `Checked` is "
          "the text the reader saw, where it differs from the card. One "
          "section per kind of check, notes in the order of the deck. "
          + legend, secs)

    # 8. definitions by the round that wrote them
    rounds = defaultdict(list)
    for n in notes:
        rounds[n["round"]].append(card(n, own=True))
    names = {"r1": "First writing, never rewritten",
             "r2": "Rewritten in the second round (mechanical check)",
             "r3": "Rewritten in the third round (after the readers' first "
                   "pass)",
             "r4": "Rewritten in the fourth round (after the readers' "
                   "second pass; not read again)"}
    write("decision-definitions-by-round.md",
          "Definitions by the round that wrote them",
          "Decision shown: how many rounds of rewriting were run, and on "
          "which notes. `Def.` is here the definition written for the note "
          "alone; in a group of synonyms the card can show the shared one. "
          + legend,
          [(f"{names[k]} ({len(rounds[k]):,})", fence(rounds[k]))
           for k in sorted(rounds, reverse=True)])

    # 9. patterns where the two workers differed
    out = defaultdict(list)
    for r in tsv(J / "patterns.tsv"):
        if r["judge"] != "wrong":
            continue
        how = ("as the second worker" if r["pattern"] == r["judge_pattern"]
               else "as the first worker" if r["pattern"] == r["first"]
               else "a third way")
        out[how].append(rec(
            f"{r['lemma']} ({r['pos']}), sense {r['sense']}",
            [("First", r["first"]), ("Second", r["judge_pattern"]),
             ("Kept", r["pattern"]), ("Objection", r["judge_reason"]),
             ("Decision", r["decide_reason"])]))
    write("decision-disputed-patterns.md",
          "Patterns on which the two workers differed",
          "Decision shown: where the second worker called the first "
          "worker's pattern wrong, which pattern was kept. `First` and "
          "`Second` are the two workers' patterns, `Objection` is the "
          "second worker's reason, `Decision` the reason of the third.",
          [(f"Decided {k} ({len(v)})", fence(v)) for k, v in out.items()])

    # 10. small tables decided by hand
    exc, par, end = [], [], []
    for r in tsv(J / "exceptions.tsv"):
        n = next((note_of[k] for k in def_of if k.startswith(
            r["lemma"] + " | ") and k.endswith(" | " + r["sense"])
            and r["definition"] in (note_of[k]["definition"],
                                    note_of[k]["own"])), None)
        exc.append(card(n, [("Word", r["word"])]) if n else
                   rec(r["lemma"], [("Def.", r["definition"]),
                                    ("Word", r["word"])]))
    for r in tsv(J / "sense-paradigms-resolution.tsv"):
        par.append(rec(f"{r['lemma']} ({r['pos']}), sense {r['sense']}",
                       [("Decided", f"{r['property']} = {r['values']}"),
                        ("Reason", r["reason"])]))
    for r in tsv(J / "paradigm-extra-resolution.tsv"):
        end.append(rec(f"{r['lemma']} ({r['pos']}), sense {r['sense']}",
                       [("First", r["first"]), ("Second", r["second"]),
                        ("Reason", r["reason"])]))
    write("decision-single-cases.md", "Single cases decided by hand",
          "Decisions shown: the words outside simple German that were left "
          "in a definition as exceptions (`Word`), and the differences "
          "between two workers on a paradigm that were decided without a "
          "third worker.",
          [(f"Words outside simple German kept as exceptions ({len(exc)})",
            fence(exc)),
           (f"Paradigm of a sense ({len(par)})", fence(par)),
           (f"Declension and use of an adjective ({len(end)})", fence(end))])


if __name__ == "__main__":
    main()
