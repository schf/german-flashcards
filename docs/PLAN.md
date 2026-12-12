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
    - `data/`: inputs. No build changes them. Two files are made by the
      project and then become inputs: `data/sense-forms/sense-forms.tsv` (D3)
      and, when v1 is done, the numbering table (D8).
    - `build/`: what a build produces by a recorded command. Not under version
      control: every file in it can be made again.
    - `judgements/`: the tables that a model made. Under version control,
      because making them again would not give the same tables.
- **Reproducible.** A table is "reproducible" when it is produced by a command
  recorded under its deliverable, and running that command again gives the
  same table. A table made by a model is not reproducible in this sense; it is
  made once, checked, and then kept.
- **Language.** What the user works with directly (these documents, the code,
  the names of files, tables and columns) is in English; what is inside the
  deck is in German (S8), and so are the names of the parts of speech (S2.3).
- **Judgement of German.** No requirement rests on the user's judgement of
  German: German is judged by a model and checked by a second worker. The user
  judges the cards (amount of information, look) and may look at any table.
- **Workers.** A "worker" is a model run through the `/headless` skill. A
  "strong model" is Opus 5.5 at medium effort or higher. A "second worker" is
  another run that checks the first; whether it is the same model or a
  different one is said case by case, and is open where it is not said (O20).
  Before any run over all rows, a trial of a few workers gives the cost.

# v1

D1 to D3.3 and the mechanical parts of D3.4 to D3.6 are built. They were
first made as a trial run before these documents were settled; the code was
then brought into the repository and run again, and the check of D3.3 was
not repeated.

## D1 word list

- [x] `data/word-list/word-list.tsv` holds 3,213 ordered entries, in the
columns `n` and `word`

## D2 word information sources

The sources are the English and the German Wiktionary, each as a kaikki
extract and as a raw dump. All four files are parsed. The extract is the
primary file: it is the only one that holds the tables of forms, which the
raw pages produce through templates. The raw page is read for the facts that
the extract does not hold (D3.2), and it is the text to go back to when a
line of the extract looks distorted by the extraction.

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
version and the later ones. It covers all 3,213 words; the selection for v1
happens later (D6). The history of a word (etymology, descendants in other
languages) is not wanted for any version.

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
with the capital of its first letter changed (S1)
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
- [ ] the facts that only the page holds are found by comparing line and page
field by field, and the list above is completed
- [x] every part-of-speech tag of the two Wiktionaries is mapped to one of the
thirteen parts of speech, or to nothing, by the rules of S2.3, in a table kept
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
from a page is checked again where it is used (D3.5).

### D3.4 from words to lemmas

- [x] `build/word-marks.tsv` marks every word with each of these that holds:
has a source sense of its own, is a form of one or more entries (with pointers
to all of them), has no entry. A derivation that a source files as a form
counts as a source sense of its own (S3.1) (`python3 code/word_lemmas.py`)
- [x] every word that is a form of another entry is decided by a strong
model, one row of `judgements/form-words.tsv` per word and pointer: whether
the word is replaced by that lemma (rules 2 and 4 of S3.1) or not (rule 3, or
a wrong pointer), with the reason. A second worker, also Opus 5.5, checks
every row. Where the two differ, or where their answer cannot be carried
out, the assistant decides and gives the reason
(`judgements/form-words-resolution.tsv`, three words); the column `final` is
what the build uses (`code/form_words.py`; prompts
`code/prompts/form-words.md` and `form-words-check.md`)
- [ ] the user has read `judgements/form-words.tsv`. 273 words; 27 are
replaced by a lemma (their rows: `awk -F'\t' '$8!="-"'
judgements/form-words.tsv`), one goes to the words without entry (`letzt`)
- [x] every word that has no entry has the same fields as the others, in
`judgements/no-entry-words.jsonl`, written by a strong model and checked, all
of them, by a Fable 5.2 worker: the content is written from knowledge, so the
check is made by another model. 16 words; the findings of the check and what
was done about each are in `judgements/no-entry-words-check.tsv` (prompts
`code/prompts/no-entry.md` and `no-entry-check.md`)
- [x] `build/word-lemmas.tsv` gives the lemmas of every word by the rules of
S3.1, with the rule that was applied; it is reproducible from the marks and
the two judgement tables (`python3 code/word_lemmas.py`)

### D3.5 forms for each source sense

The sources give forms per entry and not per source sense (S2.5).

- [x] the closed list is made. On it are: every entry, of any part of speech,
whose forms vary (two genders, two plurals, two noun classes, two forms of
the third person present, the preterite or the participle, both auxiliaries,
two comparatives), whether it has one source sense or more; and every word
that a strong model names from its own knowledge as belonging on the list
although no entry shows it, because the data of Wiktionary is incomplete.
Entries that are not used (family names, given names; S2.3) are not on it.
Whether the list goes further is open (O2) (`python3 code/paradigm_facts.py`
writes `build/closed-list.tsv`, `python3 code/closed_list_knowledge.py`
writes `build/closed-list-knowledge.tsv`; 286 lemmas by the data, 16 more by
knowledge)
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
- [ ] every row of that file is accounted for: the build uses each row, and
each entry of the closed list has its rows

### D3.6 what each source sense needs

- [ ] every source sense has what S2.5 compares for its part of speech
(non-exhaustive: gender and plural; principal parts and auxiliary).
`build/paradigm-facts.tsv` has, for every entry of a lemma: gender, genitive,
plural and class of a noun; third person present, preterite, participle,
auxiliary and separability of a verb; comparative and superlative
(`python3 code/paradigm_facts.py`). Not in it yet: whether an adjective
declines, or is restricted to predicative or attributive use; whether a name
is used with the article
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
that are one construction (S2.4, joined patterns): every lemma with more than
one pattern goes to a worker, and `judgements/pattern-frames.tsv` holds, for
every sense, its own pattern and the joined one. Result: the
distinct patterns of the verbs went from 2,063 to 1,071, of the nouns from
2,180 to 1,822, of the adjectives from 633 to 509.

## D4 lexical unit table

needs: D3

- `judgements/wordings.tsv`: `lemma`, `pos`, `sense`, `origin`, `entry`,
  `source_sense`, `text`. One row per wording. `origin` is a source (`de`,
  `en`), `written` for a definition of a word without entry (D3.4), or
  `written-new` for a wording that a worker of the merge wrote; the rows with the same
  `sense` are the wordings of one sense (S2.6, step 1)
- `build/source-senses.jsonl`: one object per definition of every entry of
  a lemma, with `id`, `lemma`, `pos`, `source`, `entry`, `sense`, `index`,
  `text`, `labels`, `examples`, `kind` (`sense`, `heading`, `note`), and
  `heading` or `upper` where it is nested (`python3 code/source_senses.py
  table`)
- `judgements/upper-lines.tsv`: `id`, `lemma`, `pos`, `text`, `decision`,
  `reason`. One row per definition that has definitions nested under it;
  `decision` is `heading`, `sense` or `only` (S1)
- `build/lexical-units.tsv`: `unit`, `n`, `word`, `lemma`, `pos`, `pattern`,
  `paradigm`, `notation`. `unit` is a key that is valid within one build; the
  other tables use it to name a lexical unit
- `build/unit-senses.tsv`: `unit`, `sense`

- [x] every definition that has definitions nested under it is decided by an
Opus 5.5 worker at low effort, one row of `judgements/upper-lines.tsv` each
(S1): 227 upper lines in the entries of the lemmas; 34 are headings, 185 are
source senses, and under 8 the lower lines are only notes
(`code/source_senses.py`, prompt `code/prompts/upper-lines.md`)
- [x] every source sense of every lemma is a wording of exactly one sense,
and every sense has at least two wordings in English (S1, S2.6). Three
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
no senses, and so no lexical units, until a later version needs them. Result: 16,532 source senses of 3,466 pairs of lemma and part of
speech make 11,707 senses (5,904 of nouns, 2,891 of verbs, 1,514 of
adjectives, 866 of adverbs, 358 of names, 92 of interjections, 82 of
numerals), with 16,094 wordings written new. The second pass objected in 267
pairs (144 objections to a written wording, 75 to a source sense in the
wrong sense, 33 to two senses that are one); the third changed the division
of 103 of them
- [x] every sense is in exactly one lexical unit (S2.6)
- [x] the table contains all of the lexical units (S2) of all of the words in
the word list, with words replaced by lemmas as in S3.1
- [x] every pattern is written in the notation of S2.9, and `notation` holds
the lexical unit as S2.9 writes it
- [x] `paradigm` holds the values of the properties that S2.5 compares for
the part of speech, in a fixed order, and two paradigms are the same when
these texts are equal
- [x] `lexical-units.tsv` and `unit-senses.tsv` are reproducible, given
`sense-forms.tsv` and the judgement tables

## D5 form table

needs: D4

`build/forms.tsv`: `lemma`, `pos`, `paradigm`, `form`, `tags`, `on_note`.

- [x] the table contains every inflected form of every lexical unit in D4,
without the forms that are out of scope (S4.3)
- [x] the forms that make up the inflection line of S7.2 are marked in
`on_note`
- [x] the table is reproducible

## D6 lexical unit and sense filtering

needs: D4

`judgements/sense-choice.tsv`: one row per sense of every lexical unit, with
`unit`, `lemma`, `pattern`, `sense`, `decision`, `group`, `rank`, `unit_rank`,
`reason`. `decision` is one of: unit out of scope (S4.2), sense out of scope
(S4.3), chosen, grouped, discarded (S4.4). `group` names the chosen sense
that a grouped sense belongs to.

Each decision is made by a worker, which writes the row with its reason. The
review of these decisions is tentative (O16): a second, stronger model reviews
a random sample of 100 rows for each box below, and the box is checked when it
disagrees with at most 5 of them. The user does not review the German; the
user reviews the cards (D12).

- [x] the lexical units of the parts of speech that are out of scope are
marked (S4.2)
- [x] of the remaining, the senses that are out of scope are marked (S4.3)
- [x] of the remaining, for each lexical unit, up to three senses are chosen
and their groups formed by the procedure in S4.4
- [x] every fourth or later chosen sense of a lexical unit has its reason,
and the user has seen the list of them
- [x] the lexical units of every lemma are ranked (S4.5)

## D7 simple-German definitions and English helpers

needs: D5, D6

- `judgements/definitions.tsv`: one row per chosen sense, with `unit`,
  `lemma`, `pattern`, `rank`, `definition`, `synonym_number`, `helper`,
  `usage`
- `judgements/exceptions.tsv`: `lemma`, `rank`, `word`
- `judgements/synonyms.tsv`: one row per candidate pair, with the two chosen
  senses, `found_by`, `verdict`, `reason`

- [x] one definition and one English helper per chosen sense (S5.1, S5.3)
- [x] a usage helper where S6.3 intends one, its example in simple German
- [x] every definition uses only simple German, checked against the form
table, or its other words are in the exceptions table (S5.1, S5.2) (blocked
by O14)
- [ ] the exceptions table has been reviewed by the user
- [ ] no definition contains its own lexeme or a word built on the same stem
(S5.1) (blocked by O14)
- [ ] a worker given only the definition names the lemma within three guesses
(S5.1)
- [ ] a worker given the definition and the chosen senses of the same lemma
matches the definition to its chosen sense (S5.1)
- [ ] no definition is longer than 15 words (S5.1)
- [ ] synonyms (S5.4): Haiku 5.5 workers at low effort, given each definition
and the word list, name a lemma; every definition for which a worker names
another lemma, and every pair of chosen senses whose lemmas a source lists as
synonyms (`build/mentions.tsv`), is a candidate. Sonnet 5.5 workers decide
each candidate. In a further pass, Sonnet 5.5 workers, given each definition
and the word list, name every other lemma that the definition is also true
of; these are candidates too and are decided in the same way. Synonyms get
one shared definition, which passes every check above for each of its
lemmas, and their synonym numbers
- [ ] the German of the definitions and of the usage helpers has been checked
by Sonnet 5.5 workers at medium effort

## D8 numbering table

needs: D6

`build/numbering.tsv`: `id`, `unit_id`, `inflection_id`, `lemma`,
`lexical_unit`, `number`. `lexical_unit` is the notation of D4.

- [x] the chosen senses are in the order of S3.2
- [x] every chosen sense has an id, a unit id, an inflection id where it has an
inflection note, and a number, assigned as in S6.4
- [ ] when v1 is done the table is locked: it is moved to
`data/numbering/numbering.tsv`, and later builds read it and do not write to
rows that exist. Until then it is rebuilt freely

## D9 sense notes

needs: D7, D8

`build/sense-notes.tsv`: `id`, `numbered_lemma`, `numbered_unit`, `definition`,
`synonym_number`, `helper`, `usage`.

- [x] the sense note table exists, with the fields of S6.1, the notation of
S2.9 and the numbers of the numbering table

## D10 inflection notes

needs: D5, D8

`build/inflection-notes.tsv`: `inflection_id`, `lemma`, `pos`, `paradigm`,
`lemma_with_numbers`, `inflection_line`.

- [x] the inflection note table exists, with the fields of S7.1, the
inflection lines of S7.2 and the number groups of S7.3

## D11 licence

needs: D1, D2

- [x] a project `LICENSE` and `ATTRIBUTION.md` exist
- [x] they credit the word list (an adaptation of "Deutsch im Blick")
and Wiktionary, through the dumps and the kaikki extracts
- [x] the licence of the deck is compatible with the share-alike terms of
Wiktionary
- [x] the programs, the prompts and the documents are under CC BY-NC-SA 4.0;
the deck and the tables under `judgements/` cannot be, because CC BY-SA 4.0
allows no added condition on an adaptation

## D12 deck

needs: D9, D10, D11

`build/german-v1.apkg`

- [x] the cards exist in an `.apkg` package that imports correctly into Anki
in the order of S3.2 (S8)
- [x] every card has a stable identity (S8)
- [x] a second import leaves existing scheduling untouched (S8)
- [x] every name and text in the package is German, except the content of the
English helper (S8)
- [ ] a sample of cards has been reviewed by the user, for the amount of
information and the look

## D13 alternative source

needs: D1

The data that the deck takes from Wiktionary, written a second time by
workers from their own knowledge of German, without Wiktionary
(`code/alt.py`, `code/alt_chain.sh`, prompts `code/prompts/alt-*.md`, results
in `judgements/alt/`). It is not yet used by the deck: D4 to D12 still run on
Wiktionary.

- [x] senses with part of speech, rank, pattern, register, an English and a
German gloss and an example, for every word of the word list: three
independent drafts, by Sonnet 5.5 (medium effort), Opus 5.5 (high effort) and
Fable 5.2 (medium effort) (`senses.tsv`)
- [x] final senses (`senses-final.tsv`): where the drafts of Sonnet and Opus
hold the same parts of speech and patterns, the draft of Opus; otherwise an
Opus 5.5 worker at high effort, given the drafts, writes the senses and puts
its doubts about the German as questions for a teacher (`doubts.tsv`)
- [x] the words on which the third draft differs from the final senses are
listed (`third-draft-differs.tsv`)
- [x] forms for every final sense (gender, genitive, plural, class; present,
preterite, participle, auxiliary, separable; comparative, superlative,
declines, use; article), written by Sonnet 5.5 and by Opus 5.5 at medium
effort independently (`forms.tsv`, with the state of each value: same,
differ, unsure)
- [x] the forms are compared with the paradigms taken from Wiktionary, by
lemma, part of speech and property (`forms-vs-wiktionary.tsv`)
- [x] the final senses are compared with the entries of Wiktionary by an
Opus 5.5 worker at medium effort, only to name what a person should check
(`wiktionary-flags.tsv`)
- [ ] the differing and unsure forms are decided
- [ ] the findings and the doubts are decided, by a teacher or a third worker
- [ ] synonyms and the map from word to lemma are taken from this source
- [ ] the deck is built on this source (units, definitions, notes)

# Open decisions

Each entry: what is to decide; where it stands; what to see in the data first;
what it blocks. The numbers that are missing belong to decisions that are
taken; their outcome is in the spec or in the deliverables above.

## O2 how far the closed list of D3.5 goes

- **Decide:** whether the closed list covers more than the entries with
  varying forms: the user is tempted to put on it every word whose lemma has
  more than one lexical unit.
- **Stands:** decided so far is D3.5 as written; the list has 290 words. The
  extension is not decided. Against it: where a lemma has several lexical
  units because the sources divide it into entries, each entry already has
  its own forms, and the list adds nothing; it is needed only where one entry
  holds two values.
- **See first:** the number of lemmas with more than one lexical unit (known
  after D4; the proxy in "Measured so far" is 280 to 749 words); the cost of
  one entry on the list, measured on the first entries.
- **Blocks:** nothing; D3.5 can start with the list as decided.

## O14 the checks of a definition (S1, S5.1)

- **Decide:** how "built on the same stem" is tested; how names, numbers in
  digits and capitals at the start of a sentence count in simple German.
- **Stands:** put off until there are definitions to look at. The fields
  `derived` and `related` of the two extracts could feed the stem test.
- **See first:** the first batch of definitions from D7, with the failures of
  the mechanical check by cause.
- **Blocks:** D7.

## O16 the review of D6

- **Decide:** the review itself, and its two numbers (100 rows, at most 5
  disagreements).
- **Stands:** put off until there are decisions to review. A second model for
  the German and the user for the cards is approved tentatively. The two
  numbers were never discussed.
- **See first:** the disagreement rate of the second model on a first sample.
- **Blocks:** D6.

## O20 which model does which judgement

- **Decide:** the model and the effort for each judgement that the
  deliverables leave unnamed, and for each "second worker" whether it is the
  same model as the first or a different one.
- **Stands:** fixed are: the check of D3.3 (Haiku 5.5, low effort); "a strong
  model" (Opus 5.5, medium effort or higher); the merge and the patterns of D4
  (Opus 5.5 throughout); the synonyms of D7 (Haiku 5.5 at low effort finds
  candidates, Sonnet 5.5 decides and adds candidates); every second worker
  named in D3.4, D3.5, D3.6 and D7. Fable 5.2 costs twice as much as Opus 5.5
  for each token and is kept to the places named. Not said: the workers and the
  reviewer of D6 (Fable 5.2 reviews the samples only if the workers are Opus
  5.5); the writer of the definitions in D7. The assistant chooses these when
  the deliverable starts. Measured: at low effort Haiku 5.5 finds dropped facts
  and misses altered ones, and Sonnet 5.5 barely reads the text; Sonnet 5.5 at
  medium effort found what both missed.
- **See first:** the count of rows each judgement has, and a trial of a few
  workers, for the cost.
- **Blocks:** nothing; each is chosen when its deliverable starts.

## O21 the forms on the back of a sense card (S6.2)

- **Decide:** whether, and when, the back of a sense card shows forms.
- **Stands:** a lexical unit that differs from another one of its lemma only
  in its paradigm (`hängen`, `die Mutter`) is tied to its forms only by the
  number that its sense card and its inflection card share, which is a weak
  tie. The user counts this as a fault of the design. The back of a sense
  card already has three or four lines, which the user finds too many.
  Rejected: showing the inflection line on the back where the lemma has more
  than one inflection note in the same part of speech; it puts more on a
  card, and in the user's experience what works is less on a card (a split
  card, or the same information in a shorter form). The user is thinking
  about it.
- **See first:** the number of lemmas with more than one paradigm in one part
  of speech after D4 (in the extracts, 112 German and 79 English titles have
  entries that differ in a compared property).
- **Blocks:** nothing. v1 is built with the cards of S6.2 as they are.

# Measured so far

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
- Words by what the sources show (S3.1): 2,924 have a source sense of their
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
- Nothing that D4 to D10 read from the sources is missing: of 1,840 noun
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

**Alternative source** (`judgements/alt/`)

- 3,213 words; 89 have no sense in a part of speech of the deck. The other
  3,124 have 4,628 final senses: 2,108 words one, 680 two, 229 three, 107
  four or more (at most eight).
- The drafts of Sonnet and Opus held the same parts of speech and patterns
  for 2,161 words; 1,052 were decided, with 203 doubts on 198 words. The
  third draft differs from the final senses for 733 words.
- Forms: 18,283 values for 4,490 senses; the two drafts differ on 219 and one
  marks 349 as unsure. Of 10,484 properties that Wiktionary also gives, 917
  hold other values over all senses of the word (330 plural, 244 comparison,
  103 use, 90 gender).
- Check against Wiktionary: 2,567 words without finding; 622 with one: 467
  findings of a common sense missing, 187 unsupported, 49 wrong, 44
  contradiction.

# later

- extra forms cards
- other parts of speech; the prepositions may fit grammar cards better than
sense notes
- expansion to 15k words
- grammar deck
- the pattern codes `irgendwo`, `irgendwohin`, `irgendwoher` and `irgendwie`
(S2.9) are themselves German words: either the learner knows them by the time
they appear on a card, or they are encoded in another way
- the tie between a sense card and its forms (O21), if v1 leaves it as it is

**Lexical units** (`code/lexical_units.py`, on the joined patterns)

- 4,464 lexical units for 11,707 senses: 2,026 nouns, 1,145 verbs, 643
  adjectives, 360 adverbs, 188 names, 59 interjections, 43 numerals. 2,851
  pairs of lemma and part of speech have one unit, 616 have more; the most
  are `kommen` 13, `machen` 10, `gehen` 9.
- At most three senses for each unit gives an upper bound of 8,506 notes,
  before the filter of S4.3 and the grouping of S4.4.
- The vocabulary of simple German (`build/simple-german.txt`) has 28,693
  words.

**Choice of senses** (`judgements/sense-choice.tsv`)

- Of 11,707 senses: 5,407 chosen, 3,696 grouped under a chosen sense, 2,515
  out of scope (S4.3), 89 discarded. A chosen sense is a sense note.
- By part of speech: 2,482 nouns, 1,407 verbs, 788 adjectives, 506 adverbs,
  118 names, 62 interjections, 44 numerals.
- 3,127 lemmas have a note: 1,837 have one, 731 two, 343 three, 216 more;
  the most are `kommen` 15, `gehen` 13, `machen` 12, `halten` 12.
- 4,106 lexical units have a note: 3,112 one, 698 two, 285 three, 11 four.

**Definitions** (`judgements/definitions.tsv`, after four rounds)

- Mechanical check: 19 of 5,407 definitions keep a mark (9 with a word
  outside simple German, which are the exceptions; 8 with a word that the
  program takes for the same stem, mostly wrongly; 1 with 16 words; 1 with
  the word itself).
- Readers, on the wording after the third round: the lemma was not among
  three guesses for 317 definitions; 37 of 3,570 definitions of lemmas with
  more than one card were taken for another sense or were unclear; the check
  of the German had 90 findings (47 German, 26 meaning, 17 stem). The 110
  cards with a finding other than a guess were written again in the fourth
  round; that round has not been read again.
- Synonyms: of 7,409 decided candidates 1,894 were called synonyms; they
  give 741 groups (660 pairs, 73 of three, 8 larger), and 1,364 senses have
  a shared definition and a synonym number. For the 94 groups that have no
  member whose definition is free of the lemmas and stems of all, a worker
  wrote three proposals and the first that passed the mechanical check was
  taken (`code/shared_definitions.py`,
  `judgements/synonym-shared-definitions.tsv`); with them 1,575 senses have
  a shared definition. No reader has checked these 94.
- A strong reader (Sonnet 5.5, medium effort; `code/guess_strong.py`,
  `judgements/guess-strong.tsv`), given each of the 4,689 distinct card
  texts and the list of lemmas: the lemma was the first guess for 3,556, the
  second for 283, the third for 138, and not among three for 712. By the
  number of the sense within its lemma: of the texts of a first sense 2% were
  missed (57 of 2,879), of a second 31%, of a third 42%, of a fourth or
  later 46%.

**Choice of senses, trial with merged units** (`code/sense_choice_test.py`;
nothing in `judgements/` changed)

- 330 lemmas have units that differ only in the paradigm. With these taken
  as one unit, their notes go from 960 to 769.

**Patterns on the cards**

- The card shows the pattern written for its own sense, not the joined
  pattern of its unit: for 1,235 of the 4,677 notes with a pattern the
  joined one held parts that the sense does not take.
- Of the 1,407 verb notes, 704 have a pattern that holds nothing beyond an
  accusative object, a clause, a dative beside an accusative, or a place,
  direction or manner.

**Deck** (`build/german-v1.apkg`)

- 5,407 sense notes and 2,543 inflection notes; 13,357 cards. Imported with
  the library of Anki into an empty collection; after a card was given a
  review state, a second import left the counts and that state unchanged.
