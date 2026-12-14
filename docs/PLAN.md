# Plan

The objective of this project is a German Anki deck. So that the user can start
studying soon, a basic v1 is done first, for the user's own study, and later
improved in rounds, with a v2, v3 and so on.

Specifications (terms, rules, formats) are in `SPEC.md`, in sections `S1`, `S2`,
and so on. This file says what has to exist, in which order, what is done, and
what is still to decide.

## How this file works

- **Deliverables and requirements.** Deliverables (`D1`, `D2`, ...) are things
  that exist. Requirements are things that are true about deliverables; where
  a requirement is a rule of the deck, it is written in the spec and cited
  here by its section. A deliverable is done when all its requirements are
  true; a version is done when its last deliverable is. File order is build
  order: a deliverable appears below everything it needs.
- **Open decisions.** A decision that is not taken yet is an entry `O1`, `O2`,
  ... in "Open decisions" below. Each says what is to decide, where the
  discussion stands, and what has to be seen in the data before deciding. A
  requirement that cannot be met before a decision is taken cites it as
  "blocked by". An entry is deleted when its decision is taken and written
  into the spec or into a deliverable; its number is not used again, so the
  numbers have gaps.
- **Where things are.**
    - `data/`: inputs. No build changes them. Two files are made by the project
      and then become inputs: `data/sense-forms/sense-forms.tsv` (D3) and the
      numbering table (D8). Such a file is first written under
      `.work/incoming/` and then moved to `data/` by hand.
    - `build/`: what a build produces by a recorded command. Not under version
      control: every file in it can be made again.
    - `judgements/`: the tables that a model made; those of the alternative
      source (D6) are in `judgements/alt/`. Under version control, because
      making them again would not give the same tables.
- **Reproducible.** A table is "reproducible" when it is produced by a command
  recorded under its deliverable, and running that command again gives the
  same table. A table made by a model is not reproducible in this sense; it is
  made once, checked, and then kept.
- **Language.** What the user works with directly (these documents, the code,
  the names of files, tables and columns) is in English; what is inside the
  deck is in German (S8), and so are the names of the parts of speech (S2.3).
- **Judgement of German.** No requirement rests on the user's judgement of
  German. German is written by workers, checked by other workers and against
  references, and then read in full by the reader, who has the last word (S1).
  The reader of v1 is the assistant of the chat, Claude Fable 5.2. By the
  user's decision v1 is finished without a review by the user: the reader
  checked everything and took the decisions that were open.
- **Workers.** A "worker" is a model run through the `/headless` skill. A
  "strong model" is Opus 5.5 at medium effort or higher. A "second worker" is
  another run that checks the first; each deliverable names its models. Fable
  5.2 costs twice as much as Opus 5.5 for each token and is kept to the
  places named. Before any run over all rows, a trial of a few workers gives
  the cost.

# v1

v1 is released, and the user studies from it: the package of 14 December
2026, kept as `build/release/german-v1-2026-12-14.apkg`. Since then every
sense has got an example (D13). The package with the examples is
`build/german-v1.apkg` (D12); it imports over the released one. Which
version it is called is the user's decision.

The deck is built on the alternative source (D6). D2 to D5 build the
Wiktionary reference (S9): the alternative source is checked against it, and
its forms say which words a definition may use; no text of it is on a card.

## D1 word list

- [x] `data/word-list/word-list.tsv` holds 3,213 ordered entries, in the
columns `n` and `word`

## D2 word information sources

The sources of the reference (S9.1) are the English and the German
Wiktionary, each as a kaikki extract and as a raw dump. All four files are
parsed. The extract is the primary file: it is the only one that holds the
tables of forms, which the raw pages produce through templates. The raw page
is read for the facts that the extract does not hold (D3.2), and it is the
text to go back to when a line of the extract looks distorted by the
extraction.

- [x] kaikki extracts exist in the project
    - [x] `data/kaikki/dewiktionary-Deutsch.jsonl.gz`
    - [x] `data/kaikki/enwiktionary-German.jsonl.gz`
- [x] raw Wiktionary dumps exist in the project, each of the same date as
the dump its kaikki extract was made from, with the checksum file of that dump
    - [x] `data/wiktionary/dewiktionary-20261101-pages-articles.xml.bz2`,
    `data/wiktionary/dewiktionary-20261101-sha1sums.txt`
    - [x] `data/wiktionary/enwiktionary-20261001-pages-articles.xml.bz2`,
    `data/wiktionary/enwiktionary-20261001-sha1sums.txt`
- [x] `data/SOURCES.md` records, for each of the four files, its URL, the date
of the dump it comes from, its checksum and the date of download. The German
kaikki extract was made on 2026-11-01 from the dump of 2026-11-01, and the
English one on 2026-10-30 from the dump of 2026-10-01

## D3 word information

needs: D1, D2

Everything that the sources hold about every word of the word list, for this
version and the later ones. It covers all 3,213 words. The history of a word
(etymology, descendants in other languages) is not wanted for any version.

An "item" is one unit of a file: a line of a kaikki extract, or the German
part of a page of a raw dump. A page `Flexion:{title}` of the German
Wiktionary is an item of its own.

Files:

- `build/items.jsonl`: one object per selected item, with `source`, `title`,
  `text`, and the words it was selected for
- `build/mentions.tsv`: `word`, `source`, `title`, `field`
- `build/parsed.jsonl`: one object per item, with everything parsed from it
- `build/word-info.jsonl`: one object per word, with `n`, `word`, its lemmas,
  and under each lemma everything parsed, every fact with the item it comes
  from
- `build/word-marks.tsv`: `n`, `word`, `entry`, `own_sense`, `form_of`
- `build/word-lemmas.tsv`: `n`, `word`, `status`, `lemma`, `rule`, `reason`
- `judgements/word-info-check.tsv`: `round`, `word`, `item`, `finding`
- `judgements/kaikki-review.tsv`: `finding`, `item`, `text`, `verdict`, `reason`
- `judgements/form-words.tsv`: `n`, `word`, `pointer`, `decision`, `reason`,
  `check`, `check_reason`, `final`, `final_reason`
- `judgements/no-entry-words.jsonl`: one object per word without an entry,
  with the fields of an entry
- `judgements/patterns.tsv`: one row per sense of a verb, a noun or an
  adjective, with `lemma`, `pos`, `sense`, `pattern`, and what the first
  worker, the judge and the third worker wrote
- `judgements/pattern-frames.tsv`: `lemma`, `pos`, `sense`, `pattern`,
  `frame` (the joined pattern, S9.2)
- `judgements/paradigm-extra.tsv`: one row per sense of an adjective or a
  name, with what two workers answered and the final values
- `data/sense-forms/sense-forms.tsv`: `word`, `pos`, `source`, `entry`,
  `sense`, `slot`, `forms`, `evidence`. `sense` is the position of the
  source sense in its entry, counted from 1
- `judgements/sense-forms-check.tsv`, `judgements/sense-forms-resolution.tsv`
- `judgements/adjectival-nouns.tsv`: `title`, `lemma`, `forms`, `note`,
  `check`
- `judgements/no-entry-words-check.tsv`: `word`, `check`, `finding`,
  `applied`

### D3.1 selection

- [x] for every word, every item that belongs to it is selected from each of
the four files: the items titled with the word, exactly as written, and the
items of other entries that list the word as an inflected form (`mögen` for
`möchten`)
- [x] a form listed by an entry counts for a word when it equals the word, or
equals it after one pronoun or article that the extract put in front of it
(`ich mag`, `die Ärzte`). The raw pages hold no tables of forms, so the pages
of this second kind are found through the extract of the same Wiktionary
- [x] not selected: the items of inflected forms of a word (`gehst` for
`gehen`), and the items that list a word only as an auxiliary, a variant, an
abbreviation or a counterpart (`Ärztin` lists `Arzt`). An entry that names a
word as its counterpart gives nothing to that word
- [x] every other item that names the word in one of its link fields
(synonyms, derived terms, related terms, form-of) is recorded in the mentions
table, as a pointer and not as an item; so is an entry that lists the word
only as an auxiliary, a variant, an abbreviation or a counterpart, with the
field `forms:{kind}`. Mentions in free text are not recorded. A plain
substring search is not used, because a few words of the list are part of the
scaffolding of the sources (`Deutsch`, `Sprache`, `Aussprache`, `Form`); see
"Measured so far"
- [x] a word with no item under its own spelling is searched a second time
with the capital of its first letter changed (S9.1)
- [x] an item found more than once is stored once
- [x] the selection is reproducible: `python3 code/select_items.py kaikki`,
then `raw de`, `raw en` and `merge` (about ten minutes)

### D3.2 parsing

- [x] a parser, written for the selected items only, puts everything relevant
in them into the word information. For one entry, both its kaikki line and its
raw page are parsed (non-exhaustive: part of speech, senses with glosses,
labels and examples, forms, gender, auxiliary, reflexivity, case,
prepositions, pronunciation, related words)
- [x] the parse of a kaikki line copies every key of the line except a fixed
list of keys, which is written in the code with the reason for each
- [x] where the line and the page of one entry give the same fact, the fact
of the line is used. From the page are taken only the facts that the line does
not hold. Known so far: forms stated for single senses (the group headers
"Plural »Bänder«:" on the German page of `Band`; `{{+plural}}` inside a
definition on the English one), and notes above the first part-of-speech
heading of a German page (`weder`)
- the list of the facts that only the page holds is the one above. Line and
page were not compared field by field to complete it
- [x] every part-of-speech tag of the two Wiktionaries is mapped to one of the
thirteen parts of speech, or to nothing, by the rules of S9.4, in a table kept
with the code (`code/pos-map.tsv`). Three tags are decided for each entry
and not for the tag (D4): an abbreviation, a conjunction of the English
Wiktionary, a name of the English Wiktionary
- [x] the parsing is reproducible: `python3 code/parse_items.py`

### D3.3 checking

- [x] the kaikki lines are checked by a command: every value of every key
that is not on the list of left-out keys is compared with the parse, and no
difference remains (`python3 code/verify_kaikki.py`)
- [x] the raw pages are checked by Haiku 5.5 workers at low effort. Each is
given items and what was parsed from them, and reports every fact that is
missing or altered; the parser is corrected and the round repeated until a
round finds no new kind of miss, at most three rounds
- [x] the findings of every round are in `judgements/word-info-check.tsv`
(`code/make_check.py` writes the messages of a round, `code/collect_check.py`
collects the replies; the prompt is `code/prompts/check.md`). The second
reading of the findings on kaikki lines is in `judgements/kaikki-review.tsv`
(`code/make_review.py`, `code/prompts/review.md`)

What this check establishes: at low effort a worker finds facts that the
parse dropped. It does not find facts that the parse kept but attached to the
wrong thing; a sample read by Sonnet 5.5 at medium effort found eight of
those in 386 English pages and none in 160 German pages ("Measured so far").
The parse of the pages is therefore not proven free of such faults. This is
accepted, because the line is the primary file (D3.2) and each fact taken
from a page is checked again where it is used (D3.5). The check was made on
a trial run of the selection and the parse; the code was then brought into
the repository and run again, and the check was not repeated.

### D3.4 from words to lemmas

- [x] `build/word-marks.tsv` marks every word with each of these that holds:
has a source sense of its own, is a form of one or more entries (with pointers
to all of them), has no entry. A derivation that a source files as a form
counts as a source sense of its own (S9.3) (`python3 code/word_lemmas.py`)
- [x] every word that is a form of another entry is decided by a strong
model, one row of `judgements/form-words.tsv` per word and pointer: whether
the word is replaced by that lemma (rules 2 and 4 of S9.3) or not (rule 3, or
a wrong pointer), with the reason. A second worker, also Opus 5.5, checks
every row. Where the two differ, or where their answer cannot be carried
out, the assistant decides and gives the reason
(`judgements/form-words-resolution.tsv`, three words); the column `final` is
what the build uses (`code/form_words.py`; prompts
`code/prompts/form-words.md` and `form-words-check.md`). 273 words; 27 are
replaced by a lemma (their rows: `awk -F'\t' '$8!="-"'
judgements/form-words.tsv`), one goes to the words without entry (`letzt`)
- [x] every word that has no entry has the same fields as the others, in
`judgements/no-entry-words.jsonl`, written by a strong model and checked, all
of them, by a Fable 5.2 worker: the content is written from knowledge, so the
check is made by another model. 16 words; the findings of the check and what
was done about each are in `judgements/no-entry-words-check.tsv` (prompts
`code/prompts/no-entry.md` and `no-entry-check.md`)
- [x] `build/word-lemmas.tsv` gives the lemmas of every word by the rules of
S9.3, with the rule that was applied; it is reproducible from the marks and
the two judgement tables (`python3 code/word_lemmas.py`)

### D3.5 forms for each source sense

The sources give forms per entry and not per source sense (S9.5).

- [x] the closed list is made. On it are: every entry, of any part of speech,
whose forms vary (two genders, two plurals, two noun classes, two forms of
the third person present, the preterite or the participle, both auxiliaries,
two comparatives), whether it has one source sense or more; and every word
that a strong model names from its own knowledge as belonging on the list
although no entry shows it, because the data of Wiktionary is incomplete.
Entries that are not used (family names, given names; S9.4) are not on it
(`python3 code/paradigm_facts.py` writes `build/closed-list.tsv`, `python3
code/closed_list_knowledge.py` writes `build/closed-list-knowledge.tsv`; 286
lemmas by the data, 16 more by knowledge). The list goes no further: it is
needed only where one entry holds two values, and the deck takes the forms
of each sense from the alternative source (D6)
- [x] a strong model assigns the forms to each source sense, one entry at a
time, leaves out the forms that are out of scope (S4.3), puts the more usual
form first, and records its evidence. Where a source states forms for single
senses, that statement is the first evidence; the extract carries these
statements with the definition. A Fable 5.2 worker checks every row: the file
is taken as correct from then on, so the check is made by another model
(`code/sense_forms.py`; prompts `code/prompts/sense-forms.md` and
`sense-forms-check.md`). The check confirmed 860 of 910 answers; the other 50
are decided by the assistant, each with its reason, in
`judgements/sense-forms-resolution.tsv` (48 follow the check, one keeps the
first answer; five cite Duden). Every answer with its check is in
`judgements/sense-forms-check.tsv`
- [x] the result is `data/sense-forms/sense-forms.tsv` (1,940 rows). It is an
input like the rest of `data/`: no build changes it, it is published with the
repository, and it is taken as correct. A new version is written to
`.work/incoming/sense-forms/` and moved to `data/` by hand
- not checked: that the build uses every row of that file, and that each
entry of the closed list has its rows

### D3.6 what each source sense needs

- [x] every source sense has what S2.5 and S9.2 compare for its part of
speech. `build/paradigm-facts.tsv` has, for every entry of a lemma: gender,
genitive, plural and class of a noun; third person present, preterite,
participle, auxiliary and separability of a verb; comparative and
superlative (`python3 code/paradigm_facts.py`). What the sources do not give
is answered by an Opus 5.5 worker at medium effort and checked by a second
one, for every sense of D4: whether an adjective declines, and whether it is
restricted to predicative or to attributive use; whether a name is used with
the article (`code/paradigm_extra.py`; `judgements/paradigm-extra.tsv`,
1,872 senses; where the two workers differ, the decision is in
`judgements/paradigm-extra-resolution.tsv`)
- [x] the nouns of the adjectival class are marked. The sources tag almost
none of them, so a strong model names them and a second worker, also Opus
5.5, checks the list (`code/adjectival_nouns.py`; 20 nouns in
`judgements/adjectival-nouns.tsv`, out of 514 noun lemmas in -e, -er or -es;
the second worker found no mistake)
- [x] every pattern that S2 needs is in `judgements/patterns.tsv`. The
sources do not suffice: a tag for transitivity or reflexivity is on 76% of
the verb definitions of the English Wiktionary and on 42% of the German one,
a case or a preposition is in a structured place on 18% and 2%, and optional
against obligatory complements, required adverbials and free datives are
tagged nowhere. So three passes of Opus 5.5 workers (`code/patterns.py`),
over the senses of D4, for verbs, nouns and adjectives; the other parts of
speech in scope have the lemma alone. The first, at medium effort, writes the
pattern of each sense from its wordings, with the labels and an example of
each source sense, so that what a source states about the grammar is used.
The second, at medium effort, judges every pattern without being told where
it comes from, and writes its own where it calls one wrong. The third, at
high effort, decides each pattern that was called wrong
(`judgements/patterns.tsv`). A fourth pass then joins the patterns of a lemma
that are one construction (S9.2, joined patterns): every lemma with more than
one pattern goes to a worker, and `judgements/pattern-frames.tsv` holds, for
every sense, its own pattern and the joined one. Result: the distinct
patterns of the verbs went from 2,063 to 1,071, of the nouns from 2,180 to
1,822, of the adjectives from 633 to 509.

## D4 lexical units of the reference

needs: D3

- `judgements/wordings.tsv`: `lemma`, `pos`, `sense`, `origin`, `entry`,
  `source_sense`, `text`. One row per wording. `origin` is a source (`de`,
  `en`), `written` for a definition of a word without entry (D3.4), or
  `written-new` for a wording that a worker of the merge wrote; the rows
  with the same `sense` are the wordings of one sense (S9.2, step 1)
- `build/source-senses.jsonl`: one object per definition of every entry of
  a lemma, with `id`, `lemma`, `pos`, `source`, `entry`, `sense`, `index`,
  `text`, `labels`, `examples`, `kind` (`sense`, `heading`, `note`), and
  `heading` or `upper` where it is nested (`python3 code/source_senses.py
  table`)
- `judgements/upper-lines.tsv`: `id`, `lemma`, `pos`, `text`, `decision`,
  `reason`. One row per definition that has definitions nested under it;
  `decision` is `heading`, `sense` or `only` (S9.1)
- `judgements/sense-paradigms.tsv`: one row per value of a paradigm that the
  sources leave unsettled for a sense, with what two workers answered and
  the final value
- `build/lexical-units.tsv`: `unit`, `n`, `word`, `lemma`, `pos`, `pattern`,
  `paradigm`, `notation`. `unit` is a key that is valid within one build; the
  other tables use it to name a lexical unit
- `build/unit-senses.tsv`: `unit`, `sense`

- [x] every definition that has definitions nested under it is decided by an
Opus 5.5 worker at low effort, one row of `judgements/upper-lines.tsv` each
(S9.1): 227 upper lines in the entries of the lemmas; 34 are headings, 185 are
source senses, and under 8 the lower lines are only notes
(`code/source_senses.py`, prompt `code/prompts/upper-lines.md`)
- [x] every source sense of every lemma is a wording of exactly one sense,
and every sense has at least two wordings in English (S9.1, S9.2). Three
passes of Opus 5.5 workers (`code/merge.py`). The first, at medium effort, is
given all the source senses of one lemma and part of speech, from both
sources, divides them into senses at once, so that the result does not depend
on the order in which they are read, and writes the English wordings that are
missing (`code/prompts/merge.md`). The second, at medium effort, is given the
same source senses with that division and reports every sense whose wordings
do not express one idea, every two senses that express the same idea, and
every written wording that says something else (`merge-check.md`). The
third, at high effort, is given each lemma with an objection, the division
and the objections, and writes the division that holds (`merge-decide.md`).
The objections and what became of them are in `judgements/merge-check.tsv`.
Only the parts of speech in scope for v1 (S4.2) are merged; the others have
no senses, and so no lexical units, until a later version needs them.
Result: 16,532 source senses of 3,466 pairs of lemma and part of speech make
11,707 senses (5,904 of nouns, 2,891 of verbs, 1,514 of adjectives, 866 of
adverbs, 358 of names, 92 of interjections, 82 of numerals), with 16,094
wordings written new. The second pass objected in 267 pairs (144 objections
to a written wording, 75 to a source sense in the wrong sense, 33 to two
senses that are one); the third changed the division of 103 of them
- [x] the values of a paradigm that the sources leave unsettled for a sense
are decided by an Opus 5.5 worker at medium effort and checked by a second
one (`code/sense_paradigm_judge.py`; `judgements/sense-paradigms.tsv`, 1,800
answers; where the two differ, the decision is in
`judgements/sense-paradigms-resolution.tsv`)
- [x] every sense is in exactly one lexical unit (S9.2)
- [x] the table contains all of the lexical units (S2, S9.2) of all of the
words in the word list, with words replaced by lemmas as in S9.3
- [x] every pattern is written in the notation of S2.9, and `notation` holds
the lexical unit as S2.9 writes it
- [x] `paradigm` holds the values of the properties that S2.5 and S9.2
compare for the part of speech, in a fixed order, and two paradigms are the
same when these texts are equal
- [x] `lexical-units.tsv` and `unit-senses.tsv` are reproducible, given
`sense-forms.tsv` and the judgement tables

## D5 form table

needs: D4

`build/forms.tsv`: `lemma`, `pos`, `paradigm`, `form`, `tags`, `on_note`
(`python3 code/forms.py`). The check of the forms of the alternative source
reads it (D6), and so does the vocabulary of simple German (D7).

- [x] the table contains every inflected form of every lexical unit in D4,
without the forms that are out of scope (S4.3)
- [x] the forms that make up the inflection line of S7.2 are marked in
`on_note`
- [x] the table is reproducible

## D6 alternative source

needs: D1; checked against D4 and D5

The data of the deck (S1): senses, patterns and forms written by workers
from their own knowledge of German, without a dictionary, then checked
against references and read by the reader. `code/alt.py` and
`code/alt_chain.sh` make the drafts, the final senses, the forms, the
comparison with Wiktionary and the audit (prompts `code/prompts/alt-*.md`);
`code/reference.py` makes the tables of the references; `code/alt_check.py`
gives the forms their states, shows the reader a batch of words and writes
the checked tables; `code/alt_units.py` forms the lexical units.

In `judgements/alt/`:

- `senses.tsv`: the three drafts, told apart by the column `set`
- `senses-final.tsv`: `n`, `word`, `how`, `lemma`, `pos`, `sense`, `rank`,
  `pattern`, `register`, `english`, `german`, `example`; `doubts.tsv`;
  `third-draft-differs.tsv`
- `forms.tsv`, `forms-status.tsv`, `forms-vs-wiktionary.tsv`: one row per
  sense and property
- `wiktionary-flags.tsv`, `audit.tsv`: findings to look at
- `fixes.tsv`: the decisions of the reader, with `word`, `pos`, `sense`,
  `field`, `value`, `note`; `usage.tsv`: the usage helpers (S6.3)
- `senses-checked.tsv`, `forms-checked.tsv`: what the deck is built on
- `REFERENCES.md`: the references, with their addresses, dates and licences

`build/senses.tsv`: `key`, `n`, `word`, `lemma`, `pos`, `sense`, `rank`,
`notation`, `paradigm`, `inflection_line`, `english`.

- [x] senses with lemma, part of speech, rank, pattern, register, an English
and a German gloss and an example, for every word of the word list, by the
rules of S4: three independent drafts, by Sonnet 5.5 (medium effort), Opus
5.5 (high effort) and Fable 5.2 (medium effort) (`senses.tsv`)
- [x] final senses (`senses-final.tsv`): where the drafts of Sonnet and Opus
hold the same parts of speech and patterns, the draft of Opus; otherwise an
Opus 5.5 worker at high effort, given the drafts, writes the senses and puts
its doubts about the German as questions (`doubts.tsv`). The words on which
the third draft differs from the final senses are listed
(`third-draft-differs.tsv`)
- [x] forms for every final sense (gender, genitive, plural, class; present,
preterite, participle, auxiliary, separable; comparative, superlative,
declines, use; article), written by Sonnet 5.5 and by Opus 5.5 at medium
effort independently (`forms.tsv`, with the state of each value: same,
differ, unsure). 24 words had no final senses yet when the messages of this
step were written, and their 26 senses with forms were not sent: the reader
wrote those forms (`fixes.tsv`, with the note "no forms were written"). Of
their 88 values that a card can show, the references hold 84; the other four
say that a sense is not compared
- [x] the references are fetched and turned into tables (`python3 -I
code/reference.py`): the word lists of the Goethe-Institut for A1, A2 and
B1, the Ding dictionary, the valency dictionary E-VALBU, OpenThesaurus. A
site whose `robots.txt` shuts out the automated clients of AI companies is
not used (dwds.de, duden.de and others)
- [x] every value of the forms has a state (`python3 code/alt_check.py
forms`, `forms-status.tsv`): `confirmed`, the drafts agree and a reference
holds the value; `unconfirmed`, they agree and no reference says anything;
`conflict`, they agree and the references hold something else; `settled`,
they differ and the references hold exactly one of the two; `open`, they
differ and the references do not settle it. The references for this are the
paradigms of D4 and D5, the Goethe lists, Ding and E-VALBU
- [x] the final senses of every word are compared with the entries of
Wiktionary by an Opus 5.5 worker at medium effort, only to name what should
be looked at (`wiktionary-flags.tsv`), and the forms with the paradigms of
D4 by lemma, part of speech and property (`forms-vs-wiktionary.tsv`). The
same 24 words were compared after the reader's pass, in two messages added
to the run; the reader read their eleven findings, and none changed a sense
(the one sense that was missing, `früh` "in the morning", had been added)
- [x] audit: an Opus 5.5 worker at high effort reads every word with its
senses and their forms and reports, from its own knowledge, what is wrong,
doubtful or missing (`audit.tsv`)
- [x] the reader has read every word of the word list with everything known
about it (`python3 code/alt_check.py batch N`: the senses, the forms with
their states, the flags, the doubts, what the third draft holds besides, the
findings of the audit, the readings of E-VALBU), has written a decision for
every point (`fixes.tsv`, each row with its ground), and has written the
usage helpers (`usage.tsv`)
- [x] the checked tables are made from the final senses, the forms and the
fixes (`python3 code/alt_check.py apply`). `forms-checked.tsv` holds the
basis of every value: its state, or `reader` where a fix set it. No value
that a card shows is left open
- [x] every word leads to one lemma (S3.1). 94 words get no notes: 93 have
no sense in a part of speech in scope, and the notes of `mögen` stand at
`möchten`
- [x] lexical units, paradigms, notations and inflection lines (S2.5, S2.6,
S2.9, S7.2), in the order of the deck (S3.2): `python3 code/alt_units.py`
writes `build/senses.tsv`

What these checks establish: the senses and patterns of the deck were
written three times by different models, written a fourth time where the
first two differed, compared with Wiktionary, audited and read by the
reader; the forms were written twice and compared with the references. What
the reader wrote alone (11 senses, and the forms of the 26 senses above) had
no second writer. Of the 13,934 form values that a card can show, 13,327 are
held by a reference and 338 were set by the reader; 205 stand against a
reference, which speaks about the lemma and not about the sense (195 of them
say that the sense lacks the form: it has no plural, or it is not compared),
and 64 are in no reference. The reader read these and kept them. Of the 338
values that the reader set, a reference holds 190, 143 stand against one
(121 of them say that the sense lacks the form) and 5 are in none. Senses
and patterns have no reference of that kind: E-VALBU has 385 of the 560
verbs of the deck, and the Goethe lists give examples. No person who speaks
German as a first language has read the data, so a mistake that every model
makes alike can still be in it.

## D7 simple-German definitions and English helpers

needs: D5, D6

- `judgements/definitions.tsv`: one row per sense, with `key`, `lemma`,
  `pos`, `sense`, `rank`, `notation`, `definition` (the sense's own),
  `synonym_number`, `helper`, `usage`, `round`, `open_problems`
- `judgements/exceptions.tsv`: `lemma`, `sense`, `word`, `definition`
- `judgements/synonyms.tsv`: one row per candidate, with `a` (a sense), `b`
  (the sense of the other lemma that was judged, or that lemma),
  `found_by`, `verdict`, `reason`
- `judgements/synonym-groups.tsv`: `group`, `key`, `synonym_number`,
  `definition`, `shared_definition`
- `judgements/synonym-shared-definitions.tsv`: `members`, `definition`
- `judgements/definition-checks.tsv`: the findings of the checks that are
  left
- in `judgements/alt/`, the tables of the reader: `definition-fixes.tsv`,
  `definition-accepted.tsv`, `synonym-fixes.tsv`, and the log of the
  reading, `definitions-read.tsv`
- `build/simple-german.txt`: the vocabulary of simple German

- [x] the vocabulary of simple German (S1) is a table: the words of the word
list, their lemmas, every form that the entries of a lemma list (D3, D5),
the lemmas and forms of the alternative source, and the forms that S1
allows by rule (`python3 code/definitions.py vocabulary`)
- [x] one definition for every sense, written by an Opus 5.5 worker at high
effort that is given the sense with its notation, its glosses and its
example, 20 senses to a message (`code/definitions.py`,
`code/alt_def_chain.sh`, prompt `code/prompts/definitions-head.md`). A sense
whose line has a mark of the program or a finding of a check goes back to a
worker in a later round; there were five rounds
- [x] the English helper is the checked English gloss with its register
(S5.3); the usage helper is the reader's (S6.3, D6)
- [x] a program marks every definition that breaks a rule it can test
(`python3 code/definitions.py problems`): a word outside simple German, more
than 15 words, a form of the lemma, a word that looks built on its stem, a
digit. No definition is left with a mark. The words outside simple German
that the reader kept are the exceptions (S5.2, `judgements/exceptions.tsv`);
a text that the reader kept against a mark of the vocabulary or of the stem,
or against a finding of a check, is in `definition-accepted.tsv` with the
reason
- [x] three checks by workers, on the text that the card shows
(`code/definition_checks.py`). German: every card is read for its German,
its meaning, the rule of the stem and its usage helper (Opus 5.5, high
effort; prompt `def-german.md`). Guess: a worker given only the definitions
and the lemmas of the deck names three lemmas for each, and the lemma has to
be among them (Sonnet 5.5, medium effort; `def-guess.md`; S5.1, rule 3).
Match: for every lemma with more than one card, a worker matches the
definitions to the senses (Opus 5.5, medium effort; `def-match.md`; S5.1,
rule 4). A text that changes is read again by a later pass. After eight
passes every text of the deck has been read in its last wording by each
check that applies to it, and two findings are left, which the reader
accepted
- [x] the reader has read every card text, one by one
(`code/definition_read.py`; the log is `definitions-read.tsv`), and has
rewritten what was wrong, unclear or against S5 (`definition-fixes.tsv`;
`code/definition_fix.py` shows the cards of a lemma and tests a wording)
- [x] synonyms (S5.4). The candidates are put together
(`definition_checks.py pairs`) from the guess check, from Sonnet 5.5 workers
at medium effort that name the other lemmas of which a definition is just as
true (`def-synonym-find.md`), and from OpenThesaurus. An Opus 5.5 worker at
medium effort decides each (`def-synonym-decide.md`), and then the pairs
that the verdicts join in a chain. The reader has read every pair with the
verdict "synonym" and has overruled it where S5.4 keeps the two apart
(`synonym-fixes.tsv`), and has written the shared definition of every group
in which no member's own definition fits all
(`synonym-shared-definitions.tsv`)
- [x] `python3 code/definitions.py collect` writes `definitions.tsv`,
`exceptions.tsv` and `synonym-groups.tsv`

What these checks establish: every text on a card was written by a worker or
by the reader, tested by the program, read by the reader, and read by the
three checks in its last wording. The checks and the reader are models; no
person who speaks German as a first language has read the definitions.

## D13 examples

needs: D6, D7

- `judgements/examples.tsv`: one row per sense, with `key`, `lemma`, `pos`,
  `sense`, `notation`, `example` (the forms of the lemma between asterisks),
  `round`, `open_problems`
- `judgements/example-checks.tsv`: the findings of the checks that are left
- in `judgements/alt/`, the tables of the reader: `example-fixes.tsv`,
  `example-accepted.tsv`, and the log of the reading, `examples-read.tsv`

- [x] one example for every sense (S5.5), written by an Opus 5.5 worker at
medium effort, 20 senses to a message (`code/examples.py`,
`code/examples_chain.sh`, prompt `code/prompts/examples-head.md`). The
worker is given the lexical unit, the inflection line, the English helper,
the definition and the usage helper of the card, the other cards of the
lemma, and the example that the alternative source holds for the sense, as
a draft to keep where it meets the rules. It marks the forms of the lemma
in its sentence. A sense whose sentence has a mark of the program goes back
to a worker in a later round; there were three rounds
- [x] a program marks every sentence that breaks a rule it can test
(`python3 code/examples.py problems`): a word outside simple German, more
than 12 words, a digit, a marked word that is not a form of the lemma or no
marked word, an end that does not end a sentence, and a sentence that an
earlier card has already, also with only the lemma changed (S5.5, rule 9:
the words beside the marked ones are compared in any order, without
articles and without the endings of `mein`, `kein`, `dieser` and their
like; a sentence with fewer than three such words is not compared). No
sentence is left with a mark. A sentence that the reader kept against a
mark is in `example-accepted.tsv` with the reason
- [x] two checks by workers (`code/example_checks.py`). German: every card
is read for the German of its sentence, for the sense, the pattern, the
forms and the marks (Opus 5.5, high effort; prompt `ex-german.md`). Match:
for every lemma with more than one card, a worker given the senses and the
sentences in a mixed order says which sense each sentence shows (Opus 5.5,
medium effort; `ex-match.md`; S5.5, rule 5). A sentence that changes is read
again by a later pass. After three passes every sentence has been read in
its last wording by each check that applies to it, and no finding is left
- [x] the German check was tried on mistakes that were put into three copies
of one message of 40 cards, four into each (`code/example_control.py`: a
case, an ending, the order of the words, a spelling, a preposition, a
pattern, a sense, an auxiliary, a plural, the marks): it named all twelve,
and nothing on the other 108 cards
- [x] the reader has read every sentence, one by one
(`code/example_read.py`; the log is `examples-read.tsv`), and has rewritten
what was wrong, unnatural or against S5.5 (`example-fixes.tsv`, each row
with its reason)
- [x] `python3 code/examples.py collect` writes `examples.tsv`

What these checks establish: every sentence was written by a worker or by
the reader, tested by the program, read by the reader, and read by the
checks in its last wording. The checks and the reader are models; no person
who speaks German as a first language has read the examples. The German
check finds mistakes; a collocation that is correct but that few people
would use it let pass (*die Leitung für das Wasser*, *ein Eis mit Vanille*),
and those rested on the reader alone.

### D13.1 short forms of sayings

- **Needs:** D7, D13.
- **Makes:** `build/short-forms.tsv` (`code/short_forms.py`, prompt
  `code/prompts/short-forms.md`): the cards on which a worker finds the
  lemma to be the short form of a longer saying (S2.9).

The word list holds `gut`, `Morgen`, `Tag`, `auf` and `Wiedersehen` next to
each other and not the sayings they form, so the first deck had cards for
*Morgen* and *Tag* as short greetings. A worker (Opus 5.5, medium effort)
read all 4,056 cards, 100 a message, and named five: `Morgen - 2`, `Tag -
2`, `Wiedersehen - 1`, `wie - 2` and `bitte - 3`. The reader rewrote four
in place, through the tables of the fixes (D6, D7, D13): pattern, register,
English helper, definition and example. `bitte - 3` keeps the word alone,
which is standard by itself; its example, which showed *Wie bitte?*, was
replaced. Keys, ids and numbers are unchanged (D8); `wie - 2` has a lexical
unit of its own now. The checks of D7 and D13 read the changed texts and
found nothing. `Abend` and `Nacht` have no sense as a greeting, so *Guten
Abend* and *Gute Nacht* are not in the deck.

### D13.2 translations of the examples

- **Needs:** D13.
- **Makes:** `judgements/example-translations.tsv` (`key`, `example`,
  `english`; `code/example_translations.py`, prompts `ex-translate.md` and
  `ex-translate-check.md`).

A worker (Opus 5.5, low effort, 40 cards a message) translated every
sentence and marked the English words that render the marked German word;
in a trial of two messages, low and medium effort gave translations of the
same quality. A second worker (Opus 5.5, medium effort) read every
translation beside its sentence and named 97. The reader judged each: 82
were corrected (`judgements/alt/example-translation-fixes.tsv`, each row
with its reason), and 15 were kept, where the finding was only that an
auxiliary verb stands outside the marks. A second pass read the 82
corrected ones and named two; one was corrected. A translation is kept
with the sentence it was made for: when a sentence changes, `code/notes.py`
stops until `messages`, the run and `collect` have given the new one its
translation. Five translations have no mark, because English has no word
for the marked one. The checks and the reader are models.

## D8 numbering table

needs: D6

`build/numbering.tsv`: `id`, `unit_id`, `inflection_id`, `key`, `lemma`,
`lexical_unit`, `number`. `lexical_unit` is the notation of S2.9.

- [x] the senses are in the order of S3.2
- [x] every sense has an id, a unit id, an inflection id where it has an
inflection note, and a number, assigned as in S6.4 (`python3 code/notes.py`)
- [x] the lock of S6.4 is built: a build reads the locked table,
`data/numbering/numbering.tsv`, and keeps the ids and the numbers of its
rows. `python3 code/notes.py lock`, run when a deck is released, writes the
next version of the table to `.work/incoming/numbering/numbering.tsv`; a
file that waits there counts as the locked table
- [x] the table of the release of v1 is written, and waits in
`.work/incoming/numbering/`
- [ ] the user has moved it to `data/numbering/numbering.tsv`. Until then the
lock rests on a file that is not under version control

## D9 sense notes

needs: D7, D8, D13

`build/sense-notes.tsv`: `id`, `numbered_lemma`, `numbered_unit`, `definition`,
`synonym_number`, `helper`, `usage`, `example`, `example_english` (both
sentences with their marks).

- [x] the sense note table exists, with the fields of S6.1, the notation of
S2.9 and the numbers of the numbering table. `definition` is the text that
the card shows: the shared one for a sense in a group of synonyms; `example`
is the sentence without its marks (`python3 code/notes.py`). No table is
written when a sense has no example

## D10 inflection notes

needs: D6, D8

`build/inflection-notes.tsv`: `inflection_id`, `lemma`, `pos`, `paradigm`,
`lemma_with_numbers`, `inflection_line`. `build/deck-order.tsv`: `kind`,
`id`.

- [x] the inflection note table exists, with the fields of S7.1, the
inflection lines of S7.2 (`code/inflection.py`) and the number groups of S7.3
- [x] the reader has read every inflection line
- [x] `deck-order.tsv` lists the notes of both kinds in the order of S3.2

## D11 licence

needs: D1, D2, D6

- [x] a project `LICENSE` and `ATTRIBUTION.md` exist
- [x] they credit the word list (an adaptation of "Deutsch im
Blick"); Wiktionary, through the dumps and the kaikki extracts, for the
tables of the reference; OpenThesaurus for the pairs of words among the
candidates for synonyms; and they name the references that the forms were
compared with
- [x] the deck, the tables under `judgements/` and the two tables that the
project puts under `data/` are under CC BY-SA 4.0, the licence that the
share-alike terms of Wiktionary require of the tables that are adapted from
it. The deck holds no text of Wiktionary; it is kept under the same licence,
and whether it could carry another one has not been examined
- [x] the programs, the prompts and the documents are under CC BY-NC-SA 4.0

## D12 deck

needs: D9, D10, D11

`build/german-v1.apkg` (`python3 code/deck.py`)

- [x] the cards exist in an `.apkg` package that imports correctly into Anki
in the order of S3.2 (S8)
- [x] every card has a stable identity (S8)
- [x] a second import leaves existing scheduling untouched (S8)
- [x] every name and text in the package is German, except the content of the
English helper (S8)
- [x] a program compares every note of the package with the tables and tests
every field for what a program can see (`python3 code/deck_check.py`); it
finds no fault
- [x] the package is imported with the library of Anki into an empty
collection and its cards are rendered; after a card is given a review state,
a second import leaves the counts and that state unchanged (`deck_check.py
import`, `deck_check.py render`)
- [x] the package imports over the released one (S8; `deck_check.py import
build/release/german-v1-2026-12-14.apkg`). The released package is imported
into an empty collection and a card is answered; then the new package is
imported with "merge note types" on and "update notes: always". No note or
card is added, all 6,463 notes equal those of the new package, the note
type `Bedeutung` has its seven fields, and the review state of the answered
card is unchanged. The test also prints what the other settings do, and
"Measured so far" has the figures

The time of the release (S8) is `RELEASED` in `code/deck.py`. It is raised
for every package that is given out, to a time later than the import of the
package before it: a merge of note types gives the note types of the
collection the time of that import, and Anki replaces a note type only by a
newer one. It is also the time of the two files inside the package, so that
a build from the same tables, with the same Python and zlib, gives the same
file, byte for byte; the package of the first release was built before
that, and a build of its commit gives its tables, not its bytes.

The import was tested with the library of Anki, version 26.11, and not in
the windows of the program. The names of the settings are those of the
library's own texts for the import dialogue: "Merge note types"; "Update
notes" with "If newer", "Always" and "Never"; "Update note types"; "Import
any learning progress"; "Import any deck presets". The text that Anki shows
for "Merge note types" says what was measured here: "This will require a
one-way sync, and may mark existing notes as modified."

The import that adds the field changes the schema time of the collection
(measured). The manual of Anki ("Syncing", under "Conflicts", read on 14
December 2026) says that a new field is a change that a sync cannot merge:
at the next sync the user chooses whether the collection of the device or
that of AnkiWeb is kept, and the other devices then download it. The sync
itself was not tried. A collection that is studied on more than one device
is therefore synced on all of them before the import, and uploaded after it
from the device of the import.

"Update notes: always" replaces a note whole: a change that the user made
to a field of a note of the deck, and a tag that the user put on one, are
gone after the import (measured). What belongs to a card stays: its review
state, its history, a suspension, a flag; and so does the preset of the
deck.

An import does not bring the notes of a build made before the release up to
date: a package built on the reference alone has other GUIDs (S8), and until
the release the ids of the senses moved from build to build. Such notes are
deleted from a collection before v1 is imported. `deck_check.py` requires
that the numbers of a lemma run without a gap, which holds until a sense is
retired (S6.4).

# Open decisions

Each entry: what is to decide; where it stands; what to see in the data first;
what it blocks. The numbers that are missing belong to decisions that are
taken; their outcome is in the spec or in the deliverables above.

## O21 the forms on the back of a sense card (S6.2)

- **Decide:** whether, and when, the back of a sense card shows forms.
- **Stands:** a lexical unit that differs from another one of its lemma only
  in its paradigm (`die Mutter`, `die Bank`) is tied to its forms only by the
  number that its sense card and its inflection card share, which is a weak
  tie. The user counts this as a fault of the design. The back of a sense
  card already has three or four lines, which the user finds too many.
  Rejected: showing the inflection line on the back where the lemma has more
  than one inflection note in the same part of speech; it puts more on a
  card, and in the user's experience what works is less on a card (a split
  card, or the same information in a shorter form). The user is thinking
  about it.
- **See first:** in v1, 46 pairs of lemma and part of speech have more than
  one inflection note.
- **Blocks:** nothing. By the user's decision it is not part of v1: finding
  a better tie between the forms and the sense, where the form dictates the
  sense (`hängen`), is a larger piece of work than the examples and the
  layout of the cards. v1 keeps the cards of S6.2.

## O22 the place of the example and the layout of the cards (S6.2)

- **Decide:** on which side of which card the example stands.
- **Stands:** the layout of S6.2 is the user's: the front repeated on the
  back above a faint line, the example in italics, the English helper
  behind a button and the key `h`, and with it the translation of the
  example, the word of the card in bold in both sentences. The place of the example is not: it
  stands on the back of both cards, where the assistant put it, and the
  user has changed its look and not its place. The key and the button were
  tried in a browser, not in Anki and not in AnkiDroid.
- **See first:** the cards in Anki and in AnkiDroid, in the user's study.
- **Blocks:** nothing. A package that differs from the collection only in
  its card types and styling imports with Anki's default settings and does
  not change the schema time, so no one-way sync follows (tested with the
  library, D12).

# Measured so far

## The reference

From the trial run, over the 3,213 words, on the files of D2. The words are
compared exactly as written.

**Selection and parse**

- Items selected: 16,042. Kaikki lines: 4,177 German (4,008 titled with a
  word, 169 through a form) and 4,062 English (3,848 and 214). Raw pages:
  4,447 German (`Flexion:` pages included) and 3,356 English.
- Sizes: items 198 MB, parse 122 MB, word information 128 MB, mentions 7.5 MB.
  Selection and parse run in about ten minutes.
- Mentions: 179,756 rows; 53,038 are hypernyms, 39,404 are pages of inflected
  forms, 26,512 are entries that list a word as their auxiliary.
- Why no substring search: with every word of at least 6 letters, a plain
  substring search selects 99.6% of the lines of the German extract; with at
  least 10 letters, still 43%. Whole-word mentions in all text come to about
  50 million pairs of word and item. (Measured on dumps of 2026-12-01.)
- Words by what the sources show (S9.3): 2,924 have a source sense of their
  own and no pointer; 263 have one and are also listed as a form of another
  entry (219 of them through a pointer that their own entry states); 10 are
  only a form (`Ihnen`, `letzt`, `Unterlagen`, `erkältet`, `mancher`,
  `solcher`, `Chips`, `Klamotten`, `deren`, `entspannend`); 16 have no entry.
  Most of the 263 are coincidences (`lieben` and `lieb`, `Haus` and `Hau`).
  One word leads to more than one lemma (`deren`).
- Words with no entry (16): `Meldebescheinigung`, `Agentur für Arbeit`,
  `PIN-Code`, `EC-Karte`, `Versichertenkarte`, `Servus`, `Orientierungskurs`,
  `Wohnungsgeberbestätigung`, `Zwischenmiete`, `Steuer-ID`, `Kursangebot`,
  `irgendwelch`, `Niederlassungserlaubnis`, `Putenfleisch`, `Schreibware`,
  `Rechnungsbetrag`. `Servus` exists as `servus`. Without a German item: 22
  words; without an English one: 54.

**The check (D3.3)**

- Kaikki lines: 8,239 items, 4,128,163 values compared, no difference.
- Three rounds of Haiku 5.5 at low effort: round 1 over all four files (2,753
  workers), rounds 2 and 3 over the raw pages (617 and 621 workers). Round 3
  found no new kind of miss. On kaikki lines a worker reports about 4 false
  misses per 100 items.
- A read of all 334 findings on kaikki lines by Sonnet 5.5 at low effort found
  that the left-out keys held nothing useful except word history.
- A sample of 30 messages of raw pages (546 items), three ways:

| Run | Thinking tokens per message | Real findings |
|---|---|---|
| Haiku 5.5, low effort | 12,347 | 1 |
| Sonnet 5.5, low effort | 585 | 1 |
| Sonnet 5.5, medium effort | 1,056 | 9 |

- The eight further findings at medium effort are all facts attached to the
  wrong thing, all in English pages; they are corrected, and no worker has
  checked the corrections. The same facts are intact in the kaikki lines.
- Nothing that D4 and D5 read from the sources is missing: of 1,840 noun
  lemmas, 670 verbs and 499 adjectives, the few without a gender, a plural,
  principal parts or a comparison are nouns with only a plural, nouns without
  one, `möchten`, and words that do not compare.

**Entries, senses and forms**

- Pairs of title and part of speech with exactly one entry in each extract:
  2,735. With more than one entry: 143 titles in the German extract, 111 in
  the English one. Of these, 112 and 79 differ in a compared property (gender
  69 and 42, plural 69 and 52, participle 21 and 13, preterite 19 and 13,
  auxiliary 6 and 6); 31 and 32 do not (`Ball`, `kosten`, `Gericht`).
- Source senses: 9,801 in the German extract, 7,732 in the English one. Pairs
  of one German and one English source sense of the same title and part of
  speech: 29,112. A mark of S4.3 (rare, regional, dated, vulgar, technical) is
  on 393 and 433 source senses. Without those, 824 German and 491 English
  pairs of title and part of speech still have four source senses or more.
- Nested definitions: 53 of 4,177 German entries, 181 of 4,062 English ones.
- Entries whose forms vary (German / English): gender 46 / 18; plural 106 /
  109; auxiliary 35 / 36; preterite 9 / 12; participle 12 / 11; comparative
  21 / 19. The German extract marks no second value as rare or dated; the
  English one marks 35 of 109 second plurals. The closed list of D3.5 has 274
  words by these counts, and 290 with the 16 named from knowledge by Claude
  Fable 5.2 (unchecked).
- Where each extract has one entry, the two disagree on gender for 26 titles,
  plural 36, auxiliary 19, preterite 4, participle 11, comparative 12; many
  second values are dated (`Hünde`, `Handies`).
- Two genitive singulars (*des Wortes*, *des Worts*): 550 German and 531
  English noun entries.
- Verbs: a tag for transitivity or reflexivity is on 76% of the English verb
  definitions and 42% of the German ones; 107 of 670 verbs have none. The
  class of conjugation is given by the English extract only.
- Nouns of the adjectival class: the tag of the English extract finds 2; the
  word list has at least ten (`Angestellte`, `Bekannte`, `Verwandte`,
  `Erwachsene`, `Jugendliche`, `Deutsche`, `Beamte`, `Arbeitslose`,
  `Reisende`, `Verletzte`).

**Parts of speech**

- The German extract has 50 distinct tags, the English one 15. The German one
  separates `Subjunktion` (26 entries) from `Konjunktion` (19).
- 70 words have only name entries (countries, regions); 229 have a name entry
  beside another part of speech, nearly all family names and given names; one
  word is only an abbreviation (`IBAN`); two are written as several words
  (`zu Hause`, `Agentur für Arbeit`).
- Lemmas by part of speech (either extract, names left out): 1,840 nouns, 670
  verbs, 499 adjectives, 357 adverbs, 290 others. Prepositions: 45 titles, 15
  to 17 of them with more than three source senses. Pronouns: 50 titles.
  Numerals: 45, one with more than three source senses.
- Counterparts: 232 pairs of a word and an entry that names it as its
  counterpart.
- Synonyms: the sources name 2,916 pairs of list words as synonyms, touching
  1,919 words; the fields are loose (`Abend` and `Westen`).

**Lexical units of the reference** (`code/lexical_units.py`, on the joined
patterns)

- 4,464 lexical units for 11,707 senses: 2,026 nouns, 1,145 verbs, 643
  adjectives, 360 adverbs, 188 names, 59 interjections, 43 numerals. 2,851
  pairs of lemma and part of speech have one unit, 616 have more; the most
  are `kommen` 13, `machen` 10, `gehen` 9.

## The alternative source

**Drafts and final senses** (`judgements/alt/`)

- Each draft covers the 3,213 words. Sonnet 5.5 wrote 3,992 senses and left
  106 words without a sense in scope, Opus 5.5 4,741 and 87, Fable 5.2 4,626
  and 92.
- The drafts of Sonnet and Opus held the same parts of speech and patterns
  for 2,161 words; 1,052 were decided, with 203 doubts on 198 words. Final:
  4,628 senses of 3,124 words (2,108 words with one, 680 two, 229 three, 107
  four or more, at most eight); 89 words without a sense in scope. The third
  draft differs from the final senses for 733 words.
- Forms: 18,283 values for 4,490 senses; the two drafts differ on 219 and one
  marks 349 as unsure. States: 16,338 confirmed, 1,266 unconfirmed, 452
  conflict, 166 settled, 61 open.
- Of 10,484 properties that the paradigms of D4 also give, 917 hold other
  values over all senses of the word (330 plural, 244 comparison, 103 use, 90
  gender).
- Comparison with Wiktionary: 2,581 words without a finding; 632 with one:
  475 findings of a common sense missing, 189 unsupported, 49 wrong, 45
  contradiction.
- Audit: 493 findings on 390 words: 334 errors, 111 doubts, 44 senses
  missing, 4 senses to drop.

**The reader's pass and the checked tables**

- 1,135 fixes on 743 words: 583 senses deleted and 11 added; 341 values of
  forms set; 96 English glosses, 33 patterns, 25 registers, 22 examples and
  17 German glosses rewritten; 2 parts of speech and 2 lemmas changed; the 3
  senses of `mögen` moved to `möchten` (S3.1). 40 usage helpers.
- Checked: 4,056 senses of 3,119 words, which are 3,119 lemmas; 94 words get
  no notes: 93 have no sense in a part of speech in scope, and `mögen` has
  its notes at `möchten`. 178 senses were changed or added by the reader in
  something other than their forms.
- By part of speech: 2,049 nouns, 947 verbs, 588 adjectives, 313 adverbs, 74
  names, 57 numerals, 28 interjections. By register: 3,902 neutral, 139
  colloquial, 15 formal.
- Lemmas by number of senses: 2,450 one, 486 two, 120 three, 49 four, 9 five,
  4 six (`kommen`, `lassen`, `ziehen`, `stehen`), 1 nine (`halten`).
- Checked forms: 16,057 values, 13,934 of them of properties that a card can
  show (gender, genitive, plural, class; present, preterite, participle,
  auxiliary; comparative, superlative; article). Of those: 13,234 confirmed,
  93 settled, 338 set by the reader, 205 conflict, 64 unconfirmed. Of the 338
  that the reader set, a reference holds 190, 143 stand against one and 5
  are in no reference.
- 3,644 lexical units: 3,298 with one sense, 289 two, 48 three, 9 four. 28
  notations hold `(Pl.)`.

## The deck

**Definitions** (`judgements/definitions.tsv`)

- The vocabulary of simple German (`build/simple-german.txt`) has 28,697
  words.
- The 4,056 definitions by their last writer: 3,521 the first round of the
  worker, 71 the second, 16 the third, 130 the fourth, 10 the fifth, 308 the
  reader. They have 10.3 words on average; 106 have 15, none more.
- 7 exceptions, on six lemmas: `Schraube` (`Mutter`), `Winkel` (`Grad`),
  `Spalten` (`Tabelle`), `Bakterien` (`Antibiotikum`), `hundertzwanzig`
  (`Jahrzehnt`), `Netz` (`Volleyball`, twice). 13 accepted texts: these
  seven; four that the program marks for a stem that is not one (`Schule` in
  the texts of `Entschuldigung` and `entschuldigen`, `anderen` in those of
  `Ausländerbehörde` and `auswandern`); and the two findings below.
- The reader's log has 4,753 rows: every wording that was read, also the
  ones replaced later.
- Checks, over eight passes: the German check read 4,056 cards, the guess
  check 3,877 distinct texts, the match check 1,606 definitions of the 669
  lemmas with more than one card. Left: `klingeln - 1`, where the check
  objects to `es klingeln` in the lexical unit, which is the notation of
  S2.9; and `Pronomen - 1`, whose text holds `Nomens` (S5.1, the kept
  related words).
- 40 sense notes have a usage helper.

**Examples** (`judgements/examples.tsv`)

- The 4,056 examples by their last writer: 3,837 the first round of the
  worker, 94 the second, 17 the third, 108 the reader. 2,976 are the draft
  of the alternative source, word for word. They have 7.2 words on average;
  18 have 12, none more.
- The second round had 98 senses with a mark of the program: 96 for a
  sentence that another card had already, one for a word outside simple
  German and one for a thirteenth word. The third had 19, all for a sentence
  of another card; the two that it left were rewritten by the reader. One
  sentence is accepted against a mark: that of `Aufmerksamkeit - 1` beside
  that of `Verständnis - 1` (*Vielen Dank für Ihre Aufmerksamkeit.*, *Vielen
  Dank für Ihr Verständnis.*), both set phrases.
- The program compares the other words of two sentences as a whole. Two
  sentences that differ in the lemma and in one more word (another day,
  another number, another preposition) are not a pair for it: 146 pairs of
  sentences with five or more other words differ in one of them, most of
  them rightly. The reader rewrote the ones that were one sentence told
  twice.
- The reader's log has 4,224 rows: every sentence that was read, also the
  ones replaced later.
- Checks, over three passes: the German check read 4,056 cards, the match
  check 1,606 sentences of the 669 lemmas with more than one card. Six
  findings, each on a sentence that was then rewritten: in the first pass
  `Deutschkurs - 1` (an article), `deswegen - 1` (the order of the words),
  `anders - 2` (read as either sense), `Bio - 1` (used as an adjective) and
  `Klima - 1` (a missing article); in the second, on the 74 sentences that
  had changed, `Urkunde - 1`, where a sentence of the reader did not fit the
  definition. The third pass read that one sentence and found nothing.
- The 108 sentences of the reader by their reason: 79 replace a sentence
  that another card had as well, word for word or with the lemma, a day or
  a number changed; 24 replace German that is wrong or that nobody says (a
  collocation, a missing article, a sentence that does not show the sense
  or says nothing); 5 answer a finding of a check.

**Synonyms**

- `judgements/synonyms.tsv` has 6,996 rows over 6,698 pairs of senses: 4,739
  from OpenThesaurus, 1,243 named by the find workers, 541 by the guess
  check, 430 by both, 43 joined by a chain. 793 rows, which are 495 pairs,
  were called synonyms.
- The reader kept 304 of the 495 pairs apart (S5.4), and one more candidate
  (`nein` and `nee`). The 191 pairs left make 167 groups, 155 of two senses
  and 12 of three: 346 senses have a shared definition and a synonym number.
  50 groups have a shared definition written by the reader; 117 use the
  definition of a member.

**Notes and package** (`build/german-v1.apkg`)

- 4,056 sense notes with two cards each and 2,407 inflection notes with one:
  6,463 notes, 10,519 cards, 1,014,212 bytes. The sense notes show 3,877
  distinct definitions.
- Two builds from the same tables give the same file. The package with the
  sayings of D13.1 and the translations of D13.2 has the SHA-256
  `ccac16127a9ea69dc6a7796d1165f2a5a47907cd1ac5c20698542517d20250a3`; a copy
  is `build/release/german-v1-2026-12-14-translations.apkg`. The package
  with the examples and the layout of S6.2
  (`build/release/german-v1-2026-12-14-layout.apkg`) has
  `fcf9ebd0121b34386b1b58b0755dcc3c0006e6187b2dc14d72798a4b4d1e9f39`, and
  the one before it, with the examples in the first layout
  (`build/release/german-v1-2026-12-14-examples.apkg`), has
  `11af9ea0870e04e9b2e057854f01355876aa81de85b788e4f7e91ae3d7dc5a38`.
- Over a collection that holds the package of the examples, the package of
  the layout imports with Anki's default settings: 6,463 notes updated, no
  conflict, the new card types and styling in place, the review state of an
  answered card kept, the schema time unchanged. Over the released package
  it needs "Merge note types"; "Update notes" may then stay at "If newer",
  because its notes are newer than those of the release.
- The package with the translations has one field more than every package
  before it. Over the released package and over the package of the layout
  it imports with "Merge note types" on, "Update notes" at "If newer" or
  "Always": 6,463 notes updated, none added, all equal to those of the new
  package, the note type `Bedeutung` with eight fields, the review state
  kept. With Anki's defaults the sense notes are left as they were and an
  empty note type `Bedeutung+` appears.
- Inflection notes: 1,803 of nouns, 575 of verbs, 24 of adjectives, 5 of
  adverbs. 3,039 senses have one; 446 notes cover more than one sense. 46
  pairs of lemma and part of speech have more than one inflection note
  (`Band`, `Wort` and `Zoll` have three). 23 nouns have two articles
  (`der/das Joghurt`, `der/die Deutsche`).
- Without an inflection note: 541 senses of adjectives and 308 of adverbs
  (regular comparison or none), 74 names, 57 numerals, 28 interjections, and
  9 senses of nouns (5 used only in the plural beside a singular, 4 without
  article).
- Imported with the library of Anki into an empty collection: 6,463 notes
  and 10,519 cards, none empty. After a card was given a review state, a
  second import added nothing and left the counts and that state unchanged.
- Imported over the released package, which has no examples, after a card
  was answered there. In every case no note or card is added and the review
  state of the answered card stays.
    - "Merge note types" on, "update notes: always": 6,463 notes updated;
      all of them equal those of the new package.
    - "Merge note types" on, notes updated "if newer", which is the default:
      2,407 updated, 4,056 counted as duplicates. `Bedeutung` gets its
      seventh field, and it stays empty on all 4,056 sense notes: the merge
      gives them the time of the import, and Anki then holds them for the
      newer ones.
    - The defaults (no merge): 2,407 updated, 4,056 in conflict. The sense
      notes keep the note type with six fields, and a second note type,
      `Bedeutung+`, with seven fields and no note, is added.
    - After either of the last two, an import with the first settings
      brings all 6,463 notes up to date; `Bedeutung+` is gone after it.
    - With the first settings, the switches for the learning progress and
      for the presets of the deck make no difference, on or off: three
      answered cards, a suspended one and a flagged one keep their state,
      the review log keeps its rows, and a preset changed to 33 new cards a
      day keeps the 33.
    - With the first settings, a field that was edited in the collection
      and a tag that was added there are replaced by those of the package;
      with "if newer" both stay, and the example does not arrive.
    - The first settings change the schema time of the collection; the
      defaults, and a second import of the same package, do not.

# later

- extra forms cards
- other parts of speech; the prepositions may fit grammar cards better than
sense notes
- expansion to 15k words
- grammar deck
- the pattern codes `irgendwo`, `irgendwohin`, `irgendwoher` and `irgendwie`
(S2.9) are themselves German words: either the learner knows them by the time
they appear on a card, or they are encoded in another way
- the tie between a sense card and its forms (O21)
- a reading of the deck by a person who speaks German as a first language
- `deck_check.py` requires the numbers of a lemma to run without a gap; a
build that retires a sense (S6.4) has to change that check
