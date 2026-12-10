#!/usr/bin/env python3
"""Markdown views of the deck for review by a person.

    python3 code/review.py        -> build/review/*.md

Every file shows the same notes sorted or grouped another way, so that one
kind of decision can be looked at on its own.
"""
import csv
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


def write(name, title, intro, sections):
    """sections: [(heading, [lines])]"""
    lines = [f"# {title}", "", intro, "", f"Sections: {len(sections)}.", ""]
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
    numbering = {r["id"]: r for r in tsv(BUILD / "numbering.tsv")}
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

    def card(n, own=False):
        """One note on one line."""
        t = f"`{n['id']}` **{n['numbered_unit']}**: {n['definition']}"
        if n["synonym_number"]:
            t += f" [synonym {n['synonym_number']}]"
        t += f" ({n['helper']})"
        if n["usage"]:
            t += f" {{{n['usage']}}}"
        return t

    for r in tsv(J / "synonym-groups.tsv"):   # the text before sharing
        note_of[r["key"]]["own"] = r["definition"]

    # 1. every note, in the order of the deck
    body = []
    for r in tsv(BUILD / "deck-order.tsv"):
        if r["kind"] == "sense":
            n = by_id[r["id"]]
            body += ["Notiztyp: Bedeutung", f"Lemma: {n['numbered_lemma']}",
                     f"Lexikalische Einheit: {n['numbered_unit']}",
                     f"Definition: {n['definition']}",
                     f"Synonymnummer: {n['synonym_number']}",
                     f"Englische Hilfe: {n['helper']}",
                     f"Gebrauchshinweis: {n['usage']}", ""]
        else:
            f = infl[r["id"]]
            body += ["Notiztyp: Formen", f"Lemma: {f['lemma_with_numbers']}",
                     f"Formen: {f['inflection_line']}", ""]
    (OUT / "notes.md").write_text(
        "# All notes in the order of the deck\n\n"
        "One field per line, as `name of the field: content`; an empty field "
        "has nothing after the colon. The first line of a note names its note "
        "type and is not a field.\n\n" + "\n".join(body))
    print("notes.md:", body.count(""), "notes")

    # 2. groups of synonyms
    groups = defaultdict(list)
    for r in tsv(J / "synonym-groups.tsv"):
        groups[r["group"]].append(r)
    ordered = sorted(groups.values(), key=lambda g: (
        -len(g), min(pos_of[r["key"]] for r in g)))
    secs, none = [], []
    for g in ordered:
        names = ", ".join(note_of[r["key"]]["numbered_lemma"] for r in g)
        shared = g[0]["shared_definition"]
        b = [f"Shared definition: {shared}" if shared else
             "Shared definition: none (every definition holds the lemma or "
             "stem of another member); each note keeps its own.", ""]
        for r in g:
            n = note_of[r["key"]]
            b.append(f"- {r['synonym_number'] or '–'}. `{n['id']}` "
                     f"**{n['numbered_unit']}** ({n['helper']}); own "
                     f"definition: {r['definition']}")
        secs.append((f"{len(g)}: {names}", b))
        if not shared:
            none.append(secs[-1])
    write("synonym-groups.md", "Groups of synonyms",
          "Largest group first; among groups of one size, the group whose "
          "earliest word comes first in the deck. The number before a member "
          "is its synonym number. On the cards of a group with a shared "
          "definition, every member shows that definition.", secs)
    write("decision-synonym-groups-without-shared-definition.md",
          "Groups of synonyms without a shared definition",
          "Decision shown: a shared definition is taken only when it holds "
          "the lemma or stem of no member. In these groups no member's "
          "definition passes, so the members keep their own definitions and "
          "get no synonym number.", none)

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
        b = [card(note_of[a]), "", "Called a synonym of, but not grouped "
             "with:", ""]
        seen = set()
        for k, reason in sorted(lost[a], key=lambda x: pos_of[x[0]]):
            if k not in seen:
                seen.add(k)
                b.append(f"- {card(note_of[k])} — decider: {reason}")
        secs.append((note_of[a]["numbered_lemma"], b))
    write("decision-synonym-pairs-left-out.md",
          "Synonym verdicts that did not make a group",
          "Decision shown: a group holds only senses that are each a synonym "
          "of every other member, and a sense joins the first group in deck "
          "order that takes it. A pair called synonyms is therefore left "
          "apart when one of the two does not fit the other's group. One "
          "section per sense, in the order of the deck.", secs)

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
            b = [f"Joined pattern: `{frame}`; literal patterns: {len(pats)}",
                 ""]
            for r in rs:
                n = note_of.get(f"{lemma} | {pos} | {r['sense']}")
                b.append(f"- sense {r['sense']}: `{r['pattern']}`"
                         + (f" → {card(n)}" if n else " (no note)"))
            secs.append((len(pats), f"{lemma} ({pos}): {frame}", b))
    secs.sort(key=lambda s: -s[0])
    write("decision-joined-patterns.md", "Patterns joined into one",
          "Decision shown: the senses of a lemma whose patterns are one "
          "pattern with optional parts were given one joined pattern, so "
          "that they fall into one lexical unit. One section per joined "
          "pattern that differs from what was written for a single sense; "
          "the most literal patterns first. A sense with a note shows the "
          "note; the others were not chosen for the deck.",
          [s[1:] for s in secs])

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
            b += [f"Paradigm: `{u['paradigm']}`", ""]
            b += [f"- {card(n)}" for n in per_unit[u["unit"]]] + [""]
        first = min(n["position"] for u in us for n in per_unit[u["unit"]])
        secs.append((-total, first, f"{lemma} ({pos}): {pattern} — "
                     f"{len(us)} units, {total} notes", b[:-1]))
    secs.sort()
    write("decision-units-differing-only-in-paradigm.md",
          "Lexical units with one pattern and different paradigms",
          "Decision shown: up to three senses are chosen per lexical unit, "
          "and a unit is the lemma, the pattern and the paradigm. Units that "
          "differ only in the paradigm (for example the auxiliary, or the "
          "plural) each get their own up to three notes, which can be close "
          "to each other. Most notes first.", [s[2:] for s in secs])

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
    secs = []
    for lemma in sorted(by_lemma, key=lambda l: first.get(l, 10**9)):
        b, last = [], None
        counts = defaultdict(int)
        for r in by_lemma[lemma]:
            if r["unit"] != last:
                last = r["unit"]
                u = units[r["unit"]]
                b += ["", f"Unit `{u['notation']}` ({u['pos']}; "
                      f"{u['paradigm'] or 'no paradigm'})", ""]
            counts[r["decision"]] += 1
            ws = wording[(r["lemma"], r["pos"], r["sense"])]
            w = next((t for o, t in ws if o == "en"), ws[0][1] if ws else "")
            t = f"- sense {r['sense']}, **{r['decision']}**"
            if r["decision"] == "grouped":
                t += f" with sense {r['group']}"
            if r["decision"] == "chosen":
                n = note_of[(r["unit"], r["sense"])]
                t += f" as {n['numbered_lemma']}: {n['definition']}"
            t += f" — source: {w[:160]} — reason: {r['reason']}"
            b.append(t)
        head = ", ".join(f"{v} {k}" for k, v in counts.items())
        secs.append((f"{lemma} ({head})", b[1:]))
    write("decision-choice-of-senses.md", "Choice of senses",
          "Decision shown: which senses of each lexical unit became notes. "
          "`chosen` is a note; `grouped` is covered by the note of another "
          "sense; `sense out of scope` is dated, regional, technical and the "
          "like; `discarded` is a sense beyond the three per unit. One "
          "section per lemma, in the order of the deck; lemmas without a "
          "note come last. The source text is the English one where there "
          "is one.", secs)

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
        state = ("definition unchanged since the check"
                 if r["definition"] == n["own"] else
                 f"rewritten since the check; checked text: "
                 f"{r['definition']}")
        t = f"- {card(n)} — finding: {r['finding']}"
        if r["proposal"]:
            t += f" — proposal: {r['proposal']}"
        found[r["check"]].append((n["position"], t + f" — {state}"))
    for d, n in zip(defs, notes):
        if d["open_problems"]:
            found["mechanical"].append(
                (n["position"], f"- {card(n)} — {d['open_problems']}"))
    secs = [(f"{kinds[k]} ({len(found[k])})",
             [t for _, t in sorted(found[k])]) for k in kinds if found[k]]
    write("decision-open-findings.md", "Definitions with an open finding",
          "Decision shown: the deck was built with these findings open. The "
          "readers checked the third round of the definitions; the fourth "
          "round rewrote 185 of them and was not read again, which the end "
          "of each line states. One section per kind of check, notes in the "
          "order of the deck.", secs)

    # 8. definitions by the round that wrote them
    rounds = defaultdict(list)
    for n in notes:
        rounds[n["round"]].append(f"- {card(n)}")
    names = {"r1": "First writing, never rewritten",
             "r2": "Rewritten in the second round (mechanical check)",
             "r3": "Rewritten in the third round (after the readers' first "
                   "pass)",
             "r4": "Rewritten in the fourth round (after the readers' "
                   "second pass; not read again)"}
    write("decision-definitions-by-round.md",
          "Definitions by the round that wrote them",
          "Decision shown: how many rounds of rewriting were run, and on "
          "which notes. The text shown is the one on the card; in a group "
          "of synonyms that is the shared definition.",
          [(f"{names[k]} ({len(rounds[k])})", rounds[k])
           for k in sorted(rounds, reverse=True)])

    # 9. patterns where the two workers differed
    out = defaultdict(list)
    for r in tsv(J / "patterns.tsv"):
        if r["judge"] != "wrong":
            continue
        how = ("as the second worker" if r["pattern"] == r["judge_pattern"]
               else "as the first worker" if r["pattern"] == r["first"]
               else "a third way")
        out[how].append(
            f"- **{r['lemma']}** ({r['pos']}), sense {r['sense']}: first "
            f"`{r['first']}`, second `{r['judge_pattern']}`, decided "
            f"`{r['pattern']}` — second worker: {r['judge_reason']} — "
            f"decision: {r['decide_reason']}")
    write("decision-disputed-patterns.md",
          "Patterns on which the two workers differed",
          "Decision shown: where the second worker called the first "
          "worker's pattern wrong, which pattern was kept.",
          [(f"Decided {k} ({len(v)})", v) for k, v in out.items()])

    # 10. small tables decided by hand
    secs = []
    for r in tsv(J / "exceptions.tsv"):
        n = next((note_of[k] for k in def_of if k.startswith(
            r["lemma"] + " | ") and k.endswith(" | " + r["sense"])
            and r["definition"] in (note_of[k]["definition"],
                                    note_of[k]["own"])), None)
        b = [card(n) if n else r["definition"]]
        if n and r["word"] not in n["definition"]:
            b += ["", "The word is in this note's own definition, which the "
                  "card does not show, because the note takes the shared "
                  f"definition of its synonyms: {n['own']}"]
        secs.append((f"Word outside simple German: {r['word']}", b))
    for r in tsv(J / "sense-paradigms-resolution.tsv"):
        secs.append((f"Paradigm of a sense: {r['lemma']} ({r['pos']}), "
                     f"sense {r['sense']}",
                     [f"{r['property']} = `{r['values']}`. {r['reason']}"]))
    for r in tsv(J / "paradigm-extra-resolution.tsv"):
        secs.append((f"Endings of an adjective: {r['lemma']} ({r['pos']}), "
                     f"sense {r['sense']}",
                     [f"First worker `{r['first']}`, second "
                      f"`{r['second']}`. {r['reason']}"]))
    write("decision-single-cases.md", "Single cases decided by hand",
          "Decisions shown: the words outside simple German that were left "
          "in a definition as exceptions, and the differences between two "
          "workers on a paradigm that were decided without a third worker.",
          secs)


if __name__ == "__main__":
    main()
