#!/usr/bin/env python3
"""Mechanical check of the kaikki half of the parse: every value of a kaikki
line, outside the keys left out on purpose, must be in what was parsed from
it, as often as in the line. Written without using the parser's own code.
Writes build/kaikki-verify.tsv (item, missing values) and prints the totals."""
import json
from collections import Counter
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1] / "build"
LEFT_OUT = {"_dis", "_dis1", "ogg_url", "mp3_url", "wav_url", "oga_url",
            "flac_url", "opus_url", "bold_text_offsets",
            "bold_translation_offsets", "bold_literal_offsets", "links",
            "etymology_links", "ref", "lang", "lang_code"}


def leaves(x, path, acc, source):
    if isinstance(x, dict):
        for k, v in x.items():
            if source and k in LEFT_OUT:
                continue
            if source and k == "translations":
                v = [t for t in v if t.get("lang_code") == "en"]
            if source and k == "categories":
                v = [c["name"] if isinstance(c, dict) else c for c in v]
            if source and k == "english" and x.get("translation") == v:
                continue
            leaves(v, path + (k,), acc, source)
    elif isinstance(x, list):
        for v in x:
            leaves(v, path, acc, source)
    else:
        acc[(path, json.dumps(x, ensure_ascii=False))] += 1


parsed = {}
for line in open(BUILD / "parsed.jsonl"):
    p = json.loads(line)
    if p["source"].endswith("kaikki"):
        parsed[p["item"]] = p["entries"]
n = bad = values = 0
with open(BUILD / "kaikki-verify.tsv", "w") as out:
    out.write("item\tmissing\n")
    for line in open(BUILD / "items.jsonl"):
        it = json.loads(line)
        if not it["source"].endswith("kaikki"):
            continue
        n += 1
        a, b = Counter(), Counter()
        leaves(json.loads(it["text"]), (), a, True)
        for e in parsed[it["item"]]:
            leaves(e, (), b, False)
        values += sum(a.values())
        miss = a - b
        extra = b - a
        if miss or extra:
            bad += 1
            out.write(f"{it['item']}\t{dict(list(miss.items())[:5])}\t"
                      f"{dict(list(extra.items())[:5])}\n")
print(f"kaikki items {n}, values compared {values}, items with a "
      f"difference {bad}")
