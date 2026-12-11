#!/usr/bin/env python3
"""Trial: the choice of senses when units that differ only in the paradigm
count as one unit.

    python3 code/sense_choice_test.py messages  -> build/work/sense-choice-merged/
    python3 code/sense_choice_test.py validate  (for the runner)
    python3 code/sense_choice_test.py compare   -> build/review/trial-merged-units.md

Only the lemmas that have such units are sent. Nothing in `judgements/` is
changed.
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import review as R
import sense_choice as SC

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
W = BUILD / "work/sense-choice-merged"
EXTRA = """
A unit can show several sets of forms. Then each set stands on a line that
starts with `FORMS`, followed by the senses that take these forms. They are
still one unit: choose at most three senses in the whole unit, and group a
sense under a chosen sense of the unit also when the two take different
forms.
"""


def lemmas():
    src = {}
    for line in open(BUILD / "source-senses.jsonl"):
        r = json.loads(line)
        src[(r["entry"], r["sense"])] = r
    words = defaultdict(list)
    for r in SC.tsv(ROOT / "judgements/wordings.tsv"):
        t = SC.LETTER[r["origin"]] + " " + r["text"][:240]
        s = src.get((r["entry"], r["source_sense"]))
        if s and s["labels"]:
            t += "  {" + ", ".join(x[:40] for x in s["labels"][:6]) + "}"
        words[(r["lemma"], r["pos"], r["sense"])].append(t)
    members = defaultdict(list)
    for r in SC.tsv(BUILD / "unit-senses.tsv"):
        members[r["unit"]].append((r["lemma"], r["pos"], r["sense"]))
    by = defaultdict(lambda: defaultdict(list))
    for u in SC.tsv(BUILD / "lexical-units.tsv"):
        by[u["lemma"]][(u["pos"], u["pattern"])].append(u)
    out = []
    for lemma, groups in by.items():
        if all(len(us) < 2 for us in groups.values()):
            continue
        lines, need, i = [f"## {lemma}"], {}, 0
        for (pos, pattern), us in groups.items():
            merged = us[0]["unit"] if len(us) < 2 else \
                f"{lemma}|{pos}|{pattern}"
            head = f"UNIT {pattern}  ({pos}"
            if len(us) < 2 and us[0]["paradigm"]:
                head += "; " + us[0]["paradigm"]
            lines.append(head + ")")
            for u in us:
                if len(us) > 1:
                    lines.append(" FORMS " + (u["paradigm"] or "-"))
                for k in members[u["unit"]]:
                    lab = SC.label(i)
                    i += 1
                    need[lab] = [merged, k[2], u["unit"]]
                    ws = words[k]
                    show = [w for w in ws if w[0] != "W"][:4]
                    show += [w for w in ws if w[0] == "W"][
                        :max(1, 3 - len(show))]
                    lines.append(f"  {lab}. " + show[0])
                    lines += ["     " + w for w in show[1:]]
        out.append((lemma, "\n".join(lines), need))
    return out


def messages():
    (W / "msgs").mkdir(parents=True, exist_ok=True)
    for old in (W / "msgs").glob("*"):
        old.unlink()
    head, tail = (ROOT / "code/prompts/sense-choice.md").read_text().split(
        "\nDecide for every sense", 1)
    (W / "system.md").write_text(head + EXTRA + "\nDecide for every sense"
                                 + tail)
    ls = lemmas()
    n = 0
    for k in range(0, len(ls), 8):
        n += 1
        part = ls[k:k + 8]
        (W / "msgs" / f"{n:04d}.txt").write_text(
            "\n\n".join(t for _, t, _ in part) + "\n")
        (W / "msgs" / f"{n:04d}.need").write_text(json.dumps(
            {l: nd for l, _, nd in part}, ensure_ascii=False))
    print(len(ls), "lemmas,", n, "messages")


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    need = json.loads(msg.with_suffix(".need").read_text())
    _, err = SC.parse(open(os.environ["AGENT_REPLY"]).read(),
                      {l: {k: v[:2] for k, v in nd.items()}
                       for l, nd in need.items()})
    if err:
        sys.exit(err)


def compare():
    now = defaultdict(dict)
    for r in SC.tsv(ROOT / "judgements/sense-choice.tsv"):
        now[r["lemma"]][(r["unit"], r["sense"])] = r
    en = {}
    for r in SC.tsv(ROOT / "judgements/wordings.tsv"):
        k = (r["lemma"], r["pos"], r["sense"])
        if k not in en or (r["origin"] == "en" and en[k][0] != "en"):
            en[k] = (r["origin"], r["text"])
    title = {(r["unit"], r["sense"]): (r["lemma"], r["pos"], r["sense"])
             for r in SC.tsv(BUILD / "unit-senses.tsv")}
    secs, before, after, n = [], 0, 0, 0
    for f in sorted((W / "msgs").glob("*.txt")):
        rf = W / "out" / f.name
        if not rf.exists():
            continue
        need = json.loads(f.with_suffix(".need").read_text())
        got, err = SC.parse(rf.read_text(), {l: {k: v[:2] for k, v in
                                                 nd.items()}
                                             for l, nd in need.items()})
        if err:
            sys.exit(f"{rf}: {err}")
        for lemma, labs in need.items():
            n += 1
            b = sum(r["decision"] == "chosen" for r in now[lemma].values())
            a = sum(v[0] == "chosen" for v in got[lemma].values())
            before += b
            after += a
            recs = []
            for lab, (merged, sense, unit) in labs.items():
                old = now[lemma].get((unit, sense))
                d, ref, why = got[lemma][lab]
                new = {"out": "out of scope", "chosen": "CHOSEN"}.get(d, d)
                if d == "grouped":
                    new += " with sense " + labs[ref][1]
                o = old["decision"].replace("sense ", "").replace(
                    "chosen", "CHOSEN") if old else "?"
                if old and old["decision"] == "grouped":
                    o += " with sense " + old["group"]
                mark = "" if o.split()[0] == new.split()[0] else "   <- differs"
                text = en.get(title.get((unit, sense)), ("", ""))[1]
                recs.append(R.rec(
                    f"sense {sense:<3} unit {unit.rsplit('|', 1)[1]}{mark}",
                    [("Source", text[:300]), ("Now", o), ("Trial", new),
                     ("Reason", why)]))
            secs.append((b - a, f"{lemma}: {b} notes now, {a} in the trial",
                         R.fence(recs)))
    secs.sort(key=lambda s: -s[0])
    R.OUT.mkdir(exist_ok=True)
    R.write("trial-merged-units.md",
            "Trial: units that differ only in the paradigm taken as one",
            f"{n} lemmas have such units. They have {before} notes now and "
            f"would have {after} in the trial. One section per lemma, the "
            "largest drop first. `unit` is the number of the present unit, "
            "so that senses with other forms can be told apart. `Now` is "
            "the present decision, `Trial` the one of the trial, `Reason` "
            "the trial worker's. Nothing in the deck was changed.",
            [x[1:] for x in secs])
    print(n, "lemmas;", before, "notes now,", after, "in the trial")


if __name__ == "__main__":
    {"messages": messages, "validate": validate,
     "compare": compare}[sys.argv[1]]()
