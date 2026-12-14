#!/usr/bin/env python3
"""Senses that are the short form of a longer saying (`Morgen` for "Guten
Morgen"): a worker reads every card and names them.

    short_forms.py messages   -> build/work/short-forms/msgs/NNNN.txt
    short_forms.py validate FILE   (for --check of the runner)
    short_forms.py collect    -> build/short-forms.tsv

A message holds 100 cards of build/sense-notes.tsv, in the order of the
deck. A reply is `none` or one line per card found: id, the whole saying, a
reason.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build/work/short-forms"
PER = 100


def notes():
    return list(csv.DictReader(open(ROOT / "build/sense-notes.tsv"),
                               delimiter="\t", quoting=csv.QUOTE_NONE))


def parse(text, ids):
    text = text.strip()
    if text == "none":
        return []
    rows = []
    for line in text.split("\n"):
        f = line.split("\t")
        if len(f) != 3 or f[0] not in ids or not f[1].strip():
            sys.exit(f"bad line: {line!r}")
        rows.append(f)
    return rows


def main():
    cmd = sys.argv[1]
    ns = notes()
    if cmd == "messages":
        (WORK / "msgs").mkdir(parents=True, exist_ok=True)
        for i in range(0, len(ns), PER):
            lines = [" | ".join((n["id"], n["numbered_unit"], n["definition"],
                                 n["helper"], n["example"]))
                     for n in ns[i:i + PER]]
            (WORK / "msgs" / f"{i // PER + 1:04d}.txt").write_text(
                "\n".join(lines) + "\n")
        print((len(ns) + PER - 1) // PER, "messages")
    elif cmd == "validate":
        parse(open(sys.argv[2]).read(), {n["id"] for n in ns})
    elif cmd == "collect":
        by = {n["id"]: n for n in ns}
        out, read = [], 0
        for m in sorted((WORK / "msgs").glob("*.txt")):
            ids = {x.split(" | ")[0] for x in m.read_text().splitlines()}
            r = WORK / "out" / m.name
            if not r.exists():
                continue
            read += len(ids)
            for i, saying, reason in parse(r.read_text(), ids):
                out.append((i, by[i]["numbered_unit"], saying, reason))
        with open(ROOT / "build/short-forms.tsv", "w") as f:
            f.write("id\tnumbered_unit\tsaying\treason\n")
            for r in out:
                f.write("\t".join(r) + "\n")
        print(read, "of", len(ns), "cards read;", len(out), "named")


if __name__ == "__main__":
    main()
