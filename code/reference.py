#!/usr/bin/env python3
"""Reference data from outside the project, used to check the alternative
source (judgements/alt) and to name candidates for synonyms: no text of it
goes into the deck.

    python3 -I code/reference.py evalbu-fetch   -> build/reference/evalbu/*.html
    python3 -I code/reference.py evalbu         -> build/reference/evalbu.tsv
    python3 -I code/reference.py goethe         -> build/reference/goethe.tsv
    python3 -I code/reference.py ding           -> build/reference/ding.tsv
    python3 -I code/reference.py openthesaurus
                                        -> build/reference/openthesaurus.tsv

The sources, each in its own folder under build/reference/ (see
judgements/alt/REFERENCES.md for the addresses, dates and licences):

- evalbu: the valency dictionary of the Leibniz-Institut für Deutsche
  Sprache (grammis, "Wörterbuch zur Verbvalenz"). One page per verb with its
  principal parts and readings, one page per reading with its structure.
  Only the verbs of the deck are fetched, one request every two seconds.
- goethe: the word lists of the Goethe-Institut for the levels A1, A2 and
  B1 (PDF, turned into text with `pdftotext -layout`): article and plural of
  nouns, principal parts and auxiliary of verbs.
- ding: the German-English dictionary of TU Chemnitz as packaged by Debian
  (`trans-de-en`): gender and plural of nouns, principal parts and auxiliary
  of verbs.
- openthesaurus: the text dump of OpenThesaurus, one set of synonyms a
  line. The table holds every pair of lemmas of the deck that stand in one
  set; a worker then decides whether two senses of the pair are synonyms
  (code/definition_checks.py).

Sites that shut out automated clients of AI companies in their robots.txt
(dwds.de, duden.de and others) are not used.
"""
import csv
import html
import re
import sys
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "build/reference"
ALT = ROOT / "judgements/alt"
UA = "Mozilla/5.0 (compatible; dictionary-check/1.0)"
GRAMMIS = "https://grammis.ids-mannheim.de"
PAUSE = 2.0


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t",
                               quoting=csv.QUOTE_NONE))


def out(path, head, rows):
    with open(path, "w") as f:
        f.write("\t".join(head) + "\n")
        f.writelines("\t".join(r) + "\n" for r in rows)
    print(path.name + ":", len(rows), "rows")


def verbs():
    return {r["lemma"] for r in tsv(ALT / "senses-final.tsv")
            if r["pos"] == "Verb"}


# -------------------------------------------------------------------- evalbu

def get(url, path):
    """Fetch url to path unless it is there; one request, then a pause."""
    if path.exists() and path.stat().st_size > 500:
        return path.read_text(errors="replace")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    path.write_bytes(data)
    time.sleep(PAUSE)
    return data.decode("utf-8", "replace")


def evalbu_fetch():
    d = REF / "evalbu"
    d.mkdir(parents=True, exist_ok=True)
    want = verbs()
    entries = []
    for letter in "abcdefghijklmnopqrstuvwxyzäöü":
        try:
            t = get(f"{GRAMMIS}/verbvalenz/letter?l="
                    + urllib.request.quote(letter), d / f"letter-{letter}.html")
        except Exception as e:                      # a letter without verbs
            print("letter", letter, e)
            continue
        entries += re.findall(r'href="/verbvalenz/(\d+)">([^<]+)</a>', t)
    entries = list(dict.fromkeys(entries))
    mine = [(i, n) for i, n in entries
            if html.unescape(n).split(",")[0].strip() in want]
    print(len(entries), "verbs in the dictionary,", len(mine), "in the deck",
          flush=True)
    errors = 0
    for k, (i, name) in enumerate(mine, 1):
        try:
            t = get(f"{GRAMMIS}/verbvalenz/{i}", d / f"v-{i}.html")
            for n in dict.fromkeys(re.findall(
                    rf'href="/verbs/view/{i}/(\d+)"', t)):
                get(f"{GRAMMIS}/verbs/view/{i}/{n}", d / f"r-{i}-{n}.html")
        except Exception as e:
            errors += 1
            print("error", i, name, e, flush=True)
            if errors > 10:
                sys.exit("too many errors; stopped")
            time.sleep(30)
        if k % 25 == 0:
            print(k, "of", len(mine), flush=True)
    print("done", flush=True)


def text_of(t, start, end):
    i = t.find(start)
    j = t.find(end, i) if i >= 0 else -1
    t = t[i:j] if i >= 0 and j >= 0 else ""
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def evalbu():
    d = REF / "evalbu"
    names = {}
    for f in d.glob("letter-*.html"):
        for i, n in re.findall(r'href="/verbvalenz/(\d+)">([^<]+)</a>',
                               f.read_text(errors="replace")):
            names[i] = html.unescape(n).strip()
    rows = []
    for f in sorted(d.glob("v-*.html")):
        i = f.stem[2:]
        t = f.read_text(errors="replace")
        name = names.get(i, "")
        lemma = name.split(",")[0].strip()
        stem = text_of(t, "<h2>Stammformen</h2>", "<h2>Konjugationsmuster")
        stem = stem.removeprefix("Stammformen").strip()
        rows.append([lemma, name, "0", "", stem, "", ""])
        for n in dict.fromkeys(re.findall(rf'href="/verbs/view/{i}/(\d+)"',
                                          t)):
            rf = d / f"r-{i}-{n}.html"
            if not rf.exists():
                continue
            r = rf.read_text(errors="replace")
            body = r[r.find('id="dictionariesresult" class="document"'):]
            title = text_of(body, "<h1", "</h1>")
            title = title.split(">", 1)[-1].strip()
            ex = text_of(body, "Strukturbeispiel", "Im Sinne von")
            ex = ex.removeprefix("Strukturbeispiel").strip()
            sense = text_of(body, "Im Sinne von", "Satzbauplan")
            sense = sense.removeprefix("Im Sinne von").strip()
            rules = text_of(body, "Belegungsregeln", "Passivkonstruktionen") \
                or text_of(body, "Belegungsregeln", "Zum Text")
            prp = "; ".join(dict.fromkeys(
                re.sub(r"\s+", "", m) for m in re.findall(
                    r"\b([a-zäöü]+ ?\+ ?(?:Akk|Dat|Gen)(?:/Dat|/Akk)?)",
                    rules)))
            rows.append([lemma, name, n, title, ex, sense, prp])
    out(REF / "evalbu.tsv", ["lemma", "name", "reading", "title",
                             "structure", "sense", "prepositions"], rows)


# -------------------------------------------------------------------- goethe

def columns(line, cuts):
    return [line[a:b] for a, b in zip(cuts, cuts[1:] + [None])]


def goethe():
    """Head words with their forms, from the three lists. The lists are set
    in two columns; a head word stands at the start of a column, its example
    to the right of it. Only what a pattern recognises is taken."""
    noun = re.compile(
        r"^(der|die|das)(?:/(der|die|das))? ([A-ZÄÖÜ][\wäöüß-]+)"
        r"(?:, ?((?:¨|-|–)[\wäöüß/¨–-]*|[A-ZÄÖÜ][\wäöüß]+))?"
        r"(?: \((Sg\.|Pl\.|nur Sg\.|nur Pl\.)\))?")
    rows = []
    for name in ("A1_SD1_Wortliste_02", "Goethe-Zertifikat_A2_Wortliste",
                 "Goethe-Zertifikat_B1_Wortliste"):
        level = "A1" if name.startswith("A1") else name.split("_")[1]
        raw = (REF / "goethe" / f"{name}.txt").read_text()
        text = (REF / "goethe" / f"{name}.raw.txt")
        if not text.exists():
            import subprocess
            subprocess.run(["pdftotext", "-raw",
                            str(REF / "goethe" / f"{name}.pdf"), str(text)],
                           check=True)
        lines = [l.strip() for l in text.read_text().splitlines()]
        del raw
        joined = "\n".join(lines)
        # verbs: infinitive, 3rd person, preterite, hat/ist participle
        flat = re.sub(r"-\n(?=[a-zäöü])", "", joined)   # hyphenation
        flat = re.sub(r"\s*\n\s*", " ", flat)
        for m in re.finditer(
                r"(?<![\wäöüß])(\(sich\) |sich )?([a-zäöü][a-zäöüß]+(?:/[a-zäöüß]+)?), "
                r"((?:[a-zäöüß]+)(?: sich)?(?: [a-zäöüß]+)?), "
                r"((?:[a-zäöüß]+)(?: sich)?(?: [a-zäöüß]+)?), "
                r"((?:hat|ist|hat/ist|ist/hat)(?: sich)? "
                r"[a-zäöüß]+(?:/[a-zäöüß]+)?)", flat):
            rows.append([level, m.group(2), "Verb",
                         (m.group(1) or "").strip(), m.group(3), m.group(4),
                         m.group(5)])
        for l in lines:
            m = noun.match(l)
            if m and (m.group(4) or m.group(5)):
                rows.append([level, m.group(3), "Substantiv",
                             "/".join(x for x in (m.group(1), m.group(2))
                                      if x),
                             goethe_plural(m.group(3), m.group(4) or ""),
                             m.group(5) or "", m.group(4) or ""])
    out(REF / "goethe.tsv", ["level", "lemma", "pos", "a", "b", "c", "d"],
        rows)


# ---------------------------------------------------------------------- ding

def umlaut(w):
    """The word with its last a, o, u (or au) changed to ä, ö, ü (äu)."""
    for i in range(len(w) - 1, -1, -1):
        c = w[i].lower()
        if c in "aou":
            if c == "u" and i > 0 and w[i - 1].lower() == "a":
                i -= 1
            rep = {"a": "ä", "o": "ö", "u": "ü", "A": "Ä", "O": "Ö",
                   "U": "Ü"}[w[i]]
            return w[:i] + rep + w[i + 1:]
    return w


def goethe_plural(lemma, mark):
    """The plural that a mark of the lists stands for (`¨-e`, `-n`, a whole
    word), or "" when the mark is not understood."""
    mark = mark.replace("–", "-").strip()
    if not mark:
        return ""
    if mark[0] not in "¨-":
        return mark if mark[0].isupper() else ""
    um = mark.startswith("¨")
    end = mark.lstrip("¨").lstrip("-")
    if "/" in end or "¨" in end:
        return ""
    return (umlaut(lemma) if um else lemma) + end


def ding():
    """Per head word: genders, plurals, verb forms, as the file states them.
    A line is `German :: English`; parts are separated by ` | `, synonyms
    within a part by `; `. A part with as many members as the head part is
    read as aligned with it; otherwise only a head part of one member is
    used."""
    want = {(r["lemma"], r["pos"]) for r in tsv(ALT / "senses-final.tsv")
            if r["pos"] != "-"}
    nouns = {l for l, p in want if p in ("Substantiv", "Eigenname")}
    verbs_ = {l for l, p in want if p == "Verb"}
    gender = defaultdict(set)
    plural = defaultdict(set)
    vforms = defaultdict(lambda: defaultdict(set))
    g_re = re.compile(r"^([\wÄÖÜäöüß-]+) \{([mfn])\}")

    def clean(h):
        return re.sub(r"\{.*?\}|\(.*?\)|\[.*?\]", "", h).strip()

    def fits(lemma, form):
        w = form.split()
        stem = lemma[len(w[1]):] if len(w) == 2 and lemma.startswith(w[1]) \
            else lemma
        if len(w) == 2 and not lemma.startswith(w[1]):
            return False
        f = lambda c: {"ä": "a", "ö": "o", "ü": "u"}.get(c, c)
        return bool(stem) and f(w[0][0]) == f(stem[0])

    for line in open(REF / "ding/usr/share/trans/de-en", errors="replace"):
        if line.startswith("#") or " :: " not in line:
            continue
        de = line.split(" :: ")[0]
        parts = [[x.strip() for x in p.split(";")] for p in de.split(" | ")]
        heads = parts[0]
        for k, h in enumerate(heads):
            m = g_re.match(h)
            if not m or m.group(1) not in nouns:
                continue
            lemma = m.group(1)
            gender[lemma].add(m.group(2))
            if len(parts) > 1 and (len(parts[1]) == len(heads)
                                   or len(heads) == 1):
                cand = parts[1] if len(heads) == 1 else [parts[1][k]]
                for x in cand:
                    pm = re.match(r"^([\wÄÖÜäöüß-]+) \{pl\}", x)
                    if pm and pm.group(1)[0] in (lemma[0], umlaut(lemma)[0]):
                        plural[lemma].add(pm.group(1))
        ch = [clean(h) for h in heads]
        for k, h in enumerate(ch):
            lemma = h.removeprefix("sich ")
            if lemma not in verbs_ or len(parts) < 3:
                continue
            for p in parts[1:]:
                if len(p) != len(heads) and len(heads) != 1:
                    continue
                for x in (p if len(heads) == 1 else [p[k]]):
                    m = re.match(r"^(?:er/sie/es|er/sie|es) (ist/war|hat/hatte)"
                                 r" (?:sich )?([\wäöüß]+)$", x)
                    if m:
                        vforms[lemma]["aux"].add(
                            "sein" if m.group(1) == "ist/war" else "haben")
                        vforms[lemma]["participle"].add(m.group(2))
                        continue
                    m = re.match(r"^(?:ich/er/sie/es|ich/er/sie) "
                                 r"([\wäöüß]+(?: sich)?(?: [\wäöüß]+)?)$", x)
                    if m:
                        f = m.group(1).replace(" sich", "")
                        if fits(lemma, f):
                            vforms[lemma]["preterite"].add(f)
                        continue
                    m = re.match(r"^(?:er/sie/es|er/sie|es) "
                                 r"([\wäöüß]+(?: sich)?(?: [\wäöüß]+)?)$", x)
                    if m:
                        f = m.group(1).replace(" sich", "")
                        if fits(lemma, f):
                            vforms[lemma]["present"].add(f)
    rows = []
    for l in sorted(nouns):
        if gender[l] or plural[l]:
            rows.append([l, "Substantiv", " | ".join(sorted(gender[l])),
                         " | ".join(sorted(plural[l])), "", ""])
    for l in sorted(verbs_):
        v = vforms.get(l)
        if v:
            rows.append([l, "Verb", " | ".join(sorted(v["present"])),
                         " | ".join(sorted(v["preterite"])),
                         " | ".join(sorted(v["participle"])),
                         " | ".join(sorted(v["aux"]))])
    out(REF / "ding.tsv", ["lemma", "pos", "a", "b", "c", "d"], rows)


def openthesaurus():
    lemmas = {r["lemma"] for r in tsv(ALT / "senses-checked.tsv")
              if r["pos"] != "-"}
    pairs = defaultdict(int)
    for line in open(REF / "openthesaurus/openthesaurus.txt",
                     encoding="utf-8"):
        if line.startswith("#"):
            continue
        ws = {re.sub(r"\s*\([^)]*\)", "", w).strip()
              for w in line.strip().split(";")} & lemmas
        for a in ws:
            for b in ws:
                if a < b:
                    pairs[(a, b)] += 1
    out(REF / "openthesaurus.tsv", ["a", "b", "sets"],
        [[a, b, str(n)] for (a, b), n in sorted(pairs.items())])


if __name__ == "__main__":
    fn = {"evalbu-fetch": evalbu_fetch, "evalbu": evalbu, "goethe": goethe,
          "ding": ding, "openthesaurus": openthesaurus}.get(
              (sys.argv[1:] or [""])[0])
    if not fn:
        sys.exit(__doc__)
    fn()
