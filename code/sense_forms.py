#!/usr/bin/env python3
"""D3.5: the forms of each source sense of the entries on the closed list.

Usage: sense_forms.py messages        -> build/work/sense-forms/msgs/
       sense_forms.py validate        (for run_agents.py --check)
       sense_forms.py check-messages  -> build/work/sense-forms/check-msgs/
       sense_forms.py collect         -> judgements/sense-forms-check.tsv
                                         and the staged sense-forms.tsv

The closed list: the entries of build/closed-list.tsv (a compared property
with two values), and every entry of the words of
build/closed-list-knowledge.tsv that the data does not put on the list
(named from knowledge: the entries may be incomplete). A message holds the
lemmas of one part of speech, five at a time, each with all its entries of
that part of speech from both extracts; the entries to assign are marked
ASSIGN with their slots. The worker writes one line per entry, group of
senses and slot (prompt: code/prompts/sense-forms.md); the second worker is
given the same message with those lines (code/prompts/sense-forms-check.md).
A sense is named by its position in the `senses` of the kaikki entry,
counted from 1.

Where the second worker calls a line wrong, the assistant decides, one row
of judgements/sense-forms-resolution.tsv per decision (`entry`, `senses`,
`slot`, `forms`, `reason`); `collect` puts these forms in place of the first
answer, and fails when a line called wrong has no decision. The result is
written to `.work/incoming/sense-forms/sense-forms.tsv`, from where it is
moved to `data/sense-forms/` by hand.
`path()` gives the file in `data/` when it is there, else the staged one.
"""
import csv
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paradigm_facts as pf  # noqa: E402
import pos_map  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WORK = BUILD / "work/sense-forms"
PER = 5
KIND_SLOTS = {"gender": ["gender"], "plural": ["plural"],
              "auxiliary": ["auxiliary"], "comparative": ["comparative"],
              "conjugation or prefix": ["present", "preterite", "participle",
                                        "auxiliary", "separable"]}


STAGED = ROOT / ".work/incoming/sense-forms/sense-forms.tsv"
FINAL = ROOT / "data/sense-forms/sense-forms.tsv"


def path():
    return FINAL if FINAL.exists() else STAGED


def tsv(path):
    return list(csv.DictReader(open(path), delimiter="\t"))


def load():
    """lemma -> pos -> list of entries (dicts) in file order."""
    assign = defaultdict(set)           # item -> slots
    lemmas = set()
    for r in tsv(BUILD / "closed-list.tsv"):
        assign[r["item"]].update(r["varies"].split(","))
        lemmas.add(r["lemma"])
    known = defaultdict(set)            # lemma -> slots, named from knowledge
    for r in tsv(BUILD / "closed-list-knowledge.tsv"):
        if r["in_data"] == "-":
            known[r["word"]].update(KIND_SLOTS[r["kind"]])
            lemmas.add(r["word"])
    out = defaultdict(lambda: defaultdict(list))
    for line in open(BUILD / "items.jsonl"):
        it = json.loads(line)
        if not it["source"].endswith("kaikki") or it["title"] not in lemmas:
            continue
        src = it["source"][:2]
        d = json.loads(it["text"])
        pos = pos_map.pos(src, d)
        senses = [(i + 1, s) for i, s in enumerate(d.get("senses", []))
                  if s.get("glosses") and not s.get("form_of")
                  and "form-of" not in s.get("tags", [])]
        if pos == "-" or not senses:
            continue
        f = pf.facts(src, d)
        slots = set(assign.get(it["item"], ()))
        verb = pos == "Verb"
        noun = pos in ("Substantiv", "Eigenname")
        for s in known.get(it["title"], ()):
            if (s in pf.VERB) == verb and (s in pf.NOUN) <= noun:
                slots.add(s)
        out[it["title"]][pos].append({
            "item": it["item"], "src": src, "tag": pos_map.tag(src, d),
            "facts": f, "senses": senses, "slots": sorted(slots),
            "known": it["title"] in known})
    return out


def sense_text(src, s):
    g = (s.get("raw_glosses") or s.get("glosses"))[-1]
    idx = s.get("sense_index")
    tags = [t for t in s.get("tags", []) + s.get("raw_tags", [])
            if t not in ("masculine", "feminine", "neuter", "strong", "weak",
                         "mixed")]
    return (f"[{idx}] " if idx else "") + g[:300] + \
        (f"  {{{', '.join(tags)}}}" if tags else "")


def block(lemma, pos, entries):
    lines = [f"## {lemma} ({pos})"]
    need = []
    for e in entries:
        head = f"### {e['item']} ({e['tag']})"
        if e["slots"]:
            head += " ASSIGN: " + ", ".join(e["slots"])
            if e["known"]:
                head += " (the forms of this entry may be incomplete)"
        lines.append(head)
        for p in pf.PROPS:
            if e["facts"].get(p):
                lines.append(f"{p}: " + " | ".join(
                    v + (" [" + ",".join(sorted(m)) + "]" if m else "")
                    for v, m in e["facts"][p].items()))
        lines.append("Senses:")
        for i, s in e["senses"]:
            lines.append(f"{i}. {sense_text(e['src'], s)}")
        real = [i for i, s in e["senses"]
                if not s["glosses"][-1].rstrip().endswith(":")]
        for slot in e["slots"]:
            need.append([e["item"], slot, real])
    return "\n".join(lines), need


def groups():
    data = load()
    units = []
    for lemma in sorted(data):
        for pos, entries in sorted(data[lemma].items()):
            if any(e["slots"] for e in entries):
                units.append((pos, lemma, entries))
    units.sort(key=lambda u: (u[0], u[1]))
    by = defaultdict(list)
    for u in units:
        by[u[0]].append(u)
    n = 0
    for pos, us in sorted(by.items()):
        for i in range(0, len(us), PER):
            n += 1
            yield f"{n:03d}", us[i:i + PER]


def messages():
    out = WORK / "msgs"
    out.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, us in groups():
        text, need = [], []
        for pos, lemma, entries in us:
            b, nd = block(lemma, pos, entries)
            text.append(b)
            need += nd
        total += len(need)
        (out / f"{name}.txt").write_text("\n\n".join(text) + "\n")
        (out / f"{name}.need").write_text(json.dumps(need))
    print(name, "messages;", total, "pairs of entry and slot")


def parse(reply, need):
    """rows (item, senses, slot, forms, evidence), or an error text."""
    want = {(i, s): set(n) for i, s, n in need}
    got = defaultdict(set)
    rows = []
    for line in reply.splitlines():
        p = [x.strip() for x in line.split("\t")]
        if len(p) < 5 or (p[0], p[2]) not in want:
            # an answer for a slot that was not asked is passed over
            if line.strip() and len(p) >= 3 and not (
                    len(p) >= 5 and any(p[0] == i for i, _ in want)):
                return None, "line not understood: " + line[:80]
            continue
        full = want[(p[0], p[2])]
        if p[1] == "all":
            ns = set(full)
        else:
            try:
                ns = set()
                for x in re.split(r"[ ,]+", p[1]):
                    if "-" in x:
                        a, b = x.split("-")
                        ns |= set(range(int(a), int(b) + 1)) & full
                    elif x:
                        ns.add(int(x))
            except ValueError:
                return None, "sense numbers: " + line[:80]
        if not ns <= full or ns & got[(p[0], p[2])]:
            return None, "senses unknown or doubled: " + line[:80]
        got[(p[0], p[2])] |= ns
        rows.append((p[0], sorted(ns), p[2], p[3], p[4]))
    miss = [k for k in want if got[k] != want[k]]
    if miss:
        return None, "not all senses covered: " + ", ".join(
            f"{i} {s}" for i, s in miss[:5])
    return rows, None


def validate():
    msg = Path(os.environ["AGENT_MESSAGE"])
    need = json.loads(msg.with_suffix(".need").read_text())
    rows, err = parse(open(os.environ["AGENT_REPLY"]).read(), need)
    if err:
        sys.exit(err)


def check_messages():
    out = WORK / "check-msgs"
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted((WORK / "msgs").glob("*.txt")):
        reply = (WORK / "out" / f.name).read_text().strip()
        lines = [f"{k + 1}\t{line}" for k, line in
                 enumerate(x for x in reply.splitlines() if x.strip())]
        (out / f.name).write_text(
            f.read_text() + "\n---- ASSIGNMENTS ----\n"
            + "\n".join(lines) + "\n")
        (out / f.with_suffix(".items").name).write_text(
            "\n".join(str(k + 1) for k in range(len(lines))) + "\n")


def collect():
    info = {}
    for lemma, bypos in load().items():
        for pos, entries in bypos.items():
            for e in entries:
                info[e["item"]] = (lemma, pos, e["src"])
    rows, checks = [], []
    for f in sorted((WORK / "msgs").glob("*.txt")):
        need = json.loads(f.with_suffix(".need").read_text())
        reply = (WORK / "out" / f.name).read_text()
        parsed, err = parse(reply, need)
        if err:
            sys.exit(f"{f.name}: {err}")
        lines = [x for x in reply.splitlines() if x.strip()]
        verdict = {}
        cf = WORK / "check-out" / f.name
        if cf.exists():
            for line in cf.read_text().splitlines():
                p = [x.strip() for x in line.split("\t")]
                if len(p) >= 3 and p[0].isdigit():
                    verdict[int(p[0])] = (p[1], p[2])
        k = 0
        for n, line in enumerate(lines):
            p = [x.strip() for x in line.split("\t")]
            if k < len(parsed) and p[0] == parsed[k][0] and \
                    len(p) >= 5 and p[2] == parsed[k][2]:
                item, ns, slot, forms, ev = parsed[k]
                k += 1
                v = verdict.get(n + 1, ("", ""))
                lemma, pos, src = info[item]
                for s in ns:
                    rows.append((lemma, pos, src, item, str(s), slot, forms,
                                 ev))
                checks.append((f.stem, str(n + 1), item,
                               ",".join(map(str, ns)), slot, forms, v[0],
                               v[1], ev))
    res = {}
    for r in tsv(ROOT / "judgements/sense-forms-resolution.tsv"):
        for n in r["senses"].split(","):
            res[(r["entry"], n, r["slot"])] = (r["forms"], r["reason"])
    for c in checks:
        if c[6] == "wrong" and not any(
                (c[2], n, c[4]) in res for n in c[3].split(",")):
            sys.exit("no decision for " + " ".join(c[2:5]))
    used = set()
    for k, r in enumerate(rows):
        key = (r[3], r[4], r[5])
        if key in res:
            used.add(key)
            rows[k] = r[:6] + (res[key][0], "decided after the check; "
                               + res[key][1] + "; first answer: " + r[6])
    if set(res) - used:
        sys.exit("decision without a row: " + str(sorted(set(res) - used)[:3]))
    STAGED.parent.mkdir(parents=True, exist_ok=True)
    with open(STAGED, "w") as out:
        out.write("word\tpos\tsource\tentry\tsense\tslot\tforms\tevidence\n")
        for r in rows:
            out.write("\t".join(r) + "\n")
    with open(ROOT / "judgements/sense-forms-check.tsv", "w") as out:
        out.write("message\tline\tentry\tsenses\tslot\tforms\tcheck"
                  "\tcheck_reason\tevidence\n")
        for r in checks:
            out.write("\t".join(r) + "\n")
    print(len(rows), "rows;", sum(1 for c in checks if c[6] == "wrong"),
          "of", len(checks), "lines called wrong")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = {"messages": messages, "validate": validate,
          "check-messages": check_messages, "collect": collect}.get(cmd)
    if not fn:
        sys.exit(__doc__)
    fn()
