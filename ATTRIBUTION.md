# Attribution

## What the deck is made of

The senses of the words, their grammar patterns, their forms, the definitions in
simple German, the English glosses, the example sentences and their English
translations were written by language models (Claude Sonnet 5.5, Claude Opus 5.5
and Claude Fable 5.2) from their own knowledge of German. They were checked by
further runs of the models, against the works below, and in a last reading by a
model. No person who speaks German as a first language has read the deck. No
text of a dictionary or of another reference work stands on a card.

## Word list

The words of the deck and their order are the word list,
`data/word-list/word-list.tsv`. It is an adaptation of the vocabulary of:

**Deutsch im Blick**, 2nd edition (2017), by Zsuzsanna Abrams. Center for Open
Educational Resources and Language Learning (COERLL), The University of Texas at
Austin. https://coerll.utexas.edu/dib/, licensed under the Creative Commons
Attribution 4.0 International License (CC BY 4.0),
https://creativecommons.org/licenses/by/4.0/.

What was changed:

1. **Extraction.** The words that the course makes the learner use were taken
   from its ten chapters in the order of the book, one row per base form, with
   the help of a language model and checked by a program against the text.
2. **Adaptation for adults who have moved to Germany.** Words for university or
   US student life, words of pronunciation drills, exercise language, words tied
   to a single reading text and redundant variants were removed (1,300 of 4,028
   rows). Ten base forms were corrected or normalised.
3. **Additions.** 485 words that are not in the course were added: everyday life
   in Germany (authorities, housing, work, health, money, school), the
   naturalisation test, words needed to write simple definitions, and grammar
   terms.
4. **New order.** The list was put into four stages, each of which passes
   through the same sixteen situations of life. Inside a situation the order of
   the course was kept where possible.
5. **Review.** The selection was compared with published word lists for learners
   only through a capped, unordered sample of missing words. No content, order
   or level of those lists was copied.

`data/word-list/how-it-was-made.md` outlines the steps.

The German word frequencies of **wordfreq** were consulted in steps 2 and 3, to
find candidate words and to look again at common words that had been cut: Robyn
Speer (2022). rspeer/wordfreq: v3.0 (v3.0.2). Zenodo.
https://doi.org/10.5281/zenodo.7199437. Its data is licensed under CC BY-SA 4.0
and is built in part from other sources, among them SUBTLEX and the Google Books
Ngram data, which were used only through wordfreq. No frequency value, rank or
word list of wordfreq is part of the word list, and no word was placed in it by
its frequency.

## Wiktionary

The German Wiktionary (https://de.wiktionary.org) and the English Wiktionary
(https://en.wiktionary.org), by their contributors, are licensed under the
Creative Commons Attribution-ShareAlike 4.0 International License (CC BY-SA
4.0), https://creativecommons.org/licenses/by-sa/4.0/. The history of each
entry, with its authors, is on its page in the Wiktionary it comes from.

What was made of it:

- `tables/simple-german.txt` is an adaptation of Wiktionary: most of its words
  are the inflected forms that the entries of the two Wiktionaries list for the
  words of the word list.
- The forms of every sense were compared with the paradigms of Wiktionary, and
  the senses with its entries. No definition, gloss or example of Wiktionary is
  on a card.

Two forms of each Wiktionary were used: the page dumps of the Wikimedia
Foundation, and the machine-readable extracts of kaikki.org, made with
Wiktextract:

Tatu Ylonen: Wiktextract: Wiktionary as Machine-Readable Structured Data.
Proceedings of the 13th Conference on Language Resources and Evaluation (LREC),
pp. 1317-1325, Marseille, 20-25 June 2022. https://kaikki.org

| File                                                                                             | Dump of    | SHA-1                                      |
| ------------------------------------------------------------------------------------------------ | ---------- | ------------------------------------------ |
| `https://kaikki.org/dewiktionary/Deutsch/kaikki.org-dictionary-Deutsch.jsonl.gz`                 | 2026-11-01 | `cff838460d5aa4aae16c655f88e788ec88722965` |
| `https://kaikki.org/dictionary/German/kaikki.org-dictionary-German.jsonl.gz`                     | 2026-10-01 | `f9813c57c7ce8cfcdb50309b9275474ef0a0cd2c` |
| `https://dumps.wikimedia.org/dewiktionary/20261101/dewiktionary-20261101-pages-articles.xml.bz2` | 2026-11-01 | `81ba2bd8b624c71c9242026555f5bc011070faa4` |
| `https://dumps.wikimedia.org/enwiktionary/20261001/enwiktionary-20261001-pages-articles.xml.bz2` | 2026-10-01 | `f9ed426c69c6b21d026613bd0f200c2aaa1145e9` |

The extracts were downloaded on 4 December 2026, the dumps on 6 December 2026.
kaikki.org serves only its latest extract under these addresses and publishes no
checksums; those of the extracts were computed on the files as downloaded.

## OpenThesaurus

OpenThesaurus (https://www.openthesaurus.de), by its contributors, is offered
under the GNU Lesser General Public License 2.1 or under CC BY-SA 4.0; it is
used here under CC BY-SA 4.0. Pairs of words of the deck that stand in one of
its sets of synonyms (text version, downloaded on 12 December 2026) were
candidates for the groups of synonyms of the deck. Which senses share a
definition was decided by a language model for each pair and then in the last
reading.

## Works used for comparison only

The forms were also compared with:

- the word lists of the Goethe-Institut for the examinations A1, A2 and B1
  (https://www.goethe.de; copyright of the Goethe-Institut);
- Ding, the German-English dictionary of TU Chemnitz, by Frank Richter, as
  packaged by Debian (`trans-de-en` 1.9-10; GNU General Public License, version
  2 or later);
- E-VALBU, the valency dictionary of the Leibniz-Institut für Deutsche Sprache
  (https://grammis.ids-mannheim.de/verbvalenz).

They were fetched on 13 December 2026. Nothing of them is on a card or in a
table: the column `basis` of `tables/forms.tsv` says only whether these works
and Wiktionary hold a value (`README.md`).

Neither Wiktionary, kaikki.org, the author and the publisher of "Deutsch im
Blick", the author of wordfreq, OpenThesaurus, the Goethe-Institut, the authors
of Ding nor the Leibniz-Institut für Deutsche Sprache endorse this deck or have
any connection to it.
