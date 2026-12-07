#!/usr/bin/env python3
"""D3.4: the words that are a form of another entry (rules 2 and 4 of S3.1).

Usage: form_words.py messages        -> build/work/form-words/msgs/NNN.txt
       form_words.py check-messages  -> build/work/form-words/check-msgs/NNN.txt
       form_words.py collect         -> judgements/form-words.tsv

`messages` packs ten words into a message: the word, what its own entries
say, and every entry that lists it as a form. A worker names the lemma or
lemmas that replace the word, or `-` (prompt: code/prompts/form-words.md).
`check-messages` adds the first worker's answer for a second worker (prompt:
code/prompts/form-words-check.md). `collect` writes one row per word and
pointer, with the verdict of the second worker. Where the two workers differ,
or where their answer cannot be carried out, the assistant decides; these
decisions are the rows of judgements/form-words-resolution.tsv (`word`,
`final`, `reason`; `final` is a lemma, `-`, or `no entry`), and `collect`
writes them into the columns `final` and `final_reason`. `final` is what the
build uses: the lemmas that replace the word, `-` when it keeps its place,
`no entry` when it goes to the words without entry.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/form-words"
PER = 10


def load():
    marks = [r for r in csv.DictReader(open(BUILD / "word-marks.tsv"),
                                       delimiter="\t") if r["form_of"] != "-"]
    want = set()
    for r in marks:
        r["ptr"] = [(m.group(1), m.group(2)) for m in
                    re.finditer(r"(?:^|; )(.+?) \(([^)]*)\)", r["form_of"])]
        want.add(r["word"])
        want.update(p for p, _ in r["ptr"])
    entries = defaultdict(list)
    for line in open(BUILD / "items.jsonl"):
        it = json.loads(line)
        if it["source"].endswith("kaikki") and it["title"] in want:
            entries[it["title"]].append((it["source"][:2],
                                         json.loads(it["text"])))
    return marks, entries


def show(title, entries, most=6):
    out = []
    for src, d in entries.get(title, []):
        tag = d.get("pos_title") or d.get("pos")
        gl = []
        for s in d.get("senses", []):
            g = "; ".join(s.get("glosses") or [])
            if s.get("form_of"):
                g = "[form of " + ", ".join(x["word"] for x in s["form_of"]) \
                    + "] " + g
            if g:
                gl.append(g[:160])
        more = f" (+{len(gl) - most} more)" if len(gl) > most else ""
        out.append(f"  - {src}, {tag}: " + " | ".join(gl[:most]) + more)
    return "\n".join(out) or "  - (no entry)"


def block(r, entries):
    lines = [f"### {r['word']}", "Own entries:", show(r["word"], entries)]
    lines.append("Listed as a form by:")
    full = len(r["ptr"]) <= 4
    for lemma, ev in r["ptr"]:
        stated = "form_of" in ev
        lines.append(f"- {lemma} ({'stated by the word’s own entry' if stated else 'only in that entry’s table of forms'}; {ev})")
        if full or stated:
            lines.append(show(lemma, entries, 3))
    return "\n".join(lines)


def messages(check=False):
    marks, entries = load()
    first = {}
    if check:
        first = answers(WORK / "out")
    out = WORK / ("check-msgs" if check else "msgs")
    out.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(marks), PER):
        part = marks[i:i + PER]
        text = []
        for r in part:
            b = block(r, entries)
            if check:
                a = first[r["word"]]
                b += f"\nFirst answer: {a[0]}\nIts reason: {a[1]}"
            text.append(b)
        name = f"{i // PER + 1:03d}"
        (out / f"{name}.txt").write_text("\n\n".join(text) + "\n")
        (out / f"{name}.items").write_text(
            "\n".join(r["word"] for r in part) + "\n")
    print(len(marks), "words,", (len(marks) + PER - 1) // PER, "messages")


def answers(d):
    a = {}
    for f in sorted(d.glob("*.txt")):
        for line in f.read_text().splitlines():
            p = [x.strip() for x in line.split("\t")]
            if len(p) >= 3:
                a[p[0]] = p[1:]
    return a


def collect():
    marks, _ = load()
    first = answers(WORK / "out")
    second = answers(WORK / "check-out")
    rows = []
    res = {r["word"]: r for r in csv.DictReader(
        open(ROOT / "judgements/form-words-resolution.tsv"), delimiter="\t")}
    for r in marks:
        lem, reason = first[r["word"]][:2]
        final, fwhy = lem, ""
        if r["word"] in res:
            final, fwhy = res[r["word"]]["final"], res[r["word"]]["reason"]
        elif second[r["word"]][0] != "agree":
            sys.exit("no resolution for " + r["word"])
        if final == "-" and r["own_sense"] == "-":
            sys.exit("kept without a sense of its own: " + r["word"])
        chosen = [] if lem == "-" else [x.strip() for x in lem.split(",")]
        verdict, why = second[r["word"]][:2]
        seen = set()
        for p, ev in r["ptr"]:
            seen.add(p)
            rows.append((r["n"], r["word"], p,
                         "replace" if p in chosen else "keep",
                         reason, verdict, why, final, fwhy))
        for p in chosen:
            if p not in seen:
                rows.append((r["n"], r["word"], p, "replace (named by the "
                             "worker, not a pointer)", reason, verdict, why,
                             final, fwhy))
    (ROOT / "judgements").mkdir(exist_ok=True)
    with open(ROOT / "judgements/form-words.tsv", "w") as f:
        f.write("n\tword\tpointer\tdecision\treason\tcheck\tcheck_reason"
                "\tfinal\tfinal_reason\n")
        for row in rows:
            f.write("\t".join(row) + "\n")
    print(len(rows), "rows")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "messages":
        messages()
    elif cmd == "check-messages":
        messages(check=True)
    elif cmd == "collect":
        collect()
    else:
        sys.exit(__doc__)
