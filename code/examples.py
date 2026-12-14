#!/usr/bin/env python3
"""D13: an example sentence for every sense of the deck (S5.5).

Usage: examples.py prompt           -> build/work/examples/write.md
       examples.py messages N       -> build/work/examples/rN/msgs/
       examples.py validate         (for run_agents.py --check)
       examples.py problems         -> build/example-problems.tsv
       examples.py collect          -> judgements/examples.tsv

Round 1 gives every sense of the deck to a worker, 20 to a message, in the
order of the deck (S3.2): its lexical unit, its inflection line, its English
helper, the definition that its card shows, its usage helper, the example
that the alternative source holds for it (the draft) and the other senses of
its lemma. The worker writes one sentence and marks, with an asterisk before
and after, every word of it that is a form of the lemma. A program then
tests every sentence (`problems`): its words against simple German (S1), its
length, digits, its marks against the forms of the lemma, its end, and
whether an earlier card of the deck has the same sentence, also with only
the marked word changed. A later round N gives the senses with a problem
back to a worker, each with its sentence and its problems; the sentence of
the latest round counts. Last, the reader reads every sentence, and a line
of judgements/alt/example-fixes.tsv (`key`, `example`, `note`) replaces the
worker's sentence; its round is `reader`. A line of
judgements/alt/example-accepted.tsv (`key`, `example`, `note`) says that the
reader keeps this very sentence although the program or a check of
code/example_checks.py has a finding on it.

The marks are kept in judgements/examples.tsv; the note shows the sentence
without them (code/notes.py).
"""
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alt_units  # noqa: E402
import definitions as D  # noqa: E402

ROOT = D.ROOT
BUILD = D.BUILD
J = D.J
WORK = BUILD / "work/examples"
FIXES = J / "alt/example-fixes.tsv"
ACCEPTED = J / "alt/example-accepted.tsv"
PER, MAX_WORDS = 20, 12
FRAME = 3       # words beside the marked ones that make two sentences twins
MARK = re.compile(r"\*([^*]+)\*")
END = re.compile(r"[.!?]“?$")


def plain(text):
    """The sentence as the note shows it."""
    return text.replace("*", "")


def marked(text):
    """The marked words of a sentence."""
    return [w for m in MARK.findall(text) for w in D.WORD.findall(m)]


ARTICLES = set("der die das den dem des ein eine einen einem einer eines"
               .split())
AGREE = re.compile(r"(mein|dein|sein|ihr|unser|kein|dies|jed|welch)e[nmrs]?$")
EUER = set("eure euren eurem eurer eures".split())


def bare(word):
    """A word that takes its ending from the noun beside it (meine, keinen,
    dieses), without the ending."""
    m = AGREE.match(word)
    return m.group(1) if m else "euer" if word in EUER else word


def frame(text):
    """The words of a sentence without the marked ones and without
    articles, in any order; mein, kein, dieser and their like without the
    ending, which changes with the marked word."""
    return tuple(sorted(bare(w.lower())
                        for w in D.WORD.findall(MARK.sub(" ", text))
                        if w.lower() not in ARTICLES))


def senses():
    """The senses of the deck in its order, each with what a writer or a
    reader of its example needs: `line` (S7.2), `helper` (S5.3), `card` (the
    definition that the card shows), `usage` (S6.3), `others`."""
    defs = {r["key"]: r for r in D.tsv(J / "definitions.tsv")}
    out = []
    for r in alt_units.senses():
        d = defs[r["key"]]
        r.update(line=alt_units.line(r), helper=d["helper"],
                 card=d["definition"], usage=d["usage"])
        out.append(r)
    by = defaultdict(list)
    for r in out:
        by[r["lemma"]].append(r)
    for r in out:
        r["others"] = [o for o in by[r["lemma"]] if o is not r]
    return out


def block(r, before=None, probs=()):
    lines = [f"## {r['key']}", f"UNIT: {r['notation']}"]
    if r["line"]:
        lines.append(f"FORMS: {r['line']}")
    lines += [f"SENSE: {r['helper']}", f"DEFINITION: {r['card']}"]
    if r["usage"]:
        lines.append(f"USE: {r['usage']}")
    lines.append(f"DRAFT: {r['example']}")
    if r["others"]:
        lines.append("OTHER CARDS OF THE LEMMA: " + "; ".join(
            f"{o['notation']}: {o['helper'][:70]}" for o in r["others"][:8]))
    if before:
        lines.append("BEFORE: " + before)
        lines += ["PROBLEM: " + p for p in probs]
    return "\n".join(lines)


def prompt():
    WORK.mkdir(parents=True, exist_ok=True)
    ws = [r["word"] for r in D.tsv(ROOT / "data/word-list/word-list.tsv")]
    extra = sorted(({r["lemma"] for r in D.tsv(BUILD / "word-lemmas.tsv")
                     if r["lemma"]} | {r["lemma"] for r in alt_units.senses()})
                   - set(ws))
    (WORK / "write.md").write_text(
        (ROOT / "code/prompts/examples-head.md").read_text()
        + ", ".join(ws + extra) + "\n")


def write_messages(n, blocks):
    out = WORK / f"r{n}/msgs"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    for k in range(0, len(blocks), PER):
        part = blocks[k:k + PER]
        name = f"{k // PER + 1:04d}"
        (out / f"{name}.txt").write_text(
            "\n\n".join(b for _, b in part) + "\n")
        (out / f"{name}.need").write_text(json.dumps(
            [key for key, _ in part], ensure_ascii=False))
    print(-(-len(blocks) // PER), "messages,", len(blocks), "senses")


def read_lines(text, need):
    """{key: sentence with its marks}, or None and what is wrong."""
    got = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        p = [x.strip() for x in line.split("\t")]
        p[0] = p[0].removeprefix("## ")
        if len(p) != 2 or p[0] not in need or p[0] in got or not p[1]:
            return None, "line not understood or doubled: " + line[:80]
        if p[1].count("*") % 2 or not marked(p[1]):
            return None, "marks missing or not in pairs: " + line[:80]
        got[p[0]] = p[1]
    if len(got) != len(need):
        return None, "no line for " + sorted(set(need) - set(got))[0]
    return got, None


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    _, err = read_lines(open(os.environ["AGENT_REPLY"]).read(),
                        json.loads(msg.with_suffix(".need").read_text()))
    if err:
        sys.exit(err)


def table(path):
    return D.tsv(path) if path.exists() else []


def latest():
    """{key: (sentence with its marks, round)}"""
    keys = {r["key"] for r in alt_units.senses()}
    out = {}
    for d in sorted((p for p in WORK.glob("r[0-9]*") if p.is_dir()),
                    key=lambda p: int(p.name[1:])):
        for f in sorted((d / "msgs").glob("*.txt")):
            rf = d / "out" / f.name
            if not rf.exists():
                continue
            got, err = read_lines(
                rf.read_text(), json.loads(f.with_suffix(".need").read_text()))
            if err:
                sys.exit(f"{rf}: {err}")
            for k, v in got.items():
                if k in keys:
                    out[k] = (v, d.name)
    for r in table(FIXES):
        if r["key"] not in keys:
            sys.exit(f"{FIXES.name}: no sense {r['key']}")
        out[r["key"]] = (r["example"], "reader")
    return out


def lemma_forms(r, own):
    """The written words that are forms of the lemma of a sense: those of
    simple German (code/definitions.py), the forms of the sense with the
    prefix of a separable verb, and the declined forms by rule. The set is
    wide on purpose: it only tells whether a marked word can be the lemma."""
    fs = set(own.get(r["lemma"], [])) | set(own.get(r["word"], [])) \
        | set(D.WORD.findall(r["lemma"]))
    par = r["par"]
    for prop in ("present", "preterite", "participle", "plural", "genitive",
                 "comparative", "superlative"):
        for v in par.get(prop, []):
            fs.update(D.WORD.findall(v))
    if r["pos"] in ("Adjektiv", "Numerale"):
        stems = {r["lemma"]} | set(par.get("comparative", [])) \
            | {s.removesuffix("en") for s in par.get("superlative", [])}
        if r["lemma"].endswith(("el", "er")):       # dunkel, ein dunkles
            stems.add(r["lemma"][:-2] + r["lemma"][-1])
        fs |= {s + e for s in stems for e in ("e", "er", "es", "en", "em")}
    if r["pos"] == "Substantiv":
        fs |= {pl + "n" for pl in par.get("plural", [])}
        fs |= {r["lemma"] + e for e in ("s", "es", "n", "en")}
    return fs | {f.lower() for f in fs}


def text_problems(r, text, vocab, own):
    """What a program finds in the sentence of a sense."""
    out, p = [], plain(text)
    n = len(D.WORD.findall(p))
    if n > MAX_WORDS:
        out.append(f"the sentence has {n} words; the limit is {MAX_WORDS}")
    if re.search(r"\d", p):
        out.append("the sentence has a digit")
    if not END.search(p):
        out.append("the sentence does not end with a full stop, a question "
                   "mark or an exclamation mark")
    if '"' in p or "'" in p or "..." in p or p.count("„") != p.count("“"):
        out.append("quotation marks that are not the German ones („…“) or "
                   "not in pairs, or three dots")
    if p != p.strip() or "  " in p or "\t" in p:
        out.append("a space too many")
    if text.count("*") % 2 or not marked(text):
        out.append("no word is marked, or the marks are not in pairs")
    fs = lemma_forms(r, own)
    wrong = [w for w in marked(text) if w not in fs and w.lower() not in fs]
    if wrong:
        out.append("a marked word is not a form of the word itself (mark "
                   "only its forms; the word itself must stand in the "
                   "sentence): " + ", ".join(dict.fromkeys(wrong)))
    rest = MARK.sub(" ", text)
    left = [w for w in D.WORD.findall(rest) if len(w) > 3
            and (w in fs or w.lower() in fs)]
    if left:
        out.append("a form of the word itself is not marked: "
                   + ", ".join(dict.fromkeys(left)))
    bad = D.outside(p, vocab)
    if bad:
        out.append("words that are not in the list: " + ", ".join(bad))
    if r["usage"] and p.rstrip(".!?") in r["usage"]:
        out.append("the sentence repeats the one of the usage note")
    return out


def find_problems(rs=None, exs=None):
    """{key: [problem]} for the sentences as they stand."""
    vocab, own = D.vocabulary()
    rs = rs or senses()
    exs = exs or latest()
    accepted = {(r["key"], r["example"]) for r in table(ACCEPTED)}
    probs = defaultdict(list)
    first = {}                      # a sentence -> the first card with it
    twin = {}                       # its other words -> the first card
    for r in rs:
        if r["key"] in exs:
            first.setdefault(plain(exs[r["key"]][0]), r["key"])
            if len(frame(exs[r["key"]][0])) >= FRAME:
                twin.setdefault(frame(exs[r["key"]][0]), r["key"])
    extra = defaultdict(list)       # findings of code/example_checks.py
    for x in table(BUILD / "example-extra-problems.tsv"):
        extra[(x["key"], x["example"])].append(x["problem"])
    for r in rs:
        k = r["key"]
        if k not in exs or (k, exs[k][0]) in accepted:
            continue
        ps = text_problems(r, exs[k][0], vocab, own)
        if first[plain(exs[k][0])] != k:
            ps.append("the same sentence stands on an earlier card, that of "
                      + first[plain(exs[k][0])].split(" | ")[0]
                      + "; write another one")
        elif twin.get(frame(exs[k][0]), k) != k:
            ps.append("an earlier card, that of "
                      + twin[frame(exs[k][0])].split(" | ")[0]
                      + ", has this sentence with only the word changed;"
                      " write another one")
        ps += extra.get((k, exs[k][0]), [])
        if ps:
            probs[k] = ps
    return probs


def messages(n):
    rs = senses()
    if n == 1:
        write_messages(1, [(r["key"], block(r)) for r in rs])
        return
    exs = latest()
    probs = find_problems(rs, exs)
    mine = [k for k in probs if exs[k][1] == "reader"]
    if mine:
        print(len(mine), "sentences of the reader have a problem; they are "
              "left to the reader:", mine[:8])
    write_messages(n, [(r["key"], block(r, exs[r["key"]][0], probs[r["key"]]))
                       for r in rs if probs.get(r["key"])
                       and exs[r["key"]][1] != "reader"])


def problems():
    rs = senses()
    exs = latest()
    probs = find_problems(rs, exs)
    with open(BUILD / "example-problems.tsv", "w") as f:
        f.write("key\tround\texample\tproblem\n")
        for k, ps in probs.items():
            for p in ps:
                f.write("\t".join([k, exs[k][1], exs[k][0], p]) + "\n")
    kinds = defaultdict(int)
    for ps in probs.values():
        for p in ps:
            kinds[re.sub(r", that of [^,;]+", "", p.split(":")[0]
                         .split(";")[0])[:60]] += 1
    print(len(exs), "of", len(rs), "senses have a sentence;", len(probs),
          "have a problem:", dict(kinds))


def collect():
    rs = senses()
    exs = latest()
    probs = find_problems(rs, exs)
    out = ["key\tlemma\tpos\tsense\tnotation\texample\tround\topen_problems"]
    for r in rs:
        if r["key"] in exs:
            e, rnd = exs[r["key"]]
            out.append("\t".join([r["key"], r["lemma"], r["pos"], r["sense"],
                                  r["notation"], e, rnd,
                                  " ;; ".join(probs.get(r["key"], []))]))
    (J / "examples.tsv").write_text("\n".join(out) + "\n")
    print(len(out) - 1, "examples,", len(probs), "with an open problem")


if __name__ == "__main__":
    cmd = sys.argv[1:] or [""]
    if cmd[0] == "messages" and len(cmd) == 2:
        messages(int(cmd[1]))
    else:
        fn = {"prompt": prompt, "validate": validate, "problems": problems,
              "collect": collect}.get(cmd[0])
        if not fn:
            sys.exit(__doc__)
        fn()
