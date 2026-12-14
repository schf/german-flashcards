#!/usr/bin/env python3
"""The Anki package (S8).

    deck.py  -> build/german-v1.apkg

Reads build/sense-notes.tsv, build/inflection-notes.tsv and
build/deck-order.tsv (code/notes.py). The package is written with the
standard library alone: an SQLite collection in the format that Anki calls
schema 11 (`collection.anki2`), zipped with an empty media list.

The GUID of a note is derived from its permanent id (S6.4), from `SOURCE`,
the name of the series of ids, and from nothing else, so a second import
updates a note and keeps its scheduling. The new cards are due in the order
of the deck (S3.2); the two cards of a sense note follow each other.

`RELEASED` is the modification time of every note, card and note type. Anki
updates a note on import only when the imported one is newer, so it is
raised for every package that is given out, to a time later than the import
of the package before it. It is also the time of the files inside the
package, so that the same tables give the same package, byte for byte.
"""

import hashlib
import html
import json
import re
import sqlite3
import time
import zipfile
from typing import Any

import tables

PACKAGE = tables.BUILD / "german-v1.apkg"
DECK_ID = 1765000000001
SENSE_MODEL = 1765000000002
FORM_MODEL = 1765000000003
NOTE_BASE = 1765000100000
CARD_BASE = 1765000200000
CREATED = 1765000000  # fixed, so that a build is reproducible
# The licence and the credits travel with the package (LICENSE,
# ATTRIBUTION.md).
DESCRIPTION = (
    "German flashcards. Copyright (c) 2026 Franco Schmidt. Licensed under "
    '<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA '
    "4.0</a>: free to use, change and share with credit and under the same "
    "licence, not for commercial use. For any other use, ask the author: "
    "francosr98@gmail.com. The words and their order are adapted from "
    '"Deutsch im Blick", 2nd edition (2017), by Zsuzsanna Abrams, COERLL, The '
    "University of Texas at Austin (CC BY 4.0). Source, licence and all "
    'credits: <a href="https://github.com/schf/german-flashcards">'
    "github.com/schf/german-flashcards</a>"
)

RELEASED = 1797260400  # 14 December 2026, 15:00 UTC
SOURCE = "german-2"
CSS = """.card { font-family: sans-serif; font-size: 22px; text-align: center;
  color: black; background-color: white; }
hr { border: 0; border-top: 1px solid #ddd; margin: 14px 0; }
.einheit { font-weight: bold; }
.beispiel { font-size: 20px; font-style: italic; color: #333;
  margin-top: 18px; }
.hinweis { font-size: 18px; margin-top: 8px; }
.hilfe { color: #555; font-size: 18px; margin-top: 18px; }
.satz { font-style: italic; margin-top: 8px; }
.knopf { margin-top: 18px; font-size: 16px; color: #555;
  background-color: white; border: 1px solid #ccc; border-radius: 4px;
  padding: 4px 14px; }
"""
SENSE_FIELDS = [
    "Lemma",
    "Lexikalische Einheit",
    "Definition",
    "Synonymnummer",
    "Englische Hilfe",
    "Gebrauchshinweis",
    "Beispiel",
    "Beispiel Englisch",
]
# The English helper and the translation of the example are hidden until the
# button or the key `h` is pressed.
# The key is bound once for the life of the page; a card without a helper on
# its side has no element `hilfe`, and the key does nothing there.
HELP = """<div id="hilfe" hidden><div class="hilfe">{{Englische Hilfe}}</div>
<div class="hilfe satz">{{Beispiel Englisch}}</div></div>
<button id="knopf" class="knopf" onclick="dkHilfe()">Englisch</button>
<script>
window.dkHilfe = function () {
  var h = document.getElementById("hilfe");
  var k = document.getElementById("knopf");
  if (h) { h.hidden = false; }
  if (k) { k.style.display = "none"; }
};
if (!window.dkTaste) {
  window.dkTaste = true;
  document.addEventListener("keydown", function (e) {
    if (e.key === "h" && !e.ctrlKey && !e.altKey && !e.metaKey) {
      window.dkHilfe();
    }
  });
}
</script>"""
# On the card that asks for the definition, a lexical unit that is written
# like the front (`hallo - 1`) is not shown a second time.
SAME = """<script>
(function () {
  var v = document.getElementById("vorn");
  var e = document.getElementById("einheit");
  if (v && e && v.textContent.trim() === e.textContent.trim()) {
    e.style.display = "none";
  }
})();
</script>"""
LINE = '{{FrontSide}}<hr id="answer">'
BACK_REST = (
    '<div class="beispiel">{{Beispiel}}</div>'
    '{{#Gebrauchshinweis}}<div class="hinweis">{{Gebrauchshinweis}}'
    "</div>{{/Gebrauchshinweis}}" + HELP
)
SENSE_CARDS = [
    (
        "Lemma zu Definition",
        '<div id="vorn">{{Lemma}}</div>',
        LINE + '<div id="einheit" class="einheit">{{Lexikalische Einheit}}</div>'
        "<div>{{Definition}}</div>" + BACK_REST + SAME,
    ),
    (
        "Definition zu Lemma",
        "{{Definition}}{{#Synonymnummer}} - {{Synonymnummer}}{{/Synonymnummer}}",
        LINE + '<div class="einheit">{{Lexikalische Einheit}}</div>' + BACK_REST,
    ),
]
FORM_FIELDS = ["Lemma", "Formen"]
FORM_CARDS = [("Formen", "{{Lemma}}<br>Formen", LINE + "{{Formen}}")]

SCHEMA = """
CREATE TABLE col (id integer primary key, crt integer not null,
  mod integer not null, scm integer not null, ver integer not null,
  dty integer not null, usn integer not null, ls integer not null,
  conf text not null, models text not null, decks text not null,
  dconf text not null, tags text not null);
CREATE TABLE notes (id integer primary key, guid text not null,
  mid integer not null, mod integer not null, usn integer not null,
  tags text not null, flds text not null, sfld integer not null,
  csum integer not null, flags integer not null, data text not null);
CREATE TABLE cards (id integer primary key, nid integer not null,
  did integer not null, ord integer not null, mod integer not null,
  usn integer not null, type integer not null, queue integer not null,
  due integer not null, ivl integer not null, factor integer not null,
  reps integer not null, lapses integer not null, left integer not null,
  odue integer not null, odid integer not null, flags integer not null,
  data text not null);
CREATE TABLE revlog (id integer primary key, cid integer not null,
  usn integer not null, ease integer not null, ivl integer not null,
  lastIvl integer not null, factor integer not null, time integer not null,
  type integer not null);
CREATE TABLE graves (usn integer not null, oid integer not null,
  type integer not null);
CREATE INDEX ix_notes_usn on notes (usn);
CREATE INDEX ix_cards_usn on cards (usn);
CREATE INDEX ix_revlog_usn on revlog (usn);
CREATE INDEX ix_cards_nid on cards (nid);
CREATE INDEX ix_cards_sched on cards (did, queue, due);
CREATE INDEX ix_revlog_cid on revlog (cid);
CREATE INDEX ix_notes_csum on notes (csum);
"""


def model(
    mid: int, name: str, fields: list[str], cards: list[tuple[str, str, str]]
) -> dict[str, Any]:
    return {
        "id": mid,
        "name": name,
        "type": 0,
        "mod": RELEASED,
        "usn": -1,
        "sortf": 0,
        "did": DECK_ID,
        "css": CSS,
        "tags": [],
        "vers": [],
        "latexPre": "",
        "latexPost": "",
        "latexsvg": False,
        "req": [[i, "any", [0]] for i in range(len(cards))],
        "flds": [
            {
                "name": f,
                "ord": i,
                "sticky": False,
                "rtl": False,
                "font": "Arial",
                "size": 20,
                "media": [],
            }
            for i, f in enumerate(fields)
        ],
        "tmpls": [
            {
                "name": n,
                "ord": i,
                "qfmt": q,
                "afmt": a,
                "did": None,
                "bqfmt": "",
                "bafmt": "",
            }
            for i, (n, q, a) in enumerate(cards)
        ],
    }


def deck(did: int, name: str) -> dict[str, Any]:
    return {
        "id": did,
        "name": name,
        "mod": RELEASED,
        "usn": -1,
        "desc": DESCRIPTION if did == DECK_ID else "",
        "dyn": 0,
        "conf": 1,
        "collapsed": False,
        "extendNew": 0,
        "extendRev": 0,
        "newToday": [0, 0],
        "revToday": [0, 0],
        "lrnToday": [0, 0],
        "timeToday": [0, 0],
    }


DCONF = {
    "1": {
        "id": 1,
        "name": "Standard",
        "mod": 0,
        "usn": 0,
        "maxTaken": 60,
        "autoplay": True,
        "timer": 0,
        "replayq": True,
        "dyn": False,
        "new": {
            "bury": False,
            "delays": [1, 10],
            "initialFactor": 2500,
            "ints": [1, 4, 7],
            "order": 1,
            "perDay": 20,
            "separate": True,
        },
        "lapse": {
            "delays": [10],
            "leechAction": 0,
            "leechFails": 8,
            "minInt": 1,
            "mult": 0,
        },
        "rev": {
            "bury": False,
            "ease4": 1.3,
            "fuzz": 0.05,
            "ivlFct": 1,
            "maxIvl": 36500,
            "minSpace": 1,
            "perDay": 200,
        },
    }
}
CONF = {
    "activeDecks": [1],
    "curDeck": 1,
    "newSpread": 0,
    "collapseTime": 1200,
    "timeLim": 0,
    "estTimes": True,
    "dueCounts": True,
    "curModel": None,
    "nextPos": 1,
    "sortType": "noteFld",
    "sortBackwards": False,
    "addToCur": True,
}


def bold(text: str) -> str:
    """The marked words of an example (`*word*`) in bold."""
    return re.sub(r"\*([^*]+)\*", r"<b>\1</b>", text)


def guid(permanent_id: str) -> str:
    return hashlib.sha1(f"{SOURCE}:{permanent_id}".encode()).hexdigest()[:16]


def main() -> None:
    sense = {r["id"]: r for r in tables.read(tables.BUILD / "sense-notes.tsv")}
    infl = {
        r["inflection_id"]: r
        for r in tables.read(tables.BUILD / "inflection-notes.tsv")
    }
    path = tables.BUILD / "collection.anki2"
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    models = {
        str(SENSE_MODEL): model(SENSE_MODEL, "Bedeutung", SENSE_FIELDS, SENSE_CARDS),
        str(FORM_MODEL): model(FORM_MODEL, "Formen", FORM_FIELDS, FORM_CARDS),
    }
    decks = {"1": deck(1, "Standard"), str(DECK_ID): deck(DECK_ID, "Deutsch")}
    db.execute(
        "INSERT INTO col VALUES (1,?,?,?,11,0,0,0,?,?,?,?,'{}')",
        (
            CREATED,
            RELEASED * 1000,
            CREATED * 1000,
            json.dumps(CONF),
            json.dumps(models),
            json.dumps(decks),
            json.dumps(DCONF),
        ),
    )
    nid, cid, due = NOTE_BASE, CARD_BASE, 0
    for r in tables.read(tables.BUILD / "deck-order.tsv"):
        if r["kind"] == "sense":
            s = sense[r["id"]]
            mid, ncards = SENSE_MODEL, 2
            fields = [
                s["numbered_lemma"],
                s["numbered_unit"],
                s["definition"],
                s["synonym_number"],
                s["helper"],
                s["usage"],
                s["example"],
                s["example_english"],
            ]
        else:
            f = infl[r["id"]]
            mid, ncards = FORM_MODEL, 1
            fields = [f["lemma_with_numbers"], f["inflection_line"]]
        nid += 1
        fields = [bold(html.escape(x, quote=False)) for x in fields]
        csum = int(hashlib.sha1(fields[0].encode()).hexdigest()[:8], 16)
        db.execute(
            "INSERT INTO notes VALUES (?,?,?,?,-1,'',?,?,?,0,'')",
            (nid, guid(r["id"]), mid, RELEASED, "\x1f".join(fields), fields[0], csum),
        )
        for o in range(ncards):
            cid += 1
            due += 1
            db.execute(
                "INSERT INTO cards VALUES " "(?,?,?,?,?,-1,0,0,?,0,0,0,0,0,0,0,0,'')",
                (cid, nid, DECK_ID, o, RELEASED, due),
            )
    db.commit()
    db.close()
    with zipfile.ZipFile(PACKAGE, "w") as z:
        for name, data in (("collection.anki2", path.read_bytes()), ("media", b"{}")):
            info = zipfile.ZipInfo(name, time.gmtime(RELEASED)[:6])
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    path.unlink()
    print(nid - NOTE_BASE, "notes,", cid - CARD_BASE, "cards in", PACKAGE.name)


if __name__ == "__main__":
    main()
