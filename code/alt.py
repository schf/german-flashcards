#!/usr/bin/env python3
"""The alternative source: the data of the deck written by workers from
their own knowledge of German, without Wiktionary.

    python3 code/alt.py messages senses   -> build/work/alt-senses-{sonnet,opus,fable}/
    python3 code/alt.py validate senses   (for the runner)
    python3 code/alt.py collect senses    -> judgements/alt/senses.tsv

Every word is written by three workers independently (Sonnet 5.5, Opus 5.5,
Fable 5.2); `collect` keeps the three drafts side by side, column `set`.
Later passes (the decision between the drafts, forms, checks) are added as
further kinds.
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
J = ROOT / "judgements"
ALT = J / "alt"
P = ROOT / "code/prompts"
POS = ("Verb", "Substantiv", "Adjektiv", "Adverb", "Numerale", "Interjektion",
       "Eigenname")
REG = ("neutral", "colloquial", "formal")
WRITERS = ("sonnet", "opus", "fable")     # independent drafts
PER = {"sonnet": 15, "opus": 10, "fable": 10}


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))


def work(kind, part):
    return BUILD / f"work/alt-{kind}-{part}"


def words():
    """[(n, word, hard)] in the order of the word list."""
    notes = Counter(r["lemma"] for r in tsv(J / "definitions.tsv"))
    senses = Counter(r["lemma"] for r in tsv(J / "sense-choice.tsv"))
    units = Counter(r["lemma"] for r in tsv(BUILD / "lexical-units.tsv"))
    out, seen = [], set()
    for r in tsv(BUILD / "word-lemmas.tsv"):
        w, l = r["word"], r["lemma"] or r["word"]
        if w in seen:
            continue
        seen.add(w)
        out.append((r["n"], w, notes[l] >= 4 or senses[l] >= 8
                    or units[l] >= 3))
    return out


def write(kind, part, items, system):
    """items: [(text, need)]"""
    w = work(kind, part)
    (w / "msgs").mkdir(parents=True, exist_ok=True)
    for old in (w / "msgs").glob("*"):
        old.unlink()
    (w / "system.md").write_text(system)
    n = PER[part]
    for k in range(0, len(items), n):
        chunk = items[k:k + n]
        name = f"{k // n + 1:04d}"
        (w / "msgs" / f"{name}.txt").write_text(
            "\n".join(t for t, _ in chunk) + "\n")
        (w / "msgs" / f"{name}.need").write_text(json.dumps(
            [nd for _, nd in chunk], ensure_ascii=False))
    print(f"{kind}-{part}:", len(items), "items,", -(-len(items) // n),
          "messages")


def messages_senses():
    system = (P / "alt-senses.md").read_text()
    ws = words()
    for part in WRITERS:
        write("senses", part, [(f"## {w}", w) for _, w, _ in ws], system)


def parse_senses(text, need):
    """{word: [fields]} or an error."""
    got = defaultdict(list)
    for line in text.splitlines():
        if not line.strip():
            continue
        p = [x.strip() for x in line.split("\t")]
        p[0] = p[0].removeprefix("## ")
        if p[0] not in need:
            return None, "word not in the message: " + line[:60]
        if len(p) > 1 and not set("".join(p[1:])) - set("-|0 "):
            got[p[0]].append(None)      # a word without sense in scope
            continue
        k = [x.strip() for x in (p[1] if len(p) > 1 else "").split("|")]
        if len(k) != 3:
            return None, "second field not understood: " + line[:80]
        if k[1] == "-":                 # a word without sense in scope
            got[p[0]].append(None)
            continue
        if len(p) != 8:
            return None, "not eight fields: " + line[:80]
        if k[1] not in POS or not k[2].isdigit() or not p[2].isdigit():
            return None, "part of speech, number or rank not understood: " \
                + line[:80]
        if p[4] not in REG:
            return None, "register not understood: " + line[:80]
        if any(k[0] not in v.split() and not (" " in k[0] and k[0] in v)
               for v in p[3].split(" | ")):
            return None, "a pattern variant does not hold the lemma: " \
                + line[:80]
        if not all(p[5:8]):
            return None, "an empty field: " + line[:80]
        got[p[0]].append([k[0], k[1], k[2]] + p[2:])
    for w in need:
        rows = got.get(w)
        if not rows:
            return None, "no line for " + w
        real = [r for r in rows if r]
        if real and len(real) != len(rows):
            return None, w + ": a line without sense beside senses"
        ranks = sorted(int(r[3]) for r in real)
        if ranks != list(range(1, len(real) + 1)):
            return None, w + ": the ranks must be 1 to n, each once"
        if len({tuple(r[:3]) for r in real}) != len(real):
            return None, w + ": a sense number is used twice"
    return got, None


def validate(kind):
    msg = Path(os.environ["AGENT_MESSAGE"])
    need = json.loads(msg.with_suffix(".need").read_text())
    text = open(os.environ["AGENT_REPLY"]).read()
    err = {"senses": lambda: parse_senses(text, need)[1],
           "decide": lambda: parse_decide(text, need)[2],
           "forms": lambda: parse_forms(text, need)[1],
           "check": lambda: parse_check(text, need)[1],
           "audit": lambda: parse_audit(text, need)[1]}[kind]()
    if err:
        sys.exit(err)


def collect_senses():
    order = {w: int(n) for n, w, _ in words()}
    rows = []
    for part in WRITERS:
        w = work("senses", part)
        for f in sorted((w / "msgs").glob("*.txt")):
            rf = w / "out" / f.name
            if not rf.exists():
                continue
            got, err = parse_senses(rf.read_text(), json.loads(
                f.with_suffix(".need").read_text()))
            if err:
                sys.exit(f"{rf}: {err}")
            for word, rs in got.items():
                for r in rs:
                    rows.append([order[word], word, part]
                                + (r or ["-"] * 9))
    rows.sort(key=lambda r: (r[0], WRITERS.index(r[2]),
                             POS.index(r[4]) if r[4] in POS else 9,
                             int(r[5]) if r[5].isdigit() else 0))
    ALT.mkdir(exist_ok=True)
    with open(ALT / "senses.tsv", "w") as f:
        f.write("n\tword\tset\tlemma\tpos\tsense\trank\tpattern\tregister"
                "\tenglish\tgerman\texample\n")
        f.writelines("\t".join(map(str, r)) + "\n" for r in rows)
    real = [r for r in rows if r[4] != "-"]
    print(len({r[1] for r in rows}), "words,", len(real), "senses,",
          len(rows) - len(real), "words without sense")


# ---------------------------------------------------- decision on the senses

def drafts():
    """{writer: {word: [row or None]}} of the replies that exist."""
    out = {}
    for part in WRITERS:
        w = work("senses", part)
        got_all = {}
        for f in sorted((w / "msgs").glob("*.txt")):
            rf = w / "out" / f.name
            if not rf.exists():
                continue
            got, err = parse_senses(rf.read_text(), json.loads(
                f.with_suffix(".need").read_text()))
            if not err:
                got_all.update(got)
        if got_all:
            out[part] = got_all
    return out


def shape(rows):
    """What two drafts must share to count as agreeing."""
    return sorted((r[0], r[1], r[4]) for r in rows if r)


def line(word, r):
    return "\t".join([word, f"{r[0]} | {r[1]} | {r[2]}"] + r[3:]) if r \
        else f"{word}\t- | - | 0"


def split_words():
    """(agreed {word: rows}, differing [(word, {writer: rows})])"""
    ds = drafts()
    agreed, differ = {}, []
    for _, w, _ in words():
        have = {m: d[w] for m, d in ds.items() if w in d}
        if not have:
            continue
        # the two full drafts decide; a third draft is a further opinion
        pair = [have[m] for m in ("sonnet", "opus") if m in have]
        shapes = {json.dumps(shape(rs)) for rs in pair}
        if len(pair) > 1 and len(shapes) == 1:
            agreed[w] = have.get("opus") or next(iter(have.values()))
        else:
            differ.append((w, have))
    return agreed, differ


def decide_dirs():
    return sorted(BUILD.glob("work/alt-senses-decide[0-9]*"),
                  key=lambda d: int(d.name.rsplit("decide", 1)[1]))


def messages_decide():
    agreed, differ = split_words()
    items = []
    for w, have in differ:
        if len(have) < 2:               # the second draft is still to come
            continue
        t = [f"## {w}"]
        for letter, (m, rs) in zip("ABC", have.items()):
            t += [f"DRAFT {letter}"] + [line(w, r) for r in rs]
        items.append(("\n".join(t) + "\n", w))
    sent = set()                # a later batch holds only the words not
    olds = decide_dirs()        # sent in an earlier one
    for d in olds:
        for f in (d / "msgs").glob("*.need"):
            sent.update(json.loads(f.read_text()))
    items = [(t, w) for t, w in items if w not in sent]
    part = f"decide{len(olds) + 1}"
    PER[part] = 8
    write("senses", part, items, (P / "alt-decide.md").read_text())
    print(len(agreed), "words on which the drafts agree are not sent")


def parse_decide(text, need):
    sense_lines, doubts = [], []
    for l in text.splitlines():
        p = [x.strip() for x in l.split("\t")]
        if len(p) == 3 and p[1] == "doubt":
            if p[0].removeprefix("## ") not in need:
                return None, None, "doubt for a word not in the message"
            doubts.append((p[0].removeprefix("## "), p[2]))
        else:
            sense_lines.append(l)
    got, err = parse_senses("\n".join(sense_lines), need)
    return got, doubts, err


def collect_decide():
    agreed, differ = split_words()
    order = {w: int(n) for n, w, _ in words()}
    final = {w: ("agreed", rs) for w, rs in agreed.items()}
    doubts = []
    for f in sorted(x for d in decide_dirs()
                    for x in (d / "msgs").glob("*.txt")):
        rf = f.parent.parent / "out" / f.name
        if not rf.exists():
            continue
        got, ds, err = parse_decide(rf.read_text(), json.loads(
            f.with_suffix(".need").read_text()))
        if err:
            sys.exit(f"{rf}: {err}")
        for word, rs in got.items():
            final[word] = ("decided", rs)
        doubts += ds
    left = [x for x, _ in differ if x not in final]
    rows = []
    for word, (how, rs) in final.items():
        for r in rs:
            rows.append([order[word], word, how] + (r or ["-"] * 9))
    rows.sort(key=lambda r: (r[0], POS.index(r[4]) if r[4] in POS else 9,
                             int(r[5]) if r[5].isdigit() else 0))
    with open(ALT / "senses-final.tsv", "w") as f:
        f.write("n\tword\thow\tlemma\tpos\tsense\trank\tpattern\tregister"
                "\tenglish\tgerman\texample\n")
        f.writelines("\t".join(map(str, r)) + "\n" for r in rows)
    with open(ALT / "doubts.tsv", "w") as f:
        f.write("n\tword\tabout\tquestion\n")
        f.writelines(f"{order[w]}\t{w}\tsenses\t{q}\n"
                     for w, q in sorted(doubts, key=lambda d: order[d[0]]))
    print(len(final), "words final (", sum(h == "agreed" for h, _ in
                                           final.values()), "agreed ),",
          sum(r[4] != "-" for r in rows), "senses,", len(doubts), "doubts,",
          len(left), "words not decided yet")


# --------------------------------------------------------------------- forms

PROPS = {"Substantiv": ("gender", "genitive", "plural", "class"),
         "Verb": ("present", "preterite", "participle", "auxiliary",
                  "separable"),
         "Adjektiv": ("comparative", "superlative", "declines", "use"),
         "Adverb": ("comparative", "superlative"),
         "Eigenname": ("gender", "article"), "Numerale": (),
         "Interjektion": ()}
FORM_WRITERS = ("sonnet", "opus")


def final_senses():
    by = defaultdict(list)
    for r in tsv(ALT / "senses-final.tsv"):
        if r["pos"] != "-":
            by[(r["lemma"], r["pos"])].append(r)
    return by


def messages_forms():
    items = []
    for (lemma, pos), rs in final_senses().items():
        if not PROPS[pos]:
            continue
        seen, t, need = set(), [f"## {lemma} | {pos}"], []
        for r in rs:
            if r["sense"] in seen:      # the same lemma from two words
                continue
            seen.add(r["sense"])
            t.append(f"{r['sense']}. {r['pattern']} — {r['english']}")
            need.append(f"{lemma} | {pos} | {r['sense']}")
        items.append(("\n".join(t) + "\n", need))
    PER.update(sonnet=40, opus=40)
    for part in FORM_WRITERS:
        write("forms", part, items, (P / "alt-forms.md").read_text())


def parse_forms(text, need):
    want = {k for ks in need for k in ks}
    got = {}
    for l in text.splitlines():
        if not l.strip():
            continue
        p = [x.strip() for x in l.split("\t")]
        k = " | ".join(x.strip() for x in p[0].removeprefix("## ").split("|"))
        if len(p) != 2 or k not in want or k in got:
            return None, "line not understood or doubled: " + l[:80]
        pos = k.split(" | ")[1]
        vals = dict(x.strip().split("=", 1) for x in p[1].split(";")
                    if "=" in x)
        if tuple(vals) != PROPS[pos] or not all(vals.values()):
            return None, "properties missing or out of order: " + l[:80]
        got[k] = vals
    if set(got) != want:
        return None, "no line for " + sorted(want - set(got))[0]
    return got, None


def collect_forms():
    got = {}
    for part in FORM_WRITERS:
        w = work("forms", part)
        got[part] = {}
        for f in sorted((w / "msgs").glob("*.txt")):
            rf = w / "out" / f.name
            if rf.exists():
                g, err = parse_forms(rf.read_text(), json.loads(
                    f.with_suffix(".need").read_text()))
                if err:
                    sys.exit(f"{rf}: {err}")
                got[part].update(g)
    keys = list(dict.fromkeys(k for g in got.values() for k in g))
    n = d = q = 0
    with open(ALT / "forms.tsv", "w") as f:
        f.write("lemma\tpos\tsense\tproperty\tsonnet\topus\tstate\n")
        for k in keys:
            lemma, pos, sense = k.split(" | ")
            for prop in PROPS[pos]:
                a = got["sonnet"].get(k, {}).get(prop, "")
                b = got["opus"].get(k, {}).get(prop, "")
                state = "one draft" if not (a and b) else \
                    "unsure" if "?" in a + b else \
                    "same" if a == b else "differ"
                n += 1
                d += state == "differ"
                q += state == "unsure"
                f.write("\t".join([lemma, pos, sense, prop, a, b, state])
                        + "\n")
    print(len(keys), "senses,", n, "values,", d, "differ,", q, "unsure")


def compare_forms():
    """The forms against the paradigms taken from Wiktionary, by lemma, part
    of speech and property: the sets of values, over all senses."""
    def values(text):
        return {v.strip().rstrip("?") for v in text.split("|") if v.strip()}
    ours = defaultdict(set)
    for r in tsv(ALT / "forms.tsv"):
        for m in FORM_WRITERS:
            ours[(r["lemma"], r["pos"], r["property"])] |= values(r[m])
    wikt = defaultdict(set)
    for u in tsv(BUILD / "lexical-units.tsv"):
        for part in u["paradigm"].split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                wikt[(u["lemma"], u["pos"], k.strip())] |= values(v)
    n = 0
    with open(ALT / "forms-vs-wiktionary.tsv", "w") as f:
        f.write("lemma\tpos\tproperty\tours\twiktionary\n")
        for k in ours:
            if k in wikt and ours[k] != wikt[k]:
                n += 1
                f.write("\t".join(list(k) + [" | ".join(sorted(ours[k])),
                                             " | ".join(sorted(wikt[k]))])
                        + "\n")
    print(sum(k in wikt for k in ours), "properties compared with "
          "Wiktionary,", n, "differ")


def third():
    """Words on which the third draft differs from the final senses."""
    ds = drafts().get("fable", {})
    final = defaultdict(list)
    for r in tsv(ALT / "senses-final.tsv"):
        final[r["word"]].append(None if r["pos"] == "-" else
                                [r["lemma"], r["pos"], r["sense"], r["rank"],
                                 r["pattern"]])
    n = 0
    with open(ALT / "third-draft-differs.tsv", "w") as f:
        f.write("word\tfinal\tthird_draft\n")
        for w, rs in final.items():
            if w in ds and shape(rs) != shape(ds[w]):
                n += 1
                show = lambda x: " ;; ".join(f"{p}: {t}" for _, p, t in
                                             shape(x)) or "-"
                f.write(f"{w}\t{show(rs)}\t{show(ds[w])}\n")
    print(len(ds), "words with a third draft,", n, "differ from the final")


def review():
    """Markdown files for a person: build/review/alt-*.md"""
    import review as R
    R.OUT.mkdir(exist_ok=True)
    by = defaultdict(list)
    for r in tsv(ALT / "senses-final.tsv"):
        by[r["word"]].append(r)
    secs = []
    for w, rs in by.items():
        if rs[0]["pos"] == "-":
            continue
        recs = [R.rec(f"{r['pos']} {r['sense']}   {r['pattern']}   "
                      f"(rank {r['rank']}, {r['register']})",
                      [("English", r["english"]), ("German", r["german"]),
                       ("Example", r["example"])])
                for r in sorted(rs, key=lambda r: int(r["rank"]))]
        secs.append((f"{w} ({rs[0]['how']})", R.fence(recs)))
    R.write("alt-senses.md", "Alternative source: senses and patterns",
            "Written by workers from their own knowledge of German, without "
            "Wiktionary. One section per word, in the order of the word "
            "list; `agreed` means two independent drafts held the same "
            "parts of speech and patterns, `decided` that a third worker "
            "chose between differing drafts. Senses in the order of their "
            "rank.", secs)
    dp = ALT / "doubts.tsv"
    if dp.exists():
        d = defaultdict(list)
        for r in tsv(dp):
            d[r["word"]].append(r["question"])
        R.write("alt-doubts.md", "Alternative source: questions for a teacher",
                "Points on which the worker that decided between the drafts "
                "was not sure of the German, each as a question.",
                [(w, [x for q in qs for x in R.wrap(q, "- ", "  ")])
                 for w, qs in d.items()])
    fp = ALT / "wiktionary-flags.tsv"
    if fp.exists():
        d = defaultdict(list)
        for r in tsv(fp):
            d[r["kind"]].append(R.rec(f"{r['word']}   {r['sense']}",
                                      [("Check", r["what_to_check"])]))
        names = {"wrong": "Wrong by the checker's own knowledge",
                 "contradiction": "Stated otherwise in Wiktionary",
                 "unsupported": "Not supported by Wiktionary",
                 "missing": "A common sense of Wiktionary that is missing"}
        R.write("alt-wiktionary-flags.md",
                "Alternative source: findings of the check against Wiktionary",
                "A worker compared the senses of the alternative source with "
                "the entries of Wiktionary and reported what a person should "
                "check. Wiktionary is not taken as the truth here.",
                [(f"{names[k]} ({len(d[k])})", R.fence(d[k]))
                 for k in names if d[k]])
    fo = ALT / "forms.tsv"
    if fo.exists():
        d = defaultdict(list)
        for r in tsv(fo):
            if r["state"] in ("differ", "unsure"):
                d[r["state"]].append(R.rec(
                    f"{r['lemma']} ({r['pos']}), sense {r['sense']}: "
                    f"{r['property']}", [("Sonnet", r["sonnet"]),
                                         ("Opus", r["opus"])]))
        wv = ALT / "forms-vs-wiktionary.tsv"
        if wv.exists():
            for r in tsv(wv):
                d["wikt"].append(R.rec(
                    f"{r['lemma']} ({r['pos']}): {r['property']}",
                    [("Ours", r["ours"]), ("Wikt.", r["wiktionary"])]))
        names = {"differ": "The two drafts differ",
                 "unsure": "A draft marks the value as unsure",
                 "wikt": "The values differ from those taken from Wiktionary"}
        R.write("alt-forms-to-check.md",
                "Alternative source: forms to check",
                "The forms were written twice, independently. Listed are "
                "the values on which the drafts differ, those a draft marked "
                "as unsure, and those that differ from Wiktionary over all "
                "senses of the word.",
                [(f"{names[k]} ({len(d[k])})", R.fence(d[k]))
                 for k in names if d[k]])


# ------------------------------------------------- check against Wiktionary

KINDS = ("unsupported", "contradiction", "missing", "wrong", "ok")


def messages_check():
    final = defaultdict(list)
    for r in tsv(ALT / "senses-final.tsv"):
        final[r["word"]].append(r)
    word_lemma = {r["word"]: r["lemma"] or r["word"]
                  for r in tsv(BUILD / "word-lemmas.tsv")}
    wording = defaultdict(lambda: defaultdict(list))
    for r in tsv(J / "wordings.tsv"):
        if r["origin"] in ("de", "en"):
            wording[r["lemma"]][(r["pos"], r["sense"])].append(
                ("D" if r["origin"] == "de" else "E") + " " + r["text"][:200])
    pattern = {(r["lemma"], r["pos"], r["sense"]): r["pattern"]
               for r in tsv(J / "pattern-frames.tsv")}
    items = []
    for w, rs in final.items():
        t = [f"## {w}", "OURS"]
        for r in rs:
            t.append("  -" if r["pos"] == "-" else
                     f"  {r['pos']} {r['sense']}: {r['pattern']} "
                     f"[{r['register']}] {r['english']} / {r['german']} / "
                     f"{r['example']}")
        t.append("WIKT")
        lemmas = dict.fromkeys([word_lemma.get(w, w)]
                               + [r["lemma"] for r in rs if r["pos"] != "-"])
        n = 0
        for l in lemmas:
            for (pos, sense), ws in wording.get(l, {}).items():
                if n >= 40:
                    break
                n += 1
                d = next((x for x in ws if x[0] == "D"), None)
                e = next((x for x in ws if x[0] == "E"), None)
                pat = pattern.get((l, pos, sense))
                t.append(f"  {l} ({pos}): " + " // ".join(
                    x for x in (d, e) if x)
                    + (f"  PATTERN: {pat}" if pat else ""))
        if n == 0:
            t.append("  (no entry)")
        items.append(("\n".join(t) + "\n", w))
    PER["check"] = 12
    write("senses", "check", items, (P / "alt-check.md").read_text())


def parse_check(text, need):
    got = defaultdict(list)
    for l in text.splitlines():
        if not l.strip():
            continue
        p = [x.strip() for x in l.split("\t")]
        p[0] = p[0].removeprefix("## ")
        if p[0] not in need or len(p) < 2 or p[1] not in KINDS \
                or (p[1] != "ok" and len(p) != 4):
            return None, "line not understood: " + l[:80]
        got[p[0]].append(p[1:])
    miss = [w for w in need if w not in got]
    if miss:
        return None, "no line for " + miss[0]
    return got, None


def collect_check():
    order = {w: int(n) for n, w, _ in words()}
    rows, c = [], Counter()
    w = work("senses", "check")
    for f in sorted((w / "msgs").glob("*.txt")):
        rf = w / "out" / f.name
        if not rf.exists():
            continue
        got, err = parse_check(rf.read_text(), json.loads(
            f.with_suffix(".need").read_text()))
        if err:
            sys.exit(f"{rf}: {err}")
        for word, fs in got.items():
            for p in fs:
                c[p[0]] += 1
                if p[0] != "ok":
                    rows.append([order[word], word] + p)
    rows.sort(key=lambda r: r[0])
    with open(ALT / "wiktionary-flags.tsv", "w") as f:
        f.write("n\tword\tkind\tsense\twhat_to_check\n")
        f.writelines("\t".join(map(str, r)) + "\n" for r in rows)
    print(dict(c), "words with a finding:", len({r[1] for r in rows}))


# --------------------------------------------------------------------- audit

AUDIT = ("error", "drop", "missing", "doubt", "ok")


def draft_forms():
    """{(lemma, pos, sense): {property: (sonnet, opus, state)}}"""
    d = defaultdict(dict)
    for r in tsv(ALT / "forms.tsv"):
        d[(r["lemma"], r["pos"], r["sense"])][r["property"]] = (
            r["sonnet"], r["opus"], r["state"])
    return d


def same_genitive(a, b):
    key = lambda t: {re.sub(r"e?s$", "", v.strip()) for v in t.split("|")}
    return key(a) == key(b)


def forms_line(props):
    out = []
    for prop, (a, b, state) in props.items():
        a2, b2 = a.rstrip("?"), b.rstrip("?")
        if prop == "genitive" and same_genitive(a2, b2):
            a2 = b2             # -s beside -es is no difference (S2.5)
        if a2 == b2 or not a2 or not b2:
            out.append(f"{prop}={b2 or a2}" + (" (a writer was unsure)"
                                                if "?" in a + b else ""))
        else:
            out.append(f"{prop}={b2} / {a2} (writers differ)")
    return "; ".join(out)


def messages_audit():
    final = defaultdict(list)
    for r in tsv(ALT / "senses-final.tsv"):
        final[r["word"]].append(r)
    forms = draft_forms()
    items = []
    for w, rs in final.items():
        t = [f"## {w}"]
        for r in sorted(rs, key=lambda r: int(r["rank"]) if r["rank"].isdigit()
                        else 0):
            if r["pos"] == "-":
                t.append("(no sense)")
                continue
            t.append(f"{r['pos']} {r['sense']}"
                     + (f" (lemma {r['lemma']})" if r["lemma"] != w else "")
                     + f" | {r['rank']} | {r['pattern']} | {r['register']} | "
                     f"{r['english']} | {r['german']} | {r['example']}")
            f = forms.get((r["lemma"], r["pos"], r["sense"]))
            if f:
                t.append("  forms: " + forms_line(f))
        items.append(("\n".join(t) + "\n", w))
    PER["audit"] = 10
    system = (P / "alt-audit.md").read_text().replace(
        "__RULES__", (P / "patterns-rules.md").read_text().strip())
    write("senses", "audit", items, system)


def parse_audit(text, need):
    got = defaultdict(list)
    for l in text.splitlines():
        if not l.strip():
            continue
        p = [x.strip() for x in l.split("\t")]
        p[0] = p[0].removeprefix("## ")
        if p[0] not in need or len(p) < 2 or p[1] not in AUDIT \
                or (p[1] != "ok" and len(p) != 5):
            return None, "line not understood: " + l[:80]
        got[p[0]].append(p[1:])
    miss = [w for w in need if w not in got]
    if miss:
        return None, "no line for " + miss[0]
    return got, None


def collect_audit():
    order = {w: int(n) for n, w, _ in words()}
    rows, c = [], Counter()
    w = work("senses", "audit")
    for f in sorted((w / "msgs").glob("*.txt")):
        rf = w / "out" / f.name
        if not rf.exists():
            continue
        got, err = parse_audit(rf.read_text(), json.loads(
            f.with_suffix(".need").read_text()))
        if err:
            sys.exit(f"{rf}: {err}")
        for word, fs in got.items():
            for p in fs:
                c[p[0]] += 1
                if p[0] != "ok":
                    rows.append([order[word], word] + p)
    rows.sort(key=lambda r: r[0])
    with open(ALT / "audit.tsv", "w") as f:
        f.write("n\tword\tkind\twhere\twhat\tcorrection\n")
        f.writelines("\t".join(map(str, r)) + "\n" for r in rows)
    print(dict(c), "words with a finding:", len({r[1] for r in rows}))


if __name__ == "__main__":
    a = sys.argv[1:] + ["", ""]
    fn = {("messages", "senses"): messages_senses,
          ("validate", "senses"): lambda: validate("senses"),
          ("collect", "senses"): collect_senses,
          ("messages", "decide"): messages_decide,
          ("validate", "decide"): lambda: validate("decide"),
          ("collect", "decide"): collect_decide,
          ("messages", "forms"): messages_forms,
          ("validate", "forms"): lambda: validate("forms"),
          ("collect", "forms"): collect_forms,
          ("compare", "forms"): compare_forms,
          ("review", ""): review,
          ("third", ""): third,
          ("messages", "check"): messages_check,
          ("validate", "check"): lambda: validate("check"),
          ("collect", "check"): collect_check,
          ("messages", "audit"): messages_audit,
          ("validate", "audit"): lambda: validate("audit"),
          ("collect", "audit"): collect_audit}.get((a[0], a[1]))
    if not fn:
        sys.exit(__doc__)
    fn()
