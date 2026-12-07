#!/usr/bin/env python3
"""D4: the source senses of every lemma, and the upper lines among them.

Usage: source_senses.py table          -> build/source-senses.jsonl
       source_senses.py upper-messages -> build/work/upper-lines/msgs/
       source_senses.py upper-collect  -> judgements/upper-lines.tsv

`table` lists every definition of every kaikki entry that is titled with a
lemma (build/word-lemmas.tsv) and has a part of speech (code/pos_map.py),
and the senses of the words without entry (judgements/no-entry-words.jsonl).
One object per definition: `id` (`<item>/<position in the entry>`), `lemma`,
`pos`, `source`, `entry`, `sense`, `index` (the source's own number), `text`,
`labels`, `examples` (at most two), `upper` (the id of the definition it is
nested under), `kind`:
  sense    a source sense
  heading  not a source sense: a line that only heads the lines below it
  upper    a definition with definitions nested under it, until
           judgements/upper-lines.tsv decides it: `heading`, `sense`, or
           `only` (the upper line is the source sense, and its lower lines
           are notes on its use: they get the kind `note` and their texts
           become labels of the upper line)
A lower line carries the text of its heading in `heading`. The English
extract gives an upper line as the first part of the `glosses` of its lower
lines; where it has no line of its own, one is made (`sense` 0.k).

`upper-messages` packs ten upper lines with their lower lines into a message
(prompt: code/prompts/upper-lines.md).
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pos_map  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/upper-lines"
GRAMMAR = {"masculine", "feminine", "neuter", "strong", "weak", "mixed",
           "proper-noun", "class-1", "class-2", "class-3", "class-4",
           "class-5", "class-6", "class-7", "irregular", "preterite-present"}


def lemmas():
    return {r["lemma"] for r in csv.DictReader(
        open(BUILD / "word-lemmas.tsv"), delimiter="\t")
        if r["status"] in ("own", "form")}


def labels(s):
    out = [t for t in s.get("tags", []) + s.get("raw_tags", [])
           + s.get("topics", []) if t not in GRAMMAR]
    if s.get("qualifier"):
        out.append(s["qualifier"])
    return out


def examples(s):
    return [e["text"][:200] for e in s.get("examples", [])
            if e.get("text")][:2]


def entry_rows(item, src, d, pos):
    rows = []
    base = {"lemma": d["word"], "pos": pos, "source": src, "entry": item}
    senses = [(i + 1, s) for i, s in enumerate(d.get("senses", []))
              if s.get("glosses") and not s.get("form_of")
              and "form-of" not in s.get("tags", [])]

    def row(n, s, text, **more):
        r = dict(base, id=f"{item}/{n}", sense=str(n),
                 index=s.get("sense_index", ""), text=text,
                 labels=labels(s), examples=examples(s), kind="sense")
        r.update(more)
        rows.append(r)
        return r

    if src == "de":
        group = None
        by_index = {}
        for n, s in senses:
            text = s["glosses"][-1]
            idx = s.get("sense_index", "")
            if not idx and text.rstrip().endswith(":"):
                group = row(n, s, text, kind="heading")
                continue
            r = row(n, s, text)
            if group:
                r["heading"] = group["text"]
            by_index[idx] = r
            m = re.match(r"^(\d+)[a-z]$", idx)
            if m and m.group(1) in by_index:
                up = by_index[m.group(1)]
                up["kind"] = "upper"
                r["upper"] = up["id"]
    else:
        own = {}
        for n, s in senses:
            path = tuple(s["glosses"])
            text = (s.get("raw_glosses") or s["glosses"])[-1]
            own[path] = row(n, s, text)
        made = 0
        for n, s in senses:
            path = tuple(s["glosses"])
            for k in range(1, len(path)):
                up = path[:k]
                if up not in own:
                    made += 1
                    own[up] = dict(base, id=f"{item}/0.{made}",
                                   sense=f"0.{made}", index="", text=up[-1],
                                   labels=[], examples=[], kind="upper")
                    rows.append(own[up])
            if len(path) > 1:
                own[path[:-1]]["kind"] = "upper"
                own[path]["upper"] = own[path[:-1]]["id"]
    return rows


def table():
    want = lemmas()
    decided = {}
    up = ROOT / "judgements/upper-lines.tsv"
    if up.exists():
        decided = {r["id"]: r["decision"] for r in csv.DictReader(
            open(up), delimiter="\t")}
    rows = []
    for line in open(BUILD / "items.jsonl"):
        it = json.loads(line)
        if not it["source"].endswith("kaikki") or it["title"] not in want:
            continue
        src = it["source"][:2]
        d = json.loads(it["text"])
        pos = pos_map.pos(src, d)
        if pos != "-":
            rows += entry_rows(it["item"], src, d, pos)
    for line in open(ROOT / "judgements/no-entry-words.jsonl"):
        d = json.loads(line)
        for n, s in enumerate(d["senses"], 1):
            for lang in ("de", "en"):
                rows.append({
                    "lemma": d["lemma"], "pos": d["pos"], "source": "written",
                    "entry": "written:" + d["word"], "sense": f"{n}.{lang}",
                    "id": f"written:{d['word']}/{n}.{lang}", "index": "",
                    "text": s[lang], "labels": [], "examples": [],
                    "kind": "sense"})
    by_id = {r["id"]: r for r in rows}
    for r in rows:
        if r["kind"] == "upper" and r["id"] in decided:
            r["kind"] = decided[r["id"]]
            if r["kind"] == "only":
                r["kind"] = "sense"
                for x in rows:
                    if x.get("upper") == r["id"]:
                        x["kind"] = "note"
                        r["labels"] = r["labels"] + [x["text"]]
    for r in rows:
        u = by_id.get(r.get("upper"))
        if u is not None and u["kind"] == "heading":
            r["heading"] = u["text"]
    with open(BUILD / "source-senses.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    c = defaultdict(int)
    for r in rows:
        c[r["kind"]] += 1
    print(dict(c), len({(r["lemma"], r["pos"]) for r in rows}),
          "pairs of lemma and part of speech")
    return rows


def upper_messages():
    rows = [json.loads(x) for x in open(BUILD / "source-senses.jsonl")]
    low = defaultdict(list)
    for r in rows:
        if r.get("upper"):
            low[r["upper"]].append(r)
    ups = [r for r in rows if r["id"] in low]
    out = WORK / "msgs"
    out.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(ups), 10):
        part = ups[i:i + 10]
        text = []
        for u in part:
            lab = f" {{{', '.join(u['labels'])}}}" if u["labels"] else ""
            b = [f"### {u['id']}  ({u['lemma']}, {u['pos']})",
                 f"Upper line: {u['text']}{lab}"]
            if u["examples"]:
                b.append("  examples of the upper line: "
                         + " | ".join(u["examples"]))
            elif u["sense"].startswith("0."):
                b.append("  (the upper line has no examples of its own)")
            b.append("Lower lines:")
            for x in low[u["id"]]:
                b.append(f"- {x['text']}")
            text.append("\n".join(b))
        name = f"{i // 10 + 1:03d}"
        (out / f"{name}.txt").write_text("\n\n".join(text) + "\n")
        (out / f"{name}.items").write_text(
            "\n".join(u["id"] for u in part) + "\n")
    print(len(ups), "upper lines")


def upper_collect():
    rows = {}
    for line in open(BUILD / "source-senses.jsonl"):
        r = json.loads(line)
        rows[r["id"]] = r
    out = ["id\tlemma\tpos\ttext\tdecision\treason"]
    for f in sorted((WORK / "out").glob("*.txt")):
        for line in f.read_text().splitlines():
            p = [x.strip() for x in line.split("\t")]
            if len(p) >= 3 and p[0] in rows:
                if p[1] not in ("heading", "sense", "only"):
                    sys.exit("decision not understood: " + line)
                r = rows[p[0]]
                out.append("\t".join([p[0], r["lemma"], r["pos"], r["text"],
                                      p[1], p[2]]))
    (ROOT / "judgements/upper-lines.tsv").write_text("\n".join(out) + "\n")
    print(len(out) - 1, "rows")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = {"table": table, "upper-messages": upper_messages,
          "upper-collect": upper_collect}.get(cmd)
    if not fn:
        sys.exit(__doc__)
    fn()
