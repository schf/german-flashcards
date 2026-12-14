# Attribution

## What the deck is made of

The senses of the words, their grammar patterns, their forms, the definitions in
simple German, the English glosses, the example sentences and their English
translations were written by language models (Claude Sonnet 5.5, Claude Opus 5.5
and Claude Fable 5.2) from their own knowledge of German. They were then checked
against the works below (the example sentences only in the words that they may
use), by further runs of the models, and in a last reading by a model. No person
who speaks German as a first language has read the deck. `docs/PLAN.md` (D6, D7
and D13) describes every step. No text of a dictionary or of another reference
stands on a card.

The deck and the tables under `judgements/` build on the following works.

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

Two forms of each were used: the page dumps of the Wikimedia Foundation
(https://dumps.wikimedia.org), and the machine-readable extracts of kaikki.org,
made with Wiktextract:

Tatu Ylonen: Wiktextract: Wiktionary as Machine-Readable Structured Data.
Proceedings of the 13th Conference on Language Resources and Evaluation (LREC),
pp. 1317-1325, Marseille, 20-25 June 2022. https://kaikki.org

The exact files, with their dates and checksums, are listed in
`data/SOURCES.md`.

What was made of it:

- The tables of the reference (`docs/PLAN.md`, D3 and D4; `docs/SPEC.md`, S9)
  are adaptations of Wiktionary. Changes made: entries were selected for the
  words of the word list; their definitions were merged into senses, and English
  wordings were written where one was missing; grammar patterns were written for
  the senses; forms were assigned to senses. Language models did most of these
  steps.
- Three tables of the check of the deck hold values of its paradigms or
  statements about its entries: `forms-status.tsv`, `forms-vs-wiktionary.tsv`
  and `wiktionary-flags.tsv` in `judgements/alt/`.
- For the deck, the forms of every sense were compared with the paradigms of
  Wiktionary and the senses with its entries, and the forms that its entries
  list are a part of the list of words that a definition or an example may use.
  No definition, gloss or example of Wiktionary is on a card.

## OpenThesaurus

OpenThesaurus (https://www.openthesaurus.de), by its contributors, is offered
under the GNU Lesser General Public License 2.1 or under CC BY-SA 4.0; it is
used here under CC BY-SA 4.0. The rows of `judgements/synonyms.tsv` whose column
`found_by` is `source` are pairs of words of the deck that stand in one of its
sets of synonyms. Such a pair was only a candidate: whether two senses share a
text on their cards was decided by a language model and then in the last
reading.

## References used for comparison only

The forms were also compared with:

- the word lists of the Goethe-Institut for the examinations A1, A2 and B1
  (copyright of the Goethe-Institut);
- Ding, the German-English dictionary of TU Chemnitz, by Frank Richter (GNU
  General Public License, version 2 or later);
- E-VALBU, the valency dictionary of the Leibniz-Institut für Deutsche Sprache
  (https://grammis.ids-mannheim.de/verbvalenz).

Nothing of them is on a card or in a table. Their addresses, the dates of
download and their licences are in `judgements/alt/REFERENCES.md`.

Neither Wiktionary, kaikki.org, the author and the publisher of "Deutsch im
Blick", the author of wordfreq, OpenThesaurus, the Goethe-Institut, the authors
of Ding nor the Leibniz-Institut für Deutsche Sprache endorse this deck or have
any connection to it.
