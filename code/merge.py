#!/usr/bin/env python3
"""D4: merge the source senses of a lemma into senses (S9.2, step 1).

Usage: merge.py messages [POS ...]  -> build/work/merge/msgs/
       merge.py validate            (for run_agents.py --check)
       merge.py check-messages      -> build/work/merge/check-msgs/
       merge.py check-validate      (for run_agents.py --check)
       merge.py decide-messages     -> build/work/merge/decide-msgs/
       merge.py collect             -> judgements/wordings.tsv,
                                       judgements/merge-check.tsv

`messages` packs the source senses (build/source-senses.jsonl, kind `sense`)
of the lemmas of the parts of speech in scope (S4.2), or of the ones named,
into messages of at most 7,000 characters or 12 lemmas. Each definition gets
a label within its lemma: D for the German Wiktionary, E for the English
one, W for a word without entry. A worker divides the definitions of each
lemma into senses and writes English wordings where a sense has fewer than
two (prompt: code/prompts/merge.md). A second worker is given the same
message with that division and reports what it finds wrong
(code/prompts/merge-check.md). Every lemma with an objection goes to a
third worker at high effort, which is given the definitions, the division
and the objections, and writes the division that holds
(code/prompts/merge-decide.md; the replies are validated with `validate`).
`collect` writes one row per wording: the source senses of each sense, and
the English wordings written for it (`origin` `written-new`).
"""
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/merge"
IN_SCOPE = ("Verb", "Substantiv", "Adjektiv", "Adverb", "Numerale",
            "Interjektion", "Eigenname")
LETTER = {"de": "D", "en": "E", "written": "W"}
MAX_CHARS, MAX_PAIRS = 7000, 12


def pairs(poses=IN_SCOPE):
    """[(lemma, pos, [(label, row)])] in the order of the table."""
    g = defaultdict(list)
    for line in open(BUILD / "source-senses.jsonl"):
        r = json.loads(line)
        if r["kind"] == "sense" and r["pos"] in poses:
            g[(r["lemma"], r["pos"])].append(r)
    out = []
    for (lemma, pos), rows in g.items():
        n = defaultdict(int)
        lab = []
        for r in rows:
            n[r["source"]] += 1
            lab.append((f"{LETTER[r['source']]}{n[r['source']]}", r))
        out.append((lemma, pos, lab))
    return out


def english(label, row):
    return label[0] == "E" or (label[0] == "W" and row["id"].endswith(".en"))


def block(lemma, pos, lab):
    lines = [f"## {lemma} | {pos}"]
    for label, r in lab:
        t = f"{label} "
        if r["index"]:
            t += f"[{r['index']}] "
        if r.get("heading"):
            t += f"(under the heading “{r['heading'][:80]}”) "
        t += r["text"][:320]
        if r["labels"]:
            t += "  {" + ", ".join(x[:60] for x in r["labels"][:6]) + "}"
        if r["examples"]:
            t += "  ex: " + r["examples"][0][:140]
        lines.append(t)
    return "\n".join(lines)


def messages(poses):
    out = WORK / "msgs"
    out.mkdir(parents=True, exist_ok=True)
    batch, size, n = [], 0, 0

    def flush():
        nonlocal batch, size, n
        if not batch:
            return
        n += 1
        (out / f"{n:04d}.txt").write_text(
            "\n\n".join(b for b, _ in batch) + "\n")
        (out / f"{n:04d}.need").write_text(json.dumps(
            [nd for _, nd in batch], ensure_ascii=False))
        batch, size = [], 0

    for lemma, pos, lab in pairs(poses):
        b = block(lemma, pos, lab)
        need = {"key": f"{lemma} | {pos}",
                "labels": [x for x, _ in lab],
                "english": [x for x, r in lab if english(x, r)]}
        if batch and (size + len(b) > MAX_CHARS or len(batch) >= MAX_PAIRS):
            flush()
        batch.append((b, need))
        size += len(b)
    flush()
    print(n, "messages")


def parse(reply, need):
    """{key: [(number, [labels], [written])]}, or an error text."""
    want = {nd["key"]: nd for nd in need}
    got = defaultdict(list)
    for line in reply.splitlines():
        p = [x.strip() for x in line.split("\t")]
        if len(p) < 4:
            if line.strip():
                return None, "line not understood: " + line[:80]
            continue
        p[0] = p[0].removeprefix("## ")
        if p[0] not in want:
            return None, "unknown block: " + p[0][:60]
        labs = [x for x in re.split(r"[ ,]+", p[2]) if x]
        written = [] if p[3] in ("-", "") else \
            [x.strip() for x in p[3].split(" | ") if x.strip()]
        got[p[0]].append((p[1], labs, written))
    for key, nd in want.items():
        seen = [x for _, labs, _ in got[key] for x in labs]
        if sorted(seen) != sorted(nd["labels"]):
            return None, f"{key}: definitions missing, doubled or unknown"
        for num, labs, written in got[key]:
            en = sum(1 for x in labs if x in nd["english"]) + len(written)
            if en < 2:
                return None, f"{key}: sense {num} has fewer than two " \
                    "English wordings"
    return got, None


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    need = json.loads(msg.with_suffix(".need").read_text())
    _, err = parse(open(os.environ["AGENT_REPLY"]).read(), need)
    if err:
        sys.exit(err)


def blocks_of(text):
    """{key: block text} of a message."""
    out = {}
    for b in re.split(r"\n\n(?=## )", text.strip()):
        out[b.split("\n")[0][3:]] = b
    return out


def check_messages():
    out = WORK / "check-msgs"
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted((WORK / "msgs").glob("*.txt")):
        reply = (WORK / "out" / f.name).read_text().strip()
        (out / f.name).write_text(
            f.read_text() + "\n---- DIVISION ----\n" + reply + "\n")
        need = json.loads(f.with_suffix(".need").read_text())
        (out / f.with_suffix(".items").name).write_text(
            "\n".join(nd["key"] for nd in need) + "\n")


def check_validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    want = [x.strip() for x in open(msg.with_suffix(".items")) if x.strip()]
    seen = set()
    for line in open(os.environ["AGENT_REPLY"]).read().splitlines():
        p = [x.strip() for x in line.split("\t")]
        if len(p) >= 4 and p[1] in ("ok", "merge", "split", "wording"):
            seen.add(p[0])
        elif line.strip():
            sys.exit("line not understood: " + line[:80])
    miss = [w for w in want if w not in seen]
    if miss:
        sys.exit("no line for: " + ", ".join(miss[:5]))


def objections():
    """{key: [(kind, where, why)]} from the replies of the check."""
    out = defaultdict(list)
    for f in sorted((WORK / "check-out").glob("*.txt")):
        for line in f.read_text().splitlines():
            p = [x.strip() for x in line.split("\t")]
            if len(p) >= 4 and p[1] in ("merge", "split", "wording"):
                out[p[0]].append((p[1], p[2], p[3]))
    return out


def decide_messages():
    obj = objections()
    out = WORK / "decide-msgs"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    batch, n = [], 0

    def flush():
        nonlocal batch, n
        if batch:
            n += 1
            (out / f"{n:04d}.txt").write_text(
                "\n\n".join(b for b, _ in batch) + "\n")
            (out / f"{n:04d}.need").write_text(json.dumps(
                [nd for _, nd in batch], ensure_ascii=False))
            batch = []

    for f in sorted((WORK / "msgs").glob("*.txt")):
        need = {nd["key"]: nd for nd in
                json.loads(f.with_suffix(".need").read_text())}
        blocks = blocks_of(f.read_text())
        div = defaultdict(list)
        for line in (WORK / "out" / f.name).read_text().splitlines():
            p = line.split("\t")
            if len(p) >= 4:
                div[p[0].strip()].append("\t".join(x.strip() for x in p[1:4]))
        for key in need:
            if key in obj:
                b = blocks[key] + "\nDIVISION:\n" + "\n".join(div[key]) \
                    + "\nOBJECTIONS:\n" + "\n".join(
                        "\t".join(o) for o in obj[key])
                batch.append((b, need[key]))
                if len(batch) >= 6:
                    flush()
    flush()
    print(sum(len(v) for v in obj.values()), "objections in", len(obj),
          "blocks;", n, "messages")


def collect():
    rows = {}
    for lemma, pos, lab in pairs(ALL):
        rows[f"{lemma} | {pos}"] = dict(lab)
    final, first = {}, {}
    for d, target in (("out", first), ("decide-out", final)):
        src = "msgs" if d == "out" else "decide-msgs"
        for f in sorted((WORK / src).glob("*.txt")):
            rf = WORK / d / f.name
            if not rf.exists():
                continue
            need = json.loads(f.with_suffix(".need").read_text())
            got, err = parse(rf.read_text(), need)
            if err:
                sys.exit(f"{rf}: {err}")
            target.update(got)
    obj = objections()
    out = ["lemma\tpos\tsense\torigin\tentry\tsource_sense\ttext"]
    for key, senses in first.items():
        senses = final.get(key, senses)
        lemma, pos = key.split(" | ")
        for k, (_, labs, written) in enumerate(senses, 1):
            for x in labs:
                r = rows[key][x]
                out.append("\t".join([lemma, pos, str(k), r["source"],
                                      r["entry"], r["sense"],
                                      " ".join(r["text"].split())]))
            for w in written:
                out.append("\t".join([lemma, pos, str(k), "written-new", "",
                                      "", w]))
    (ROOT / "judgements/wordings.tsv").write_text("\n".join(out) + "\n")
    chk = ["lemma\tpos\tobjection\twhere\twhy\tdecided"]
    for key, os_ in sorted(obj.items()):
        lemma, pos = key.split(" | ")
        same = key in final and \
            [sorted(l) for _, l, _ in final[key]] == \
            [sorted(l) for _, l, _ in first[key]]
        for kind, where, why in os_:
            chk.append("\t".join([
                lemma, pos, kind, where, why,
                "no decision yet" if key not in final else
                "division unchanged" if same else "division changed"]))
    (ROOT / "judgements/merge-check.tsv").write_text("\n".join(chk) + "\n")
    print(len(first), "blocks,", len(out) - 1, "wordings,",
          len(final), "blocks decided after an objection")


ALL = IN_SCOPE + ("Präposition", "Konjunktion", "Subjunktion", "Artikel",
                  "Pronomen", "Partikel")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "messages":
        messages(tuple(sys.argv[2:]) or IN_SCOPE)
    else:
        fn = {"validate": validate, "check-messages": check_messages,
              "check-validate": check_validate,
              "decide-messages": decide_messages,
              "collect": collect}.get(cmd)
        if not fn:
            sys.exit(__doc__)
        fn()
