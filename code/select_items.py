#!/usr/bin/env python3
"""D3.1 selection: items and mentions for every word of the word list.

Usage: select_items.py kaikki   -> build/items-kaikki.jsonl, build/mentions.tsv,
                                   build/raw-titles.json
       select_items.py raw de|en -> build/items-raw-{de,en}.jsonl
       select_items.py merge    -> build/items.jsonl, build/selection-counts.json

Run the three steps in this order (kaikki, raw de, raw en, merge).

Deterministic: the outputs depend only on the four input files and the word
list. Words are matched exactly as written, capitals included. A word that
gets no item at all in this way is matched a second time with the capital of
its first letter changed (`Servus` is found as `servus`); such an item
carries the reason `capital`.
"""
import csv
import gzip
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
BUILD = ROOT / "build"

KAIKKI = {
    "de": DATA / "kaikki/dewiktionary-Deutsch.jsonl.gz",
    "en": DATA / "kaikki/enwiktionary-German.jsonl.gz",
}
RAW = {
    "de": DATA / "wiktionary/dewiktionary-20261101-pages-articles.xml.bz2",
    "en": DATA / "wiktionary/enwiktionary-20261001-pages-articles.xml.bz2",
}

# A form with one of these tags is not an inflected form of the entry.
NOT_INFLECTED = {
    "variant": "variant", "alternative": "variant", "uppercase": "variant",
    "lowercase": "variant", "canonical": "variant",
    "abbreviation": "abbreviation", "symbol": "abbreviation",
    "initialism": "abbreviation", "acronym": "abbreviation",
    "clipping": "abbreviation", "short-form": "abbreviation",
    "diminutive": "derived", "augmentative": "derived",
    "table-tags": "scaffold", "inflection-template": "scaffold",
    "class": "scaffold", "error-unrecognized-form": "scaffold",
    "multiword-construction": "multiword",
}
GENDERS = {"masculine", "feminine", "neuter"}
FINITE = {"first-person", "second-person", "third-person", "infinitive",
          "participle", "imperative"}
PRONOUNS = {"ich", "du", "er", "sie", "es", "er/sie/es", "wir", "ihr", "Sie"}
ARTICLES = {"der", "die", "das", "den", "dem", "des", "ein", "eine", "einen",
            "einem", "einer", "eines"}
LINK_FIELDS = ("synonyms", "antonyms", "hypernyms", "hyponyms",
               "coordinate_terms", "meronyms", "holonyms", "derived",
               "related", "expressions", "proverbs", "form_of", "alt_of")


def word_list():
    with open(DATA / "word-list/word-list.tsv", newline="") as f:
        return [r["word"] for r in csv.DictReader(f, delimiter="\t")]


def other_capital(w):
    """The word with the capital of its first letter changed."""
    return (w[0].lower() if w[0].isupper() else w[0].upper()) + w[1:]


def form_kind(tags):
    """'inflected', or the reason why the form is not an inflected form."""
    t = set(tags)
    for tag in tags:
        if tag in NOT_INFLECTED:
            return NOT_INFLECTED[tag]
    if "auxiliary" in t and not (t & FINITE):
        return "auxiliary"
    if t and t <= GENDERS:
        return "counterpart"
    return "inflected"


def form_candidates(form, title):
    """The strings a form field stands for: itself, and itself without a
    leading pronoun or article that the extract put in front of it."""
    yield form
    parts = form.split(" ")
    if len(parts) == 2 and (parts[0] in PRONOUNS or parts[0] in ARTICLES):
        yield parts[1]


def kaikki():
    words = set(word_list())
    swapped = {other_capital(w): w for w in words
               if other_capital(w) not in words}
    held = []      # lines titled with a word in its other capital
    found = set()  # words that have an item
    BUILD.mkdir(exist_ok=True)
    mentions = set()
    raw_titles = {"de": {}, "en": {}}
    counts = {}
    with open(BUILD / "items-kaikki.jsonl", "w") as out:
        for src, path in KAIKKI.items():
            source = f"{src}-kaikki"
            seen = {}
            nth = Counter()
            c = Counter()
            with gzip.open(path, "rt", encoding="utf-8") as f:
                for line in f:
                    line = line.rstrip("\n")
                    c["lines"] += 1
                    d = json.loads(line)
                    title = d["word"]
                    nth[title] += 1
                    why = defaultdict(set)
                    if title in words:
                        why[title].add("title")
                    for fo in d.get("forms", []):
                        kind = None
                        for cand in form_candidates(fo["form"], title):
                            if cand == title or cand not in words:
                                continue
                            kind = kind or form_kind(fo.get("tags", []))
                            if kind == "inflected":
                                why[cand].add("form")
                            else:
                                mentions.add((cand, source, title,
                                              f"forms:{kind}"))
                    holders = [("", d)] + [("senses.", s)
                                           for s in d.get("senses", [])]
                    for prefix, h in holders:
                        for field in LINK_FIELDS:
                            for x in h.get(field, ()):
                                w = x.get("word") if isinstance(x, dict) else x
                                if not isinstance(w, str):
                                    continue
                                if field in ("form_of", "alt_of"):
                                    w = w.strip().rstrip(",.;:")
                                if w in words and w != title:
                                    mentions.add((w, source, title,
                                                  prefix + field))
                    if not why:
                        if title in swapped:
                            held.append((src, title, nth[title], line))
                        continue
                    found.update(why)
                    for w, ys in why.items():
                        for y in ys:
                            c[f"pairs:{y}"] += 1
                    kinds = {y for ys in why.values() for y in ys}
                    c["items:title" if "title" in kinds else "items:form"] += 1
                    raw_titles[src].setdefault(title, sorted(kinds))
                    key = hashlib.sha1(line.encode()).hexdigest()
                    if key in seen:
                        c["duplicates"] += 1
                        continue
                    seen[key] = 1
                    item = {
                        "item": f"{source}:{title}#{nth[title]}",
                        "source": source, "title": title,
                        "words": [{"word": w, "why": sorted(ys)}
                                  for w, ys in sorted(why.items())],
                        "text": line,
                    }
                    out.write(json.dumps(item, ensure_ascii=False) + "\n")
            counts[source] = dict(c)
        for src, title, k, line in held:
            w = swapped[title]
            if w in found:
                continue
            source = f"{src}-kaikki"
            counts[source]["items:capital"] = \
                counts[source].get("items:capital", 0) + 1
            raw_titles[src].setdefault(title, ["capital"])
            item = {"item": f"{source}:{title}#{k}", "source": source,
                    "title": title,
                    "words": [{"word": w, "why": ["capital"]}],
                    "text": line}
            out.write(json.dumps(item, ensure_ascii=False) + "\n")
    # an item that is selected for a word is not also a mention of it
    with open(BUILD / "mentions.tsv", "w") as f:
        f.write("word\tsource\ttitle\tfield\n")
        for row in sorted(mentions):
            f.write("\t".join(row) + "\n")
    (BUILD / "raw-titles.json").write_text(
        json.dumps(raw_titles, ensure_ascii=False, indent=0, sort_keys=True))
    (BUILD / "selection-counts-kaikki.json").write_text(
        json.dumps(counts, indent=1, sort_keys=True))
    print(json.dumps(counts, indent=1, sort_keys=True))


TITLE = re.compile(r"\s*<title>(.*)</title>")
UNESC = {"&lt;": "<", "&gt;": ">", "&quot;": '"', "&amp;": "&"}


def unescape(s):
    return re.sub(r"&(?:lt|gt|quot|amp);", lambda m: UNESC[m.group(0)], s)


def pages(path):
    """(title, text) of every page of a dump; text is None for a redirect."""
    p = subprocess.Popen(["bzip2", "-dc", str(path)], stdout=subprocess.PIPE,
                         bufsize=1 << 24)
    title, buf, redirect = None, None, False
    for raw in p.stdout:
        if buf is not None:
            if b"</text>" in raw:
                buf.append(raw[:raw.index(b"</text>")])
                yield title, b"".join(buf).decode("utf-8"), redirect
                buf = None
            else:
                buf.append(raw)
            continue
        s = raw.lstrip()
        if s.startswith(b"<title>"):
            title = unescape(TITLE.match(raw.decode("utf-8")).group(1))
            redirect = False
        elif s.startswith(b"<redirect "):
            redirect = True
        elif s.startswith(b"<text"):
            if s.rstrip().endswith(b"/>"):
                yield title, "", redirect
                continue
            body = raw[raw.index(b">") + 1:]
            if b"</text>" in body:
                yield (title, body[:body.index(b"</text>")].decode("utf-8"),
                       redirect)
            else:
                buf = [body]
    p.wait()
    if p.returncode:
        sys.exit(f"bzip2 failed on {path}")


DE_HEAD = re.compile(r"^== .*?\(\{\{Sprache\|([^}]*)\}\}\) ==\s*$", re.M)
EN_HEAD = re.compile(r"^==([^=].*?)==\s*$", re.M)


def german_part(src, title, text):
    """The part of a page that is about German: its German sections. A page
    outside the main namespace (Flexion:) is taken whole."""
    if src == "de" and ":" in title and title.split(":")[0] == "Flexion":
        return text
    head = DE_HEAD if src == "de" else EN_HEAD
    want = "Deutsch" if src == "de" else "German"
    ms = list(head.finditer(text))
    parts = []
    for i, m in enumerate(ms):
        if m.group(1).strip() == want:
            end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
            parts.append(text[m.start():end])
    return "".join(parts)


def raw(src):
    words = set(word_list())
    titles = json.loads((BUILD / "raw-titles.json").read_text())[src]
    want = {}
    for w in words:
        want[w] = w
    for t in titles:
        want[t] = t
    if src == "de":
        for t in list(want):
            want["Flexion:" + t] = t
    c = Counter()
    source = f"{src}-raw"
    with open(BUILD / f"items-raw-{src}.jsonl", "w") as out:
        for title, text, redirect in pages(RAW[src]):
            c["pages"] += 1
            if title not in want:
                continue
            c["titled"] += 1
            if redirect:
                c["redirect"] += 1
                out.write(json.dumps({"item": f"{source}:{title}",
                                      "source": source, "title": title,
                                      "redirect": True, "text": text},
                                     ensure_ascii=False) + "\n")
                continue
            part = german_part(src, title, unescape(text))
            if not part:
                c["no German section"] += 1
                continue
            c["items"] += 1
            out.write(json.dumps({"item": f"{source}:{title}",
                                  "source": source, "title": title,
                                  "entry_title": want[title], "text": part},
                                 ensure_ascii=False) + "\n")
    (BUILD / f"selection-counts-raw-{src}.json").write_text(
        json.dumps(dict(c), indent=1, sort_keys=True))
    print(src, dict(c))


def merge():
    words = word_list()
    wset = set(words)
    why_of = {}  # (src, entry title) -> {word: why}
    items = []
    with open(BUILD / "items-kaikki.jsonl") as f:
        for line in f:
            it = json.loads(line)
            src = it["source"][:2]
            d = why_of.setdefault((src, it["title"]), {})
            for w in it["words"]:
                d.setdefault(w["word"], set()).update(w["why"])
            items.append(line)
    c = Counter()
    for src in ("de", "en"):
        with open(BUILD / f"items-raw-{src}.jsonl") as f:
            for line in f:
                it = json.loads(line)
                if it.get("redirect"):
                    c[f"{src}-raw redirects"] += 1
                    continue
                et = it.pop("entry_title")
                d = {w: set(y) for w, y in why_of.get((src, et), {}).items()}
                if et in wset:
                    d.setdefault(et, set()).add("title")
                it["words"] = [{"word": w, "why": sorted(y)}
                               for w, y in sorted(d.items())]
                text = it.pop("text")
                it["text"] = text
                items.append(json.dumps(it, ensure_ascii=False) + "\n")
    per = Counter()
    have = defaultdict(set)
    with open(BUILD / "items.jsonl", "w") as out:
        for line in items:
            out.write(line)
            it = json.loads(line)
            per[it["source"]] += 1
            for w in it["words"]:
                have[w["word"]].add(it["source"])
    none = [w for w in words if w not in have]
    report = {
        "items": dict(per), **dict(c),
        "words without any item": none,
        "words without de item": [w for w in words
                                  if not any(s.startswith("de")
                                             for s in have[w])],
        "words without en item": [w for w in words
                                  if not any(s.startswith("en")
                                             for s in have[w])],
    }
    (BUILD / "selection-counts.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1))
    print(json.dumps({k: (v if not isinstance(v, list) else len(v))
                      for k, v in report.items()}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "kaikki":
        kaikki()
    elif cmd == "raw":
        raw(sys.argv[2])
    elif cmd == "merge":
        merge()
    else:
        sys.exit(__doc__)
