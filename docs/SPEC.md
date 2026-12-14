# Spec

This file defines the terms, rules and formats of the v1 deck. Work, tasks,
current state and open decisions are in `PLAN.md`. Changes here occur in place,
only when a decision is changed. History is tracked through `git`.

The objective of this project is a German Anki deck. v1 is a deck with two kinds
of notes: sense notes (S6) and inflection notes (S7).

A rule that is not decided yet is marked "open" and cites its entry in
`PLAN.md` (`O1`, `O2`, and so on). Until that entry is closed, nothing may be
built on a guess of its outcome.

S1 to S8 are the rules of the deck. S9 holds the terms and rules of the
Wiktionary reference, which is used to check the data of the deck and is on
no card.

## S1 terms

**Word list; word.** `data/word-list/word-list.tsv` is the "word list", and its
3,213 entries are "words", even though some entries are made up of several
words (`Agentur für Arbeit`). The words are not all lemmas: some are inflected
forms (`mich`, `möchten`) or the plural of a noun that has a singular
(`Chips`). A word is taken exactly as written, including its capitals:
`Essen` and `essen` are two words.

**Alternative source.** The data that the deck is built on. For every word it
holds the senses, each with its lemma, part of speech, rank, pattern,
register, an English gloss, a German gloss and an example sentence, and for
every sense its forms. Workers wrote it from their own knowledge of German,
without a dictionary; it was then checked against references and read in
full by the reader (`PLAN.md`, D6). The name sets it against Wiktionary,
which is the reference (S9).

**Reader.** The one who has the last word on the German of the deck. After
the workers and their checks, the reader reads every sense, every form and
every text of a card, corrects what is wrong and decides what the checks
leave open. `PLAN.md` says who the reader is.

**Lemma.** The citation form of a lexeme (S2.2). In S3, S4, S6 and S7, "the
senses of a lemma" are all the senses with that citation form as written,
whatever their part of speech.

**Form.** An inflected form of a lemma, with its grammatical tags (`mag`:
1st and 3rd person singular present of `mögen`).

**Lexeme.** A lemma together with all of its forms.

**Lexical unit.** "Lexical unit" is not defined the same way everywhere; some
linguistic frameworks use it somewhat differently. Here it means what S2
defines.

**Pattern; paradigm.** Two of the four constituents of a lexical unit, defined
in S2.4 and S2.5.

**Sense.** One single, exact meaning of a lemma in one part of speech,
together with the pattern and the forms that hold for it. S4.4 says what
counts as one sense. A sense belongs to exactly one lexical unit (S2.6), and
every sense of the deck gets one sense note (S6). A sense is known by its
key, `lemma | part of speech | number` (`umziehen | Verb | 2`). The number is
the one that the sense has among the senses of its word in that part of
speech in the tables of the alternative source, where it has gaps after a
sense is removed. The key is on no card, and its number is not the number of
S6.4.

**Simple German.** Standard German, with its vocabulary limited to:

- every word in the word list
- the lemmas those words lead to, in the deck (S3.1) and in the reference
  (S9.3)
- every form of those lemmas, including the declined forms of adjectives, of
  participles, of the comparative and the superlative, and of the ordinal
  numbers
- the infinitive of a verb written as a noun (*das Essen*)
- the contractions `am ans aufs beim im ins vom zum zur`

So `möchten`, which is in the word list, leads to `mögen` and allows `mag`,
and `mich` leads to `ich`. A compound counts only if it is itself in the word
list. Further:

- A word with a capital also counts when the list has it with a small first
  letter: at the start of a text, and as an adjective used as a noun (*etwas
  Neues*).
- A name counts only if it is in the word list (`Berlin`, `Polen`).
- A number is written as a word; a digit is not simple German. A number word
  put together from number words of the list (*hundertzwanzig*) is a compound
  like any other.
- A single letter is no word to learn: a definition may name one (*„a“*).

The forms are taken from the tables of the reference and from the
alternative source (`PLAN.md`, D7).

## S2 lexical unit

### S2.1 definition

A lexical unit is defined by four constituents:

1. a lemma (S2.2)
2. its part of speech (S2.3)
3. its pattern: the complements that the lemma fixes (S2.4)
4. its inflection paradigm (S2.5)

Two lexical units are the same when all four are the same. The sense is not a
constituent: one lexical unit can have several senses, related in meaning or
not. Which senses belong to which lexical unit follows from the grouping rule
(S2.6).

### S2.2 lemma

The lemma is the citation form:

- verb: the infinitive, including any separable prefix (`umziehen`). A
  reflexive pronoun is not part of the lemma; it belongs to the pattern
- noun: the nominative singular if the noun has one, the nominative plural
  otherwise (`Eltern`). A noun that has a singular keeps it as its lemma also
  where the deck teaches only its plural (`Chip` for *die Chips*). For a noun
  that declines like an adjective, it is the form that follows the definite
  article (`Angestellte`, as in *der Angestellte*, *die Angestellte*);
  *Angestellter* (*ein Angestellter*) is a form of that lemma, and the
  masculine and the feminine are one lemma
- adjective: the positive, without ending (`gut`)
- every other part of speech: the form under which dictionaries list the
  word, with the capital or the small letter that they give it (`prost`)
- a lemma can consist of several written words (`zu Hause`, `Agentur für
  Arbeit`)

### S2.3 part of speech

The parts of speech are a closed set of thirteen; seven of them are in scope
for v1 (S4.2). Their names are German wherever the project stores or shows a
part of speech (the `pos` columns, the deck); the text of these documents
uses the English words.

| In these documents | Name | Examples |
|---|---|---|
| verb | Verb | `gehen` |
| noun | Substantiv | `Haus` |
| adjective | Adjektiv | `gut` |
| adverb | Adverb | `oft`, `darauf`, `deshalb`, `nicht` |
| preposition | Präposition | `mit`, `wegen` |
| coordinating conjunction | Konjunktion | `und`, `denn` |
| subordinating conjunction | Subjunktion | `weil`, `dass` |
| article | Artikel | `der`, `ein` |
| pronoun | Pronomen | `ich`, `jemand`, `mein` |
| numeral | Numerale | `drei`, `viel` |
| particle | Partikel | `ja` in *Das ist ja schön.*, `doch` in *Komm doch mit!* |
| interjection | Interjektion | `ach`, `hallo` |
| name | Eigenname | `Deutschland`, `Schweiz` |

What belongs where:

- Coordinating and subordinating conjunction are two parts of speech (`denn`
  and `weil`).
- A word that is both a conjunction and a preposition has a lexical unit for
  each (`während` as a conjunction and `während+G`).
- An adjective used adverbially (*sie läuft schnell*) is the adjective. It
  does not make a separate adverb unit. An adverb stands beside the adjective
  only where it means something else (`sicher` "surely" beside `sicher`
  "safe").
- A word that answers a question, negates, grades or limits is an adverb:
  `ja`, `nein` and `doch` as answers, `nicht`, `sehr`, `nur`, `auch`, `gar`.
- A particle is a modal particle: a word that colours a sentence and says
  nothing that one could ask for (`ja`, `doch`, `mal`, `halt`, `eben` in such
  uses). The same written word can be an adverb or an interjection beside it
  (`halt` as a call to stop).
- A word of quantity that stands before a noun like a number is a numeral:
  `viel`, `wenig`, `mehr`, `beide`, and `ein` as the number "one". `ein` as
  an article is an article.
- A postposition is a preposition; its place shows in the pattern (S2.9).
- A contraction of a preposition and an article (`zum`) is a preposition.
- A possessive (`mein`) and any other determiner is a pronoun.
- A greeting, a word of thanks or a wish is an interjection (`hallo`,
  `danke`, `bitte`, `tschüss`, `prost`).
- A name is the name of a country, a continent, a region, a city, a sea, a
  range of mountains or a union of states (`Schweiz`, `Europa`, `Bayern`,
  `Ostsee`, `Alpen`, `EU`). A name takes a gender and, for some, an article
  (*die Schweiz*, *der Irak*), and is otherwise treated as a noun. Family
  names and given names are not in the deck. The word for an institution is
  a noun, also where there is only one of it (`Bundestag`, `Jobcenter`), and
  so are the names of the months and of the days of the week (`August`).
- An abbreviation has the part of speech of what it abbreviates (`IBAN` and
  `WG` are nouns, `EU` is a name).
- A lemma made up of several written words has the part of speech of the
  whole (`zu Hause` is an adverb, `Agentur für Arbeit` is a noun).

### S2.4 pattern

The pattern of a sense is the set of complements that the lemma fixes in that
sense. A complement belongs to the pattern when the lemma determines its form:
its case, its preposition, its kind of clause, or the kind of adverbial it has
to be. The subject does not belong to the pattern, except an expletive *es*.

The pattern covers:

- an inherent reflexive pronoun: *sich(A) verlassen auf+A* (\*ich verlasse
  dich auf ihn); *sich(D) etw(A) vorstellen* "imagine" (\*ich stelle dir das
  vor, in this sense)
- a fixed preposition: *warten (auf+A)*, *der Hunger (auf+A)*, *stolz
  (auf+A)*, *bestimmt für+A*
- an expletive *es*: *es gehen um+A*
- an object that the lemma requires or allows, with its case: *(jdm) etw(A)
  geben*
- an adverbial that the lemma requires, where any expression of that kind
  fits: *irgendwo wohnen* (\*ich wohne; *ich wohne in Berlin / dort / bei
  ihr*)
- a complement with *als* or *wie*: *gelten als+N*, *aussehen wie+N*
- a clause or an infinitive that the lemma requires or allows: *etw(A)/zu+Inf
  versuchen*
- for a preposition, the case it governs: *mit+D*, *wegen+G*

The pattern does not cover:

- an ordinary reflexive, which fills an object slot that any other noun phrase
  could fill: *ich wasche mich/dich*, *ich stelle mich/dich vor* "introduce".
  A verb that is usually or often used this way is marked in the usage helper
  (S6.3)
- a free dative: *ich kaufe mir/dir einen Kaffee*. A dative is free when the
  lemma does not call for it. It names the person for whom something is done,
  and can be replaced by *für+A* without changing the sense (*ich kaufe einen
  Kaffee für mich*); or it names the owner of the thing acted on (*ich wasche
  mir die Hände*, *sie schneidet ihm die Haare*). The second kind is possible
  with any verb that acts on a part of the body or a belonging, so it is a
  rule of grammar and not a property of `waschen`. A verb that is commonly
  used with it is marked in the usage helper (S6.3). Any other dative is an
  object, whether it is obligatory (*jdm gehören*) or optional (*(jdm) danken
  (für+A)*)
- a free adverbial: *ich warte im Park*
- a genitive attribute of a noun: *die Eroberung Roms*

**Optional complements.** A complement in the pattern is optional when the
lemma can be used without it in the same sense (*ich warte*; *ich warte auf
dich*); otherwise it is obligatory. Using a lemma with and without an optional
complement is one pattern, not two: *ich esse* and *ich esse einen Apfel* both
fit *(etw(A)) essen*.

**Pattern variants.** One sense can allow more than one whole pattern
(*(etw(A)/zu+Inf) beginnen* and *beginnen mit+D*; *irgendwie aussehen* and
*aussehen wie+N*). These are the pattern variants of that sense, and the
pattern of the sense is the whole set of them. Two patterns are the same when
their sets of variants are the same; the order of the variants does not
count.

**One pattern for each sense.** The pattern is written with the sense, for
that sense alone and as narrow as the sense: it holds no complement that the
sense does not take (`PLAN.md`, D6). Two senses of a lemma can therefore have
patterns that differ only in an optional complement.

**Prepositions.** Prepositions are out of scope for v1 (S4.2). The rules
below, and the notation for prepositions in S2.9, are written down for the
later versions and may still change.

- Cases that a preposition allows without a difference in sense are
  alternatives within one pattern: *wegen+G/D*.
- Each two-way preposition (*an, auf, hinter, in, neben, über, unter, vor,
  zwischen*) has the pattern *{lemma}+A/D* in its uses of place and direction,
  although there the case marks direction against location: that alternation
  is regular grammar shared by all nine, not a property of the single word.
- A use of a two-way preposition that allows only one case, such as *über+A*
  "about", has its own pattern, and so is a separate lexical unit.

### S2.5 paradigm

The paradigm of a sense is the way the lemma inflects in that sense. It is
compared on the properties listed here for its part of speech, and on nothing
else. A property can hold more than one value (two genders, two plurals, both
auxiliaries); two paradigms are the same when every property holds the same
values in both.

- Verbs: the third person singular of the present; the third person singular
  of the preterite; the past participle; the perfect auxiliary (*haben* or
  *sein*). The present and the preterite are held as they stand in a main
  clause (*zieht um*, *zog um*), so a separable prefix shows in them and is
  not compared a second time.
  - *quellen* "flow out; swell" (*quoll, ist gequollen*) and *quellen* "soak"
    (*quellte, hat gequellt*) differ in the preterite, the participle and the
    auxiliary
  - *umziehen* "move house" (*ist umgezogen*) and *umziehen* "change clothes"
    (*hat umgezogen*) differ in the auxiliary
  - *übersetzen* "translate" (*übersetzt, übersetzte, hat übersetzt*) and
    *übersetzen* "ferry across" (*setzt über, setzte über, hat übergesetzt*)
    differ in the present, the preterite and the participle
- Nouns: gender; nominative plural; declension class. The classes are:
  strong (genitive singular unchanged, or in *-s* or *-es*), weak (the
  n-declension: *der Student, des Studenten*; *der Name, des Namens*) and
  adjectival (*der Angestellte, ein Angestellter*). The genitive singular
  counts only through the class: *des Hundes* beside *des Hunds* is no
  difference. A noun of the adjectival class takes its gender from the
  person meant; its masculine and feminine are one paradigm.
  - *der See* and *die See* differ in gender
  - *die Bank*, plural *Banken* "bank", and *die Bank*, plural *Bänke*
    "bench", differ in the plural
  - *das Wort*, plural *Wörter* "single word", and *das Wort*, plural *Worte*
    "what someone says", differ in the plural

  In place of a gender, a noun has the value "plural" in a sense that is used
  only in the plural: a noun without a singular (*die Eltern*), and a noun
  with a singular in a sense that does not use it (*die Papiere* "identity
  documents"). A noun has no gender in a sense that is used without article
  (`Jura` as a subject of study).
- Adjectives and adverbs: comparative and superlative (*gut, besser, am
  besten*; *alt, älter, am ältesten*; *gern, lieber, am liebsten*).
- Names: gender; whether the name is used with the article.
- Numerals and interjections: no paradigm in v1. Their lexical units are told
  apart by lemma, part of speech and pattern alone.
- The parts of speech out of scope (S4.2): articles and pronouns have their
  declension; prepositions, conjunctions and particles have no paradigm.

A form that is out of scope (S4.3) is not part of any paradigm. No other
difference between forms counts: a second form of the same case or person
that the list above does not name (a genitive in *-es* beside *-s*, a dative
in *-e*, a second imperative) does not make two paradigms. The alternative
source also says whether an adjective declines and whether it is restricted
to predicative or to attributive use; v1 neither compares nor shows this.

The alternative source gives the forms for each sense (`PLAN.md`, D6). One
rule is applied on top of them. A sense in which a noun is not used in the
plural takes the plural of the other senses of its lemma that have the same
gender and class, when these share one plural: *die Zeit* "time that one has
for something" is not counted, and its paradigm has *die Zeiten* like the
other senses of `Zeit`. The sense keeps "no plural" where the references or
the reader confirm that it has none beside a sense that has one: *der Rat*
"advice" has no plural, *der Rat* "council" has *die Räte*. In the same way,
a sense in which an adjective or an adverb is not compared takes the
comparison of the other senses of its lemma. So a note says "no plural" only
where the learner must not form one, and one inflection note covers the
countable and the uncountable sense of a noun (S7.3).

### S2.6 grouping rule

Lexical units are formed from the senses of the alternative source. A sense
comes with its own pattern, the whole set of its variants (S2.4), and with
its own paradigm, every value that the sense allows (S2.5): a sense that
allows both *der* and *das* has both in its paradigm.

Senses whose lemma, part of speech, pattern and paradigm are all the same
form one lexical unit. A difference in any of the four makes separate lexical
units.

The pattern is compared as it is written for each sense: *die Ahnung
(von+D/dass…/ob…/w…)* "idea, knowledge" and *die Ahnung (dass…)* "hunch" are
two lexical units. On a card the lexical unit shows as the notation of S2.9;
the inflection notes go by the paradigm alone (S7.3).

### S2.7 rationale

It is hard to find a definition that is robust against all edge cases. The
following example shows some of the problems. It is intentionally kept simple
(only gender is shown; plural and other forms are left out), because its
purpose is to show why a sense is written once, with all of its forms, before
the lexical units are formed. `Gummi` is not in the word list.

Suppose the data held one line for every gender in which a word is used with
a meaning:
> der Joghurt -> Yoghurt
> das Joghurt -> Yoghurt
> der Gummi -> Rubber
> das Gummi -> Rubber
> der Gummi -> Eraser
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle
> das Schloss -> Lock

The intention of the project is that these are grouped into the following
lexical units (one per line):
> der/das Joghurt -> Yoghurt
> der/das Gummi -> Rubber
> der Gummi -> Eraser
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle / Lock

No rule that works on such lines in a single step achieves this result. An
exact match in all four constituents of the lexical unit would lead to this:
> der Joghurt -> Yoghurt
> das Joghurt -> Yoghurt
> der Gummi -> Rubber / Eraser
> das Gummi -> Rubber
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle / Lock

which keeps the two "Yoghurt" lines apart, and the two "Rubber" ones.
Ignoring gender and matching only lemma, part of speech and pattern would lead
to this:
> der/das Joghurt -> Yoghurt
> der/das Gummi -> Rubber / Eraser
> der/die See -> Lake / Sea
> das Schloss -> Castle / Lock

which is incorrect (*das Gummi* does not mean "Eraser"; *die See* does not
mean "Lake"). The intended result needs two steps. First each meaning is
written once, as one sense with all of its forms:
> der/das Joghurt -> Yoghurt
> der/das Gummi -> Rubber
> der Gummi -> Eraser
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle
> das Schloss -> Lock

Now that each sense appears only once, with all of its forms, the problem with
exact matching disappears, and the rule of S2.6 gives the intended grouping:
> der/das Joghurt -> Yoghurt
> der/das Gummi -> Rubber
> der Gummi -> Eraser
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle / Lock

The alternative source has the first step built in: a worker writes the
senses of a word, and the forms are then written for each sense (`PLAN.md`,
D6). The reference has to reach the same state by merging the definitions of
its sources (S9.2).

### S2.8 examples

All of these are in the deck as shown.

- Same unit, despite variation or several senses:
  - *der/das Joghurt*: one sense, two genders allowed: one unit.
  - *die Birne* "pear; light bulb": same gender, same plural (*Birnen*), same
    pattern: one unit with two senses.
  - *das Schloss* "castle; lock": same gender, same plural (*Schlösser*),
    same pattern: one unit, although neither sense is understood from the
    other.
  - *etw(A) lösen* "solve (a task); buy (a ticket)": one unit with two senses.
  - *(etw(A)) essen*: *ich esse* and *ich esse einen Apfel* fit the same
    pattern: one unit.
- Different units because of gender:
  - *der See* "lake" and *die See* "sea": two units.
  - *der Teil* "part (of a whole)" and *das Teil* "part (of a machine)": two
    units.
  - *die Band* "music band", *das Band* "ribbon" and *der Band* "volume":
    three units.
- Different units because of the plural alone (same gender):
  - *die Mutter*, plural *Mütter* "mother", and *die Mutter*, plural *Muttern*
    "nut (for a bolt)": two units.
  - *die Bank*, plural *Banken* "bank", and *die Bank*, plural *Bänke*
    "bench": two units.
  - *der Rat* "advice", without plural, and *der Rat*, plural *Räte*
    "council": two units.
- Different units because of the verb paradigm and the pattern:
  - *irgendwo hängen* "be hanging" (*hing, hat gehangen*) and *etw(A)
    irgendwohin hängen* "hang something up" (*hängte, hat gehängt*): two
    units.
  - *(irgendwohin) umziehen* "move house" (*ist umgezogen*) and *jdn
    umziehen* "change clothes" (*hat umgezogen*): two units.
- Different units because of the pattern alone:
  - *sich(A) freuen (über+A/dass…/zu+Inf)* "be pleased", *sich(A) freuen
    auf+A* "look forward to" and *jdn freuen* "please": three units with one
    paradigm.

### S2.9 notation

A lexical unit is written as its lemma together with the complements in its
pattern; a noun is written with its article or articles. Only complements in
the pattern (S2.4) are written. Two lexical units of one lemma can be written
alike (*die Mutter* twice); their numbers (S6) and their inflection notes (S7)
tell them apart.

#### Conventions

- Parentheses mark an optional complement (S2.4): *(jdn/etw(A)) waschen*.
- A slash separates alternatives in one place: *jdn/etw(A)*, *etw(A)/dass…*,
  *wegen+G/D*.
- A bar separates the pattern variants of one sense (S2.4): *(etw(A)/zu+Inf)
  beginnen | beginnen mit+D*, *D+gegenüber | gegenüber+D*.
- An inherent reflexive, objects, clause complements, required adverbials,
  *Inf*, *Präd* and an expletive *es* come before the lemma, in the order of a
  German infinitive phrase, as in dictionaries: *(jdm) etw(A) geben*,
  *jdn/etw(A) irgendwohin legen*.
- Prepositional complements, and complements with *als* or *wie*, come after
  the lemma: *warten (auf+A)*, *gelten als+N*.
- The lemma of a verb stays in the infinitive, also with an expletive *es*:
  *es regnen*.
- An ellipsis (…) separates the parts of a lemma that are written apart:
  *um+G … willen*, *entweder … oder*.
- A sense in which the lemma, said alone, is the short form of a longer
  saying is written as the whole saying, without a mark at its end: *Guten
  Morgen*, *Guten Tag*, *Auf Wiedersehen*, *Wie bitte*. The card teaches
  the saying; the lemma, the key and the number of the sense stay those of
  the word in the word list (`Morgen - 2` in front, `Guten Morgen - 2` on
  the back). A word that is a whole saying by itself (*Mahlzeit*,
  *Gesundheit*, *bitte* as a question) and a word with an ordinary sense
  that often stands in a set phrase (*Dank* in *Vielen Dank*) are written
  as the word.
- A prepositional complement can also be realized as a pronominal adverb
  plus a clause (*Ich warte darauf, dass er kommt.*). This is not written
  separately: *auf+A* covers *darauf, dass…* and *darauf, zu+Inf*.

#### Codes

| Code | Meaning |
|---|---|
| jdn / jdm / jds | person in accusative / dative / genitive |
| etw(A) / etw(D) / etw(G) | thing in accusative / dative / genitive |
| sich(A) / sich(D) | inherent reflexive in accusative / dative |
| {praep}+A / +D / +G | preposition and the case it governs |
| als+N / als+A / wie+N | *als* or *wie* with a nominative (N) or accusative |
| irgendwo / irgendwohin / irgendwoher | required adverbial of place / direction to / direction from |
| irgendwie | required adverbial of manner |
| dass… / ob… / w… | clause with *dass* / *ob* / a w-word |
| zu+Inf | infinitive with *zu* |
| Inf | bare infinitive |
| Präd | predicative complement: an adjective, or a noun in the case of what it describes (nominative for the subject, accusative for an object) |
| es | expletive *es* |

#### Verbs

The lists of this section and the following ones show the common cases, with
examples as the deck writes them. They are not exhaustive: a pattern that is
not listed is written with the same codes and conventions.

- lemma alone
> {lemma}: *schlafen*
- obligatory object
> jdn/etw(A) {lemma}: *jdn umziehen* "change clothes", *etw(A) erreichen*
- optional object
> (jdn/etw(A)) {lemma}: *(jdn/etw(A)) waschen*
- two objects
> (jdm) etw(A) {lemma}: *(jdm) etw(A) geben*
- two accusative objects
> (jdn) etw(A) {lemma}: *(jdn) etw(A) kosten* (*Das kostet mich zehn Euro.*)
- always reflexive
> sich(A) {lemma}: *sich(A) erkälten*, *sich(A) verspäten*
- optionally reflexive (the reflexive can be left out, but not replaced)
> (sich(A)) {lemma}: *(sich(A)) ausschlafen*
- inherent reflexive plus object
> sich(D) etw(A) {lemma}: *sich(D) etw(A)/dass…/w… vorstellen* "imagine"
- fixed preposition, obligatory / optional
> {lemma} {praep}+A: *sich(A) verlassen auf+A*
> {lemma} ({praep}+A): *warten (auf+A)*
- clause or infinitive as an alternative to an object
> etw(A)/zu+Inf {lemma}: *etw(A)/zu+Inf versuchen*
> (jdn) (etw(A)/ob…/w…) {lemma} (nach+D): *fragen*
- bare infinitive
> Inf {lemma}: *Inf können*, *Inf müssen*
> jdn/etw(A) Inf {lemma}: *jdn/etw(A) Inf lassen*
- predicative complement
> Präd {lemma}: *Präd bleiben*
> jdn/etw(A) Präd {lemma}: *jdn/etw(A) Präd nennen* (*Er nennt ihn einen
> Lügner.*)
- required adverbial
> irgendwo {lemma}: *irgendwo wohnen*
> jdn/etw(A) irgendwohin {lemma}: *jdn/etw(A) irgendwohin legen*
> irgendwoher {lemma}: *irgendwoher kommen*
- complement with *als* or *wie*
> {lemma} als+N: *gelten als+N*
> jdn/etw(A) {lemma} als+A: *jdn/etw(A) bezeichnen als+A*
> irgendwie {lemma} | {lemma} wie+N: *irgendwie aussehen | aussehen wie+N*
- expletive *es*
> es {lemma}: *es regnen*
> es etw(A) {lemma}: *es etw(A) geben*
> es {lemma} um+A: *es gehen um+A*

#### Nouns

A noun is written with its article. A noun whose paradigm has two genders is
written with both articles, in the order *der*, *die*, *das*; so is a noun of
the adjectival class that names a man or a woman. A sense that is used only
in the plural (S2.5) is written in the plural, with *die*, and marked *(Pl.)*
after the whole pattern. A sense that is used without article is written
without it.

- lemma alone
> {article} {lemma}: *die Birne*, *das Schloss*, *der/das Joghurt*, *der/die
> Angestellte*
> die {plural} (Pl.): *die Eltern (Pl.)*, *die Papiere (Pl.)*, *die Chips
> (Pl.)*
> {lemma}: *Jura*
- fixed preposition
> {article} {lemma} ({praep}+A): *der Hunger (auf+A)*
> {article} {lemma} ({praep}+D): *das Interesse (an+D)*
> die {plural} ({praep}+D) (Pl.): *die Schulden (bei+D) (Pl.)*
- clause or infinitive
> {article} {lemma} (dass…): *das Gefühl (dass…)*
> {article} {lemma} (auf+A/zu+Inf): *die Lust (auf+A/zu+Inf)*

#### Adjectives

- lemma alone
> {lemma}: *schnell*, *lila*
- case complement
> (jdm/etw(D)) {lemma}: *(jdm/etw(D)) ähnlich*
> (jdm) {lemma} ({praep}+A): *(jdm) dankbar (für+A)*
> etw(A) {lemma}: *etw(A) alt* (*drei Jahre alt*)
> jdn/etw(A) {lemma}: *jdn/etw(A) los*
> (jdm) etw(A) {lemma}: *(jdm) etw(A) wert*
- reflexive
> (sich(D)) (etw(G)/dass…/ob…/w…) {lemma}: *sicher* "sure"
- fixed preposition
> {lemma} {praep}+A: *bestimmt für+A*
> {lemma} ({praep}+A): *stolz (auf+A)*
> {lemma} ({praep}+D): *verheiratet (mit+D)*
- clause or infinitive
> {lemma} (über+A/dass…): *froh (über+A/dass…)*
> {lemma} (zu+D/zu+Inf): *fähig (zu+D/zu+Inf)*

#### Adverbs

Usually the lemma alone; a few fix a preposition.
> {lemma}: *gern*, *oft*, *darauf*
> {lemma} {praep}+D: *je nach+D*, *innerhalb von+D*

#### Numerals, interjections

The lemma alone.
> {lemma}: *drei*, *ach*

#### Names

A name that is used with the article is written with it; any other name is
written alone. A name that is a plural is marked like a noun.
> {article} {lemma}: *die Schweiz*, *der Irak*, *die USA (Pl.)*
> {lemma}: *Deutschland*

#### Prepositions

Not used in v1 (S2.4, S4.2). The governed case is always written. The place
of the case code shows the place of the complement: a code after the lemma
means that the complement follows the lemma, a code before the lemma means
that it precedes the lemma.

- preposition
> {lemma}+D: *mit+D*; {lemma}+A: *für+A*
- alternative cases
> {lemma}+G/D: *wegen+G/D*
- two-way preposition
> {lemma}+A/D: *in+A/D*
- postposition
> D+{lemma}: *D+zufolge*
- a word that can be used either way, with the same sense
> D+{lemma} | {lemma}+D: *D+gegenüber | gegenüber+D*
> A+{lemma} | {lemma}+G/D: *A+entlang | entlang+G/D*
- circumposition
> {lemma}+G … {lemma2}: *um+G … willen*

#### Conjunctions

Not used in v1 (S4.2). Whether a conjunction is coordinating or subordinating
is shown by its part of speech (S2.3), not by its pattern.

- single word or fixed group
> {lemma}: *und*, *weil*, *als ob*
- with an infinitive
> {lemma} … zu+Inf: *um … zu+Inf*, *ohne … zu+Inf*
- correlative (multi-part)
> {lemma} … {lemma2}: *entweder … oder*, *weder … noch*, *je … desto/umso*

#### Articles, pronouns, particles

Not used in v1 (S4.2). The lemma alone.
> {lemma}: *der*, *jemand*, *doch*

## S3 from words to notes

### S3.1 from a word to its lemma

The alternative source gives every sense of a word its lemma (S2.2):

1. A word that is a citation form with a sense of its own is its own lemma,
   also where it looks like a form of another word: `gefallen` is the verb
   "to please", not the participle of `fallen`; `Essen` is the noun, `essen`
   the verb.
2. A word that is an inflected form takes the lemma that it is a form of:
   `möchten` leads to `mögen`. A plural whose noun has a singular leads to
   the singular, and its sense is marked as used only in the plural (S2.5):
   `Chips`, `Klamotten`, `Schulden` and `Unterlagen` lead to `Chip`,
   `Klamotte`, `Schuld` and `Unterlage`. A word that the list writes with a
   capital which its citation form does not have leads to that form: `Prost`
   and `Servus` lead to `prost` and `servus`. These seven are all the words
   of v1 whose lemma is not the word itself.
3. A word leads to one lemma. A sense that belongs to another lemma is not
   written under the word.

The lemma takes the position of the word in the word list. A lemma gets notes
only once, at the first position in the word list that leads to it: `mögen`
has its notes at `möchten` (word 91), and the word `mögen` itself (word 326)
adds none.

A word that has no sense in a part of speech in scope (S4.2) gets no notes.

### S3.2 order of the deck

The sense notes are ordered by:

1. the position in the word list of the word that first leads to the lemma
2. within one word, the rank of the sense (S4.5), whatever its part of speech
   and its lexical unit

Each inflection note comes directly after the first sense note it covers, so
that the word can be used as soon as its first sense is learned.

## S4 scope and senses

### S4.1 the senses of a word

The senses of a word are those that the alternative source holds for it
after its checks (`PLAN.md`, D6). They are written within the limits of S4.2
and S4.3 and divided as S4.4 says, and each has a rank (S4.5).

### S4.2 parts of speech out of scope for v1

Some words should be learned with information that v1 does not have: the
pronouns need inflection tables larger than a v1 note holds, and the common
prepositions have many uses each and fit grammar cards better. Scope is set
by part of speech. A use of a word in a part of speech that is out of scope
is not written as a sense, and a word with no other use gets no notes in v1.

- In scope: verbs, nouns, adjectives, adverbs, numerals, interjections,
  names.
- Out of scope: prepositions, coordinating conjunctions, subordinating
  conjunctions, articles, pronouns, particles.

The adverbs that ask a question (`wo`, `wann`, `warum`) are in scope like the
others: a sense note teaches their meaning, which is the same in a question
and in a subordinate clause. A word that is an adverb and also a
subordinating conjunction (`da`, `damit`, `seitdem`) has a lexical unit for
each, and only the one of the adverb is in scope.

### S4.3 senses and forms out of scope for all versions

A sense that is rare, technical (a term of a science, a trade, a sport, law
or another special field that people outside the field do not use), regional
(also one that is only Austrian or only Swiss), dated or vulgar is out of
scope for all versions. A common colloquial sense is in scope, and so is a
formal one that the learner meets in offices; the English helper shows the
register (S5.3). Fixed expressions and proverbs are not senses.

The same holds for forms: a gender, a plural or any other form that is rare,
regional or dated is out of scope for all versions, and is not part of a
paradigm (S2.5).

### S4.4 what one sense is

The time for study is limited. The aim is that the learner, an adult
immigrant who lives in Germany, on meeting the word in a sentence,
understands the sentence. A use that the learner would understand from a
sense already learned needs no note of its own.

1. Two uses are one sense when a learner who knows one would understand the
   other on meeting it in a sentence for the first time. The test is not
   whether the two are alike in words. `nähen` "sew (cloth)" and "stitch (a
   wound)" have different English words, and the second is understood from
   the first: both join things with needle and thread, and they are one
   sense. `etw(A) lösen` "solve (a task)" and "buy (a ticket)" are one
   lexical unit, and neither is understood from the other: they are two
   senses.
2. A sense is not split because its object, its subject or its translation
   changes.
3. A use with its own grammar and its own meaning is its own sense: `sich(A)
   verstehen (mit+D)` "get along" beside `(jdn/etw(A)/dass…/w…) verstehen`
   "understand". The same meaning with a wider or a narrower grammar is not.
4. There is no fixed number of senses. Most words have one to three, a few
   very frequent words more (`halten` has nine). A sense that a person living
   in Germany meets every week is not left out, and none is added to fill a
   word up.
5. In doubt, a sense is left out: a missing sense does little harm; a wrong
   one is learned by heart.

### S4.5 rank of the senses

The senses of one word are ranked by how much the learner of S4.4 needs
them: 1 for the most needed, then 2, and so on, across all its parts of
speech, without ties and without gaps. S3.2 uses this rank for the order of
the deck, and S6.4 for the numbers.

## S5 definitions, English helpers and examples

### S5.1 definition

Every sense is defined in simple German (S1). For every definition:

1. It uses only simple German, except for the words that S5.2 allows.
2. It does not contain its own lexeme (the lemma or any of its forms), nor any
   word built on the same stem: the definition of `Arbeit` may not use
   `arbeiten`, and that of `umziehen` may not use `anziehen`. The parts of a
   compound count as its stems: the definition of `Deutschkurs` uses neither
   *Deutsch* nor *Kurs*. A form of up to three letters is not the word
   itself (*an* of *ruft an*).
3. It is enough, on its own, to name the lemma within three guesses. For a
   shared definition (S5.4), naming any of its lemmas counts.
4. It can be matched to its sense among the senses of the same lemma.
5. It is not longer than 15 words. A gap that stands for the word (below) is
   not counted.
6. It is a phrase without a full stop at its end and without digits. Its
   quotation marks are the German ones (*„…“*).

How rule 2 is tested: a word of the definition is marked when the lemma or
its stem (without the ending of the infinitive and, for a verb, without its
prefix; at least four letters, umlauts aside) is part of the word, or when
the stem of the word is part of the lemma. A marked word is replaced, unless
the two words are unrelated (*Schule* in a definition of `Entschuldigung`);
the reader accepts each such case with its reason (`PLAN.md`, D7). A related
word that this test does not mark is judged by the same rule, and stays only
where the definition would be less clear without it: *drei* for `Drittel`,
*essen* for `fressen`, *Schlüssel* for `abschließen`, *Nomen* for `Pronomen`,
and the preposition of a verb that is built with it (*mit* for `mitkommen`).

A definition can end with a hint that tells the sense or the word apart from
another one:

- the main sense of the lemma, for a sense that is far from it: *…; sonst das
  Wort für ein Essen aus Milch* (`Käse` "nonsense"). This hint always begins
  with *sonst*
- an example with a gap in the place of the word, in German quotation marks:
  *zum Beispiel „Ich … viel zu tun“* (`haben` with *zu* and an infinitive).
  A gap (…) stands only inside quotation marks
- where or among whom the word is used: *im Norden und Osten von
  Deutschland* (`Sonnabend`), *so nennt man ihn in der Familie* (`Opa`)
- that the word is a short form: *kurzes Wort für …* (`Uni`)
- a fact of grammar: *Wort mit Artikel „die“, nicht „der“* (`die See`)

The definition of an interjection, and of a word that is an answer, says when
it is said: *das sagt man, wenn …*.

Two senses of different lemmas that mean the same get one shared definition
(S5.4).

### S5.2 exceptions

A sense that cannot be defined within the vocabulary limit may use words
outside it. Each such word is recorded in the exceptions table, and the
reader accepts it with its reason (`PLAN.md`, D7).

### S5.3 English helper

Every sense also has an English helper, such as `to move (house)`. It is the
English gloss of the sense in the alternative source: short, exact for this
sense, with what tells it apart from the other senses of the word in
parentheses; for a verb it starts with `to`. Where the sense is colloquial or
formal, the helper says so first: `(colloquial) to get, to receive`
(`kriegen`), `(formal) to buy (a ticket)` (`lösen`).

### S5.4 synonyms

Two senses of different lemmas can mean the same (`beginnen` and `anfangen`).
Their definitions would then say the same, and the card that shows the
definition would have more than one right answer.

1. Candidates are found in three ways: in the check of rule 3 of S5.1, a
   worker names another lemma before the right one, or in its place; a
   worker, given a definition with its lemma and the lemmas of the deck,
   names the other lemmas of which the definition is just as true; a
   thesaurus holds the two lemmas in one set of synonyms.
2. A strong model decides for each candidate which sense of the other lemma,
   if any, is a synonym. The reader reads every pair that was called a
   synonym and overrules the verdict where it does not hold (`PLAN.md`, D7).
3. Two senses are synonyms when one definition is true of both and nothing
   that the learner has to know tells them apart. They are kept apart when
   one is broader or narrower than the other; when they are not used in the
   same frame (S2.4), an optional complement aside; when the definition of
   one holds a hint or a fact of its own, such as a region or the people
   among whom the word is used (`Sonnabend` beside `Samstag`, `Opa` beside
   `Großvater`); when the verdicts for the two directions differ; and
   whenever there is doubt. Register alone does not keep two senses apart:
   `bekommen` and `kriegen` are synonyms, and the English helper of `kriegen`
   shows its register (S5.3).
4. A group of synonyms is a set of senses of different lemmas in which every
   two are synonyms. A chain (a with b, b with c, but not a with c) is not
   one group: in the order of the deck, a sense joins the first group of
   which it is a synonym of every member, or starts a group.
5. A group gets one shared definition: a single text that is true of every
   member and meets the rules of S5.1 for each of them. It contains none of
   their lexemes and no word built on the stem of any of them, so one
   synonym is never defined by the other. It is the definition of a member
   where one fits all, and is written for the group otherwise.
6. The senses that share a definition are numbered 1, 2, 3, and so on, in the
   order of the deck (S3.2). This synonym number is shown after the definition
   where the definition is the front of a card (S6.2).

A shared definition can be shared by more than two senses.

Senses that are kept apart do not define each other: where the definition
of one names the lemma of the other, the definition of the other does not
name the first. Two definitions may name each other's lemma only where the
two words are no answers to the same question: antonyms (*nicht
geschlossen*), neighbours in a series (the days of the week, the numbers), a
part and its whole, a class that lists its kinds (`Jahreszeit`: *Sommer*),
words of different kinds (`Lehrer`: *Unterricht*). A marked word may name the
plain one together with what marks it (`Opa`: *Großvater, so nennt man ihn in
der Familie*); the plain word does not name the marked one.

### S5.5 example

Every sense has an example: one German sentence in which the lemma is used
in this sense. For every example:

1. It is correct, natural standard German: a sentence that the learner of
   S4.4 could hear or read in everyday life. It is understood without any
   context.
2. It uses only simple German (S1), and no digit.
3. The lemma stands in it as a word of its own, in a form that the sense has
   (S2.5): not inside a compound (*Tomatensoße* for `Soße`) and not as a
   derived word (*Kandidatin* for `Kandidat`).
4. The lemma is used with the pattern of the sense (S2.4): every obligatory
   complement is there. An optional complement is shown where that makes the
   grammar visible (*Ich warte auf den Bus.* for `warten (auf+A)`), and a
   case preferably on a noun whose article shows it (*den Bus*, *dem Chef*).
5. It shows this sense: a reader who knows the other senses of the lemma can
   tell from the sentence which one is meant.
6. It is one sentence of at most 12 words. A word that is said on its own (a
   greeting, an answer, a call) may have a short exchange or two short
   sentences: *„Kommst du nicht mit?“ – „Doch!“*
7. Its grammar is simple: the present tense, or the perfect for something
   past; the preterite only of *sein*, *haben*, *werden* and the modal
   verbs; at most one subordinate clause.
8. It does not repeat the sentence of the usage helper (S6.3).
9. It is the sentence of this card alone: no other card has the same
   sentence, and none has it with only the lemma changed (*Mein Bruder wohnt
   in Hamburg.* for `Bruder` and *Meine Cousine wohnt in Hamburg.* for
   `Cousine`). Two set phrases that share their words may both stay (*Vielen
   Dank für Ihr Verständnis.*, *Vielen Dank für Ihre Aufmerksamkeit.*).

The table of the examples holds each sentence with the forms of its lemma
marked (`PLAN.md`, D13); a note shows the marked words in bold. A sentence
that the reader keeps against one of these rules is recorded with its
reason.

Every example has an English translation: correct, natural English that
stays close to the German sentence, so that the two can be compared. The
English words that render the lemma are marked and shown in bold; where
English has no word for it, nothing is marked. The translation is a help,
like the English helper (S5.3), and is shown with it.

## S6 sense notes

### S6.1 fields

A sense note is a note in Anki with the following fields:

- numbered lemma: `{lemma} - {number}`. The lemma is written without article
- numbered lexical unit: `{lexical unit} - {number}`. The lexical unit is
  written in the notation of S2.9, so for a noun it shows the article; its
  pattern is the one of the note's own sense (S2.4)
- definition (S5.1); the shared one where the sense is in a group of synonyms
  (S5.4)
- synonym number (S5.4); empty unless the definition is shared
- English helper (S5.3)
- usage helper (S6.3); empty on most notes
- example (S5.5)
- English translation of the example (S5.5)

The number is the same in both numbered fields. It tells apart the fronts of
cards that have the same lemma: `See - 1` in front and `der See - 1` on the
back; `See - 2` in front and `die See - 2` on the back.

### S6.2 cards

A sense note has two cards:

- front -> back: the numbered lemma in front; the numbered lexical unit, the
  definition, the example, the usage helper and the English helper on the
  back. A lexical unit that is written like the front (`hallo - 1`) is not
  shown a second time
- back -> front: the definition in front, followed by ` - {synonym number}`
  when the definition is shared; the numbered lexical unit, the example, the
  usage helper and the English helper on the back

The back of a card repeats its front, unchanged and in the same place, so
that nothing moves when the back is revealed; a faint line follows, and the
back stands under it. The example is in italics, a little apart from the
line above it and in a very dark grey, so that it is told from the
definition at a glance. The English helper is hidden: it appears when the
button `Englisch` is pressed or the key `h`, so that the German definition
is read first. The translation of the example appears with it, under it.
They are the last lines, so that nothing moves when they appear.

A lexical unit that differs from another one of its lemma only in its
paradigm (`die Mutter`, *Mütter* against *Muttern*; `die Bank`, *Banken*
against *Bänke*) is tied to its forms only through the number that its sense
card and its inflection card share. Whether the back of such a sense card
also shows the forms is open (O21).

### S6.3 usage helper

The usage helper is a support field, written in German by the reader; its
examples are in simple German. It says how a word is used where the pattern
cannot say it. Its uses in v1 (*meist* is "mostly", *oft* is "often"):

- a verb that is mostly or often used reflexively, although its reflexive is
  an ordinary object (S2.4): `meist reflexiv: „Ich ziehe mich schnell um.“`,
  `oft reflexiv: „Ich melde mich für den Kurs an.“`
- a verb that is commonly used with a dative of the person concerned (S2.4):
  `oft mit Dativ der Person: „Ich putze mir die Zähne.“`
- a verb that is mostly or often used in one construction: `meist: sich
  scheiden lassen: „Sie hat sich von ihrem Mann scheiden lassen.“`
- the e that some adjectives drop by rule (S7.2): `ohne e: dunkler, ein
  dunkles Zimmer`

### S6.4 numbers and ids

The numbers are assigned when the deck is released. With the order of the
deck (S3.2) settled, the sense notes of one lemma take the numbers 1, 2, 3,
and so on, in the order of the deck.

At the same moment each sense gets a permanent id, each lexical unit a
permanent unit id and each inflection note (S7) a permanent inflection id.
These ids, the key of the sense (S1), the lemma, the lexical unit and the
number are stored in the numbering table, which is locked at the release
(`PLAN.md`, D8). From then on:

- a sense that is in the locked table keeps its id and its number; they are
  read from the table and not computed again
- a sense is the same sense as long as its key is the same: rewriting its
  definition, its pattern or its forms keeps the id and the number
- a sense that is removed retires its id and its number. Neither is ever
  given to another sense; the row stays in the table
- a new sense takes an id that no row of the table has, and the next number
  above every number that its lemma has in the table
- a lexical unit and an inflection note keep the id that the first of their
  senses, in the order of the deck, has in the table, unless another unit or
  note of the same build holds that id already; otherwise they take a new one

After the first release the numbers of a lemma may therefore have gaps and
need not follow the order of the deck. Until the first release, ids and
numbers may change freely.

### S6.5 examples

The fields are shown as L (numbered lemma), U (numbered lexical unit), D
(definition), N (synonym number), E (English helper) and H (usage helper).
The note:
> L: umziehen - 2
> U: jdn umziehen - 2
> D: die Kleidung wechseln, zum Beispiel nach der Arbeit oder für eine Party
> E: to change (clothes)
> H: meist reflexiv: „Ich ziehe mich schnell um.“

leads to the cards
> F: umziehen - 2
> B: jdn umziehen - 2 LINEBREAK die Kleidung wechseln, zum Beispiel nach der Arbeit oder für eine Party LINEBREAK to change (clothes) LINEBREAK meist reflexiv: „Ich ziehe mich schnell um.“

> F: die Kleidung wechseln, zum Beispiel nach der Arbeit oder für eine Party
> B: jdn umziehen - 2 LINEBREAK to change (clothes) LINEBREAK meist reflexiv: „Ich ziehe mich schnell um.“

Two synonyms share a definition and differ in the synonym number:
> L: ziehen - 2
> U: irgendwohin ziehen - 2
> D: an einen anderen Ort gehen, um dort zu wohnen, zum Beispiel nach Berlin
> N: 1
> E: to move (house)

> L: umziehen - 1
> U: (irgendwohin) umziehen - 1
> D: an einen anderen Ort gehen, um dort zu wohnen, zum Beispiel nach Berlin
> N: 2
> E: to move (house)

The front of the second card of each is
> F: an einen anderen Ort gehen, um dort zu wohnen, zum Beispiel nach Berlin - 1

> F: an einen anderen Ort gehen, um dort zu wohnen, zum Beispiel nach Berlin - 2

The numbers of a lemma follow the rank of its senses, not its lexical units
or its parts of speech. `sicher` has four sense notes: `sicher (vor+D) - 1`
"safe" (adjective), `(sich(D)) (etw(G)/dass…/ob…/w…) sicher - 2` "sure"
(adjective), `sicher - 3` "surely" (adverb) and `sicher - 4` "confident"
(adjective). A lemma with a single sense takes `1`.

## S7 inflection notes

### S7.1 fields and card

An inflection note has two fields:

- lemma with group of numbers: `{lemma} - {numbers}`, the numbers separated by
  commas (`freuen - 1, 2, 3`). The lemma is written without article
- inflection line

An inflection note has one card. Its front is the lemma with its group of
numbers and, on a second line, the fixed label `Formen`, which tells it apart
from the front of a sense card. Its back is the inflection line.

### S7.2 inflection line

The inflection line holds the following parts, separated by a comma and a
space, by part of speech:

- verb: infinitive; 3rd person singular present, only when its stem differs
  from the stem of the infinitive; 3rd person singular preterite; participle
  with its auxiliary (`gehen, ging, ist gegangen`; `sehen, sieht, sah, hat
  gesehen`). The present and the preterite stand as in a main clause
  (`anfangen, fängt an, fing an, hat angefangen`)
- noun: singular with article; plural with article. The genitive singular,
  with article, stands between them for a noun of the weak class (`der
  Student, des Studenten, die Studenten`; `das Herz, des Herzens, die
  Herzen`; `der Name, des Namens, die Namen`). A noun of the adjectival class
  has, in that place, the form after *ein*, for each of its genders (`der/die
  Angestellte, ein Angestellter/eine Angestellte, die Angestellten`; `der
  Beamte, ein Beamter, die Beamten`). A noun without a plural has `die Milch
  (kein Plural)`. A noun that the deck has only in the plural has `die Eltern
  (nur Plural)`, also when it has a singular (`die Chips (nur Plural)`, lemma
  `Chip`)
- adjective, and adverb with comparison: positive; comparative; superlative,
  only when the comparison is irregular (`gern, lieber, am liebsten`).
  Irregular means an umlaut (`alt, älter, am ältesten`) or another stem
  (`gut, besser, am besten`). A dropped e (`dunkel, dunkler`; `teuer,
  teurer`) follows a rule and is regular; the usage helper shows it (S6.3)
- every other part of speech: no inflection line in v1

Where there is nothing to show (an adverb without comparison, an adjective
with regular comparison, a part of speech without an inflection line), there
is no inflection note. Two more cases have none: a sense used only in the
plural of a noun whose other senses have a singular (*die Papiere (Pl.)*:
the note of `Papier - 1`, `das Papier, die Papiere`, shows the plural), and
a sense used without article (`Jura`).

A property with two values (S2.5) shows both, separated by a slash without
spaces: `der/das Joghurt, die Joghurts`; `schwimmen, schwamm, ist/hat
geschwommen`. The slash means "either of these", as it does in the notation
of S2.9, and it is used for nothing else on the line. Genders stand in the
order *der*, *die*, *das*; other values stand with the more usual one first.
Only values in scope are shown (S4.3).

### S7.3 which senses a note covers

One inflection note covers all the senses of a lemma that have the same part
of speech and the same paradigm, whatever their patterns and their lexical
units. Its group of numbers lists their numbers: the three senses of
`freuen` (*sich(A) freuen (über+A/dass…/zu+Inf)*, *sich(A) freuen auf+A*,
*jdn freuen*) share the inflection note `freuen - 1, 2, 3`, while `hängen`
has two: `hängen - 1, 3, 4` (*hing*) and `hängen - 2` (*hängte*). Two
paradigms of a lemma that give the same inflection line share one note.

### S7.4 example

Suppose `quellen` was part of the word list (it is not). There would be three
sense notes (only relevant fields shown):
> L: quellen - 1
> D: aus der Erde oder aus einem Loch kommen, zum Beispiel Wasser

> L: quellen - 2
> D: durch Wasser größer und dicker werden, zum Beispiel Reis

> L: quellen - 3
> D: etwas ins Wasser legen, damit es größer und weicher wird

but only two inflection notes; the first covers sense 1 and sense 2, which
share a paradigm:
> L: quellen - 1, 2
> I: quellen, quillt, quoll, ist gequollen

> L: quellen - 3
> I: quellen, quellte, hat gequellt

The second one leads to the card
> F: quellen - 3 LINEBREAK Formen
> B: quellen, quellte, hat gequellt

Like a sense card (S6.2), the back repeats the front above a faint line.

In the deck the order is: sense note 1, inflection note `1, 2`, sense note 2,
sense note 3, inflection note `3` (S3.2).

## S8 deck

- the cards of S6 and S7 are in an `.apkg` package that imports correctly into
  Anki, in the order of S3.2
- every card has a stable identity: the Anki GUID of a sense note is derived
  from the permanent id of its sense (S6.4), and that of an inflection note
  from its permanent inflection id (S6.4); neither is derived from a number or
  from the text of a field. The name of the series of ids, `german-2`, is
  part of every GUID, so that a note is never taken for a note of a deck that
  gave the same ids to other senses
- a second import leaves existing scheduling untouched
- every note, card and note type carries the time of the release as its time
  of modification. Anki updates a note on import only when the imported one
  is newer, so this time is raised with every release
- a release that adds a field to a note type imports over an earlier release
  when two settings of Anki's import dialogue are changed from their
  defaults: "merge note types" is on, and "update notes" is "always". With
  the defaults Anki sees a conflict of note types and leaves the sense notes
  as they were; with the merge alone it adds the empty field and then takes
  the notes it has just changed for the newer ones. With both settings no
  note or card is added, every note holds the fields of the new release, and
  the scheduling is untouched. A note is replaced whole: what the user
  changed in a field or in the tags of a note of the deck is not kept
- everything in the deck is in German: the text on the cards and the names of
  the deck, the note types, the card types and the fields, down to the
  internals of the package. The exceptions are the content of the English
  helper and of the translation of the example; the names of their fields
  are still German. Where a name has to be ASCII,
  `ä ö ü` become `ae oe ue` and `ß` becomes `ss`
- the names are: deck `Deutsch`; note types `Bedeutung` (sense note) and
  `Formen` (inflection note); fields of a sense note `Lemma`, `Lexikalische
  Einheit`, `Definition`, `Synonymnummer`, `Englische Hilfe`,
  `Gebrauchshinweis`, `Beispiel`, `Beispiel Englisch`; fields of an
  inflection note `Lemma`,
  `Formen`; card types `Lemma zu Definition` (front -> back), `Definition zu
  Lemma` (back -> front), `Formen`

## S9 the Wiktionary reference

The German and the English Wiktionary are parsed for every word of the word
list (`PLAN.md`, D2 to D5). No text of them is on a card. The reference is
used for three things:

- its paradigms are one of the references against which the forms of the
  alternative source are checked, and its senses and patterns are compared
  with those of the alternative source to name what the reader should look at
  (`PLAN.md`, D6)
- its tables of forms give the forms that count as simple German (S1)
- its lemmas (S9.3) say to which lemma a word without a note leads, for
  simple German (S1)

The terms and rules of this section hold for the reference only. Where S9
says nothing else, the reference follows S2: the same thirteen parts of
speech, the same pattern and paradigm, the same notation.

### S9.1 terms

**Source.** The German Wiktionary and the English Wiktionary. Each one is read
from two files, a kaikki extract and a raw dump (`PLAN.md`, D2); the two files
of one Wiktionary are one source. A word is compared with the sources exactly
as written, including its capitals. Only a word that has no entry under its
own spelling is compared a second time with the capital of its first letter
changed (`Servus` is found as `servus`).

**Entry.** One part-of-speech section of one page of a source, under one
etymology. A kaikki extract holds one line per entry. A page can hold several
entries with the same title (`Band`).

**Source sense.** One definition of one entry, as its source gives it. Where
a source nests definitions under a definition, every lower line is a source
sense. The upper line is a source sense too when it states a meaning of its
own; when it is only a heading ("As a copulative verb:" over the definitions
of `sein`), it is not, and its text becomes a label of the lines below it.
The lower lines can also be no definitions at all, but notes on how the upper
line is used ("used adverbially"); then only the upper line is a source
sense, and the notes become its labels. Which of the three holds is decided
line by line (`PLAN.md`, D4).

**Wording.** A text that expresses a sense. One sense can be worded in many
ways, in German or in English: "to undress", "to take off one's own clothes"
and *die eigene Kleidung ablegen* are three wordings of one sense of
`ausziehen`, not three senses. In the reference a sense is held as the set of
its wordings. Every source sense is a wording; further wordings are written
where a sense has fewer than two in English. Two wordings belong to the same
sense only when they express the same idea, not when they express similar
ideas (S9.2, step 1).

### S9.2 senses and lexical units of the reference

The lexical units of the reference are formed in two steps. The rule starts
from the source senses of one lemma and part of speech, each with the forms
(S9.5) and the patterns that hold for it. Only the parts of speech in scope
for v1 (S4.2) are treated.

1. **Merge.** Every source sense is a wording (S9.1). Source senses that
   express the same idea are wordings of one sense; "the same" means the one
   exact idea, not a similar one. The test, for a source sense and a sense:
   does this text express the same idea as the wordings that the sense
   already holds? If it does, it joins them. If it does so for no sense, it
   starts a new sense. A source sense that covers more, or less, than a sense
   does not express the same idea and stays apart. The same test holds for
   the source senses of the two Wiktionaries and for those of two entries of
   one of them, and what a source keeps together or apart does not decide it.
   How the test is carried out and checked is in `PLAN.md`, D4; a source
   sense ends up in exactly one sense. The paradigm of the sense collects all
   the forms its source senses allow: if a sense allows both *der* and *das*,
   its paradigm has both. The pattern of the sense collects all the patterns
   that hold for it, as pattern variants.
2. **Group.** Senses whose lemma, part of speech, joined pattern (the whole
   set of variants) and paradigm are all the same form one lexical unit. A
   difference in any of the four makes separate lexical units.

**Joined patterns.** The sources do not give patterns; workers write and
judge the pattern of each sense (`PLAN.md`, D3.6). A pattern is first written
for each sense alone, so one construction of a lemma can come out written in
several ways: *(jdm) etw(A) bezahlen (für+A)* for one sense, *(etw(A))
bezahlen* for another. Such patterns are joined before the lexical units are
formed. Two patterns of a lemma are one construction when they differ only in
whether a complement is optional, in whether an object in a plain case is
there at all, in which alternatives of one slot are named (*jdn*, *etw(A)*,
*dass…*), or in an optional complement with a preposition or an optional
adverbial that one has and the other lacks. They are not one construction
when only one of them has an inherent reflexive, an expletive *es*, an
obligatory complement with a preposition, with *als* or with *wie*, or an
obligatory adverbial, or when a slot differs in case or in preposition:
*etw(A) verstehen*, *sich(A) verstehen auf+A* and *etw(A) verstehen von+D*
stay apart. The joined pattern holds every complement of the patterns it
joins; a complement is optional in it when it is optional or absent in one of
them. So the joined pattern of a sense can show as optional an object that
this sense requires. The deck does not join patterns (S2.4).

**Compared properties.** The paradigms of the reference are compared on the
properties of S2.5 and on three more: for a verb, whether a prefix is
separable; for an adjective, whether it declines at all (*lila* and *prima*
do not) and whether it is restricted to predicative use (*quitt*) or to
attributive use (*ehemalig*).

### S9.3 from a word to its lemmas

For each word, the sources show any of three things: an entry titled with the
word that has a source sense of its own (one that is not "form of" another
word); entries that give the word as a form of another lemma; no entry at all.
The lemmas of a word follow from these:

1. A word with no entry in either source is its own lemma.
2. A word that is only a form is replaced by the lemma, or lemmas, that it is
   a form of.
3. A word that has a source sense of its own is its own lemma, and its
   pointers to other lemmas are dropped: `gefallen` is the verb "to please",
   not the participle of `fallen`. Most such pointers are coincidences:
   `lieben` is also a declined form of `lieb`.
4. Exception to rule 3: when the word's own entry belongs to the same lexeme
   as the lemma it points to (`möchten` and `mögen`, `mich` and `ich`), the
   word is replaced by that lemma, as in rule 2.

A source sense "of its own" includes a derivation that a source files as a
form: a female equivalent, an agent noun, a nominalised infinitive, a
diminutive (`Freundin`, `Lehrer`, `Essen`).

Rules 2 and 4 are not applied mechanically, because a source can give a
pointer that is wrong for the word (`letzt` is listed only as a form of the
verb `letzen`). Every word that is a form of another entry, with or without a
source sense of its own, is decided on its own and listed in a table with the
reason (`PLAN.md`, D3.4).

The lemmas take the position of the word in the word list.

### S9.4 parts of speech of the sources

The two sources tag parts of speech differently from S2.3, and more finely.
Every tag of a source is mapped to one of the thirteen, or to nothing, in a
table (`PLAN.md`, D3.2). The mapping follows S2.3, with these rules of its
own:

- The finer classes of a source fall into their class: every kind of pronoun
  is a pronoun, every kind of adverb an adverb, every kind of particle a
  particle; a greeting (`hallo`) is an interjection. A word that a source
  calls a particle is therefore a particle in the reference, also where S2.3
  makes it an adverb (`nicht`, `ja`).
- An entry for a family name or a given name (`Band`, `August`) is not used
  at all.
- A tag that names a form and not a class (an inflected form, a participle, a
  comparative) is mapped to nothing; S9.3 deals with words that are forms.

### S9.5 forms for each source sense

The sources give forms for a whole entry, not for each of its source senses.
Where the forms of an entry vary, the forms are assigned to each of its source
senses in a closed list that is kept as data (`PLAN.md`, D3.5). Every other
source sense takes the forms of its entry. A form that is out of scope (S4.3)
is left out.
