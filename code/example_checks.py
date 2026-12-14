#!/usr/bin/env python3
"""D13: the checks of the examples that a program cannot make (S5.5).

Usage: example_checks.py messages KIND  -> build/work/examples-KIND/msgs/
       example_checks.py validate KIND  (for run_agents.py --check)
       example_checks.py collect        -> judgements/example-checks.tsv,
                                           build/example-extra-problems.tsv

KIND is one of:

german  every card (the unit, its forms, the English helper, the definition,
        the sentence with its marks) is read for the German of the sentence,
        for the sense, for the pattern, for the forms and for the marks
        (prompt: ex-german.md).
match   for each lemma with more than one card, a worker is given the senses
        in English and the sentences in a mixed order, and says which sense
        each sentence shows (ex-match.md).

A digit after the kind (`german2`, `match2`, ...) is a later pass of that
check: its messages hold only the cards whose sentence, as it stands now, no
earlier pass has read (for match: the lemmas with such a card).

`collect` reads the replies that exist, of every pass, for the sentences as
they stand now (a reply about an older sentence is ignored) and writes
every finding to judgements/example-checks.tsv and, as a problem for the
next round of code/examples.py, to build/example-extra-problems.tsv.
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import definition_checks as C  # noqa: E402
import examples as E  # noqa: E402

BUILD, J = E.BUILD, E.J
P = E.ROOT / "code/prompts"
KINDS = ("german", "match")
PER = {"german": 40, "match": 25}
FAULTS = ("german", "meaning", "pattern", "form", "marks")


def work(kind):
    return BUILD / f"work/examples-{kind}"


def passes(kind):
    """The passes of a check that have messages, the first one first."""
    out = [kind] if (work(kind) / "msgs").exists() else []
    n = 2
    while (work(f"{kind}{n}") / "msgs").exists():
        out.append(f"{kind}{n}")
        n += 1
    return out


def replies(kind):
    w = work(kind)
    for f in sorted((w / "msgs").glob("*.txt")):
        rf = w / "out" / f.name
        if rf.exists():
            yield json.loads(f.with_suffix(".need").read_text()), \
                rf.read_text()


def all_replies(kind):
    for k in passes(kind):
        yield from replies(k)


def read_before(kind):
    """{(key, sentence)} that a pass of the check before `kind` has read."""
    b, out = C.base(kind), set()
    for k in passes(b):
        if k == kind:
            break
        for need, _ in replies(k):
            if b == "german":
                out |= {(x[0], x[1]) for x in need}
            else:
                out |= {(x[1], x[2]) for _, nds in need for x in nds}
    return out


def cards():
    """The senses that have a sentence, in the order of the deck; `ex` is
    the sentence with its marks."""
    exs = E.latest()
    out = [r for r in E.senses() if r["key"] in exs]
    for r in out:
        r["ex"] = exs[r["key"]][0]
    return out


def write(kind, blocks, system):
    """blocks: [(text, need)]"""
    w = work(kind)
    out = w / "msgs"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    (w / "system.md").write_text(system)
    n = PER[C.base(kind)]
    for k in range(0, len(blocks), n):
        part = blocks[k:k + n]
        name = f"{k // n + 1:04d}"
        (out / f"{name}.txt").write_text(
            "\n\n".join(b for b, _ in part) + "\n")
        (out / f"{name}.need").write_text(json.dumps(
            [nd for _, nd in part], ensure_ascii=False))
    print(kind + ":", -(-len(blocks) // n), "messages,", len(blocks), "items")


def messages(name):
    kind = C.base(name)
    cs = cards()
    if name != kind:
        done = read_before(name)
        new = {r["key"] for r in cs if (r["key"], r["ex"]) not in done}
        if kind == "match":
            lem = {r["lemma"] for r in cs if r["key"] in new}
            cs = [r for r in cs if r["lemma"] in lem]
        else:
            cs = [r for r in cs if r["key"] in new]
    if kind == "german":
        blocks = []
        for r in cs:
            t = [f"## {r['key']}", "UNIT: " + r["notation"]]
            if r["line"]:
                t.append("FORMS: " + r["line"])
            t += ["EN: " + r["helper"][:300], "DEF: " + r["card"],
                  "EX: " + r["ex"]]
            blocks.append(("\n".join(t), [r["key"], r["ex"]]))
        write(name, blocks, (P / "ex-german.md").read_text())
    else:
        by = defaultdict(list)
        for r in cs:
            by[r["lemma"]].append(r)
        blocks = []
        for lemma, group in by.items():
            if len(group) < 2:
                continue
            t = [f"## {lemma}"]
            for i, r in enumerate(group):
                t.append(f"{chr(97 + i)}. {r['notation']}: "
                         + r["helper"][:160])
            need = []
            for i, r in enumerate(C.mixed(group), 1):
                t.append(f"{i}. {r['ex']}")
                need.append([str(i), r["key"], r["ex"],
                             chr(97 + group.index(r))])
            blocks.append(("\n".join(t), [lemma, need]))
        write(name, blocks, (P / "ex-match.md").read_text())


def check(kind, text, need):
    """An error text, or None."""
    lines = [l for l in text.splitlines() if l.strip()]
    if C.base(kind) == "german":
        keys = {k for k, _ in need}
        if lines == ["no mistakes"]:
            return None
        for l in lines:
            p = [x.strip() for x in l.split("\t")]
            if len(p) < 4 or p[0].removeprefix("## ") not in keys \
                    or p[1] not in FAULTS:
                return "line not understood: " + l[:80]
        return None
    want = {(lemma, nd[0]) for lemma, nds in need for nd in nds}
    got = {(p[0].removeprefix("## "), p[1]) for p in C.rows(text, 3)}
    if got != want or len(lines) != len(want):
        return "lines missing, doubled or not understood"
    return None


def validate(kind):
    msg = Path(os.environ["AGENT_MESSAGE"])
    err = check(kind, open(os.environ["AGENT_REPLY"]).read(),
                json.loads(msg.with_suffix(".need").read_text()))
    if err:
        sys.exit(err)


def collect():
    now = {r["key"]: r for r in cards()}
    found = []                      # (key, check, what, proposal)
    seen = defaultdict(set)
    for need, text in all_replies("german"):
        cur = {k for k, e in need if k in now and now[k]["ex"] == e}
        seen["german"] |= cur
        for p in C.rows(text, 4):
            k = p[0].removeprefix("## ")
            if k in cur:
                found.append((k, p[1], p[2], p[3]))
    for need, text in all_replies("match"):
        cur = {}
        for lemma, nds in need:
            if all(k in now and now[k]["ex"] == e for _, k, e, _ in nds):
                for i, k, e, letter in nds:
                    cur[(lemma, i)] = (k, letter, nds)
        seen["match"] |= {v[0] for v in cur.values()}
        for p in C.rows(text, 3):
            hit = cur.get((p[0].removeprefix("## "), p[1]))
            if hit and p[2] != hit[1]:
                k, letter, nds = hit
                other = next((x[1] for x in nds if x[3] == p[2]), None)
                what = "a reader who was given the senses of the lemma " \
                    "could not tell which one this sentence shows" \
                    if not other else "a reader took the word in this " \
                    "sentence for another sense of the lemma: " \
                    + now[other]["helper"][:100]
                found.append((k, "match", what, ""))
    found = list(dict.fromkeys(found))
    with open(J / "example-checks.tsv", "w") as f:
        f.write("key\tcheck\texample\tfinding\tproposal\n")
        for k, ch, what, prop in found:
            f.write("\t".join([k, ch, now[k]["ex"], what, prop]) + "\n")
    with open(BUILD / "example-extra-problems.tsv", "w") as f:
        f.write("key\texample\tproblem\n")
        for k, ch, what, prop in found:
            text = what if ch == "match" else \
                f"a checker of the German says ({ch}): {what}" + (
                    f" It proposes: {prop}" if prop not in ("", "-") else "")
            f.write("\t".join([k, now[k]["ex"], text]) + "\n")
    c = defaultdict(int)
    for _, ch, _, _ in found:
        c[ch] += 1
    print("current sentences checked:",
          {k: len(v) for k, v in seen.items()}, "findings:", dict(c),
          "cards with a finding:", len({k for k, *_ in found}))


if __name__ == "__main__":
    a = sys.argv[1:] + ["", ""]
    if a[0] in ("messages", "validate") and C.base(a[1]) in KINDS:
        (messages if a[0] == "messages" else validate)(a[1])
    elif a[0] == "collect":
        collect()
    else:
        sys.exit(__doc__)
