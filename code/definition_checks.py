#!/usr/bin/env python3
"""D7: the checks of the definitions that a program cannot make (S5.1, S5.4).

Usage: definition_checks.py messages KIND  -> build/work/def-KIND/msgs/
       definition_checks.py validate KIND  (for run_agents.py --check)
       definition_checks.py collect        -> judgements/definition-checks.tsv,
                                              build/definition-extra-problems.tsv
       definition_checks.py pairs          -> build/work/def-decide/msgs/
       definition_checks.py synonyms       -> judgements/synonyms.tsv

KIND is one of:

german  every card (the unit, an English gloss, the definition, the usage
        helper) is read for its German, for its meaning, for the rule of
        the stem and for the usage helper (prompt: def-german.md).
guess   a worker is given only the definitions, in a mixed order, and the
        lemmas that have a card, and names three lemmas for each
        (def-guess.md). The definition passes when its lemma is among them.
match   for each lemma with more than one card, a worker is given the
        senses in English and the definitions in a mixed order, and says
        which sense each definition defines (def-match.md).
find    a worker is given each definition with its lemma and names the
        other lemmas of which it is just as true (def-synonym-find.md).
        Run once into build/work/def-find and once, with another model,
        into build/work/def-find2 (`messages find` writes both).

`collect` reads the replies of german, guess and match that exist, for the
definitions as they stand now (a reply about an older wording of a
definition is ignored), and writes every finding to
judgements/definition-checks.tsv and, as a problem for the next round of
code/definitions.py, to build/definition-extra-problems.tsv.

`pairs` puts together the candidates for synonyms: a lemma named by `find`
in either run, and two lemmas with cards of which a source lists one as a
synonym of the other (build/mentions.tsv). Each candidate is a card A and
the cards of the other lemma B; a worker decides (def-synonym-decide.md,
`validate decide`). `synonyms` writes the candidates with their verdicts.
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
KINDS = ("german", "guess", "match", "find", "decide")
PER = {"german": 40, "guess": 60, "match": 25, "find": 60, "decide": 30}


def work(kind):
    return BUILD / f"work/alt-def-{kind}"


def cards():
    """The chosen senses with their current line, in the order of the deck."""
    defs = D.latest()
    out = []
    for c in D.chosen():
        if c["key"] in defs:
            c["def"], c["helper"], c["usage"], c["round"] = defs[c["key"]]
            out.append(c)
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
    n = PER[kind]
    for k in range(0, len(blocks), n):
        part = blocks[k:k + n]
        name = f"{k // n + 1:04d}"
        (out / f"{name}.txt").write_text(sep.join(b for b, _ in part) + "\n")
        (out / f"{name}.need").write_text(json.dumps(
            [nd for _, nd in part], ensure_ascii=False))
    print(kind + ":", -(-len(blocks) // n), "messages,", len(blocks), "items")


def messages(kind):
    cs = cards()
    if kind == "german":
        blocks = []
        for c in cs:
            t = [f"## {c['key']}", "UNIT: " + c["unit"]["notation"],
                 "EN: " + D.first_en(c["words"])[:200] + " / " + c["helper"],
                 "DEF: " + c["def"]]
            if c["usage"] != "-":
                t.append("USE: " + c["usage"])
            blocks.append(("\n".join(t), [c["key"], c["def"]]))
        write(kind, blocks, (P / "def-german.md").read_text())
    elif kind == "guess":
        blocks = [(f"{i}\t{c['def']}", [str(i), c["key"], c["def"]])
                  for i, c in enumerate(mixed(cs), 1)]
        write(kind, blocks, (P / "def-guess.md").read_text()
              + ", ".join(lemma_list(cs)) + "\n", "\n")
    elif kind == "find":
        blocks = [(f"{i}\t{c['unit']['lemma']}\t{c['def']}",
                   [str(i), c["key"], c["def"]])
                  for i, c in enumerate(mixed(cs), 1)]
        system = (P / "def-synonym-find.md").read_text() \
            + ", ".join(lemma_list(cs)) + "\n"
        write(kind, blocks, system, "\n")
        w2 = BUILD / "work/alt-def-find2"
        w2.mkdir(parents=True, exist_ok=True)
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
        write(kind, blocks, (P / "def-match.md").read_text())
    else:
        sys.exit(__doc__)


def rows(text, n):
    return [p for p in ([x.strip() for x in line.split("\t")]
                        for line in text.splitlines() if line.strip())
            if len(p) >= n]


def check(kind, text, need):
    """An error text, or None."""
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
    if kind in ("guess", "find", "decide"):
        want = {nd[0] for nd in need}
        nf = {"guess": 4, "find": 2, "decide": 3}[kind]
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
    for need, text in replies("german"):
        cur = {k for k, d in need if k in now and now[k]["def"] == d}
        seen["german"] += len(cur)
        for p in rows(text, 4):
            k = p[0].removeprefix("## ")
            if k in cur:
                found.append((k, p[1], p[2], p[3]))
    for need, text in replies("guess"):
        cur = {i: k for i, k, d in need if k in now and now[k]["def"] == d}
        seen["guess"] += len(cur)
        for p in rows(text, 4):
            k = cur.get(p[0])
            if k and now[k]["unit"]["lemma"] not in p[1:4] \
                    and now[k]["title"] not in p[1:4]:
                found.append((k, "guess", "a reader who was given only the "
                              "definition named: " + ", ".join(p[1:4]), ""))
    for need, text in replies("match"):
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
            text = what if ch in ("guess", "match") else \
                f"a checker of the German says ({ch}): {what}" + (
                    f" It proposes: {prop}" if prop not in ("", "-") else "")
            f.write("\t".join([k, now[k]["def"], text]) + "\n")
    c = defaultdict(int)
    for _, ch, _, _ in found:
        c[ch] += 1
    print("current definitions checked:", dict(seen), "findings:", dict(c),
          "cards with a finding:", len({k for k, *_ in found}))


def pairs():
    cs = cards()
    now = {c["key"]: c for c in cs}
    by = defaultdict(list)
    for c in cs:
        by[c["unit"]["lemma"]].append(c)
    cand = defaultdict(set)         # (key of A, lemma of B) -> found by
    for name in ("find", "find2"):
        for need, text in replies("find", folder=BUILD / f"work/alt-def-{name}"):
            cur = {i: k for i, k, d in need
                   if k in now and now[k]["def"] == d}
            for p in rows(text, 2):
                k = cur.get(p[0])
                if not k or p[1] == "-":
                    continue
                for w in (x.strip() for x in p[1].split(",")):
                    if w in by and w != now[k]["unit"]["lemma"]:
                        cand[(k, w)].add(name)
    listed = set()
    for r in D.tsv(BUILD / "mentions.tsv"):
        if r["field"] in ("synonyms", "senses.synonyms") \
                and r["word"] in by and r["title"] in by \
                and r["word"] != r["title"]:
            listed.add((r["word"], r["title"]))
    for a, b in listed:
        for c in by[a]:
            if (c["key"], b) not in cand and not any(
                    (o["key"], a) in cand for o in by[b]):
                cand[(c["key"], b)].add("source")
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
    write("decide", blocks, (P / "def-synonym-decide.md").read_text())


def synonyms():
    out = ["a\tb\tfound_by\tverdict\treason"]
    n = 0
    for need, text in replies("decide"):
        got = {p[0]: p for p in rows(text, 3)}
        for i, k, b, src, cards_b, _ in need:
            p = got.get(i)
            if not p:
                continue
            hit = next((kk for l, kk in cards_b if l == p[1]), "")
            n += bool(hit)
            out.append("\t".join([k, hit or b, ", ".join(src),
                                  "synonym" if hit else "not a synonym",
                                  p[2]]))
    (J / "synonyms.tsv").write_text("\n".join(out) + "\n")
    print(len(out) - 1, "candidates,", n, "synonyms")


if __name__ == "__main__":
    a = sys.argv[1:] + ["", ""]
    if a[0] == "messages" and a[1] in KINDS:
        messages(a[1])
    elif a[0] == "validate" and a[1] in KINDS:
        validate(a[1])
    elif a[0] in ("collect", "pairs", "synonyms"):
        {"collect": collect, "pairs": pairs, "synonyms": synonyms}[a[0]]()
    else:
        sys.exit(__doc__)
