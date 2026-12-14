#!/usr/bin/env python3
"""D13: the English translation of every example (S5.5).

    example_translations.py messages         -> build/work/ex-translate/msgs/
    example_translations.py validate FILE    (for --check of the runner)
    example_translations.py collect          -> judgements/example-translations.tsv
    example_translations.py check-messages   -> build/work/ex-translate-check/msgs/
    example_translations.py check-validate FILE
    example_translations.py check-collect    -> build/example-translation-findings.tsv

A message holds 40 cards: the id of the sense, its lexical unit, its English
helper and its sentence with the marks of judgements/examples.tsv.
`messages` writes only the cards that have no translation of their sentence
as it stands now, into the next free folder (`msgs`, `msgs2`, ...); the
replies of a folder `msgsN` are in `outN`. A reply has one line per card:
id and the English sentence, in which the words that render the marked
German word stand between asterisks.

`collect` reads the replies of every folder, the later ones last, and then
judgements/alt/example-translation-fixes.tsv (`key`, `english`, `note`: the
reader's own translations). A translation is kept with the German sentence
it was made for; one made for an older sentence is dropped.

The check reads every translation beside its sentence and names what is
wrong; `check-collect` lists the findings on the translations as they stand
now, for the reader to judge.
"""
import csv
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
J = ROOT / "judgements"
WORK = ROOT / "build/work/ex-translate"
CHECK = ROOT / "build/work/ex-translate-check"
TABLE = J / "example-translations.tsv"
FIXES = J / "alt/example-translation-fixes.tsv"
PER = 40


def tsv(path):
    if not path.exists():
        return []
    return list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))


def cards():
    """The cards in the order of the deck: id, key, unit, helper, example
    (with its marks)."""
    key = {r["id"]: r["key"] for r in tsv(ROOT / "build/numbering.tsv")}
    ex = {r["key"]: r["example"] for r in tsv(J / "examples.tsv")}
    return [{"id": n["id"], "key": key[n["id"]], "unit": n["numbered_unit"],
             "helper": n["helper"], "example": ex[key[n["id"]]]}
            for n in tsv(ROOT / "build/sense-notes.tsv")]


def folders(work, name):
    out = [work / name] if (work / name).exists() else []
    n = 2
    while (work / f"{name}{n}").exists():
        out.append(work / f"{name}{n}")
        n += 1
    return out


def next_folder(work):
    n = len(folders(work, "msgs"))
    return work / ("msgs" if n == 0 else f"msgs{n + 1}")


def write(folder, lines):
    folder.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(lines), PER):
        (folder / f"{i // PER + 1:04d}.txt").write_text(
            "\n".join(lines[i:i + PER]) + "\n")
    print((len(lines) + PER - 1) // PER, "messages,", len(lines), "cards in",
          folder)


def ids_of(message):
    return [x.split(" | ")[0] for x in Path(message).read_text().splitlines()]


def bad_english(text):
    if not text.strip() or text != text.strip():
        return "empty or with spaces around it"
    if text.count("*") % 2:
        return "an odd number of asterisks"
    if any(not m or m != m.strip() for m in text.split("*")[1::2]):
        return "an empty mark or a mark with a space at its edge"
    if "„" in text or '"' in text:
        return "German or ASCII quotation marks"
    return ""


def parse(reply, ids, every):
    """{id: fields after the id}; `every`: each id must have a line."""
    text = Path(reply).read_text().strip()
    out = {}
    if not every and text == "none":
        return out
    for line in text.split("\n"):
        f = line.split("\t")
        if len(f) != (2 if every else 3) or f[0] not in ids or f[0] in out:
            sys.exit(f"bad line: {line!r}")
        why = bad_english(f[-1])
        if why:
            sys.exit(f"{why}: {line!r}")
        out[f[0]] = f[1:]
    if every and len(out) != len(ids):
        sys.exit(f"{len(ids) - len(out)} cards without a line")
    return out


def table():
    """{key: (example, english)} of the translations that are kept."""
    return {r["key"]: (r["example"], r["english"]) for r in tsv(TABLE)}


def collect():
    cs = cards()
    by = {c["id"]: c for c in cs}
    got = {}
    for m in folders(WORK, "msgs"):
        out = m.parent / m.name.replace("msgs", "out")
        for f in sorted(m.glob("*.txt")):
            if (out / f.name).exists():
                # a message keeps the sentence it was written with
                sent = {x.split(" | ")[0]: x.split(" | ")[-1]
                        for x in f.read_text().splitlines()}
                for i, (en,) in parse(out / f.name, sent, True).items():
                    got[by[i]["key"]] = (sent[i], en)
    for r in tsv(FIXES):
        got[r["key"]] = (r["example"], r["english"])
    rows = [(c["key"], c["example"], got[c["key"]][1]) for c in cs
            if got.get(c["key"], ("",))[0] == c["example"]]
    with open(TABLE, "w") as f:
        f.write("key\texample\tenglish\n")
        for r in rows:
            f.write("\t".join(r) + "\n")
    print(len(rows), "of", len(cs), "sentences have a translation")


def main():
    cmd = sys.argv[1]
    if cmd == "messages":
        have = table()
        write(next_folder(WORK),
              [" | ".join((c["id"], c["unit"], c["helper"], c["example"]))
               for c in cards()
               if have.get(c["key"], ("",))[0] != c["example"]])
    elif cmd == "validate":
        parse(sys.argv[2], ids_of(os.environ["AGENT_MESSAGE"]), True)
    elif cmd == "collect":
        collect()
    elif cmd == "check-messages":
        have = table()
        seen = set()
        for m in folders(CHECK, "msgs"):
            for f in m.glob("*.txt"):
                seen.update(tuple(x.split(" | ")[-2:])
                            for x in f.read_text().splitlines())
        write(next_folder(CHECK),
              [" | ".join((c["id"], c["unit"], c["helper"], c["example"],
                           have[c["key"]][1]))
               for c in cards() if c["key"] in have
               and (c["example"], have[c["key"]][1]) not in seen])
    elif cmd == "check-validate":
        parse(sys.argv[2], ids_of(os.environ["AGENT_MESSAGE"]), False)
    elif cmd == "check-collect":
        have = table()
        by = {c["id"]: c for c in cards()}
        rows, read = [], 0
        for m in folders(CHECK, "msgs"):
            out = m.parent / m.name.replace("msgs", "out")
            for f in sorted(m.glob("*.txt")):
                if not (out / f.name).exists():
                    continue
                shown = {x.split(" | ")[0]: x.split(" | ")[-1]
                         for x in f.read_text().splitlines()}
                read += len(shown)
                for i, (why, en) in parse(out / f.name, shown, False).items():
                    c = by[i]
                    if have.get(c["key"], ("", ""))[1] == shown[i]:
                        rows.append((c["key"], c["example"], shown[i], why,
                                     en))
        with open(ROOT / "build/example-translation-findings.tsv", "w") as f:
            f.write("key\texample\tenglish\tfinding\tproposal\n")
            for r in rows:
                f.write("\t".join(r) + "\n")
        print(read, "translations read;", len(rows),
              "findings on translations as they stand")


if __name__ == "__main__":
    main()
