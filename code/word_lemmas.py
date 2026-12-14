#!/usr/bin/env python3
"""D3.4, mechanical part: mark every word (own source sense, form of which
lemmas, no entry) and apply rules 1 to 3 of S9.3.

Reads build/items.jsonl (kaikki items only: they carry `form_of` and the form
tables) and judgements/form-words.tsv (made by code/form_words.py from the
marks). Writes build/word-marks.tsv and build/word-lemmas.tsv. A word that
is a form of another entry gets its lemmas from the judgement table; while
that table does not exist, such a word has the status `undecided`.
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"

words = [(r["n"], r["word"]) for r in csv.DictReader(
    open(ROOT / "data/word-list/word-list.tsv"), delimiter="\t")]
# In the English extract `form_of` also holds derivations; a sense whose gloss
# starts like this is a sense of its own, not an inflected form.
DERIVED = re.compile(r"(?i)(female equivalent|male equivalent|agent noun|"
                     r"gerund|causative|verbal noun|diminutive|augmentative|"
                     r"pronominal adverb|reflexive pronoun|rare form|"
                     r"abstract noun|nominali[sz]ation|instrument noun) ")
own = defaultdict(set)        # word -> sources with a sense of its own
alt = defaultdict(set)        # word -> sources where a sense is alt_of
derived = defaultdict(set)    # word -> words it is derived from (English)
entry = defaultdict(set)      # word -> sources with an entry titled so
ptr = defaultdict(lambda: defaultdict(set))  # word -> lemma -> evidence
spelled = {}                  # word -> title found with the other capital

for line in open(BUILD / "items.jsonl"):
    it = json.loads(line)
    if not it["source"].endswith("kaikki"):
        continue
    src = it["source"][:2]
    d = json.loads(it["text"])
    title = it["title"]
    for w in it["words"]:
        word = w["word"]
        if "title" in w["why"] or "capital" in w["why"]:
            if "capital" in w["why"]:
                spelled[word] = title
            entry[word].add(src)
            for s in d.get("senses", []):
                targets = [x["word"].strip().rstrip(",.;:")
                           for x in s.get("form_of", [])]
                targets = [t for t in targets if t and t != word]
                gloss = (s.get("glosses") or [""])[-1]
                if targets and src == "en" and DERIVED.match(gloss):
                    own[word].add(src)
                    for t in targets:
                        derived[word].add(t)
                elif targets:
                    for t in targets:
                        ptr[word][t].add(f"{src}:form_of")
                elif "form_of" in s or "form-of" in s.get("tags", []):
                    pass  # a form of itself, or a target that was lost
                elif s.get("alt_of"):
                    alt[word].add(src)
                    own[word].add(src)
                elif s.get("glosses"):
                    own[word].add(src)
        if "form" in w["why"] and title != word:
            ptr[word][title].add(f"{src}:forms")

with open(BUILD / "word-marks.tsv", "w") as f:
    f.write("n\tword\tentry\town_sense\tform_of\n")
    for n, word in words:
        f.write("\t".join([
            n, word, ",".join(sorted(entry[word])) or "-",
            ",".join(sorted(own[word])) or "-",
            "; ".join(f"{lem} ({','.join(sorted(ev))})"
                      for lem, ev in sorted(ptr[word].items())) or "-",
        ]) + "\n")

# the judgement table, when it exists: word -> (final, reason)
final = {}
fw = ROOT / "judgements/form-words.tsv"
if fw.exists():
    for r in csv.DictReader(open(fw), delimiter="\t"):
        final[r["word"]] = (r["final"], r["final_reason"] or r["reason"])

count = defaultdict(int)
with open(BUILD / "word-lemmas.tsv", "w") as f:
    f.write("n\tword\tstatus\tlemma\trule\treason\n")
    for n, word in words:
        lemmas = sorted(ptr[word])
        if lemmas and word in final:
            fin, why = final[word]
            if fin == "-":
                rows = [("own", word, "3", why)]
            elif fin == "no entry":
                rows = [("no entry", word, "1", why)]
            else:
                rule = "4" if own[word] else "2"
                rows = [("form", lem.strip(), rule, why)
                        for lem in fin.split(",")]
                for _, lem, _, _ in rows:
                    if lem not in ptr[word]:
                        raise SystemExit(f"{word}: {lem} is not a pointer")
        elif lemmas:
            rows = [("undecided", word, "-", "form of " + ", ".join(lemmas)
                     + "; not in judgements/form-words.tsv")]
        elif own[word]:
            rows = [("own", spelled.get(word, word), "3",
                     "sense of its own, no pointer"
                     + (", found with the other capital"
                        if word in spelled else ""))]
        elif entry[word]:
            rows = [("entry without sense", word, "-",
                     "an entry exists but gives no sense and no lemma")]
        else:
            rows = [("no entry", word, "1", "no entry in either source")]
        count[rows[0][0]] += 1
        if rows[0][0] == "form" and len(rows) > 1:
            count["form of more than one lemma"] += 1
        for status, lemma, rule, reason in rows:
            f.write("\t".join([n, word, status, lemma, rule, reason]) + "\n")
print(dict(count))
