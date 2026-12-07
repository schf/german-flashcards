"""Small wikitext helpers shared by the two raw-page parsers."""
import re

COMMENT = re.compile(r"<!--.*?-->", re.S)
REF = re.compile(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", re.S)
TAG = re.compile(r"</?(?:sup|sub|small|big|span|div|br|nowiki|u|s|i|b|center|"
                 r"includeonly|noinclude)(?=\s|/?>)[^>]*>")
SUP = re.compile(r"<sup>(.*?)</sup>", re.S)
SUB = re.compile(r"<sub>(.*?)</sub>", re.S)
QUOTES = re.compile(r"'{2,}")
PIPE = "&#124;"
FILE = re.compile(r"\[\[(?:Bild|Datei|File|Image):", re.I)


def strip_comments(text):
    """Comments removed; a pipe written as text is kept out of the way of
    the argument splitter until plain() puts it back."""
    text = COMMENT.sub("", text)
    return re.sub(r"<nowiki>\s*\|\s*</nowiki>", PIPE, text)


def quotes(m):
    """A run of quote marks: 2, 3 and 5 are italic and bold; of a run of 4,
    or of more than 5, the surplus are apostrophes."""
    n = len(m.group(0))
    return "'" if n == 4 else "'" * (n - 5) if n > 5 else ""


def find_templates(text):
    """Top-level templates of a text: list of (start, end, inner)."""
    out = []
    depth = 0
    start = None
    i = 0
    n = len(text)
    while i < n - 1:
        two = text[i:i + 2]
        if two == "{{":
            if depth == 0:
                start = i
            depth += 1
            i += 2
        elif two == "}}" and depth:
            depth -= 1
            i += 2
            if depth == 0:
                out.append((start, i, text[start + 2:i - 2]))
        else:
            i += 1
    return out


def split_args(inner):
    """Split the inside of a template on its top-level pipes."""
    parts = []
    cur = []
    curly = square = 0
    i = 0
    n = len(inner)
    while i < n:
        two = inner[i:i + 2]
        if two == "{{":
            curly += 1
            cur.append(two)
            i += 2
        elif two == "}}" and curly:
            curly -= 1
            cur.append(two)
            i += 2
        elif two == "[[":
            square += 1
            cur.append(two)
            i += 2
        elif two == "]]" and square:
            square -= 1
            cur.append(two)
            i += 2
        elif inner[i] == "|" and not curly and not square:
            parts.append("".join(cur))
            cur = []
            i += 1
        else:
            cur.append(inner[i])
            i += 1
    parts.append("".join(cur))
    return parts


def template(inner):
    """name and args of a template; positional args get the keys '1', '2'."""
    parts = split_args(inner)
    name = parts[0].strip()
    args = {}
    pos = 0
    for p in parts[1:]:
        m = re.match(r"\s*([^=\[\]{}<>|]*?)\s*=", p)
        if m and "{{" not in m.group(1):
            args[m.group(1)] = p[m.end():].strip()
        else:
            pos += 1
            args[str(pos)] = p.strip()
    return name, args


def remove_files(text):
    """Remove [[Bild:...]] / [[File:...]] links, which can nest links."""
    while True:
        m = FILE.search(text)
        if not m:
            return text
        depth = 0
        i = m.start()
        while i < len(text) - 1:
            two = text[i:i + 2]
            if two == "[[":
                depth += 1
                i += 2
            elif two == "]]":
                depth -= 1
                i += 2
                if depth == 0:
                    break
            else:
                i += 1
        else:
            i = len(text)
        text = text[:m.start()] + text[i:]


LINK = re.compile(r"\[\[([^\[\]|]*)(?:\|([^\[\]]*))?\]\]")
EXT = re.compile(r"\[(?:https?:)?//\S+\s+([^\]]*)\]")


def plain(text, links=None):
    """Links to their shown text, quote marks for bold and italic removed,
    references and layout tags removed, an exponent written ^x and a
    subscript _x. Templates are left as they are."""
    text = REF.sub("", text)
    text = re.sub(r"<br\s*/?>", " ", text)
    text = SUP.sub(r"^\1", text)
    text = SUB.sub(r"_\1", text)
    text = TAG.sub("", text)

    def link(m):
        target, shown = m.group(1), m.group(2)
        if links is not None and target and not target.startswith(
                ("w:", "s:", "Kategorie:", "Category:", ":")):
            if target.split("#")[0]:
                links.append(target.split("#")[0])
        if target.startswith(("Kategorie:", "Category:")):
            return ""
        if shown is not None:
            return shown
        return target[1:] if target.startswith(":") else target
    prev = None
    while prev != text:
        prev = text
        text = LINK.sub(link, text)
    text = EXT.sub(r"\1", text)
    text = QUOTES.sub(quotes, text)
    text = text.replace("&nbsp;", " ").replace("&#32;", " ")
    text = text.replace(PIPE, "|")
    return re.sub(r"[ \t]+", " ", text).strip()


def render(text, handler):
    """Replace every template, innermost first, by handler(name, args, raw);
    a handler that returns None leaves the template as written."""
    out = []
    last = 0
    for start, end, inner in find_templates(text):
        out.append(text[last:start])
        inner = render(inner, handler)
        name, args = template(inner)
        r = handler(name, args)
        out.append("{{" + inner + "}}" if r is None else r)
        last = end
    out.append(text[last:])
    return "".join(out)


def logical_lines(text):
    """Lines of a text; a template that spans several lines stays whole."""
    out = []
    cur = []
    depth = 0
    for line in text.split("\n"):
        cur.append(line)
        depth += line.count("{{") - line.count("}}")
        if depth <= 0:
            out.append("\n".join(cur))
            cur = []
            depth = 0
    if cur:
        out.append("\n".join(cur))
    return out
