#!/usr/bin/env python3
"""The reading of the definitions, one by one (D7): the last check of the
text that the cards show.

Usage: definition_read.py next [N] [all]
                                    the next N card texts that have not been
                                    read (default 200), in the order of the
                                    deck; they are entered in the log. With
                                    `all`, also the texts with an open
                                    problem
       definition_read.py status    how many card texts are read

A card text is the definition of a sense as the card shows it: the shared
definition where the sense is in a group of synonyms (S5.4), else its own.
`next` leaves out the senses whose line has a problem that a later round of
code/definitions.py is going to work on; they are read after that round.
The log, judgements/alt/definitions-read.tsv (`key`, `definition`), holds
every text that was read; a text that changes afterwards is unread again.
The reader writes corrections to judgements/alt/definition-fixes.tsv
(`key`, `definition`, `note`) and, for a verdict on a pair of synonyms, to
judgements/alt/synonym-fixes.tsv (`a`, `b`, `verdict`, `note`).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import definitions as D  # noqa: E402

LOG = D.J / "alt/definitions-read.tsv"
POS = {"Verb": "V", "Substantiv": "S", "Adjektiv": "Adj", "Adverb": "Adv",
       "Numerale": "Num", "Interjektion": "Int", "Eigenname": "N"}


def texts():
    """[(sense, card text, synonym number, has an open problem)]"""
    cs = D.chosen()
    defs = D.latest()
    probs, _ = D.find_problems(cs, defs)
    syn, _ = D.synonym_groups(cs, defs, D.vocabulary()[1])
    out = []
    for c in cs:
        if c["key"] in defs:
            number, text = syn.get(c["key"], ("", defs[c["key"]][0]))
            out.append((c, text, number,
                        bool(probs.get(c["key"])) and not number
                        and defs[c["key"]][3] != "reader"))
    return out, len(cs)


def read_log():
    if not LOG.exists():
        return set()
    return {(r["key"], r["definition"]) for r in D.tsv(LOG)}


def nxt(n, every=False):
    done = read_log()
    ts, total = texts()
    todo = [(c, t, num) for c, t, num, open_ in ts
            if (every or not open_) and (c["key"], t) not in done][:n]
    if not LOG.exists():
        LOG.write_text("key\tdefinition\n")
    with open(LOG, "a") as f:
        for c, t, num in todo:
            u = c["unit"]
            usage = D.usage_helpers().get(c["key"])
            print(f"{c['key'].replace(' | ' + u['pos'] + ' | ', ' ' + POS[u['pos']])}"
                  f" · {u['notation']} · {c['english']}"
                  + (f" · SYN{num}" if num else "")
                  + (f" · USE: {usage}" if usage else "")
                  + f"\n    {t}")
            f.write(f"{c['key']}\t{t}\n")
    print(f"-- {len(todo)} shown")


def status():
    done = read_log()
    ts, total = texts()
    read = sum((c["key"], t) in done for c, t, _, _ in ts)
    open_ = sum(o for c, t, _, o in ts if (c["key"], t) not in done)
    print(f"{total} senses; {len(ts)} with a definition; {read} read; "
          f"{len(ts) - read} not read, {open_} of them waiting for a round")


if __name__ == "__main__":
    a = sys.argv[1:] or [""]
    if a[0] == "next":
        nxt(int(a[1]) if len(a) > 1 and a[1].isdigit() else 200,
            "all" in a)
    elif a[0] == "status":
        status()
    else:
        sys.exit(__doc__)
