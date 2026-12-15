# German flashcards

An Anki deck for learning German: 3,213 words in learning order, each meaning
defined in simple German, with its grammar pattern, its forms, an example
sentence and English help that stays hidden until asked for.

|                                               |                    |
| --------------------------------------------- | ------------------ |
| Words of the word list                        | 3,213              |
| Lemmas with notes                             | 3,119              |
| Lexical units                                 | 3,645              |
| Senses, one sense note each, two cards a note | 4,056              |
| Inflection notes, one card a note             | 2,409              |
| Notes; cards                                  | 6,465; 10,521      |
| Groups of synonyms that share a definition    | 163, of 338 senses |

`docs/SPEC.md` defines every term and rule of the deck (`S1`, `S2`, ...).

## Build

```sh
make
```

It needs `python3` (3.11 or later) and nothing else. It writes the tables of the
notes and the package `build/german-v1.apkg`, and tests both. The same tables
give the same package, byte for byte, with the same Python and zlib; with Python
3.14.10 the package of this version has the SHA-256
`e7ba26f8e02dff13abd501b54d3c2aebc0e4de4d5cf312bc8abcf88faa82d727`.

`make review` also writes `build/review/notes.md`: every note in the order of
the deck, one field per line.

## Import into Anki

Into a collection without the deck, the package imports with Anki's default
settings.

Over an earlier release of the deck, two settings of the import dialogue are
changed:

1. "Merge note types": on.
2. "Update notes": "Always".

Then no note or card is added, every note is brought up to date, and the review
state of every card is kept.

- With "If newer", the sense notes keep their old fields and the new ones stay
  empty. With Anki's defaults they are left as they were and an empty note type
  `Bedeutung+` appears. A second import with the two settings above repairs
  both.
- "Always" replaces a note whole: what was changed by hand in a field or in the
  tags of a note of the deck is lost.
- The merge changes the note type, which Anki cannot sync in the ordinary way:
  sync every device first, import on one, upload from it, and download on the
  others.

What was tested: the import with the library of Anki 26.11 (`make import-test`),
not in the window of the program, and not the sync. The layout of the cards was
looked at in a browser; the key `h` in Anki and the button `Englisch` in
AnkiDroid are untested.

## What is where

| Path                                | Content                                                   |
| ----------------------------------- | --------------------------------------------------------- |
| `data/word-list/word-list.tsv`      | the word list: position `n` and `word`, in learning order |
| `data/word-list/how-it-was-made.md` | how the word list was made                                |
| `data/numbering/numbering.tsv`      | the locked ids and numbers of the senses (S6.4)           |
| `tables/senses.tsv`                 | the senses, with every text of their cards                |
| `tables/forms.tsv`                  | the forms of every sense                                  |
| `tables/simple-german.txt`          | the vocabulary of simple German (S1)                      |
| `tables/accepted.tsv`               | the texts that are kept against a test                    |
| `code/units.py`                     | paradigms, notations (S2.9) and inflection lines (S7.2)   |
| `code/notes.py`                     | ids, numbers and the tables of the notes                  |
| `code/deck.py`                      | the package, with the card types and their styling        |
| `code/check.py`                     | the tests of the tables and of the package                |
| `code/review.py`                    | the deck as a text to read                                |
| `code/tables.py`                    | paths, reading and writing of tables                      |
| `docs/SPEC.md`                      | the rules of the deck                                     |
| `build/`                            | what `make` writes; not under version control             |

No build changes `data/`. The numbering table is the only file there that this
project makes: `python3 code/notes.py lock` writes its next version to
`.work/incoming/numbering/`, from where it is moved by hand.

## The tables

A table has one row per line, tabs between the columns, and their names in the
first line. No value is quoted.

**`tables/senses.tsv`**: one row per sense, in the order of the deck (S3.2).

| Column            | Content                                                                                                                      |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `n`, `word`       | the position and the word of the word list                                                                                   |
| `lemma`, `pos`    | the lemma (S2.2) and its part of speech, by its German name (S2.3)                                                           |
| `sense`           | a number that tells apart the senses of a word in one part of speech; with `lemma` and `pos` it is the key of the sense (S1) |
| `rank`            | the rank of the sense within its word (S4.5)                                                                                 |
| `pattern`         | the pattern in the notation of S2.9, without article                                                                         |
| `register`        | `neutral`, `colloquial` or `formal`                                                                                          |
| `english`         | the English gloss; with the register it is the English helper (S5.3)                                                         |
| `definition`      | the definition that the cards show (S5.1), the shared one in a group of synonyms                                             |
| `synonym_number`  | the number within a group of synonyms (S5.4), or empty                                                                       |
| `usage`           | the usage helper (S6.3), or empty                                                                                            |
| `example`         | the example (S5.5), the forms of the lemma between asterisks                                                                 |
| `example_english` | its translation, the words that render the lemma between asterisks                                                           |

**`tables/forms.tsv`**: one row per sense and property; `word`, `pos` and
`sense` name the sense.

| Column     | Content                                                                                                                                                                               |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `property` | noun: `gender`, `genitive`, `plural`, `class`; verb: `present`, `preterite`, `participle`, `auxiliary`; adjective and adverb: `comparative`, `superlative`; name: `gender`, `article` |
| `value`    | the value; two values with `\|` between them, the more usual one first; `-` for none                                                                                                  |
| `basis`    | what the value rests on, see below                                                                                                                                                    |

The bases of the 13,934 values:

| Basis         | Values | Meaning                                                                                                                                          |
| ------------- | ------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `confirmed`   | 13,233 | two models wrote the value alike, and a reference work holds it                                                                                  |
| `settled`     | 93     | the two differed, and the reference works hold this one alone                                                                                    |
| `reader`      | 339    | set in a reading of the whole deck, by a model                                                                                                   |
| `conflict`    | 205    | the two agreed, and a reference work holds something else for the lemma; 195 of these values say that the sense has no plural or is not compared |
| `unconfirmed` | 64     | the two agreed, and no reference work has the word                                                                                               |

**`tables/accepted.tsv`**: `key`, `text` and `note`. A definition or an example
that `code/check.py` would mark, kept with its reason: a word outside simple
German that cannot be avoided (S5.2), a word that only looks built on the stem
of the lemma (S5.1), a sentence that another card has with another word (S5.5).

## Changing the deck

A text of a card is changed in `tables/senses.tsv`, a form in
`tables/forms.tsv`; then `make`. A sense keeps its id, its number and the review
state of its cards as long as its key is the same (S6.4). Before a changed
package is given out, `RELEASED` in `code/deck.py` is raised.

`code/check.py` tests what a program can see of the rules. It does not test that
a text is good German or that it says what the sense means.

## Work on the code

```sh
make venv      # .venv with black, ruff, mypy and mdformat
make lint      # the four, as set in pyproject.toml
make format    # black, the fixes of ruff, and mdformat for the documents
make venv-anki # adds the library of Anki
make import-test OLD=path/to/an-earlier-release.apkg
```

Every cache, the bytecode of Python included, goes to `.venv/cache`.

## What the deck rests on

The senses, patterns, forms, definitions, examples and translations were written
by language models, checked by further runs of models and against the works
named in `ATTRIBUTION.md`, and read in full by a model. No person who speaks
German as a first language has read the deck, so a mistake that every model
makes alike can still be in it.

## Left for later versions

- the greetings *Guten Abend* and *Gute Nacht*: `Abend` and `Nacht` have no
  sense as a greeting, unlike `Morgen` and `Tag` (S2.9)
- a better tie between a sense card and its forms where the form tells the sense
  (`hängen`: *hing* against *hängte*; `die Bank`: *Banken* against *Bänke*). 47
  pairs of lemma and part of speech have more than one inflection note. Putting
  the inflection line on the back of the sense card is ruled out: less on a card
  works better
- the parts of speech out of scope (S4.2); the prepositions may fit grammar
  cards better than sense notes
- the pattern codes `irgendwo`, `irgendwohin`, `irgendwoher` and `irgendwie`
  (S2.9) are German words themselves: either the learner knows them by the time
  they appear on a card, or they are written in another way
- senses that a card named beside its own and no longer does: `frei` "free of
  charge" and "at liberty", `wiegen` "find out the weight of", `Ausdruck` "look
  on a face", `Anerkennung` "praise", `Objekt` in grammar, `schlagen` "beat an
  opponent", `wahnsinnig` "insane"
- the groups of synonyms whose members differ only in the frame (`brechen` and
  `sich übergeben`, `antworten` and `beantworten`): S5.4 keeps such senses
  apart, and eight groups still join them
- further cards for forms
- a reading of the deck by a person who speaks German as a first language
- more words, up to about 15,000; a deck for grammar
- `code/check.py` requires the numbers of a lemma to run without a gap; a
  release that retires a sense (S6.4) has to change that test

## Licence

Copyright (c) 2026 Franco Schmidt. Everything here, the deck included, is under
CC BY-NC-SA 4.0: free to use, change and share with credit and under the same
licence, not for commercial use. A commercial use needs the author's permission.
One table, `tables/simple-german.txt`, is adapted from Wiktionary and is under
CC BY-SA 4.0; it is no part of the deck. `LICENSE` has the terms,
`ATTRIBUTION.md` the credits.
