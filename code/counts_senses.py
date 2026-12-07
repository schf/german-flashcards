#!/usr/bin/env python3
"""Counts for the open decisions that the first counts did not cover.
Writes build/counts-senses.md."""
import csv, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import paradigm_facts as pf

W = Path(__file__).resolve().parents[1]; B = W / "build"
words = [r["word"] for r in csv.DictReader(open(W / "data/word-list/word-list.tsv"), delimiter="\t")]
wset = set(words)
PROPS = ("gender", "plural", "auxiliary", "preterite", "participle", "comparative")
OOS = {"rare", "archaic", "obsolete", "dated", "regional", "vulgar", "outdated", "dialectal",
       "Austria", "Switzerland", "Southern-Germany", "Austrian German", "Swiss Standard German",
       "South-German", "North German", "Bavarian", "uncommon", "poetic", "nonstandard",
       "historical", "figuratively", "technical", "jargon", "slang", "derogatory", "literary",
       "Northern-Germany", "Swiss", "Austrian", "colloquial", "informal", "humorous", "proscribed"}
HARD = OOS - {"colloquial", "informal", "figuratively", "humorous", "literary", "derogatory", "slang"}
POSMAP = {"noun": "noun", "verb": "verb", "adj": "adj", "adv": "adv"}

ent = defaultdict(lambda: defaultdict(list))  # (title,pos) -> src -> [(item, facts, nsenses, senses)]
allent = defaultdict(lambda: defaultdict(list))
for line in open(B / "items.jsonl"):
    it = json.loads(line)
    if not it["source"].endswith("kaikki") or it["title"] not in wset:
        continue
    src = it["source"][:2]; d = json.loads(it["text"])
    senses = [s for s in d.get("senses", []) if not s.get("form_of") and "form-of" not in s.get("tags", []) and s.get("glosses")]
    if not senses:
        continue
    pos = d.get("pos")
    f = pf.facts(src, d)
    if pos != "verb":
        for p in ("auxiliary", "preterite", "participle"): f.pop(p, None)
    if pos not in ("noun", "name"):
        f.pop("gender", None); f.pop("plural", None)
    allent[(it["title"], pos)][src].append((it["item"] if "item" in it else it["title"], f, senses, d))
    if pos in POSMAP:
        ent[(it["title"], pos)][src].append((it.get("item"), f, senses, d))

out = []
P = out.append

# ---- several entries of one title and part of speech
P("## titles with more than one entry in one part of speech\n")
def sig(f, hard=False):
    return tuple((p, tuple(sorted(v for v, m in f.get(p, {}).items() if not (hard and set(m) & HARD)))) for p in PROPS)
for src in ("de", "en"):
    multi = {k: v[src] for k, v in ent.items() if len(v[src]) > 1}
    same = [k for k, es in multi.items() if len({sig(f) for _, f, _, _ in es}) == 1]
    diff = [k for k in multi if k not in same]
    kinds = Counter()
    for k in diff:
        es = multi[k]
        for p in PROPS:
            if len({sig(f)[PROPS.index(p)] for _, f, _, _ in es}) > 1:
                kinds[p] += 1
    npairs = sum(len(a[2]) * len(b[2]) for es in multi.values() for i, a in enumerate(es) for b in es[i+1:])
    P(f"- {src}: {len(multi)} titles with more than one entry (noun, verb, adjective, adverb). "
      f"Same values in all six properties: {len(same)} (for example {', '.join(k[0] for k in same[:12])}). "
      f"Different: {len(diff)} (by property: {dict(kinds)}; for example {', '.join(k[0] for k in diff[:15])}). "
      f"Pairs of source senses across the entries of one title: {npairs}.")
# pairs within one entry and across sources
for src in ("de", "en"):
    tot = sum(len(s) * (len(s) - 1) // 2 for v in ent.values() for _, _, s, _ in v[src])
    P(f"- {src}: pairs of source senses inside one entry: {tot}.")
cross = sum(sum(len(s) for _, _, s, _ in v["de"]) * sum(len(s) for _, _, s, _ in v["en"]) for v in ent.values())
P(f"- pairs of one German and one English source sense of the same title and part of speech: {cross}.")
# genitive-only difference (): entries with two genitives
gen2 = Counter()
for k, v in ent.items():
    if k[1] != "noun": continue
    for src in ("de", "en"):
        for _, f, _, d in v[src]:
            g = {pf.clean(fo["form"]) for fo in d.get("forms", []) if "genitive" in fo.get("tags", [])
                 and ("singular" in fo.get("tags", []) or src == "en") and not fo.get("source")
                 and not set(fo.get("tags", [])) & {"plural", "with-article", "alternative"}}
            if len(g) > 1: gen2[src] += 1
P(f"- noun entries that give two genitive singulars (`des Wortes`, `des Worts`): German {gen2['de']}, English {gen2['en']}.")
# de/en disagreement in values for single-entry titles
dis = Counter(); ex = defaultdict(list); both = 0
for k, v in ent.items():
    if len(v["de"]) == 1 and len(v["en"]) == 1:
        both += 1
        a, b = v["de"][0][1], v["en"][0][1]
        for p in PROPS:
            x, y = set(a.get(p, {})), set(b.get(p, {}))
            if x and y and x != y:
                dis[p] += 1
                if len(ex[p]) < 8: ex[p].append(f"{k[0]} ({'/'.join(sorted(x))} against {'/'.join(sorted(y))})")
P(f"- titles with exactly one entry in each extract: {both}. The two extracts give different values: " +
  "; ".join(f"{p} {dis[p]} ({', '.join(ex[p][:6])})" for p in PROPS if dis[p]) + ".")

# ---- variants after leaving out marked forms
P("\n## entries with two values of a property\n")
for src in ("de", "en"):
    c_all = Counter(); c_un = Counter()
    for k, v in ent.items():
        for _, f, _, _ in v[src]:
            for p in PROPS:
                vals = f.get(p, {})
                if len(vals) > 1: c_all[p] += 1
                if len([x for x, m in vals.items() if not m]) > 1: c_un[p] += 1
    P(f"- {src}: all values {dict(c_all)}; only values without any mark of the source {dict(c_un)}.")
adjn = sorted({k[0] for k, v in ent.items() if k[1] == "noun" for _, _, s, d in v["en"]
               if any("adjectival" in x.get("tags", []) for x in s)})
P(f"- nouns that decline like adjectives (English extract, tag `adjectival`): {len(adjn)}: {', '.join(adjn)}.")

# ---- senses per title and part of speech
P("\n## number of source senses\n")
def marked(s): return bool(set(s.get("tags", [])) & HARD)
for src in ("de", "en"):
    n = [sum(len(s) for _, _, s, _ in v[src]) for v in allent.values() if v[src]]
    nun = [sum(sum(1 for x in s if not marked(x)) for _, _, s, _ in v[src]) for v in allent.values() if v[src]]
    tot = sum(n); mk = tot - sum(nun)
    P(f"- {src}: {len(n)} pairs of title and part of speech, {tot} source senses; {mk} of them carry a mark "
      f"of S4.3 (rare, regional, dated, archaic, vulgar, technical). Per pair, before / after leaving those out: "
      f"1 sense {sum(x==1 for x in n)} / {sum(x==1 for x in nun)}; 2 or 3 {sum(2<=x<=3 for x in n)} / {sum(2<=x<=3 for x in nun)}; "
      f"4 to 6 {sum(4<=x<=6 for x in n)} / {sum(4<=x<=6 for x in nun)}; 7 or more {sum(x>=7 for x in n)} / {sum(x>=7 for x in nun)}; "
      f"none left {sum(x==0 for x in nun)}.")
    top = sorted(((sum(len(s) for _, _, s, _ in v[src]), k) for k, v in allent.items() if v[src]), reverse=True)[:15]
    P(f"  - most senses: {', '.join(f'{k[0]} ({k[1]}) {c}' for c, k in top)}.")

# ---- function words
P("\n## articles, pronouns, numerals, prepositions\n")
for src in ("de", "en"):
    for pos in ("prep", "postp", "pron", "det", "article", "num", "conj", "particle", "intj"):
        ks = [(k, v[src]) for k, v in allent.items() if k[1] == pos and v[src]]
        if not ks: continue
        ns = sorted(((sum(len(s) for _, _, s, _ in es), k[0]) for k, es in ks), reverse=True)
        P(f"- {src} {pos}: {len(ks)} titles, {sum(c for c, _ in ns)} senses; with more than three senses {sum(c>3 for c,_ in ns)}; "
          f"most: {', '.join(f'{t} {c}' for c, t in ns[:10])}.")

# ---- words whose only entries are names; abbreviations
only_name = [w for w in words if any(k[0] == w for k in allent) and all(k[1] == "name" for k in allent if k[0] == w)]
bypos = defaultdict(set)
for k in allent: bypos[k[0]].add(k[1])
only_name = [w for w in words if bypos.get(w) and bypos[w] <= {"name"}]
abbr = [w for w in words if bypos.get(w) and bypos[w] <= {"abbrev", "name"} and "abbrev" in bypos[w]]
name_and = [w for w in words if "name" in bypos.get(w, ()) and not bypos[w] <= {"name"}]
P("\n## names and abbreviations\n")
P(f"- words whose entries with a sense are all names: {len(only_name)} ({', '.join(only_name[:12])}).")
P(f"- words with a name entry beside another part of speech: {len(name_and)} ({', '.join(name_and[:15])}).")
P(f"- words whose entries are abbreviations only: {len(abbr)} ({', '.join(abbr)}).")
P(f"- words written as several words: {[w for w in words if ' ' in w]}.")
npos = Counter(len({('adj' if p in ('adj','adv') else p) for p in ps if p != 'name'}) for ps in bypos.values())
P(f"- words by number of parts of speech (adjective and adverb as one, names left out): {dict(sorted(npos.items()))}.")

# ---- nesting
P("\n## nested definitions\n")
for src in ("en",):
    par = leaf = 0; ex = []
    for k, v in allent.items():
        for _, _, s, d in v[src]:
            g = [tuple(x["glosses"]) for x in s]
            parents = {x[:-1] for x in g if len(x) > 1}
            own_parent = sum(1 for x in g if x in parents)
            if parents:
                par += len(parents); leaf += sum(1 for x in g if len(x) > 1)
                if len(ex) < 6: ex.append(f"{k[0]}: “{list(parents)[0][-1][:50]}” with {sum(1 for x in g if x[:-1]==list(parents)[0])} below")
    P(f"- en: {par} definitions have definitions below them, {leaf} definitions stand below another. Examples: {'; '.join(ex)}.")

# ---- synonyms inside the list
syn = set()
for k, v in allent.items():
    for src in ("de", "en"):
        for _, _, s, d in v[src]:
            for x in d.get("synonyms", []) + [y for z in d.get("senses", []) for y in z.get("synonyms", [])]:
                w = x.get("word")
                if w in wset and w != k[0]: syn.add(tuple(sorted((k[0], w))))
inv = Counter(w for p in syn for w in p)
P("\n## synonyms inside the word list\n")
P(f"- pairs of list words that one source names as synonyms: {len(syn)}; words in at least one pair: {len(inv)}. "
  f"Examples: {', '.join('/'.join(p) for p in sorted(syn)[:25])}.")

# ---- 
ml = defaultdict(list)
for r in csv.DictReader(open(B / "word-lemmas.tsv"), delimiter="\t"): ml[r["word"]].append(r["lemma"])
P("\n## words with more than one lemma\n")
P(f"- {', '.join(w + ' -> ' + ' | '.join(l) for w, l in ml.items() if len(l) > 1)}")

(B / "counts-senses.md").write_text("# Counts for the open decisions, second part\n\n" + "\n".join(out) + "\n")
print("\n".join(out))
