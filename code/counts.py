#!/usr/bin/env python3
"""The counts that the open decisions list under "See first", as far as they
can be made from the selection and the parse. Writes build/counts.md."""
import csv
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
out = []


def w(*a):
    out.append(" ".join(str(x) for x in a))


words = [r["word"] for r in csv.DictReader(
    open(ROOT / "data/word-list/word-list.tsv"), delimiter="\t")]
wset = set(words)
parsed = [json.loads(line) for line in open(BUILD / "parsed.jsonl")]
sel = {}
for line in open(BUILD / "items.jsonl"):
    it = json.loads(line)
    sel[it["item"]] = it["words"]
    del it

# ---- parts of speech
w("# Counts\n\n## part-of-speech tags in the selected items\n")
pos = defaultdict(Counter)
ex = defaultdict(list)
for p in parsed:
    for e in p["entries"]:
        if p["source"] == "de-kaikki":
            k = f"{e['pos']} / {e.get('pos_title')}"
        elif p["source"] == "en-kaikki":
            k = e["pos"]
        elif p["source"] == "de-raw":
            k = " + ".join(e["pos"]) or "(none: " + e["page_heading"][-30:] + ")"
            if p["title"].startswith("Flexion:"):
                k = "(Flexion page)"
        else:
            k = str(e["pos"])
        pos[p["source"]][k] += 1
        if len(ex[(p["source"], k)]) < 3:
            ex[(p["source"], k)].append(p["title"])
for s in pos:
    w(f"\n### {s}\n\n| tag | entries | examples |\n|---|---|---|")
    for k, c in pos[s].most_common():
        w(f"| {k} | {c} | {', '.join(ex[(s, k)])} |")

# ---- mentions
w("\n## mentions\n")
rows = list(csv.DictReader(open(BUILD / "mentions.tsv"), delimiter="\t"))
w(f"Rows of `mentions.tsv`: {len(rows):,}.\n")
f = Counter(r["field"] for r in rows)
w("| field | rows |\n|---|---|")
for k, c in f.most_common():
    w(f"| {k} | {c:,} |")
for kind in ("counterpart", "variant", "abbreviation", "derived"):
    rs = [r for r in rows if r["field"] == f"forms:{kind}"]
    pairs = {(r["word"], r["title"]) for r in rs}
    both = {(a, b) for a, b in pairs if b in wset}
    w(f"\n`forms:{kind}`: {len(rs)} rows, {len(pairs)} pairs of word and "
      f"entry in either source; in {len(both)} of them the entry is itself a "
      f"list word. Examples: "
      + ", ".join(f"{b} lists {a}" for a, b in sorted(pairs)[:8]) + ".")

# ---- nesting
w("\n## nested definitions\n")


def en_raw_nested(senses, depth=1):
    n = 0
    for s in senses:
        if s.get("subsenses"):
            n += 1 + en_raw_nested(s["subsenses"], depth + 1)
    return n


nest = defaultdict(lambda: [0, 0, 0, []])  # entries, entries nested, senses
for p in parsed:
    for e in p["entries"]:
        s = p["source"]
        n = 0
        total = 0
        if s.endswith("kaikki"):
            for se in e.get("senses", []):
                total += 1
                if len(se.get("glosses", [])) > 1:
                    n += 1
        elif s == "de-raw":
            for ln in e.get("blocks", {}).get("Bedeutungen", []):
                if "index" in ln:
                    total += 1
                    if ln.get("depth", 1) > 1 or re.search(
                            r"\d[a-z]", ln["index"]):
                        n += 1
        else:
            total = len(e.get("senses", []))
            n = en_raw_nested(e.get("senses", []))
        t = nest[s]
        t[0] += 1
        t[2] += total
        if n:
            t[1] += 1
            if len(t[3]) < 10:
                t[3].append(p["title"])
w("| source | entries | entries with nesting | definitions (top level for "
  "en-raw) | ten examples |\n|---|---|---|---|---|")
for s, t in nest.items():
    w(f"| {s} | {t[0]:,} | {t[1]:,} | {t[2]:,} | {', '.join(t[3])} |")

# ---- words with no entry
w("\n## words with no entry\n")
c = json.load(open(BUILD / "selection-counts.json"))
for k in ("words without any item", "words without de item",
          "words without en item"):
    w(f"- {k} ({len(c[k])}): " + ", ".join(f"`{x}`" for x in c[k]))

# ---- line against page
w("\n## kaikki line against raw page (entries and definitions)\n")
ent = defaultdict(lambda: defaultdict(int))
sen = defaultdict(lambda: defaultdict(int))
for p in parsed:
    if p["title"].startswith("Flexion:"):
        continue
    for e in p["entries"]:
        s = p["source"]
        ent[p["title"]][s] += 1
        if s.endswith("kaikki"):
            sen[p["title"]][s] += len(e.get("senses", []))
        elif s == "de-raw":
            idx = [ln for ln in e.get("blocks", {}).get("Bedeutungen", [])
                   if "index" in ln]
            gm = [ln for ln in e.get("blocks", {}).get(
                "Grammatische Merkmale", []) if ln.get("text")]
            sen[p["title"]][s] += len(idx) or len(gm)
        else:
            def cnt(ss):
                return sum(1 + cnt(x.get("subsenses", [])) for x in ss)
            sen[p["title"]][s] += cnt(e.get("senses", []))
for lang in ("de", "en"):
    a, b = f"{lang}-kaikki", f"{lang}-raw"
    titles = [t for t in ent if a in ent[t] and b in ent[t]]
    de = [t for t in titles if ent[t][a] != ent[t][b]]
    ds = [t for t in titles if sen[t][a] != sen[t][b]]
    w(f"- {lang}: {len(titles):,} titles in both files; number of entries "
      f"differs for {len(de)} ({', '.join(de[:10])}); number of definitions "
      f"differs for {len(ds)} ("
      + ", ".join(f"{t} {sen[t][a]}/{sen[t][b]}" for t in ds[:10]) + ").")
only = Counter()
for t in ent:
    for lang in ("de", "en"):
        a, b = f"{lang}-kaikki", f"{lang}-raw"
        if (a in ent[t]) != (b in ent[t]):
            only[(a if a in ent[t] else b) + " only"] += 1
w(f"- titles in one file of a source only: {dict(only)}")

# ---- division into entries
w("\n## do the two sources divide a title into entries the same way\n")
kp = defaultdict(lambda: defaultdict(Counter))
MAP = {"noun": "noun", "verb": "verb", "adj": "adj", "adv": "adv",
       "name": "name"}
for p in parsed:
    if not p["source"].endswith("kaikki"):
        continue
    for e in p["entries"]:
        if any("form_of" in s for s in e.get("senses", [])) and all(
                "form_of" in s or "alt_of" in s for s in e.get("senses", [])):
            continue
        kp[p["title"]][p["source"]][e["pos"]] += 1
same = diff = 0
multi = []
for t, d in kp.items():
    if len(d) < 2:
        continue
    for pos_ in ("noun", "verb", "adj", "adv"):
        a, b = d["de-kaikki"][pos_], d["en-kaikki"][pos_]
        if a and b:
            if a == b:
                same += 1
            else:
                diff += 1
                multi.append(f"{t} ({pos_}: {a} German, {b} English)")
w(f"Titles and parts of speech (noun, verb, adj, adv; entries that are only "
  f"forms left out) present in both extracts: {same + diff:,}. Same number "
  f"of entries: {same:,}. Different: {diff}. The first 40: "
  + "; ".join(multi[:40]) + ".")

# ---- pattern fields
w("\n## structured fields for the pattern (verbs)\n")
tagc = Counter()
tot = Counter()
for p in parsed:
    for e in p["entries"]:
        s = p["source"]
        if s.endswith("kaikki") and e.get("pos") == "verb":
            for se in e.get("senses", []):
                if "form_of" in se:
                    continue
                tot[s] += 1
                tags = set(se.get("tags", [])) | set(se.get("raw_tags", []))
                for k in ("transitive", "intransitive", "reflexive",
                          "impersonal", "ditransitive"):
                    if k in tags:
                        tagc[(s, k)] += 1
                if tags & {"transitive", "intransitive", "reflexive",
                           "impersonal", "ditransitive", "auxiliary",
                           "modal", "copulative"}:
                    tagc[(s, "any of these")] += 1
                txt = json.dumps(se, ensure_ascii=False)
                if re.search(r"\[with |\+ (?:accusative|dative|genitive)|"
                             r"mit (?:Dativ|Akkusativ|Genitiv)", txt):
                    tagc[(s, "case or preposition note in the gloss")] += 1
        elif s == "en-raw" and e.get("pos") == "Verb":
            def walk(ss):
                for x in ss:
                    yield x
                    yield from walk(x.get("subsenses", []))
            for se in walk(e.get("senses", [])):
                tot[s] += 1
                names = {t["name"] for t in se.get("templates", [])}
                if "+obj" in names or "+preo" in names:
                    tagc[(s, "template +obj / +preo")] += 1
                if set(se.get("labels", [])) & {"transitive", "intransitive",
                                                "reflexive", "impersonal",
                                                "ditransitive"}:
                    tagc[(s, "transitivity or reflexivity label")] += 1
        elif s == "de-raw" and "Verb" in e.get("pos", []):
            for ln in e.get("blocks", {}).get("Bedeutungen", []):
                if "index" not in ln:
                    continue
                tot[s] += 1
                labs = " ".join(ln.get("labels", []))
                if re.search(r"trans\.|intrans\.|refl\.|reflexiv|unpers", labs):
                    tagc[(s, "transitivity or reflexivity label")] += 1
                if re.search(r"Prä=|Kas=|Dativ|Akkusativ|Genitiv", labs):
                    tagc[(s, "case or preposition in the label")] += 1
w("| source | verb definitions | with | count | share |\n|---|---|---|---|---|")
for (s, k), c2 in sorted(tagc.items()):
    w(f"| {s} | {tot[s]:,} | {k} | {c2:,} | {100 * c2 / tot[s]:.0f}% |")

# ---- sizes
w("\n## sizes of the files of D3\n")
for name in ("items.jsonl", "mentions.tsv", "parsed.jsonl", "word-info.jsonl"):
    w(f"- `build/{name}`: {os.path.getsize(BUILD / name) / 1e6:.1f} MB")

(BUILD / "counts.md").write_text("\n".join(out) + "\n")
print("\n".join(out)[:200])
