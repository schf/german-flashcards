#!/usr/bin/env python3
"""D7: the checks of the definitions that a program cannot make (S5.1, S5.4).

Usage: definition_checks.py messages KIND  -> build/work/alt-def-KIND/msgs/
       definition_checks.py validate KIND  (for run_agents.py --check)
       definition_checks.py collect        -> judgements/definition-checks.tsv,
                                              build/definition-extra-problems.tsv
       definition_checks.py pairs          -> build/work/alt-def-decide/msgs/
       definition_checks.py pairs2         -> build/work/alt-def-decide2/msgs/
       definition_checks.py synonyms       -> judgements/synonyms.tsv

KIND is one of:

german  every card (the unit, an English gloss, the definition, the usage
        helper) is read for its German, for its meaning, for the rule of
        the stem and for the usage helper (prompt: def-german.md).
guess   a worker is given only the definitions, in a mixed order, and the
        lemmas that have a card, and names three lemmas for each
        (def-guess.md). The definition passes when its lemma is among them;
        a shared definition (S5.4) is given once and passes when the lemma
        of any of its senses is among them.
match   for each lemma with more than one card, a worker is given the
        senses in English and the definitions in a mixed order, and says
        which sense each definition defines (def-match.md).
find    a worker is given each definition with its lemma and names the
        other lemmas of which it is just as true (def-synonym-find.md).

These three read the definition that the card shows: the shared one where
the sense is in a group of synonyms, else the sense's own. `find` and the
decisions on synonyms below read the senses' own definitions.

A digit after german, guess or match (`german2`, `guess3`, ...) is a later
pass of that check: its messages hold only the cards whose definition, as it
stands now, no earlier pass has read (for match: the lemmas with such a
card), and its folder is build/work/alt-def-KIND/ as well.

`collect` reads the replies of german, guess and match that exist, of every
pass, for the definitions as they stand now (a reply about an older wording
of a definition is ignored), and writes every finding to
judgements/definition-checks.tsv and, as a problem for the next round of
code/definitions.py, to build/definition-extra-problems.tsv. A finding on a
usage helper is written to the first table only: the reader of the source
wrote the usage helpers (judgements/alt/usage.tsv) and corrects them.

`pairs` puts together the candidates for synonyms (S5.4): a lemma that a
reader of `guess` named before the right one, or in its place; a lemma named
by `find`; and two lemmas with cards that OpenThesaurus holds in one set of
synonyms (build/reference/openthesaurus.tsv, code/reference.py). A lemma
named for an earlier wording of a definition stays a candidate: the worker
who decides reads the definitions as they stand now. Each
candidate is a card A and the cards of the other lemma B; a worker decides
(def-synonym-decide.md, `validate decide`). `pairs2` adds, for the senses
that the verdicts so far join in a chain (a with b, b with c), the pairs
that no worker has decided yet (a with c); they are decided in the same way
(`validate decide2`). `synonyms` writes the candidates of both with their
verdicts.
"""
import csv
import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import definitions as D  # noqa: E402

ROOT = D.ROOT
BUILD = D.BUILD
J = D.J
P = ROOT / "code/prompts"
KINDS = ("german", "guess", "match", "find", "decide", "decide2")
PER = {"german": 40, "guess": 60, "match": 25, "find": 60, "decide": 30,
       "decide2": 30}


def base(kind):
    return kind.rstrip("0123456789")


def passes(kind):
    """The passes of a check that have messages, the first one first."""
    out = [kind] if (work(kind) / "msgs").exists() else []
    n = 2
    while (work(f"{kind}{n}") / "msgs").exists():
        out.append(f"{kind}{n}")
        n += 1
    return out


def all_replies(kind):
    for k in passes(kind):
        yield from replies(k)


def read_before(kind):
    """{(key, definition)} that a pass of the check before `kind` has
    read."""
    b, out = base(kind), set()
    for k in passes(b):
        if k == kind:
            break
        for need, _ in replies(k):
            if b == "german":
                out |= {(x[0], x[1]) for x in need}
            elif b == "guess":
                out |= {(x[1], x[2]) for x in need}
            else:
                out |= {(x[1], x[2]) for _, nds in need for x in nds}
    return out


def work(kind):
    return BUILD / f"work/alt-def-{kind}"


def cards(shown=True):
    """The chosen senses with their current line, in the order of the deck.
    `def` is the definition that the card shows: the shared one where the
    sense is in a group of synonyms (S5.4), else its own. `group` holds the
    keys of the senses that share it and `names` their lemmas. With
    shown=False, `def` is the sense's own definition: the search for
    synonyms compares those."""
    defs = D.latest()
    out = [c for c in D.chosen() if c["key"] in defs]
    text = D.card_texts(out, defs, D.vocabulary()[1]) if shown else {}
    by = {c["key"]: c for c in out}
    for c in out:
        c["def"], c["helper"], c["usage"], c["round"] = defs[c["key"]]
        c["group"] = [c["key"]]
        if shown:
            c["def"], _, c["group"] = text[c["key"]]
        c["names"] = {x for k in c["group"]
                      for x in (by[k]["unit"]["lemma"], by[k]["title"])}
    return out


def mixed(cs):
    return sorted(cs, key=lambda c: hashlib.md5(c["key"].encode()).hexdigest())


def lemma_list(cs):
    return sorted({c["unit"]["lemma"] for c in cs})


def write(kind, blocks, system, sep="\n\n"):
    """blocks: [(text, need)]"""
    w = work(kind)
    out = w / "msgs"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    (w / "system.md").write_text(system)
    n = PER[base(kind)]
    for k in range(0, len(blocks), n):
        part = blocks[k:k + n]
        name = f"{k // n + 1:04d}"
        (out / f"{name}.txt").write_text(sep.join(b for b, _ in part) + "\n")
        (out / f"{name}.need").write_text(json.dumps(
            [nd for _, nd in part], ensure_ascii=False))
    print(kind + ":", -(-len(blocks) // n), "messages,", len(blocks), "items")


def messages(kind):
    cs = cards(base(kind) != "find")
    every = cs
    if kind != base(kind):
        done = read_before(kind)
        new = {c["key"] for c in cs if (c["key"], c["def"]) not in done}
        if base(kind) == "match":
            lem = {c["unit"]["lemma"] for c in cs if c["key"] in new}
            cs = [c for c in cs if c["unit"]["lemma"] in lem]
        elif base(kind) == "guess":     # a shared definition is read once
            cs = [c for c in cs if all(k in new for k in c["group"])]
        else:
            cs = [c for c in cs if c["key"] in new]
    if base(kind) == "guess":
        cs = [c for c in cs if c["key"] == c["group"][0]]
    name, kind = kind, base(kind)
    if kind == "german":
        blocks = []
        for c in cs:
            t = [f"## {c['key']}", "UNIT: " + c["unit"]["notation"],
                 "EN: " + c["helper"][:300],
                 "DEF: " + c["def"]]
            if c["usage"] != "-":
                t.append("USE: " + c["usage"])
            blocks.append(("\n".join(t), [c["key"], c["def"]]))
        write(name, blocks, (P / "def-german.md").read_text())
    elif kind == "guess":
        blocks = [(f"{i}\t{c['def']}", [str(i), c["key"], c["def"]])
                  for i, c in enumerate(mixed(cs), 1)]
        write(name, blocks, (P / "def-guess.md").read_text()
              + ", ".join(lemma_list(every)) + "\n", "\n")
    elif kind == "find":
        blocks = [(f"{i}\t{c['unit']['lemma']}\t{c['def']}",
                   [str(i), c["key"], c["def"]])
                  for i, c in enumerate(mixed(cs), 1)]
        system = (P / "def-synonym-find.md").read_text() \
            + ", ".join(lemma_list(cs)) + "\n"
        write(kind, blocks, system, "\n")
    elif kind == "match":
        by = defaultdict(list)
        for c in cs:
            by[c["unit"]["lemma"]].append(c)
        blocks = []
        for lemma, group in by.items():
            if len(group) < 2:
                continue
            t = [f"## {lemma}"]
            for i, c in enumerate(group):
                t.append(f"{chr(97 + i)}. ({c['unit']['pos']}) "
                         + D.first_en(c["words"])[:160])
            order = mixed(group)
            need = []
            for i, c in enumerate(order, 1):
                t.append(f"{i}. {c['def']}")
                need.append([str(i), c["key"], c["def"],
                             chr(97 + group.index(c))])
            blocks.append(("\n".join(t), [lemma, need]))
        write(name, blocks, (P / "def-match.md").read_text())
    else:
        sys.exit(__doc__)


def rows(text, n):
    return [p for p in ([x.strip() for x in line.split("\t")]
                        for line in text.splitlines() if line.strip())
            if len(p) >= n]


def check(kind, text, need):
    """An error text, or None."""
    kind = base(kind) if base(kind) in ("german", "guess", "match") else kind
    lines = [l for l in text.splitlines() if l.strip()]
    if kind == "german":
        keys = {k for k, _ in need}
        if lines == ["no mistakes"]:
            return None
        for l in lines:
            p = [x.strip() for x in l.split("\t")]
            if len(p) < 4 or p[0].removeprefix("## ") not in keys or \
                    p[1] not in ("german", "meaning", "stem", "usage"):
                return "line not understood: " + l[:80]
        return None
    if kind in ("guess", "find", "decide", "decide2"):
        want = {nd[0] for nd in need}
        nf = {"guess": 4, "find": 2, "decide": 3, "decide2": 3}[kind]
        got = {p[0] for p in rows(text, nf)}
        if got != want or len(lines) != len(want):
            miss = sorted(want - got, key=int)
            return "lines missing, doubled or not understood" + (
                ": " + miss[0] if miss else "")
        return None
    if kind == "match":
        want = {(lemma, nd[0]) for lemma, nds in need for nd in nds}
        got = {(p[0].removeprefix("## "), p[1]) for p in rows(text, 3)}
        if got != want or len(lines) != len(want):
            return "lines missing, doubled or not understood"
        return None


def validate(kind):
    msg = Path(os.environ["AGENT_MESSAGE"])
    err = check(kind, open(os.environ["AGENT_REPLY"]).read(),
                json.loads(msg.with_suffix(".need").read_text()))
    if err:
        sys.exit(err)


def replies(kind, sub="out", folder=None):
    w = work(kind)
    for f in sorted((w / "msgs").glob("*.txt")):
        rf = (folder or w) / sub / f.name
        if rf.exists():
            yield json.loads(f.with_suffix(".need").read_text()), \
                rf.read_text()


def collect():
    now = {c["key"]: c for c in cards()}
    found = []                      # (key, check, what, proposal)
    seen = defaultdict(int)
    for need, text in all_replies("german"):
        cur = {k for k, d in need if k in now and now[k]["def"] == d}
        seen["german"] += len(cur)
        for p in rows(text, 4):
            k = p[0].removeprefix("## ")
            if k in cur:
                found.append((k, p[1], p[2], p[3]))
    guessed = set()                 # a shared definition counts once
    for need, text in all_replies("guess"):
        cur = {i: k for i, k, d in need if k in now and now[k]["def"] == d}
        guessed |= {now[k]["group"][0] for k in cur.values()}
        for p in rows(text, 4):
            k = cur.get(p[0])
            if k and not now[k]["names"] & set(p[1:4]):
                found.append((k, "guess", "a reader who was given only the "
                              "definition named: " + ", ".join(p[1:4]), ""))
    seen["guess"] = len(guessed)
    for need, text in all_replies("match"):
        cur = {}
        for lemma, nds in need:
            if all(k in now and now[k]["def"] == d for _, k, d, _ in nds):
                for i, k, d, letter in nds:
                    cur[(lemma, i)] = (k, letter, nds)
        seen["match"] += len(cur)
        for p in rows(text, 3):
            hit = cur.get((p[0].removeprefix("## "), p[1]))
            if hit and p[2] != hit[1]:
                k, letter, nds = hit
                other = next((x[1] for x in nds if x[3] == p[2]), None)
                what = "a reader who was given the senses of the lemma " \
                    "could not tell which one this defines" if not other \
                    else "a reader took this for the definition of " \
                    "another sense of the lemma: " + D.first_en(
                        now[other]["words"])[:100]
                found.append((k, "match", what, ""))
    with open(J / "definition-checks.tsv", "w") as f:
        f.write("key\tcheck\tdefinition\tfinding\tproposal\n")
        for k, ch, what, prop in found:
            f.write("\t".join([k, ch, now[k]["def"], what, prop]) + "\n")
    with open(BUILD / "definition-extra-problems.tsv", "w") as f:
        f.write("key\tdefinition\tproblem\n")
        for k, ch, what, prop in found:
            if ch == "usage":
                continue
            text = what if ch in ("guess", "match") else \
                f"a checker of the German says ({ch}): {what}" + (
                    f" It proposes: {prop}" if prop not in ("", "-") else "")
            f.write("\t".join([k, now[k]["def"], text]) + "\n")
    c = defaultdict(int)
    for _, ch, _, _ in found:
        c[ch] += 1
    print("current definitions checked:", dict(seen), "findings:", dict(c),
          "cards with a finding:", len({k for k, *_ in found}))


def decided():
    """{(key of A, lemma of B): key of the card of B, or ""} and the rows
    of the table, from the replies of both decisions."""
    verdict, out = {}, []
    for kind in ("decide", "decide2"):
        if not (work(kind) / "msgs").exists():
            continue
        for need, text in replies(kind):
            got = {p[0]: p for p in rows(text, 3)}
            for i, k, b, src, cards_b, _ in need:
                p = got.get(i)
                if not p:
                    continue
                hit = next((kk for l, kk in cards_b if l == p[1]), "")
                verdict[(k, b)] = hit
                out.append([k, hit or b, ", ".join(src),
                            "synonym" if hit else "not a synonym", p[2]])
    return verdict, out


def decide_blocks(cand, now, by):
    blocks = []
    for i, ((k, b), src) in enumerate(sorted(cand.items()), 1):
        a = now[k]
        t = [f"## {i}", f"A: {a['unit']['notation']} | {a['def']} | "
             f"{a['helper']}", "B:"]
        need = []
        for j, o in enumerate(by[b]):
            t.append(f"  {chr(97 + j)}. {o['unit']['notation']} | "
                     f"{o['def']} | {o['helper']}")
            need.append([chr(97 + j), o["key"]])
        blocks.append(("\n".join(t), [str(i), k, b, sorted(src), need,
                                      a["def"]]))
    return blocks


def pairs():
    cs = cards(False)
    now = {c["key"]: c for c in cs}
    by = defaultdict(list)
    for c in cs:
        by[c["unit"]["lemma"]].append(c)
    cand = defaultdict(set)         # (key of A, lemma of B) -> found by
    for need, text in all_replies("guess"):
        cur = {i: k for i, k, d in need if k in now}
        for p in rows(text, 4):
            k = cur.get(p[0])
            if not k:
                continue
            lemma, named = now[k]["unit"]["lemma"], p[1:4]
            if lemma in named:
                named = named[:named.index(lemma)]
            for w in named:
                if w in by and w != lemma:
                    cand[(k, w)].add("guess")
    for need, text in replies("find"):
        cur = {i: k for i, k, d in need if k in now}
        for p in rows(text, 2):
            k = cur.get(p[0])
            if not k or p[1] == "-":
                continue
            for w in (x.strip() for x in p[1].split(",")):
                if w in by and w != now[k]["unit"]["lemma"]:
                    cand[(k, w)].add("find")
    for r in D.tsv(BUILD / "reference/openthesaurus.tsv"):
        a, b = r["a"], r["b"]
        if a not in by or b not in by:
            continue
        for c in by[a]:
            if (c["key"], b) not in cand and not any(
                    (o["key"], a) in cand for o in by[b]):
                cand[(c["key"], b)].add("source")
    write("decide", decide_blocks(cand, now, by),
          (P / "def-synonym-decide.md").read_text())


def pairs2():
    """The pairs inside a chain of synonyms that no worker has decided."""
    cs = cards(False)
    now = {c["key"]: c for c in cs}
    by = defaultdict(list)
    for c in cs:
        by[c["unit"]["lemma"]].append(c)
    verdict, _ = decided()
    edge = defaultdict(set)
    for (k, b), hit in verdict.items():
        if hit and k in now and hit in now:
            edge[k].add(hit)
            edge[hit].add(k)
    comp, seen = [], set()
    for k in edge:
        if k in seen:
            continue
        todo, part = [k], []
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                part.append(x)
                todo += edge[x]
        comp.append(sorted(part))
    cand = defaultdict(set)
    for part in comp:
        for x in part:
            for y in part:
                lx, ly = now[x]["unit"]["lemma"], now[y]["unit"]["lemma"]
                if x < y and lx != ly and y not in edge[x] \
                        and (x, ly) not in verdict and (y, lx) not in verdict:
                    cand[(x, ly)].add("chain")
    write("decide2", decide_blocks(cand, now, by),
          (P / "def-synonym-decide.md").read_text())


def synonyms():
    _, out = decided()
    (J / "synonyms.tsv").write_text("\n".join(
        ["a\tb\tfound_by\tverdict\treason"]
        + ["\t".join(r) for r in out]) + "\n")
    print(len(out), "candidates,",
          sum(r[3] == "synonym" for r in out), "synonyms")


if __name__ == "__main__":
    a = sys.argv[1:] + ["", ""]
    if a[0] == "messages" and (a[1] in KINDS or base(a[1]) in KINDS[:3]):
        messages(a[1])
    elif a[0] == "validate" and (a[1] in KINDS or base(a[1]) in KINDS[:3]):
        validate(a[1])
    elif a[0] in ("collect", "pairs", "pairs2", "synonyms"):
        {"collect": collect, "pairs": pairs, "pairs2": pairs2,
         "synonyms": synonyms}[a[0]]()
    else:
        sys.exit(__doc__)
