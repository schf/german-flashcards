#!/usr/bin/env python3
"""D7: a definition in simple German, an English helper and a usage helper
for every chosen sense (S5.1 to S5.3, S6.3).

Usage: definitions.py vocabulary       -> build/simple-german.txt
       definitions.py prompt           -> build/work/definitions/write.md
       definitions.py messages N       -> build/work/definitions/rN/msgs/
       definitions.py validate         (for run_agents.py --check)
       definitions.py problems         -> build/definition-problems.tsv
       definitions.py collect          -> judgements/definitions.tsv,
                                          judgements/exceptions.tsv,
                                          judgements/synonym-groups.tsv

Round 1 gives every chosen sense (judgements/sense-choice.tsv) to a worker,
20 to a message, in the order of the deck (S3.2). A program then checks
every line (`problems`): the words of the definition and of the example in
the usage helper against simple German (S1), the length, the lemma and
words that look built on its stem, digits, the form of the usage helper. A
later round N gives the senses that have a problem back to a worker, each
with its line and its problems; the line of the latest round counts. The
words outside simple German that are left after the last round are the
exceptions (S5.2).

Simple German (`vocabulary`): the words of the word list, their lemmas,
every form that the kaikki entries of a lemma list, in any part of speech
(code/forms.py), the declined forms of the participles and of the
comparison by rule, the contractions of S1, and the infinitive of a verb
written with a capital (`das Essen`). A word with a capital is also accepted
when it is in the list with a small first letter: the start of a text, and
an adjective used as a noun (`etwas Neues`). Of the forms of the lemma, those
of up to three letters (`an` of `rufe an`, `zu`) do not count as the word
itself.

What counts as built on the same stem (S5.1): a program marks a word of the
definition when the stem of the lemma (without the ending of the infinitive
and without a verb prefix; at least four letters, umlauts aside) is part of
the word, or the stem of the word is part of the lemma; the writer then
replaces the word or says that the two are unrelated, and the check of the
German (code/definition_checks.py) reads every definition for this rule
again.

Synonyms (S5.4): `collect` reads judgements/synonyms.tsv
(code/definition_checks.py). A group of synonyms is a set of senses of
different lemmas in which every two are joined by a verdict `synonym`: in
the order of the deck, a sense joins the first group of which it is a
synonym of every member, or starts a group. A chain (a with b, b with c, but
not a with c) therefore does not make one group. The group shares the definition of
its first member, in the order of the deck, that holds neither the lemma of
any member nor a word that the program marks as built on one of their
stems; the members take the synonym numbers 1, 2, ... in the order of the
deck. A group for which no member's definition passes keeps its own
definitions and has no numbers; judgements/synonym-groups.tsv lists every
group.
"""
import csv
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forms  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/definitions"
J = ROOT / "judgements"
PER, MAX_CHARS = 20, 12000
LETTER = {"de": "D", "en": "E", "written": "W", "written-new": "W"}
CONTRACTIONS = "am ans aufs beim im ins vom zum zur".split()
PREFIX = ("zurück", "zusammen", "entgegen", "herunter", "hinunter", "herein",
          "hinein", "heraus", "hinaus", "herauf", "hinauf", "vorbei", "weiter",
          "wieder", "unter", "über", "durch", "nach", "fest", "fort", "her",
          "hin", "auf", "aus", "ein", "mit", "vor", "weg", "bei", "los",
          "ab", "an", "um", "zu", "be", "ent", "er", "ge", "ver", "zer", "emp",
          "miss")
HELPERS = ("meist reflexiv: ", "oft mit Dativ der Person: ", "ohne e: ")
DECLINED = {"nominative", "genitive", "dative", "accusative", "strong",
            "weak", "mixed"}
WORD = re.compile(r"[A-Za-zÄÖÜäöüßéèàç]+(?:-[A-Za-zÄÖÜäöüßéèàç]+)*")


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t"))


# ---------------------------------------------------------------- vocabulary

def build_vocabulary():
    rows = tsv(BUILD / "word-lemmas.tsv")
    lem = {r["lemma"] for r in rows if r["lemma"]}
    vocab = set(CONTRACTIONS)
    own = defaultdict(set)                  # lemma -> its forms
    for r in rows:
        for w in (r["word"], r["lemma"]):
            vocab.update(WORD.findall(w))
    for line in open(BUILD / "items.jsonl"):
        it = json.loads(line)
        if not it["source"].endswith("kaikki") or it["title"] not in lem:
            continue
        d = json.loads(it["text"])
        fs = {f for f, _ in forms.entry_forms(d)}
        verb = d.get("pos") == "verb" and d["word"].endswith("n") \
            and not all(x.get("form_of") for x in d.get("senses", [{}]))
        if verb:
            fs |= set(forms.declined(d["word"] + "d")) | {d["word"] + "d",
                                                         d["word"].capitalize()}
        for f, tags in forms.entry_forms(d):
            if set(tags.split()) & DECLINED:
                continue                    # a form that is declined already
            if verb and "participle" in tags \
                    and " " not in f and f != d["word"]:
                fs |= set(forms.declined(f))
            if d.get("pos") in ("adj", "adv") and (
                    "comparative" in tags or "superlative" in tags) \
                    and " " not in f:
                fs |= set(forms.declined(f.removesuffix("en")
                                         if "superlative" in tags else f))
        for f in fs:
            ws = WORD.findall(f)
            vocab.update(ws)
            own[it["title"]].update(ws)
    for line in open(J / "no-entry-words.jsonl"):
        d = json.loads(line)
        for k in ("word", "lemma", "genitive", "plural"):
            if isinstance(d.get(k), str):
                ws = WORD.findall(d[k])
                vocab.update(ws)
                own[d["lemma"]].update(ws)
        if d.get("pos") == "Adjektiv":
            fs = forms.declined(d["lemma"].removesuffix("e"))
            vocab.update(fs)
            own[d["lemma"]].update(fs)
    (BUILD / "simple-german.txt").write_text("\n".join(sorted(vocab)) + "\n")
    (BUILD / "lemma-forms.json").write_text(json.dumps(
        {k: sorted(v) for k, v in own.items()}, ensure_ascii=False))
    print(len(vocab), "words of simple German")


def vocabulary():
    return set((BUILD / "simple-german.txt").read_text().split()), \
        json.loads((BUILD / "lemma-forms.json").read_text())


def outside(text, vocab):
    """The words of a text that simple German does not hold."""
    bad = []
    for m in WORD.finditer(text):
        w = m.group()
        if w in vocab or (w[0].isupper() and w[0].lower() + w[1:] in vocab):
            continue
        if w not in bad:
            bad.append(w)
    return bad


def fold(w):
    w = w.lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss")):
        w = w.replace(a, b)
    return w


def stem(w):
    w = fold(w)
    for end in ("en", "n", "e"):
        if w.endswith(end) and len(w) - len(end) >= 3:
            w = w[:-len(end)]
            break
    return w


def base(w):
    """The stem without a verb prefix, if at least four letters remain."""
    s = stem(w)
    for p in PREFIX:
        if s.startswith(p) and len(s) - len(p) >= 4:
            return s[len(p):]
    return s


def same_stem(lemma, pos, text):
    out = []
    ls = {stem(x) for x in lemma.split()}
    if pos == "Verb":
        ls.add(base(lemma))
    ls = {x for x in ls if len(x) >= 4}
    fl = fold(lemma)
    for w in WORD.findall(text):
        f, s = fold(w), stem(w)
        if any(x in f for x in ls) or (len(s) >= 4 and s in fl):
            if w not in out:
                out.append(w)
    return out


# ------------------------------------------------------------------- senses

def chosen():
    """The chosen senses in the order of the deck (S3.2)."""
    units = {u["unit"]: u for u in tsv(BUILD / "lexical-units.tsv")}
    title = {(r["unit"], r["sense"]): r["lemma"]
             for r in tsv(BUILD / "unit-senses.tsv")}
    src = {}
    for line in open(BUILD / "source-senses.jsonl"):
        r = json.loads(line)
        src[(r["entry"], r["sense"])] = r
    words = defaultdict(list)
    for r in tsv(J / "wordings.tsv"):
        words[(r["lemma"], r["pos"], r["sense"])].append(
            (LETTER[r["origin"]], r["text"]))
    rows = tsv(J / "sense-choice.tsv")
    grouped = defaultdict(list)
    for r in rows:
        if r["decision"] == "grouped":
            grouped[(r["unit"], r["group"])].append(r["sense"])
    out = []
    for r in rows:
        if r["decision"] != "chosen":
            continue
        u = units[r["unit"]]
        t = title[(r["unit"], r["sense"])]
        out.append({
            "key": f"{t} | {u['pos']} | {r['sense']}",
            "title": t, "sense": r["sense"], "unit": u,
            "n": int(u["n"] or 10**6), "unit_rank": int(r["unit_rank"]),
            "rank": int(r["rank"]),
            "words": words[(t, u["pos"], r["sense"])],
            "grouped": [words[(t, u["pos"], s)] for s in
                        grouped[(r["unit"], r["sense"])]]})
    out.sort(key=lambda c: (c["n"], c["unit"]["lemma"], c["unit_rank"],
                            c["rank"]))
    by = defaultdict(list)
    for c in out:
        by[c["unit"]["lemma"]].append(c)
    for c in out:
        c["others"] = [o for o in by[c["unit"]["lemma"]] if o is not c]
    return out


def first_en(ws):
    for l, t in ws:
        if l == "E":
            return t
    return next((t for l, t in ws if l == "W"), ws[0][1])


def block(c, before=None, probs=()):
    u = c["unit"]
    lines = [f"## {c['key']}",
             f"UNIT: {u['notation']}" + (f"  ({u['paradigm']})"
                                         if u["paradigm"] else ""),
             "SENSE:"]
    show = [w for w in c["words"] if w[0] != "W"][:4]
    show += [w for w in c["words"] if w[0] == "W"][:2]
    lines += [f"  {l} {t[:260]}" for l, t in show]
    if c["grouped"]:
        lines.append("UNDERSTOOD FROM IT: " + "; ".join(
            first_en(g)[:90] for g in c["grouped"][:4]))
    if c["others"]:
        lines.append("OTHER CARDS OF THE LEMMA: " + "; ".join(
            f"{o['unit']['notation']}: {first_en(o['words'])[:70]}"
            for o in c["others"][:8]))
    par = forms.paradigm_dict(u["paradigm"])
    lemma = u["lemma"]
    if u["pos"] == "Adjektiv" and any(
            lemma.endswith(e) and comp == lemma[:-2] + e[1] + "er"
            for e in ("el", "er", "en") for comp in par.get("comparative",
                                                           [])):
        lines.append("NOTE: drops an e when it takes an ending ("
                     + par["comparative"][0] + ")")
    if before:
        lines.append("BEFORE: " + before)
        lines += ["PROBLEM: " + p for p in probs]
    return "\n".join(lines)


# ----------------------------------------------------------------- messages

def prompt():
    WORK.mkdir(parents=True, exist_ok=True)
    ws = [r["word"] for r in tsv(ROOT / "data/word-list/word-list.tsv")]
    extra = sorted({r["lemma"] for r in tsv(BUILD / "word-lemmas.tsv")
                    if r["lemma"]} - set(ws))
    (WORK / "write.md").write_text(
        (ROOT / "code/prompts/definitions-head.md").read_text()
        + ", ".join(ws + extra) + "\n")


def write_messages(n, blocks):
    out = WORK / f"r{n}/msgs"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    k, batch, size = 0, [], 0

    def flush():
        nonlocal k, batch, size
        if batch:
            k += 1
            (out / f"{k:04d}.txt").write_text(
                "\n\n".join(b for _, b in batch) + "\n")
            (out / f"{k:04d}.need").write_text(json.dumps(
                [key for key, _ in batch], ensure_ascii=False))
            batch, size = [], 0

    for key, b in blocks:
        if batch and (len(batch) >= PER or size + len(b) > MAX_CHARS):
            flush()
        batch.append((key, b))
        size += len(b)
    flush()
    print(k, "messages,", len(blocks), "senses")


def read_lines(text, need):
    got = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        p = [x.strip() for x in line.split("\t")]
        p[0] = p[0].removeprefix("## ")
        if len(p) < 4 or p[0] not in need or p[0] in got or not p[1] \
                or not p[2]:
            return None, "line not understood or doubled: " + line[:80]
        got[p[0]] = p[1:4]
    if len(got) != len(need):
        return None, "no line for " + sorted(set(need) - set(got))[0]
    return got, None


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    _, err = read_lines(open(os.environ["AGENT_REPLY"]).read(),
                        json.loads(msg.with_suffix(".need").read_text()))
    if err:
        sys.exit(err)


def latest():
    """{key: (definition, helper, usage, round)}"""
    out = {}
    for d in sorted(WORK.glob("r[0-9]*"), key=lambda p: int(p.name[1:])):
        for f in sorted((d / "msgs").glob("*.txt")):
            rf = d / "out" / f.name
            if not rf.exists():
                continue
            got, err = read_lines(
                rf.read_text(), json.loads(f.with_suffix(".need").read_text()))
            if err:
                sys.exit(f"{rf}: {err}")
            for k, v in got.items():
                out[k] = (*v, d.name)
    return out


def find_problems(cs=None, defs=None):
    """{key: [problem]} and {key: [outside words]}."""
    vocab, own = vocabulary()
    cs = cs or chosen()
    defs = defs or latest()
    probs, out = defaultdict(list), {}
    for c in cs:
        if c["key"] not in defs:
            continue
        d, h, us, _ = defs[c["key"]]
        lemma, pos = c["unit"]["lemma"], c["unit"]["pos"]
        n = len(WORD.findall(d))
        if n > 15:
            probs[c["key"]].append(f"the definition has {n} words; the "
                                   "limit is 15")
        if re.search(r"\d", d):
            probs[c["key"]].append("the definition has a digit")
        mine = {w for w in set(own.get(c["title"], []))
                | set(own.get(lemma, [])) if len(w) > 3} | set(lemma.split())
        used = [w for w in WORD.findall(d) if w in mine
                or w.lower() in {m.lower() for m in mine if len(m) > 3}]
        if used:
            probs[c["key"]].append("the definition uses the word itself: "
                                   + ", ".join(dict.fromkeys(used)))
        st = [w for w in same_stem(lemma, pos, d) if w not in used]
        if st:
            probs[c["key"]].append(
                "is this built on the same stem as the lemma, or does it "
                "contain it? " + ", ".join(st))
        bad = outside(d, vocab)
        if us != "-":
            pre = next((x for x in HELPERS if us.startswith(x)), None)
            if not pre:
                probs[c["key"]].append("the usage helper does not have one "
                                       "of the three forms")
            else:
                ub = [w for w in outside(us[len(pre):], vocab)
                      if w not in mine]
                if ub:
                    probs[c["key"]].append("the usage helper has words that "
                                           "are not in the list: "
                                           + ", ".join(ub))
        if bad:
            probs[c["key"]].append("words that are not in the list: "
                                   + ", ".join(bad))
        out[c["key"]] = (bad, st)
    ep = BUILD / "definition-extra-problems.tsv"
    if ep.exists():                 # findings of code/definition_checks.py
        for r in tsv(ep):
            if r["key"] in defs and defs[r["key"]][0] == r["definition"]:
                probs[r["key"]].append(r["problem"])
    return probs, out


def messages(n):
    cs = chosen()
    if n == 1:
        write_messages(1, [(c["key"], block(c)) for c in cs])
        return
    defs = latest()
    probs, _ = find_problems(cs, defs)
    blocks = []
    for c in cs:
        if probs.get(c["key"]):
            d = defs[c["key"]]
            blocks.append((c["key"], block(c, "\t".join(d[:3]),
                                           probs[c["key"]])))
    write_messages(n, blocks)


def problems():
    cs = chosen()
    defs = latest()
    probs, _ = find_problems(cs, defs)
    with open(BUILD / "definition-problems.tsv", "w") as f:
        f.write("key\tround\tdefinition\tproblem\n")
        for k, ps in probs.items():
            for p in ps:
                f.write("\t".join([k, defs[k][3], defs[k][0], p]) + "\n")
    kinds = defaultdict(int)
    for ps in probs.values():
        for p in ps:
            kinds[p.split(":")[0].split("?")[0][:40]] += 1
    print(len(defs), "of", len(cs), "senses have a line;", len(probs),
          "have a problem:", dict(kinds))


def own_problem(c, d, own):
    """Whether definition d holds the lemma of c or a word on its stem."""
    lemma, pos = c["unit"]["lemma"], c["unit"]["pos"]
    mine = {w for w in set(own.get(c["title"], []))
            | set(own.get(lemma, [])) if len(w) > 3} | set(lemma.split())
    low = {m.lower() for m in mine if len(m) > 3}
    return any(w in mine or w.lower() in low for w in WORD.findall(d)) \
        or bool(same_stem(lemma, pos, d))


def synonym_groups(cs, defs, own):
    """{key: (number, shared definition)} and the rows of the table."""
    sp = J / "synonyms.tsv"
    if not sp.exists():
        return {}, []
    by = {c["key"]: c for c in cs if c["key"] in defs}
    edge = defaultdict(set)
    for r in tsv(sp):
        a, b = r["a"], r["b"]
        if r["verdict"] == "synonym" and a in by and b in by \
                and by[a]["unit"]["lemma"] != by[b]["unit"]["lemma"]:
            edge[a].add(b)
            edge[b].add(a)
    wp = J / "synonym-shared-definitions.tsv"   # code/shared_definitions.py
    written = {r["members"]: r["definition"] for r in tsv(wp)} \
        if wp.exists() else {}
    groups, of = {}, {}
    for k in by:                            # the order of the deck
        if k in of or not edge[k]:
            continue
        for g in dict.fromkeys(of[o] for o in by if o in edge[k]
                               and o in of):
            if all(m in edge[k] for m in groups[g]):
                groups[g].append(k)
                of[k] = g
                break
        else:
            groups[k] = [k]
            of[k] = k
    out, rows = {}, []
    g = 0
    for members in groups.values():
        if len(members) < 2:
            continue
        g += 1
        shared = next((d for d in [written.get(" ;; ".join(members), "")]
                       + [defs[k][0] for k in members] if d and not any(
            own_problem(by[m], d, own) for m in members)), "")
        for n, k in enumerate(members, 1):
            if shared:
                out[k] = (str(n), shared)
            rows.append("\t".join([str(g), k, str(n) if shared else "",
                                   defs[k][0], shared]))
    return out, rows


def collect():
    cs = chosen()
    defs = latest()
    probs, det = find_problems(cs, defs)
    syn, syn_rows = synonym_groups(cs, defs, vocabulary()[1])
    out = ["unit\tlemma\tpattern\tsense\tunit_rank\trank\tdefinition"
           "\tsynonym_number\thelper\tusage\tround\topen_problems"]
    exc = ["lemma\tsense\tword\tdefinition"]
    for c in cs:
        if c["key"] not in defs:
            continue
        d, h, us, rnd = defs[c["key"]]
        number, d = syn.get(c["key"], ("", d))
        u = c["unit"]
        out.append("\t".join([
            u["unit"], u["lemma"], u["pattern"], c["sense"],
            str(c["unit_rank"]), str(c["rank"]), d, number, h,
            "" if us == "-" else us, rnd,
            " ;; ".join(p for p in probs.get(c["key"], [])
                        if not p.startswith("words that are not"))]))
        for w in det[c["key"]][0]:
            exc.append("\t".join([u["lemma"], c["sense"], w, d]))
    (J / "definitions.tsv").write_text("\n".join(out) + "\n")
    (J / "exceptions.tsv").write_text("\n".join(exc) + "\n")
    (J / "synonym-groups.tsv").write_text("\n".join(
        ["group\tkey\tsynonym_number\tdefinition\tshared_definition"]
        + syn_rows) + "\n")
    print(len(out) - 1, "definitions,", len(exc) - 1, "exceptions,",
          len({r.split("\t")[0] for r in syn_rows}), "groups of synonyms,",
          len(syn), "senses with a shared definition")


if __name__ == "__main__":
    cmd = sys.argv[1:] or [""]
    if cmd[0] == "messages":
        messages(int(cmd[1]))
    else:
        fn = {"vocabulary": build_vocabulary, "prompt": prompt,
              "validate": validate, "problems": problems,
              "collect": collect}.get(cmd[0])
        if not fn:
            sys.exit(__doc__)
        fn()
