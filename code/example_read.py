#!/usr/bin/env python3
"""The reader's tools for the examples (D13): read every sentence, try a
wording, put a sentence written by hand into the tables.

    python3 code/example_read.py next [N]
    python3 code/example_read.py status
    python3 code/example_read.py show LEMMA ...
    python3 code/example_read.py check "KEY<TAB>SENTENCE" ...
    python3 code/example_read.py own FILE [KEY ...]

`next` prints the next N sentences that have not been read (default 200),
in the order of the deck, each with its lexical unit, its inflection line,
its English helper, its usage helper and what the program finds in it, and
enters them in the log judgements/alt/examples-read.tsv (`key`, `example`).
A sentence that changes afterwards is unread again. `status` counts.

`show` prints every sense of the lemmas with its definition and sentence.

`check` tests a sentence, with its marks, for a sense: it prints what
code/examples.py would find in it, or `OK`, and the number of words.

`own` reads lines `key<TAB>sentence with its marks<TAB>note` and puts them
into judgements/alt/example-fixes.tsv, one row a key; a new row replaces the
old one of its key. A sentence in which the program finds something is
refused, unless its key is named after the file: then the sentence also
goes into judgements/alt/example-accepted.tsv, with its note as the reason.

After `own`: `python3 code/examples.py collect`; the checks of
code/example_checks.py read a changed sentence in their next pass.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import definitions as D  # noqa: E402
import examples as E  # noqa: E402

LOG = E.J / "alt/examples-read.tsv"
POS = {"Verb": "V", "Substantiv": "S", "Adjektiv": "Adj", "Adverb": "Adv",
       "Numerale": "Num", "Interjektion": "Int", "Eigenname": "N"}


def read_log():
    return {(r["key"], r["example"]) for r in E.table(LOG)}


def head(r, text=None):
    """The line above a sentence. The inflection line is left out when the
    sentence has the lemma in no other form than the one of its name."""
    same = text is not None and all(
        w.lower() == r["lemma"].lower() for w in E.marked(text))
    return (r["key"].replace(f" | {r['pos']} | ", " " + POS[r["pos"]])
            + f" · {r['notation']}"
            + (f" · {r['line']}" if r["line"] and not same else "")
            + f" · {r['helper']}"
            + (f" · USE: {r['usage']}" if r["usage"] else ""))


def nxt(n):
    done = read_log()
    rs, exs = E.senses(), E.latest()
    probs = E.find_problems(rs, exs)
    todo = [r for r in rs if r["key"] in exs
            and (r["key"], exs[r["key"]][0]) not in done][:n]
    if not LOG.exists():
        LOG.write_text("key\texample\n")
    with open(LOG, "a") as f:
        for r in todo:
            e = exs[r["key"]][0]
            print(head(r, e) + f"\n    {e}" + "".join(
                f"\n      ! {p}" for p in probs.get(r["key"], [])))
            f.write(f"{r['key']}\t{e}\n")
    print(f"-- {len(todo)} shown")


def status():
    done = read_log()
    rs, exs = E.senses(), E.latest()
    have = [r for r in rs if r["key"] in exs]
    read = sum((r["key"], exs[r["key"]][0]) in done for r in have)
    print(f"{len(rs)} senses; {len(have)} with a sentence; {read} read; "
          f"{len(have) - read} not read")


def show(lemmas):
    exs = E.latest()
    for r in E.senses():
        if r["lemma"] in lemmas:
            e = exs.get(r["key"], ("(no sentence)", "-"))
            print(head(r) + f"\n    DEF: {r['card']}\n    {e[0]}   [{e[1]}]")


def check(items):
    vocab, own = D.vocabulary()
    rs = {r["key"]: r for r in E.senses()}
    for item in items:
        k, _, text = item.partition("\t")
        if k not in rs:
            sys.exit(f"no sense {k}")
        ps = E.text_problems(rs[k], text, vocab, own)
        print(("; ".join(ps) if ps else "OK")
              + f" [{len(D.WORD.findall(E.plain(text)))}] {text}")


def read_rows(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        p = line.split("\t")
        if len(p) != 3:
            sys.exit(f"3 fields wanted: {line}")
        rows.append(p)
    return rows


def merge(path, head_line, new):
    """Put rows into a table of the reader, one row a key."""
    old = [x.split("\t") for x in
           path.read_text(encoding="utf-8").splitlines()[1:]] \
        if path.exists() else []
    names = {r[0] for r in new}
    rows = [r for r in old if r[0] not in names] + new
    path.write_text("\n".join([head_line] + ["\t".join(r) for r in rows])
                    + "\n", encoding="utf-8")
    return len(rows)


def own(path, allow):
    vocab, forms = D.vocabulary()
    rs = {r["key"]: r for r in E.senses()}
    new = read_rows(path)
    if len({r[0] for r in new}) != len(new):
        sys.exit("a key stands twice in the file")
    kept = []
    for k, t, note in new:
        if k not in rs:
            sys.exit(f"no sense {k}")
        ps = E.text_problems(rs[k], t, vocab, forms)
        if ps and k not in allow:
            sys.exit(f"refused: {k}: {'; '.join(ps)}: {t}")
        if ps:
            kept.append([k, t, note])
    n = merge(E.FIXES, "key\texample\tnote", new)
    print(len(new), "rows merged;", n, "rows in the table")
    done = read_log()               # the reader has read what he wrote
    with open(LOG, "a") as f:
        for k, t, _ in new:
            if (k, t) not in done:
                f.write(f"{k}\t{t}\n")
    if kept:
        n = merge(E.ACCEPTED, "key\texample\tnote", kept)
        print(len(kept), "accepted against a finding;", n, "rows in",
              E.ACCEPTED.name)


if __name__ == "__main__":
    a = sys.argv[1:] or [""]
    if a[0] == "next":
        nxt(int(a[1]) if len(a) > 1 and a[1].isdigit() else 200)
    elif a[0] == "status":
        status()
    elif a[0] == "show" and a[1:]:
        show(set(a[1:]))
    elif a[0] == "check" and a[1:]:
        check(a[1:])
    elif a[0] == "own" and a[1:]:
        own(a[1], set(a[2:]))
    else:
        sys.exit(__doc__)
