#!/usr/bin/env python3
"""D3.2 parsing: build/items.jsonl -> build/parsed.jsonl, build/word-info.jsonl.

parsed.jsonl holds one object per item: {"item", "source", "title",
"entries": [...]}. word-info.jsonl holds one object per word: {"n", "word",
"lemmas": {title: [entries, each with "item" and "why"]}}; until D3.4 the
"lemmas" are the titles of the entries selected for the word.

The parser keeps each source's own names (part-of-speech tags, section names,
template names) and the nesting of definitions. What it leaves out on purpose
is listed in LEFT_OUT; everything else in an item must come out.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wikitext as wt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"

LEFT_OUT = """\
Left out on purpose, in every source: translations into languages other than
English; references, sources and reading lists; pictures; audio file URLs (the
file name is kept); similar-looking words and anagrams; navigation boxes; categories' internal fields.
Left out of a kaikki line: the keys _dis, _dis1, links, etymology_links, ref,
lang, lang_code, the offsets of bold text, the URLs of audio files, "english" where
it repeats "translation"; of a category only its name is kept.
Left out of a raw page: sections Referenzen, Quellen, Ähnlichkeiten except
its homophones (German Wiktionary); References, Further reading, Anagrams (English
Wiktionary); <ref> notes; comments."""

# ---------------------------------------------------------------- kaikki

K_DROP = {"_dis", "_dis1", "ogg_url", "mp3_url", "wav_url", "oga_url",
          "flac_url", "opus_url", "bold_text_offsets",
          "bold_translation_offsets", "bold_literal_offsets", "links",
          "etymology_links", "ref", "lang", "lang_code"}


def k_project(x, key=None):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if k in K_DROP:
                continue
            if k == "categories":
                out[k] = [c["name"] if isinstance(c, dict) else c for c in v]
            elif k == "translations":
                en = [k_project(t) for t in v if t.get("lang_code") == "en"]
                if en:
                    out[k] = en
            elif k == "english" and x.get("translation") == v:
                continue
            else:
                out[k] = k_project(v, k)
        return out
    if isinstance(x, list):
        return [k_project(v, key) for v in x]
    return x


def parse_kaikki(item):
    d = json.loads(item["text"])
    return [k_project(d)]


# ---------------------------------------------------------------- de raw

DE_ENTRY = re.compile(r"^===(?!=)\s*(.*?)\s*===\s*$", re.M)
DE_LANG = re.compile(r"^==(?!=)\s*(.*?)\s*==\s*$", re.M)
DE_SUB = re.compile(r"^====(?!=)\s*(.*?)\s*====\s*$", re.M)
DE_SKIP_BLOCKS = {"Referenzen", "Quellen"}
DE_SKIP_TEMPLATES = ("Ähnlichkeiten", "Referenzen", "Quellen",
                     "Navigationsleiste")
DE_INDEX = re.compile(r"^\[\s*([0-9*?][0-9a-z*?,;.–—\- ]*)\]"
                      r"((?:\s*,?\s*\[\s*[0-9*?][0-9a-z*?,;.–—\- ]*\])*)"
                      r"(?!\w)\s*")
DE_LINE = re.compile(r"^([:*#]+)\s*(.*)$")


def de_handler(links):
    def h(name, args):
        if name in ("Ü", "Ü?"):
            # 2 is the linked word, 3 the form shown when it differs
            word, shown = args.get("2", ""), args.get("3", "")
            if shown and shown != word:
                return f"{shown} (→ {word})"
            return word
        if name in ("Üt", "Üt?", "Üxx4", "Üxx5", "Üxx4?", "Üxx5?"):
            # 2 is the word in its script; the rest is how it is read
            word = args.get("2", "")
            more = [v for k, v in args.items()
                    if k not in ("1", "2", "DMG") and v and v != word]
            return word + (" (" + ", ".join(more) + ")" if more else "")
        if name == "L":
            if args.get("1"):
                links.append(args["1"])
            return args.get("2") or args.get("1", "")
        if name == "Lautschrift":
            return "[" + args.get("1", "") + "]"
        if name in ("Wikipedia", "WP") and args.get("1"):
            return None
        return None
    return h


def de_text(s, links=None):
    links = links if links is not None else []
    s = wt.render(s, de_handler(links))
    return wt.plain(s, links)


def de_labels(s):
    """Label templates of a line: {{K|a|b}} and templates without arguments
    (ugs., trans., refl., ...)."""
    labels = []
    for _, _, inner in wt.find_templates(s):
        name, args = wt.template(inner)
        if name == "K":
            labels += [v for k, v in args.items() if k.isdigit() and v]
            labels += [f"{k}={v}" for k, v in args.items()
                       if not k.isdigit() and v]
        elif not args and name not in ("IPA", "Hörbeispiele", "Reime"):
            labels.append(name)
    return labels


def de_lines(body):
    """The lines of a block: index, depth, text, labels, links; a line
    without index that ends a group of senses (*''Plural »Bänder«:'') is
    carried on the following lines as 'group'."""
    out = []
    group = None
    group_depth = None
    for raw in wt.logical_lines(wt.REF.sub("", body)):
        raw = raw.strip()
        if not raw:
            continue
        m = DE_LINE.match(raw)
        marker, rest = (m.group(1), m.group(2)) if m else ("", raw)
        line = {}
        im = DE_INDEX.match(rest)
        rest_text = rest
        if im and im.group(1).strip():
            line["index"] = im.group(1).strip()
            if im.group(2):
                line["index"] += ", " + ", ".join(
                    x.strip() for x in re.findall(r"\[([^\]]*)\]",
                                                  im.group(2)))
            rest_text = rest[im.end():]
        links = []
        text = de_text(rest_text, links)
        if not text and "index" not in line:
            continue
        if marker.startswith("*") and "index" not in line:
            group = text
            group_depth = None
            out.append({"group_header": text, "depth": len(marker)})
            continue
        if marker:
            line["depth"] = len(marker)
        line["text"] = text
        labels = de_labels(rest_text)
        if labels:
            line["labels"] = labels
        if links:
            line["links"] = links
        if group and "index" in line:
            # the group holds the indexed lines that follow its header, up
            # to the first one that is less indented than the first of them
            depth = len(marker)
            if group_depth is None:
                group_depth = depth
            if depth < group_depth:
                group = None
            else:
                line["group"] = group
        out.append(line)
    return out


def de_pronunciation(body):
    p = defaultdict(list)
    for _, _, inner in wt.find_templates(body):
        name, args = wt.template(inner)
        if name == "Lautschrift" and args.get("1"):
            p["ipa"].append(args["1"])
        elif name == "Audio" and args.get("1"):
            a = {"audio": args["1"]}
            if args.get("spr"):
                a["spr"] = args["spr"]
            if args.get("2"):
                a["label"] = args["2"]
            p["audio"].append(a)
        elif name == "Reim" and args.get("1"):
            p["rhymes"].append(args["1"])
    return dict(p)


def de_translations(body):
    out = []
    for _, _, inner in wt.find_templates(body):
        name, args = wt.template(inner)
        if name != "Ü-Tabelle":
            continue
        row = {"index": args.get("1", ""), "gloss": de_text(args.get("G", ""))}
        words, notes = [], []
        # a language starts at "*{{xx}}:", also when the line break before
        # it is missing; lines indented under English belong to it
        ulist = re.sub(r"(?<!\n)(?<!\*)(\*\{\{[a-z-]+\}\}:)", r"\n\1",
                       args.get("Ü-Liste", ""))
        in_en = False
        for line in ulist.split("\n"):
            m = re.match(r"^(\**)\s*(\{\{[a-z-]+\}\})\s*:(.*)$", line)
            if not m:
                if line.strip():
                    notes.append(de_text(line.lstrip(": ")))
                continue
            if len(m.group(1)) <= 1:
                in_en = m.group(2) == "{{en}}"
                if in_en:
                    words.append(de_text(m.group(3)))
            elif in_en:
                words.append(m.group(2) + ": " + de_text(m.group(3)))
        row["en"] = words
        if notes:
            row["notes"] = notes
        dialects = []
        for x in args.get("Dialekttabelle", "").split("\n"):
            if x.strip():
                depth = len(x) - len(x.lstrip("*:"))
                t = de_text(x.lstrip("*: "))
                dialects.append({"depth": depth, "text": t} if depth > 1
                                else t)
        if dialects:
            row["dialects"] = dialects
        out.append(row)
    return out


def de_heading(h):
    pos, tags = [], []
    for _, _, inner in wt.find_templates(h):
        name, args = wt.template(inner)
        if name == "Wortart":
            pos.append(args.get("1", ""))
        else:
            tags.append(name if not args else "{{" + inner + "}}")
    rest = wt.render(h, lambda n, a: "")
    for part in rest.split(","):
        part = wt.plain(part)
        if part:
            tags.append(part)
    return pos, tags


def de_table(name, args):
    return {"template": name,
            "args": {k: de_text(v) for k, v in args.items()
                     if not k.startswith("Bild") and v != ""}}


def de_entry(heading, body, page_title, lang_heading):
    pos, tags = de_heading(heading)
    e = {"title": page_title, "page_heading": de_text(lang_heading),
         "heading": de_text(heading), "pos": pos}
    if tags:
        e["heading_tags"] = tags
    body = wt.remove_files(body)
    # translations subsection
    subs = list(DE_SUB.finditer(body))
    main = body[:subs[0].start()] if subs else body
    for i, m in enumerate(subs):
        end = subs[i + 1].start() if i + 1 < len(subs) else len(body)
        sub = body[m.end():end]
        if "Übersetzungen" in m.group(1):
            tr = de_translations(sub)
            if tr:
                e["translations_en"] = tr
            # what follows the table (Referenzen, Quellen, Ähnlichkeiten)
            tmpl = wt.find_templates(sub)
            rest = sub
            for s, en, inner in tmpl:
                if wt.template(inner)[0] == "Ü-Tabelle":
                    rest = rest.replace(sub[s:en], "")
            main += "\n" + rest
        else:
            main += "\n" + sub
    # split main into blocks at lines that hold one template alone
    tables, others, blocks = [], [], {}
    pieces = []
    last = 0
    spans = wt.find_templates(main)
    for s, en, inner in spans:
        line_start = main.rfind("\n", 0, s) + 1
        line_end = main.find("\n", en)
        line_end = len(main) if line_end < 0 else line_end
        after = wt.render(main[en:line_end], lambda n, a: "")
        alone = not main[line_start:s].strip() and not after.strip()
        if alone:
            pieces.append((s, en, inner))
    for i, (s, en, inner) in enumerate(pieces):
        nxt = pieces[i + 1][0] if i + 1 < len(pieces) else len(main)
        between = main[en:nxt]
        name, args = wt.template(inner)
        if i == 0 and main[:s].strip():
            blocks.setdefault("(before)", []).extend(de_lines(main[:s]))
        if name.startswith("Ähnlichkeiten") and args.get("Homophone"):
            e.setdefault("homophones", []).append(de_text(args["Homophone"]))
        if between.strip():
            if name in DE_SKIP_BLOCKS or name.startswith(DE_SKIP_TEMPLATES):
                continue
            lines = de_lines(between)
            if args:
                # a table or note template followed by loose text
                (tables if "Übersicht" in name or name.startswith("Deutsch ")
                 else others).append(de_table(name, args))
                name = "(after " + name + ")"
            if name == "Aussprache":
                p = de_pronunciation(between)
                if p:
                    e["pronunciation"] = p
            if lines:
                blocks.setdefault(name, []).extend(lines)
        else:
            if name.startswith(DE_SKIP_TEMPLATES) or name in DE_SKIP_BLOCKS:
                continue
            if "Übersicht" in name or name.startswith("Deutsch "):
                tables.append(de_table(name, args))
            else:
                others.append(de_table(name, args))
    if not pieces and main.strip():
        blocks["(before)"] = de_lines(main)
    if tables:
        e["tables"] = tables
    if others:
        e["other_templates"] = others
    if blocks:
        e["blocks"] = blocks
    return e


def parse_de_raw(item):
    text = wt.strip_comments(item["text"])
    title = item["title"]
    entries = []
    langs = list(DE_LANG.finditer(text))
    cats = [c.strip() for c in re.findall(r"\[\[Kategorie:([^\]|]*)", text)]
    top = []
    if title.startswith("Flexion:") and langs:
        # what stands above the first heading of a page of forms
        top = [de_table(*wt.template(inner)) for _, _, inner
               in wt.find_templates(text[:langs[0].start()])]
    for i, lm in enumerate(langs):
        end = langs[i + 1].start() if i + 1 < len(langs) else len(text)
        sec = text[lm.end():end]
        if title.startswith("Flexion:") and "Deutsch" not in lm.group(1):
            continue
        heads = list(DE_ENTRY.finditer(sec))
        if not heads:
            # Flexion page, or a section without part-of-speech heading
            e = {"title": title, "page_heading": de_text(lm.group(1)),
                 "pos": []}
            tabs = [de_table(*wt.template(inner))
                    for _, _, inner in wt.find_templates(sec)]
            if tabs:
                e["tables"] = tabs
            loose = wt.render(sec, lambda n, a: "")
            if loose.strip():
                e["blocks"] = {"(before)": de_lines(loose)}
            entries.append(e)
            continue
        pre = sec[:heads[0].start()]
        pre_tabs = [de_table(*wt.template(inner))
                    for _, _, inner in wt.find_templates(pre)]
        # text above the first part-of-speech heading (a note on the page)
        pre_lines = [x for x in de_lines(wt.remove_files(pre))
                     if not re.fullmatch(r"\{\{[^{}]*\}\}",
                                         x.get("text", ""))]
        for j, hm in enumerate(heads):
            hend = heads[j + 1].start() if j + 1 < len(heads) else len(sec)
            e = de_entry(hm.group(1), sec[hm.end():hend], title, lm.group(1))
            if pre_tabs:
                e["page_templates"] = pre_tabs
            if pre_lines:
                e["page_text"] = pre_lines
            entries.append(e)
    for e in entries:
        if top:
            e["page_top"] = top
        if cats:
            e["page_categories"] = cats
    return entries


# ---------------------------------------------------------------- en raw

EN_HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*=+\s*$", re.M)
EN_SKIP = {"References", "Further reading", "Anagrams"}
EN_NOT_POS = {"Usage notes", "Quotations", "Notes", "References"}
EN_LINKS = {"l", "m", "m+", "l-self", "m-self", "ll"}
EN_WIKI = {"w"}
EN_GLOSS = {"gloss", "gl", "non-gloss", "n-g", "ng", "ngd", "non gloss",
            "non-gloss definition", "q", "qualifier", "qual", "i", "sense",
            "s", "a", "glossary", "taxfmt", "taxlink", "vern", "smallcaps",
            "small", "lang", "IPAchar", "nowrap", "unsupported"}
EN_JOINED = {"q", "qualifier", "qual", "i", "a", "sense", "s", "IPAchar"}
EN_PAREN = {"gloss", "gl", "q", "qualifier", "qual", "i", "sense", "s", "a"}
EN_LABEL = {"lb", "lbl", "label", "tlb", "term-label"}
EN_CAT = {"C", "c", "topics", "top", "cln", "catlangname", "cat",
          "categorize"}
EN_NYM = {"syn": "synonyms", "synonyms": "synonyms", "ant": "antonyms",
          "antonyms": "antonyms", "hyper": "hypernyms",
          "hypernyms": "hypernyms", "hypo": "hyponyms",
          "hyponyms": "hyponyms", "cot": "coordinate_terms",
          "coordinate terms": "coordinate_terms", "coo": "coordinate_terms",
          "mer": "meronyms", "meronyms": "meronyms", "hol": "holonyms",
          "holonyms": "holonyms", "alti": "alternative_forms",
          "nearsyn": "near_synonyms", "near-synonyms": "near_synonyms",
          "near-syn": "near_synonyms", "nsyn": "near_synonyms",
          "inline alt forms": "alternative_forms",
          "par": "paronyms", "tro": "troponyms"}
EN_UX = {"ux", "uxi", "usex", "uxa", "eg", "coi", "co", "collocation"}
# where an example comes from is left out; the rest of a quotation is kept
EN_SOURCE_ARGS = {"url", "archiveurl", "archivedate", "accessdate", "isbn",
                  "issn", "doi", "oclc", "page", "pages", "pageurl",
                  "publisher", "location", "sectionurl", "lccn", "ol",
                  "column", "chapterurl", "titleurl", "brackets", "nocat"}
EN_LIST = re.compile(r"^(?:(?:col|der|rel)\d?|col-auto|derived terms|"
                     r"related terms)$")
EN_LEAD_LABELS = re.compile(
    r"\s*(?:\{\{(?:lb|lbl|label|tlb|term-label)\|[^{}]*\}\}\s*)*")
EN_GLUE = {"or", "and", "_", "and/or", ";", ","}


def positional(args):
    return [args[k] for k in sorted((k for k in args if k.isdigit()), key=int)]


def split_empty(vals):
    """Groups of values, separated by empty ones."""
    groups = [[]]
    for v in vals:
        if v:
            groups[-1].append(v)
        elif groups[-1]:
            groups.append([])
    return [g for g in groups if g]


def named(args, skip=()):
    return {k: v for k, v in args.items()
            if not k.isdigit() and v and k not in skip}


def put(d, key, value):
    """Set d[key]; a second section of the same name makes a list."""
    if key in d:
        if not isinstance(d[key], list):
            d[key] = [d[key]]
        d[key].append(value)
    else:
        d[key] = value


def en_labels(pos):
    """The labels of {{lb}}; 'rare|or|regional' is one label."""
    out = []
    glue = False
    for x in pos:
        if x in EN_GLUE and out:
            if x != "_":
                out[-1] += (" " if x not in (";", ",") else "") + x
            glue = True
        elif glue:
            out[-1] += " " + x
            glue = False
        else:
            out.append(x)
    return out


def en_handler(labels=None, links=None, keep=None):
    def h(name, args):
        pos = positional(args)
        if keep is not None:
            keep.append({"name": name, "args": args})
        if name in EN_CAT:
            return ""
        if name in EN_WIKI:
            return args.get("2") or args.get("1", "")
        if name in EN_LINKS:
            lang, target = args.get("1", ""), args.get("2", "")
            shown = args.get("3") or args.get("alt") or target
            if links is not None and target:
                links.append(target)
            t = args.get("t") or args.get("4") or args.get("gloss")
            notes = []
            if lang and lang != "de":
                notes.append(lang)
            if target and shown != target:
                notes.append("→ " + target)
            notes += [f"{k}={v}" for k, v in
                      named(args, ("alt", "t", "gloss")).items()]
            return (shown + (f" (“{t}”)" if t else "")
                    + (" [" + ", ".join(notes) + "]" if notes else ""))
        if name in EN_GLOSS:
            if name == "a" and len(pos) > 1 and pos[0] == "de":
                pos = pos[1:]
            body = ", ".join(pos) if name in EN_JOINED else (
                pos[0] if pos else "")
            if name == "lang":
                body = pos[1] if len(pos) > 1 else ""
            return "(" + body + ")" if name in EN_PAREN else body
        if name in EN_LABEL:
            if labels is not None:
                labels.extend(en_labels(pos[1:]))
                return ""
            return "(" + ", ".join(en_labels(pos[1:])) + ")"
        return None
    return h


def en_text(s, labels=None, links=None, keep=None):
    links = links if links is not None else []
    s = wt.render(s, en_handler(labels, links, keep))
    return wt.plain(s, links)


def en_example(rest):
    """One example or quotation line under a definition."""
    for _, _, inner in wt.find_templates(rest):
        name, args = wt.template(inner)
        pos = positional(args)
        quote = name.startswith("quote")
        if not (name in EN_UX or quote or name.startswith("RQ:")):
            continue
        ex = {"type": "example" if name in EN_UX else "quotation",
              "template": name}
        text = args.get("passage") or args.get("text")
        tr = args.get("t") or args.get("translation")
        used = {"passage", "text", "t", "translation"}
        rest_pos = {}
        if name in EN_UX or name == "quote":
            text = text or (pos[1] if len(pos) > 1 else None)
            tr = tr or (pos[2] if len(pos) > 2 else None)
        elif quote:
            # {{quote-book|lang|year|author|title|url|page|text|translation}}
            for i, k in ((1, "year"), (2, "author"), (3, "title")):
                if len(pos) > i and pos[i] and not args.get(k):
                    rest_pos[k] = pos[i]
            text = text or (pos[6] if len(pos) > 6 else None)
            tr = tr or (pos[7] if len(pos) > 7 else None)
        if text:
            ex["text"] = en_text(text)
        if tr:
            ex["translation"] = en_text(tr)
        if name.startswith("RQ:"):
            more = dict(args)
        else:
            more = {**rest_pos, **named(args, used | EN_SOURCE_ARGS)}
        if more:
            ex["args"] = {k: en_text(v) for k, v in more.items()}
        return ex
    return None


def en_term_parts(r):
    """'a<t:x>,b<g:m>' is two terms, each with its modifiers."""
    parts, cur, depth = [], "", 0
    for i, ch in enumerate(r):
        if ch == "<":
            depth += 1
        elif ch == ">" and depth:
            depth -= 1
        if ch == "," and not depth and i + 1 < len(r) and r[i + 1] != " ":
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    out = []
    for p in parts:
        m = re.match(r"([^<]*)(.*)$", p, re.S)
        word, mods = m.group(1).strip(), m.group(2).strip()
        if word or mods:
            out.append({"word": word, "modifiers": mods} if mods else word)
    return out


def en_nyms(rest):
    out = {}
    for _, _, inner in wt.find_templates(rest):
        name, args = wt.template(inner)
        if name not in EN_NYM:
            continue
        words = []
        vals = positional(args)[1:]
        grouped = ";" in vals
        group = 1
        for i, r in enumerate(vals, 1):
            for part in en_term_parts(wt.plain(r)):
                w = part if isinstance(part, dict) else {"word": part}
                if w["word"] == ";" and "modifiers" not in w:
                    group += 1
                    continue    # a separator between groups of terms
                if grouped:
                    w["group"] = group
                extra = {k: v for k, v in args.items() if v and (
                    re.fullmatch(r"[a-z]+%d" % i, k)
                    or (i == 1 and re.fullmatch(r"[a-z]+", k)))}
                if extra:
                    w["args"] = extra
                words.append(w)
        out.setdefault(EN_NYM[name], []).extend(words)
    return out


def en_senses(lines):
    """Definition lines (#, ##, #:, #*, ...) as a tree of senses."""
    root = []
    stack = []  # (depth, sense)
    last_ex = None
    for marker, rest in lines:
        hashes = len(marker) - len(marker.lstrip("#"))
        tail = marker[hashes:]
        if not tail:
            labels, links, keep = [], [], []
            lead = EN_LEAD_LABELS.match(rest)
            en_text(lead.group(0), labels, links, keep)
            text = en_text(rest[lead.end():], None, links, keep)
            sense = {"text": text}
            if labels:
                sense["labels"] = labels
            tm = [t for t in keep if t["name"] not in EN_LINKS
                  and t["name"] not in EN_GLOSS and t["name"] not in EN_LABEL
                  and t["name"] not in EN_WIKI]
            if tm:
                sense["templates"] = tm
            if links:
                sense["links"] = links
            while stack and stack[-1][0] >= hashes:
                stack.pop()
            (stack[-1][1].setdefault("subsenses", []) if stack
             else root).append(sense)
            stack.append((hashes, sense))
            last_ex = None
            continue
        # a line under a definition belongs to the definition of its depth
        while len(stack) > 1 and stack[-1][0] > hashes:
            stack.pop()
        if not stack:
            continue
        sense = stack[-1][1]
        nyms = en_nyms(rest)
        if nyms:
            for k, v in nyms.items():
                sense.setdefault(k, []).extend(v)
            # what the line says beside the template
            note = en_text(wt.render(
                rest, lambda n, a: "" if n in EN_NYM else None))
            if note:
                sense.setdefault("nym_notes", []).append(note)
            continue
        ex = en_example(rest)
        if ex:
            sense.setdefault("examples", []).append(ex)
            last_ex = ex
            continue
        text = en_text(rest)
        if not text:
            continue
        if len(tail) > 1 and last_ex is not None:
            # a continuation line: the translation of the line above
            last_ex.setdefault("more", []).append(text)
        else:
            last_ex = {"type": "quotation" if "*" in tail else "example",
                       "text": text}
            sense.setdefault("examples", []).append(last_ex)
    return root


def en_terms(body):
    """A list section (Derived terms, Synonyms, ...): the list templates,
    each with its title, and the other lines with their depth."""
    lists = []
    for _, _, inner in wt.find_templates(body):
        name, args = wt.template(inner)
        if not EN_LIST.match(name):
            continue
        lst = {"template": name}
        if args.get("title"):
            lst["title"] = en_text(args["title"])
        more = named(args, ("title",))
        if more:
            lst["args"] = more
        lst["terms"] = [p for r in positional(args)[1:]
                        for p in en_term_parts(en_text(r))]
        lists.append(lst)
    rest = wt.render(body, lambda n, a: "" if EN_LIST.match(n) else None)
    lines = []
    for raw in wt.logical_lines(rest):
        raw = raw.strip()
        m = re.match(r"^([*:#]+)\s*(.*)$", raw, re.S)
        depth, t = (len(m.group(1)), m.group(2)) if m else (0, raw)
        t = en_text(t)
        if t:
            lines.append({"depth": depth, "text": t} if depth > 1 else t)
    out = {}
    if lists:
        out["lists"] = lists
    if lines:
        out["lines"] = lines
    return out


def by_index(args, n):
    """Named arguments of a template with n items, per item: 'q2' belongs to
    the second item, 'q' to the first; 'a', 'aa' (accent) and 's' (syllables) hold for all."""
    out = [dict() for _ in range(n)]
    for k, v in named(args).items():
        m = re.fullmatch(r"(.*?)(\d+)", k)
        i = int(m.group(2)) if m else 1
        if k in ("a", "aa", "s"):
            for o in out:
                o[k] = v
        elif 1 <= i <= n:
            out[i - 1][k] = v
        elif n:
            out[0][k] = v
    return out


def en_pron(body):
    p = defaultdict(list)
    known = ("IPA", "audio", "rhymes", "rhyme", "hyphenation", "hyph",
             "homophones", "homophone", "hmp")
    for raw in wt.logical_lines(body):
        raw = raw.strip()
        if not raw:
            continue
        got = []
        for _, _, inner in wt.find_templates(raw):
            name, args = wt.template(inner)
            pos = positional(args)
            if name == "IPA":
                vals = pos[1:]
                for x, a in zip(vals, by_index(args, len(vals))):
                    if x:
                        got.append(("ipa", {"ipa": x, **({"args": a}
                                                         if a else {})}))
            elif name == "audio":
                a = {"audio": pos[1] if len(pos) > 1 else ""}
                if named(args):
                    a["args"] = named(args)
                if len(pos) > 2 and pos[2]:
                    a["label"] = pos[2]
                got.append(("audio", a))
            elif name in ("rhymes", "rhyme"):
                vals = pos[1:]
                for x, a in zip(vals, by_index(args, len(vals))):
                    if x:
                        got.append(("rhymes", {"rhyme": x, "args": a}
                                    if a else x))
            elif name in ("hyphenation", "hyph"):
                h = " | ".join("·".join(g) for g in split_empty(pos[1:]))
                got.append(("hyphenation", {"parts": h, "args": named(args)}
                            if named(args) else h))
            elif name in ("homophones", "homophone", "hmp"):
                vals = pos[1:]
                for x, a in zip(vals, by_index(args, len(vals))):
                    if x:
                        got.append(("homophones", {"word": x, "args": a}
                                    if a else x))
        # what the line says besides these templates qualifies them
        note = en_text(wt.render(
            raw, lambda n, a: "" if n in known else None)).strip("*:;, ")
        if not got:
            if note:
                p["lines"].append(note)
            continue
        for kind, v in got:
            if note:
                v = {**(v if isinstance(v, dict) else {"value": v}),
                     "note": note}
            p[kind].append(v)
    return dict(p)


def en_section(name, body):
    """A subsection that is not a part of speech."""
    base = re.sub(r"\s*\d+$", "", name)
    if base == "Pronunciation":
        return en_pron(body)
    if base in ("Declension", "Conjugation", "Inflection"):
        tm = [{"name": n, "args": a} for n, a in
              (wt.template(inner) for _, _, inner in wt.find_templates(body))
              if n.startswith("de-")]
        out = {"templates": tm} if tm else {}
        loose = "\n".join(t for t in (
            en_text(x.strip().lstrip("*:# ")) for x in wt.logical_lines(
                wt.render(body, lambda n, a: "" if n.startswith("de-")
                          else None))) if t)
        if loose:
            out["text"] = "\n".join(t for t in (
                en_text(x.strip().lstrip("*:# "))
                for x in wt.logical_lines(body)) if t) if len(tm) > 1 \
                else loose
        return out
    if base in ("Usage notes", "Notes", "Etymology", "Quotations",
                "Collocations"):
        text = "\n".join(
            t for t in (en_text(x.strip().lstrip("*:# "))
                        for x in wt.logical_lines(body)) if t)
        return {"text": text} if text else {}
    return en_terms(body)


def parse_en_raw(item):
    text = wt.remove_files(wt.strip_comments(item["text"]))
    title = item["title"]
    heads = list(EN_HEAD.finditer(text))
    root = {"level": 1, "name": None, "body": "", "children": [],
            "parent": None, "pos": False}
    stack = [root]
    nodes = []
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        level, name, body = len(m.group(1)), m.group(2), text[m.end():end]
        base = re.sub(r"\s*\d+$", "", name)
        while stack[-1]["level"] >= level:
            stack.pop()
        node = {"level": level, "name": name, "base": base, "body": body,
                "children": [], "parent": stack[-1],
                "pos": level > 2 and base not in EN_NOT_POS
                and base not in EN_SKIP
                and bool(re.search(r"^#", body, re.M))}
        stack[-1]["children"].append(node)
        stack.append(node)
        nodes.append(node)

    def has_pos(n):
        return n["pos"] or any(has_pos(c) for c in n["children"])

    def content(n):
        """A section that is not an entry, with the sections under it."""
        c = en_section(n["name"], n["body"])
        for ch in n["children"]:
            if ch["base"] in EN_SKIP or ch["pos"]:
                continue
            sub = content(ch)
            if sub:
                put(c.setdefault("subsections", {}), ch["name"], sub)
        return c

    def etymology(e, n, deep):
        # the sections under an etymology that holds entries reach those
        # entries as shared sections
        c = content(n) if deep else en_section(n["name"], n["body"])
        e["etymology_heading"] = n["name"]
        if c.get("text"):
            e["etymology"] = c["text"]
        if c.get("subsections"):
            e["etymology_subsections"] = c["subsections"]

    # what stands between the language heading and the first section
    page_head = []
    for n in nodes:
        if n["level"] == 2:
            page_head += [{"name": a, "args": b} for a, b in (
                wt.template(inner) for _, _, inner
                in wt.find_templates(n["body"])) if a not in EN_CAT]
    entries = []
    for n in nodes:
        if not n["pos"]:
            continue
        e = {"title": title, "pos": n["name"]}
        chain = []          # ancestors, outermost first
        a = n
        while a["parent"] is not None:
            chain.append(a)
            a = a["parent"]
        chain.reverse()     # [language, ..., n]
        for anc, branch in zip(chain, chain[1:]):
            if anc["level"] > 2 and anc["base"] == "Etymology":
                etymology(e, anc, False)
            kids = anc["children"]
            marks = [i for i, k in enumerate(kids)
                     if k["base"] == "Etymology" and not has_pos(k)]
            at = kids.index(branch)
            lo = max([i for i in marks if i <= at], default=None)
            hi = min([i for i in marks if i > at], default=len(kids))
            first = marks[0] if marks else len(kids)
            for i, k in enumerate(kids):
                if k is branch or has_pos(k) or k["base"] in EN_SKIP:
                    continue
                # on a page that lists "Etymology 1", "Noun", "Etymology 2",
                # "Verb" at one level, a section belongs to the entries that
                # follow its etymology heading
                if not (i < first or (lo is not None and lo <= i < hi)):
                    continue
                if k["base"] == "Etymology":
                    etymology(e, k, True)
                    continue
                c = content(k)
                if c:
                    put(e.setdefault("shared_sections", {}), k["name"], c)
        lines = wt.logical_lines(n["body"])
        head, defs, after = [], [], []
        seen_def = False
        for ln in lines:
            s = ln.strip()
            m = re.match(r"^([#][#*:]*)\s*(.*)$", s, re.S)
            if m:
                seen_def = True
                defs.append((m.group(1), m.group(2)))
            elif not seen_def:
                if s:
                    head.append(s)
            elif s:
                after.append(s)
        ht, head_text = [], []
        for h in head:
            for _, _, inner in wt.find_templates(h):
                a, b = wt.template(inner)
                ht.append({"name": a, "args": b})
            loose = en_text(wt.render(h, lambda a, b: ""))
            if loose:
                head_text.append(loose)
        if ht:
            e["head"] = ht
        if head_text:
            e["head_text"] = head_text
        e["senses"] = en_senses(defs)
        if after:
            t = [x for x in (en_text(a) for a in after) if x]
            if t:
                e["after_senses"] = t
        for ch in n["children"]:
            if ch["pos"] or ch["base"] in EN_SKIP:
                continue
            c = content(ch)
            if c:
                put(e.setdefault("sections", {}), ch["name"], c)
        if page_head:
            e["page_head"] = page_head
        entries.append(e)
    cats = []
    for _, _, inner in wt.find_templates(text):
        a, b = wt.template(inner)
        if a in EN_CAT:
            cats += [x for x in positional(b)[1:] if x]
    cats += re.findall(r"\[\[Category:([^\]|]*)", text)
    if cats:
        for e in entries:
            e["page_categories"] = cats
    if not entries:
        loose = {}
        for n in nodes:
            if n["level"] > 2 and n["base"] not in EN_SKIP:
                c = content(n) if n["parent"]["level"] == 2 else None
                if c:
                    put(loose, n["name"], c)
        e = {"title": title, "pos": None, "sections": loose}
        if page_head:
            e["page_head"] = page_head
        entries.append(e)
    return entries


# ---------------------------------------------------------------- main

PARSERS = {"de-kaikki": parse_kaikki, "en-kaikki": parse_kaikki,
           "de-raw": parse_de_raw, "en-raw": parse_en_raw}


def main():
    with open(ROOT / "data/word-list/word-list.tsv", newline="") as f:
        words = [(int(r["n"]), r["word"])
                 for r in csv.DictReader(f, delimiter="\t")]
    info = {w: {} for _, w in words}
    with open(BUILD / "items.jsonl") as f, \
            open(BUILD / "parsed.jsonl", "w") as out:
        for line in f:
            item = json.loads(line)
            entries = PARSERS[item["source"]](item)
            out.write(json.dumps({"item": item["item"],
                                  "source": item["source"],
                                  "title": item["title"],
                                  "entries": entries},
                                 ensure_ascii=False) + "\n")
            lemma = item["title"]
            if lemma.startswith("Flexion:"):
                lemma = lemma[len("Flexion:"):]
            for w in item["words"]:
                for e in entries:
                    info[w["word"]].setdefault(lemma, []).append(
                        {"item": item["item"], "source": item["source"],
                         "why": w["why"], **e})
    with open(BUILD / "word-info.jsonl", "w") as out:
        for n, w in words:
            out.write(json.dumps({"n": n, "word": w, "lemmas": info[w]},
                                 ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
