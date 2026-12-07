#!/usr/bin/env python3
"""D3.3: write the worker messages of one check round.

Usage: make_check.py ROUND [--sample K] [--sources de-raw,en-raw]

Writes build/check/roundR/msgs/<id>.txt, each with one or more items and what was
parsed from them, and build/check/roundR/msgs/<id>.items with the item ids, one per
line. Items are packed in file order, per source, up to LIMIT characters per
message, so that a prompt stays far below 100,000 tokens. With --sample K only
K messages per source are written, spread evenly over the source (the trial).
With --sources only the items of those sources are written.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
LIMIT = 100_000      # characters of item + parsed per message
ALONE = 330_000      # an item above this is not checked by a worker


def item_text(item):
    """What the worker sees of an item. Of a kaikki line the translations
    into other languages than English are cut: they are 38% of the German
    extract and are left out by key, not by judgement."""
    if item["source"].endswith("kaikki"):
        d = json.loads(item["text"])
        if "translations" in d:
            d["translations"] = [t for t in d["translations"]
                                 if t.get("lang_code") == "en"]
        return json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    return item["text"]


def main():
    rnd = sys.argv[1]
    opts = dict(zip(sys.argv[2::2], sys.argv[3::2]))
    sample = int(opts["--sample"]) if "--sample" in opts else None
    sources = opts["--sources"].split(",") if "--sources" in opts else None
    out = BUILD / "check" / f"round{rnd}" / ("trial-msgs" if sample else "msgs")
    out.mkdir(parents=True, exist_ok=True)
    parsed = {}
    with open(BUILD / "parsed.jsonl") as f:
        for line in f:
            p = json.loads(line)
            parsed[p["item"]] = json.dumps(p["entries"], ensure_ascii=False,
                                           separators=(",", ":"))
    packs = {}   # source -> list of (ids, text)
    skipped = []
    with open(BUILD / "items.jsonl") as f:
        for line in f:
            item = json.loads(line)
            if sources and item["source"] not in sources:
                continue
            block = (f"=== ITEM {item['item']} ===\n{item_text(item)}\n"
                     f"=== PARSED {item['item']} ===\n"
                     f"{parsed[item['item']]}\n")
            if len(block) > ALONE:
                skipped.append((item["item"], len(block)))
                continue
            ps = packs.setdefault(item["source"], [])
            if ps and ps[-1][2] + len(block) <= LIMIT:
                ps[-1][0].append(item["item"])
                ps[-1][1].append(block)
                ps[-1][2] += len(block)
            else:
                ps.append([[item["item"]], [block], len(block)])
    total = 0
    chars = 0
    for source, ps in packs.items():
        chosen = range(len(ps))
        if sample:
            step = max(1, len(ps) // sample)
            chosen = [i * step + step // 2 for i in range(sample)
                      if i * step + step // 2 < len(ps)]
        for i in chosen:
            ids, blocks, size = ps[i]
            name = f"{source}-{i:04d}"
            (out / f"{name}.txt").write_text("\n".join(blocks))
            (out / f"{name}.items").write_text("\n".join(ids) + "\n")
            total += 1
            chars += size
        print(source, "messages", len(ps), "characters",
              sum(p[2] for p in ps))
    (out.parent / "skipped.tsv").write_text(
        "".join(f"{i}\t{n}\n" for i, n in skipped))
    print("written", total, "messages,", chars, "characters; skipped",
          len(skipped), "items over", ALONE)


if __name__ == "__main__":
    main()
