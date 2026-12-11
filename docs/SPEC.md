# Spec

This file defines the terms, rules and formats of the v1 deck. Work, tasks,
current state and open decisions are in `PLAN.md`. Changes here occur in place,
only when a decision is changed. History is tracked through `git`.

The objective of this project is a German Anki deck. v1 is a deck with two kinds
of notes: sense notes (S6) and inflection notes (S7).

A rule that is not decided yet is marked "open" and cites its entry in
`PLAN.md` (`O1`, `O2`, and so on). Until that entry is closed, nothing may be
built on a guess of its outcome.

## S1 terms

**Word list; word.** `data/word-list/word-list.tsv` is the "word list", and its
3,213 entries are "words", even though some entries are made up of several
words (`Agentur für Arbeit`). The words are not all lemmas: some are inflected
forms (`mich`, `möchten`), and some have no Wiktionary page (`Agentur für
Arbeit`). A word is compared with the sources exactly as written, including
its capitals: `Essen` and `essen` are two words. Only a word that has no entry
under its own spelling is compared a second time with the capital of its first
letter changed (`Servus` is found as `servus`).

**Source.** The German Wiktionary and the English Wiktionary. Each one is read
from two files, a kaikki extract and a raw dump (`PLAN.md`, D2); the two files
of one Wiktionary are one source.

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

**Lemma.** The citation form of a lexeme (S2.2). In S3, S4, S6 and S7, "the
lexical units of a lemma" are all the lexical units with that citation form as
written, whatever their part of speech.

**Form.** An inflected form of a lemma, with its grammatical tags (`mag`:
1st and 3rd person singular present of `mögen`).

**Lexeme.** A lemma together with all of its forms.

**Lexical unit.** "Lexical unit" is not defined the same way everywhere; some
linguistic frameworks use it somewhat differently. Here it means what S2
defines.

**Pattern; paradigm.** Two of the four constituents of a lexical unit, defined
in S2.4 and S2.5.

**Sense.** Without "source": one single, exact meaning of a lemma in one part
of speech. A sense is not a text. It is held as the set of its wordings, and it
belongs to exactly one lexical unit (S2.6).

**Wording.** A text that expresses a sense. One sense can be worded in many
ways, in German or in English: "to undress", "to take off one's own clothes"
and *die eigene Kleidung ablegen* are three wordings of one sense of
`ausziehen`, not three senses. Every source sense is a wording; further
wordings are written where a sense has fewer than two in English. Two wordings
belong to the same sense only when they express the same idea, not when they
express similar ideas (S2.6, step 1).

**Chosen sense; sense group.** A chosen sense is a sense that S4.4 selects.
Its sense group holds the other senses of the same lexical unit that a learner
who knows the chosen sense would understand without being taught them (S4.4).
Each chosen sense gets one sense note, and the note teaches the chosen sense.

**Simple German.** Standard German, with its vocabulary limited to:

- every word in the word list
- the lemmas those words lead to (S3)
- every form of those lemmas, including the declined forms of adjectives and
  participles
- the contractions `am ans aufs beim im ins vom zum zur`

So `möchten`, which is in the word list, leads to `mögen` and allows `mag`. A
compound counts only if it is itself in the word list. How names, numbers
written in digits and capitals at the start of a sentence are treated is open
(O14).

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
  otherwise (`Eltern`). For a noun that declines like an adjective, it is the
  form that follows the definite article (`Angestellte`, as in *der
  Angestellte*, *die Angestellte*); *Angestellter* (*ein Angestellter*) is a
  form of that lemma, and the masculine and the feminine are one lemma
- adjective: the positive, without ending (`gut`)
- every other part of speech: the form under which the sources list the word
- a lemma can consist of several written words (`als ob`, `um … willen`,
  `Agentur für Arbeit`)

### S2.3 part of speech

The parts of speech are a closed set of thirteen. Their names are German
wherever the project stores or shows a part of speech (the `pos` columns, the
deck); the text of these documents uses the English words.

| In these documents | Name | Examples |
|---|---|---|
| verb | Verb | `gehen` |
| noun | Substantiv | `Haus` |
| adjective | Adjektiv | `gut` |
| adverb | Adverb | `oft`, `darauf`, `deshalb` |
| preposition | Präposition | `mit`, `wegen` |
| coordinating conjunction | Konjunktion | `und`, `denn` |
| subordinating conjunction | Subjunktion | `weil`, `dass` |
| article | Artikel | `der`, `ein` |
| pronoun | Pronomen | `ich`, `jemand`, `mein` |
| numeral | Numerale | `drei` |
| particle | Partikel | `doch`, `nicht`, `ja` |
| interjection | Interjektion | `ach`, `hallo` |
| name | Eigenname | `Deutschland`, `Schweiz` |

The two sources tag parts of speech differently, and more finely. Every tag of
a source is mapped to one of the thirteen, or to nothing, in a table (`PLAN.md`,
D3.2). The rules of the mapping:

- Coordinating and subordinating conjunction are two parts of speech (`denn`
  and `weil`).
- A word that is both a conjunction and a preposition has a lexical unit for
  each (`während` as a conjunction and `während+G`).
- An adjective used adverbially (*sie läuft schnell*) is the adjective. It
  does not make a separate adverb unit.
- A postposition is a preposition; its place shows in the pattern (S2.9).
- A contraction of a preposition and an article (`zum`) is a preposition.
- A possessive (`mein`) and any other determiner is a pronoun.
- The finer classes of a source fall into their class: every kind of pronoun
  is a pronoun, every kind of adverb an adverb, every kind of particle a
  particle; a greeting (`hallo`) is an interjection.
- A name is the name of a country, a region, a city or another single thing. A
  name takes a gender and, for some, an article (*die Schweiz*, *der Irak*),
  and is otherwise treated as a noun. An entry for a family name or a given
  name (`Band`, `August`) is not used at all.
- An abbreviation has the part of speech of what it abbreviates (`IBAN` and
  `WG` are nouns).
- A lemma made up of several written words has the part of speech of the whole
  (`zu Hause` is an adverb, `Agentur für Arbeit` a noun).
- A tag that names a form and not a class (an inflected form, a participle, a
  comparative) is mapped to nothing; S3.1 deals with words that are forms.

### S2.4 pattern

The pattern of a sense is the set of complements that the lemma fixes in that
sense. A complement belongs to the pattern when the lemma determines its form:
its case, its preposition, its kind of clause, or the kind of adverbial it has
to be. The subject does not belong to the pattern, except an expletive *es*.

The pattern covers:

- an inherent reflexive pronoun: *sich(A) verlassen auf+A* (\*ich verlasse
  dich auf ihn); *sich(D) etw(A) vorstellen* "imagine" (\*ich stelle dir das
  vor, in this sense)
- a fixed preposition: *warten (auf+A)*, *die Angst (vor+D)*, *stolz (auf+A)*,
  *angewiesen auf+A*
- an expletive *es*: *es gehen um+A*
- an object that the lemma requires or allows, with its case: *jdm etw(A)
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
  A verb that is usually used this way is marked in the usage helper (S6)
- a free dative: *ich kaufe mir/dir einen Kaffee*. A dative is free when the
  lemma does not call for it. It names the person for whom something is done,
  and can be replaced by *für+A* without changing the sense (*ich kaufe einen
  Kaffee für mich*); or it names the owner of the thing acted on (*ich wasche
  mir die Hände*, *sie schneidet ihm die Haare*). The second kind is possible
  with any verb that acts on a part of the body or a belonging, so it is a
  rule of grammar and not a property of `waschen`. A verb that is commonly
  used with it is marked in the usage helper (S6.3). Any other dative is an
  object, whether it is obligatory (*jdm helfen*) or optional (*(jdm) etw(A)
  sagen*)
- a free adverbial: *ich warte im Park*
- a genitive attribute of a noun: *die Eroberung Roms*

**Optional complements.** A complement in the pattern is optional when the
lemma can be used without it in the same sense (*ich warte*; *ich warte auf
dich*); otherwise it is obligatory. Using a lemma with and without an optional
complement is one pattern, not two: *ich esse* and *ich esse einen Apfel* both
fit *(etw(A)) essen*.

**Pattern variants.** One sense can allow more than one whole pattern
(*D+gegenüber* and *gegenüber+D*; *etw(A) beginnen* and *beginnen mit+D*).
These are the pattern variants of that sense, and the pattern of the sense is
the whole set of them. Two patterns are the same when their sets of variants
are the same; the order of the variants does not count.

**Joined patterns.** A pattern is first written for each sense alone, so one
construction of a lemma can come out written in several ways: *(jdm) etw(A)
bezahlen (für+A)* for one sense, *(etw(A)) bezahlen* for another. Such
patterns are joined before the lexical units are formed (S2.6). Two patterns
of a lemma are one construction when they differ only in whether a complement
is optional, in whether an object in a plain case is there at all, in which
alternatives of one slot are named (*jdn*, *etw(A)*, *dass…*), or in an
optional complement with a preposition or an optional adverbial that one has
and the other lacks. They are not one construction when only one of them has
an inherent reflexive, an expletive *es*, an obligatory complement with a
preposition, with *als* or with *wie*, or an obligatory adverbial, or when a
slot differs in case or in preposition: *etw(A) verstehen*, *sich(A)
verstehen auf+A* and *etw(A) verstehen von+D* stay apart. The joined pattern
holds every complement of the patterns it joins; a complement is optional in
it when it is optional or absent in one of them. So the joined pattern of a
sense can show as optional an object that this sense requires.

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

The sources do not give patterns. The pattern of each sense is written and
judged by workers (`PLAN.md`, D3.6).

### S2.5 paradigm

The paradigm of a sense is the way the lemma inflects in that sense. It is
compared on the properties listed here for its part of speech, and on nothing
else. A property can hold more than one value (two genders, two plurals, both
auxiliaries); two paradigms are the same when every property holds the same
values in both.

- Verbs: the third person singular of the present; the third person singular
  of the preterite; the past participle; the perfect auxiliary (*haben* or
  *sein*); whether a prefix is separable.
  - *quellen* "flow out; swell" (*quoll, ist gequollen*) and *quellen* "soak"
    (*quellte, hat gequellt*) differ in the preterite, the participle and the
    auxiliary
  - *umziehen* "move house" (*ist umgezogen*) and *umziehen* "change clothes"
    (*hat umgezogen*) differ in the auxiliary
  - *übersetzen* "translate" (*übersetzte*) and *übersetzen* "ferry across"
    (*setzte über*) differ in the prefix
- Nouns: gender; nominative plural; declension class. The classes are:
  strong (genitive singular unchanged, or in *-s* or *-es*), weak (the
  n-declension: *der Student, des Studenten*; *der Name, des Namens*) and
  adjectival (*der Angestellte, ein Angestellter*). The
  genitive singular counts only through the class: *des Hundes* beside *des
  Hunds* is no difference. A noun of the adjectival class takes its gender
  from the person meant; its masculine and feminine are one paradigm.
  - *der See* and *die See* differ in gender
  - *die Bank*, plural *Bänke* "bench", and *die Bank*, plural *Banken*
    "bank", differ in the plural
  - *der Strauß*, plural *Sträuße* "bouquet", and *der Strauß*, plural
    *Strauße* "ostrich", differ in the plural
- Adjectives: comparative and superlative (*gut, besser, am besten*; *alt,
  älter, am ältesten*); whether the adjective declines at all (*lila* and *prima* do
  not); whether it is restricted to predicative use (*quitt*) or to
  attributive use (*ehemalig*).
- Adverbs: comparative and superlative, which a few have (*gern, lieber, am liebsten*; *oft,
  öfter*).
- Names: gender; whether the name is used with the article.
- Articles, pronouns, numerals: their declension.
- Prepositions, conjunctions, particles, interjections: no paradigm. Their
  lexical units are told apart by lemma, part of speech and pattern alone.

A form that is out of scope (S4.3) is not part of any paradigm. No other
difference between forms counts: a second form of the same case or person
that the list above does not name (a genitive in *-es* beside *-s*, a dative
in *-e*, a second imperative) does not make two paradigms.

The sources give forms for a whole entry, not for each of its source senses.
Where the forms of an entry vary, the forms are assigned to each of its source
senses in a closed list that is kept as data (`PLAN.md`, D3). Every other
source sense takes the forms of its entry.

### S2.6 grouping rule

Lexical units are formed in two steps. The rule starts from the source senses
of one lemma and part of speech, each with the forms (S2.5) and the patterns
(S2.4) that hold for it.

1. **Merge.** Every source sense is a wording (S1). Source senses that express
   the same idea are wordings of one sense; "the same" means the one exact
   idea, not a similar one. The test, for a source sense and a sense: does
   this text express the same idea as the wordings that the sense already
   holds? If it does, it joins them. If it does so for no sense, it starts a
   new sense. A source sense that covers more, or less, than a sense does not
   express the same idea and stays apart; similar senses are dealt with later,
   in S4.4. The same test holds for the source senses of the two Wiktionaries
   and for those of two entries of one of them, and what a source keeps
   together or apart does not decide it. How the test is carried out and
   checked is in `PLAN.md`, D4; a source sense ends up in exactly one sense. The paradigm of the sense collects all the forms its
   source senses allow: if a sense allows both *der* and *das*, its paradigm
   has both. The pattern of the sense collects all the patterns that hold for
   it, as pattern variants: if a sense allows both *D+gegenüber* and
   *gegenüber+D*, its pattern has both.
2. **Group.** Senses whose lemma, part of speech, joined pattern (S2.4; the
   whole set of variants) and paradigm are all the same form one lexical
   unit. A
   difference in any of the four makes separate lexical units.

### S2.7 rationale

It is hard to find a definition that is robust against all edge cases. The
following example shows some of the problems. It is intentionally kept simple
(only gender is shown; plural and other forms are left out), because its
purpose is to show why the grouping rule was chosen. The two "Rubber" source
senses are wordings of one sense, and so are the two "Yoghurt" ones. As the project develops, the words used here may end up in different
groups than the ones shown.

The intention of the project is that the following source senses:
> der Joghurt -> Yoghurt
> das Joghurt -> Yoghurt
> der Gummi -> Rubber
> das Gummi -> Rubber
> der Gummi -> Eraser
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle
> das Schloss -> Lock

should be grouped into the following lexical units (one per line):
> der/das Joghurt -> Yoghurt
> der/das Gummi -> Rubber
> der Gummi -> Eraser
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle / Lock

There is no single-step grouping rule that achieves this result. An exact
match in all four constituents of the lexical unit would lead to this:
> der Joghurt -> Yoghurt
> das Joghurt -> Yoghurt
> der Gummi -> Rubber / Eraser
> das Gummi -> Rubber
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle / Lock

which keeps the two "Yoghurt" source senses apart, and the two "Rubber" ones.
Ignoring gender and matching only lemma, part of speech and pattern would lead
to this:
> der/das Joghurt -> Yoghurt
> der/das Gummi -> Rubber / Eraser
> der/die See -> Lake / Sea
> das Schloss -> Castle / Lock

which is incorrect (*das Gummi* does not mean "Eraser"; *die See* does not
mean "Lake"). The two-step rule achieves the intended result. The first step
merges the two "Yoghurt" source senses into one sense, and the two "Rubber"
ones into another:
> der/das Joghurt -> Yoghurt
> der/das Gummi -> Rubber
> der Gummi -> Eraser
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle
> das Schloss -> Lock

Now that each sense appears only once, with all of its forms, the problem with
exact matching disappears, and the second step gives the intended grouping:
> der/das Joghurt -> Yoghurt
> der/das Gummi -> Rubber
> der Gummi -> Eraser
> der See -> Lake
> die See -> Sea
> das Schloss -> Castle / Lock

### S2.8 examples

- Same unit, despite variation or several senses:
  - *der/das Liter*: one sense, two genders allowed: one unit.
  - *die Birne* "pear; light bulb": same gender, same plural (*Birnen*), same
    pattern: one unit with two related senses.
  - *der Ball* "ball (toy); ball (dance)": same gender, same plural (*Bälle*),
    same pattern: one unit, although the two senses come from unrelated words.
  - *(etw(A)) essen*: *ich esse* and *ich esse einen Apfel* fit the same
    pattern: one unit.
- Different units because of gender:
  - *der Kiefer* "jaw" and *die Kiefer* "pine": two units.
  - *der Leiter* "leader" and *die Leiter* "ladder": two units.
  - *der Teil* "part (share of a whole)" and *das Teil* "part (single piece)":
    two units.
  - *der Band* "volume", *das Band* "ribbon" and *die Band* "music band":
    three units.
- Different units because of the plural alone (same gender):
  - *die Mutter*, plural *Mütter* "mother", and *die Mutter*, plural *Muttern*
    "nut (for a bolt)": two units.
- Different units because of gender and plural:
  - *der Gehalt*, plural *Gehalte* "content, proportion", and *das Gehalt*,
    plural *Gehälter* "salary": two units.
- Different units because of the verb paradigm and the pattern:
  - *hängen* "be hanging" (*hing, hat gehangen*) and *etw(A) hängen* "hang
    something" (*hängte, hat gehängt*): two units.
  - *erschrecken* "get a fright" (*erschrak, ist erschrocken*) and *jdn
    erschrecken* "frighten someone" (*erschreckte, hat erschreckt*): two units.
- Different units because of the pattern alone:
  - *sich(A) freuen auf+A* "look forward to" and *sich(A) freuen über+A* "be
    pleased about": two units, because the fixed prepositions differ.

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
- A bar separates the pattern variants of one lexical unit (S2.4):
  *D+gegenüber | gegenüber+D*, *etw(A) beginnen | beginnen mit+D*.
- An inherent reflexive, objects, clause complements, required adverbials,
  *Inf*, *Präd* and an expletive *es* come before the lemma, in the order of a
  German infinitive phrase, as in dictionaries: *jdm etw(A) geben*, *etw(A)
  irgendwohin legen*.
- Prepositional complements, and complements with *als* or *wie*, come after
  the lemma: *warten (auf+A)*, *gelten als+N*.
- The lemma of a verb stays in the infinitive, also with an expletive *es*:
  *es regnen*.
- An ellipsis (…) separates the parts of a lemma that are written apart:
  *um+G … willen*, *entweder … oder*.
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

The lists of this section and the following ones show the common cases. They
are not exhaustive: a pattern that is not listed is written with the same
codes and conventions.

- lemma alone
> {lemma}: *schlafen*, *umziehen* "move house"
- obligatory object
> jdn/etw(A) {lemma}: *jdn umziehen* "change clothes", *etw(A) erreichen*
- optional object
> (jdn/etw(A)) {lemma}: *(jdn/etw(A)) waschen*
- two objects
> jdm etw(A) {lemma}: *jdm etw(A) geben*
- two accusative objects
> jdn etw(A) {lemma}: *jdn etw(A) lehren* (*Sie lehrt die Kinder das Lesen.*)
- genitive object
> jds/etw(G) {lemma}: *jds/etw(G) gedenken*
- always reflexive
> sich(A) {lemma}: *sich(A) beeilen*
- optionally reflexive (the reflexive can be left out, but not replaced)
> (sich(A)) {lemma}: *(sich(A)) irren*, *(sich(A)) ausschlafen*
- inherent reflexive plus object
> sich(D) etw(A) {lemma}: *sich(D) etw(A) vorstellen* "imagine"
- fixed preposition, obligatory / optional
> {lemma} {praep}+A: *sich(A) verlassen auf+A*
> {lemma} ({praep}+A): *warten (auf+A)*
- clause or infinitive as an alternative to an object
> (jdm) etw(A)/dass… {lemma}: *(jdm) etw(A)/dass… sagen*
> etw(A)/zu+Inf {lemma}: *etw(A)/zu+Inf versuchen*
> (jdn) (etw(A)/ob…/w…) {lemma} (nach+D): *fragen*
- bare infinitive
> Inf {lemma}: *Inf können*, *Inf müssen*
> jdn Inf {lemma}: *jdn Inf lassen*
> jdn/etw(A) (Inf) {lemma}: *jdn/etw(A) (Inf) sehen*
- predicative complement
> Präd {lemma}: *Präd werden*, *Präd bleiben*
> jdn/etw(A) Präd {lemma}: *jdn/etw(A) Präd nennen* (*Er nennt ihn einen
> Lügner.*), *jdn/etw(A) Präd finden*
- required adverbial
> irgendwo {lemma}: *irgendwo wohnen*
> etw(A) irgendwohin {lemma}: *etw(A) irgendwohin legen*
> irgendwie {lemma}: *irgendwie aussehen*
- complement with *als* or *wie*
> {lemma} als+N: *gelten als+N*
> jdn/etw(A) {lemma} als+A: *jdn/etw(A) bezeichnen als+A*
> {lemma} wie+N: *aussehen wie+N*
- expletive *es*
> es {lemma}: *es regnen*
> es etw(A) {lemma}: *es etw(A) geben*
> es {lemma} um+A: *es gehen um+A*

#### Nouns

A noun is always written with its article. A noun whose paradigm has two
genders is written with both articles, in the order *der*, *die*, *das*; so
is a noun of the adjectival class. A noun that has only a plural is written
with *die* and marked *(Pl.)*.

- lemma alone
> {article} {lemma}: *die Birne*, *das Schloss*, *der/das Joghurt*, *der/die
> Angestellte*
> {article} {lemma} (Pl.): *die Eltern (Pl.)*
- fixed preposition
> {article} {lemma} ({praep}+D): *die Angst (vor+D)*, *das Interesse (an+D)*
- clause or infinitive
> {article} {lemma} (dass…): *die Tatsache (dass…)*
> {article} {lemma} (auf+A/zu+Inf): *die Lust (auf+A/zu+Inf)*

#### Adjectives

- lemma alone
> {lemma}: *schnell*, *lila*
- case complement
> (jdm/etw(D)) {lemma}: *(jdm/etw(D)) ähnlich*
> (jdm) {lemma} ({praep}+A): *(jdm) dankbar (für+A)*
> etw(A) {lemma}: *etw(A) gewohnt*
> jdn/etw(A) {lemma}: *jdn/etw(A) los*
> etw(A)/etw(G) {lemma}: *etw(A)/etw(G) wert*
- inherent reflexive
> sich(D) etw(G)/dass… {lemma}: *sich(D) etw(G)/dass… bewusst*
- fixed preposition
> {lemma} {praep}+A: *angewiesen auf+A*
> {lemma} ({praep}+A): *stolz (auf+A)*
> {lemma} ({praep}+D): *interessiert (an+D)*
- clause or infinitive
> {lemma} (dass…): *froh (dass…)*
> {lemma} (zu+D/zu+Inf): *bereit (zu+D/zu+Inf)*

#### Adverbs

Usually the lemma alone.
> {lemma}: *gern*, *oft*, *darauf*

#### Prepositions

Not used in v1 (S2.4, S4.2). The governed case is always written. The place of the case code shows the
place of the complement: a code after the lemma means that the complement
follows the lemma, a code before the lemma means that it precedes the lemma.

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

Whether a conjunction is coordinating or subordinating is shown by its part
of speech (S2.3), not by its pattern.

- single word or fixed group
> {lemma}: *und*, *weil*, *als ob*
- with an infinitive
> {lemma} … zu+Inf: *um … zu+Inf*, *ohne … zu+Inf*
- correlative (multi-part)
> {lemma} … {lemma2}: *entweder … oder*, *weder … noch*, *je … desto/umso*

#### Articles, pronouns, numerals, particles, interjections

The lemma alone.
> {lemma}: *der*, *jemand*, *drei*, *doch*, *ach*

#### Names

A name that is used with the article is written with it; any other name is
written alone.
> {article} {lemma}: *die Schweiz*, *der Irak*
> {lemma}: *Deutschland*

## S3 from words to notes

### S3.1 from a word to its lemmas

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

The lemmas take the position of the word in the word list. A lemma gets notes
only once, at the first position in the word list that leads to it. No word
in the scope of v1 leads to more than one lemma, so v1 defines no order among
the lemmas of one word.

### S3.2 order of the deck

The sense notes are ordered by:

1. the position in the word list of the word that first leads to the lemma
2. within one lemma, its lexical units in the rank that S4.5 gives them
3. within one lexical unit, its chosen senses in the order in which S4.4
   chose them

Each inflection note comes directly after the first sense note it covers, so
that the word can be used as soon as its first sense is learned.

## S4 scope and sense selection

### S4.1 the senses of a word

The source senses of a word are all those that the German and the English
Wiktionary give for its lemmas, taken together (`PLAN.md`, D2 and D3). The
grouping rule (S2.6) makes senses out of them in its first step and lexical
units out of the senses in its second. The three filters below are then
applied in this order.

### S4.2 lexical units out of scope for v1

Some words should be learned with information that v1 does not have: the
pronouns need inflection tables larger than a v1 note holds, and the common
prepositions have many uses each and fit grammar cards better. Scope is set
by part of speech. A lexical unit of a part of speech that is out of scope
gets no notes in v1.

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

Wiktionary has source senses that are spurious, wrong, rare, technical,
regional, dated or vulgar. These are out of scope for all versions and are
filtered.

The same holds for forms: a gender, a plural or any other form that is rare,
regional or dated is out of scope for all versions, and is not part of a
paradigm (S2.5).

### S4.4 up to three senses for each lexical unit

Wiktionary has more senses for some lexical units than v1 can teach, and the
time for study is limited. The aim is that the learner, on meeting the lexical
unit in a sentence, understands the sentence. A sense that the learner would
understand from a sense already learned needs no note of its own.

Of the senses of a lexical unit that remain after S4.2 and S4.3, up to three
are chosen:

1. Choose the most important remaining sense of the lexical unit, for an adult
   immigrant learning German. It is a chosen sense.
2. Form its sense group. For every other remaining sense the question is:
   given the idea that this sense expresses, and the idea that the chosen
   sense expresses, would a learner who knows the chosen sense understand
   this sense on meeting it in a sentence for the first time? If so, the
   sense joins the group. Both senses are judged by all their wordings (S1).
3. Remove the chosen sense and its group from the remaining senses.
4. Repeat steps 1 to 3 until three senses are chosen, or none remains.

The test of step 2 is not whether two senses are alike in words. `nähen` "sew
(cloth)" and "stitch (a wound)" have different English words, and the second
is understood from the first: both join things with needle and thread.
`etw(A) lösen` "solve (a task)" and "buy (a ticket)" are one lexical unit, and
neither is understood from the other; "undo (a knot)" is a third sense, and
"loosen (a screw)" is understood from it and joins its group.

The senses that are left after the third are discarded for v1. A fourth sense
is chosen only as an exception: when it is important and cannot be understood
from any chosen sense. Every such exception is recorded with its reason. A
lexical unit with no chosen sense gets no notes.

### S4.5 rank of the lexical units

The lexical units of one lemma that have a chosen sense are ranked by the same
measure of importance, applied to the first chosen sense of each. S3.2 uses
this rank for the order of the deck.

## S5 simple-German definitions and English helpers

### S5.1 definition

Every chosen sense is rewritten as one definition in simple German (S1). The
definition is one more wording of the chosen sense; it does not have to cover
the other senses of the group. For every definition:

1. It uses only simple German, except for the words that S5.2 allows.
2. It does not contain its own lexeme (the lemma or any of its forms), nor any
   word built on the same stem: the definition of `Arbeit` may not use
   `arbeiten`, and that of `umziehen` may not use `anziehen`. How "built on
   the same stem" is tested is open (O14).
3. It is enough, on its own, to name the lemma within three guesses. For a
   shared definition (S5.4), naming any of its lemmas counts.
4. It can be matched to its chosen sense among the chosen senses of the same
   lemma.
5. It is not longer than 15 words.

Two chosen senses of different lemmas that mean the same get one shared
definition (S5.4).

### S5.2 exceptions

A sense that cannot be defined within the vocabulary limit may use words
outside it. Each such word is recorded in the exceptions table and reviewed by
the user.

### S5.3 English helper

Every chosen sense also has an English helper, such as `to move (from a house;
from an apartment)`. It is one of the English wordings of the chosen sense,
shortened: the gloss of the English Wiktionary where there is one, a wording
written new otherwise.

### S5.4 synonyms

Two chosen senses of different lemmas can mean the same (`beginnen` and
`anfangen`). Their definitions would then say the same, and the card that
shows the definition would have more than one right answer.

1. Candidates are found in three ways: a deliberately weak model, given a
   definition and the word list, names a lemma other than the one defined; a
   source lists one lemma as a synonym of the other; a stronger model, given
   a definition and the word list, names the other lemmas that the definition
   is also true of.
2. A stronger model decides for each candidate pair whether the two chosen
   senses are synonyms, that is, whether one definition is true of both.
3. Synonyms get one shared definition: a single text that describes both and
   meets the rules of S5.1 for each of the lemmas. It contains none of their
   lexemes and no word built on the stem of any of them, so one synonym is
   never defined by the other.
4. The senses that share a definition are numbered 1, 2, 3, and so on, in the
   order of the deck (S3.2). This synonym number is shown after the definition
   where the definition is the front of a card (S6.2).

A shared definition can be shared by more than two senses.

## S6 sense notes

### S6.1 fields

A sense note is a note in Anki with the following fields:

- numbered lemma: `{lemma} - {number}`. The lemma is written without article
- numbered lexical unit: `{lexical unit} - {number}`. The lexical unit is
  written in the notation of S2.9, so for a noun it shows the article. The
  pattern shown is the one of the note's own sense (S2.4), not the joined
  pattern of its unit: a joined pattern can hold parts that this sense does
  not take
- definition (S5.1)
- synonym number (S5.4); empty unless the definition is shared
- English helper (S5.3)
- usage helper (optional)

The number is the same in both numbered fields. It tells apart the fronts of
cards that have the same lemma: `See - 1` in front and `der See - 1` on the
back; `See - 2` in front and `die See - 2` on the back.

### S6.2 cards

A sense note has two cards:

- front -> back: the numbered lemma in front; the numbered lexical unit, the
  definition, the English helper and the usage helper on the back
- back -> front: the definition in front, followed by ` - {synonym number}`
  when the definition is shared; the numbered lexical unit, the English helper
  and the usage helper on the back

A lexical unit that differs from another one of its lemma only in its
paradigm (`hängen`, *hing* against *hängte*; `die Mutter`, *Mütter* against
*Muttern*) is tied to its forms only through the number that its sense card
and its inflection card share. Whether the back of such a sense card also
shows the forms is open (O21).

### S6.3 usage helper

The usage helper is a free support field, written in German; its examples are
in simple German. Its intended uses so far:

- to mark a verb that is usually, but not necessarily, used reflexively
  (S2.4), with a note and an example: `meist reflexiv: „Ich stelle mich vor.“`
- to show the e that some adjectives drop by rule (S7.2): `ohne e: dunkler,
  ein dunkles Zimmer`
- to mark a verb that is commonly used with a dative of the owner (S2.4):
  `oft mit Dativ der Person: „Ich wasche mir die Hände.“`

Other uses are decided when the deck has taken shape.

### S6.4 numbers and ids

The number is assigned once, when v1 is done. With the order of the deck
(S3.2) settled, the sense notes of one lemma take the numbers 1, 2, 3, and so
on, in the order of the deck.

At the same moment each chosen sense gets a permanent id, each lexical unit a
permanent unit id and each inflection note (S7) a permanent inflection id.
These ids, the lemma, the lexical unit and the number are stored in the
numbering table. From then on:

- the table is read and never computed again
- the selection of a sense that is in the table is frozen
- rewriting a definition keeps the id
- splitting or merging senses retires the old ids and adds new ones
- a stored number is never given to another sense; a new sense takes the next
  free number of its lemma; a removed sense retires its number

After v1 the numbers of a lemma may therefore have gaps and need not follow
the order of the deck. Until v1 is done, ids and numbers may change freely.

### S6.5 examples

The note:
> L: umziehen - 1
> U: umziehen - 1
> D: die Wohnung wechseln und mit allen Sachen an einen neuen Ort gehen
> E: to move (from a house; from an apartment)

leads to the cards
> F: umziehen - 1
> B: umziehen - 1 LINEBREAK die Wohnung wechseln und mit allen Sachen an einen neuen Ort gehen LINEBREAK to move (from a house; from an apartment)

> F: die Wohnung wechseln und mit allen Sachen an einen neuen Ort gehen
> B: umziehen - 1 LINEBREAK to move (from a house; from an apartment)

and the note (H is the usage helper):
> L: umziehen - 2
> U: jdn umziehen - 2
> D: die Kleidung einer Person wechseln, oft die eigene
> E: to change (someone's) clothes
> H: meist reflexiv: „Ich ziehe mich um.“

leads to the cards
> F: umziehen - 2
> B: jdn umziehen - 2 LINEBREAK die Kleidung einer Person wechseln, oft die eigene LINEBREAK to change (someone's) clothes LINEBREAK meist reflexiv: „Ich ziehe mich um.“

> F: die Kleidung einer Person wechseln, oft die eigene
> B: jdn umziehen - 2 LINEBREAK to change (someone's) clothes LINEBREAK meist reflexiv: „Ich ziehe mich um.“

Two synonyms share a definition (shown here as `{D}`) and differ in the
synonym number (N):
> L: beginnen - 1
> D: {D}
> N: 1

> L: anfangen - 1
> D: {D}
> N: 2

The front of the second card of each is
> F: {D} - 1

> F: {D} - 2

A lemma with two lexical units, the first in rank with three chosen senses and
the second with two, has 5 sense notes, `{lemma} - 1` to `{lemma} - 5`: the
senses of the first lexical unit take 1 to 3, those of the second take 4 and
5. A lemma with a single lexical unit and a single chosen sense takes `1`.

## S7 inflection notes

### S7.1 fields and card

An inflection note has two fields:

- lemma with group of numbers: `{lemma} - {numbers}`, the numbers separated by
  commas (`freuen - 1, 2`). The lemma is written without article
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
  gesehen`)
- noun: singular with article; plural with article. The genitive singular,
  with article, stands between them when it is neither unchanged nor formed by
  adding -s or -es (`der Student, des Studenten, die Studenten`; also
  `Herz`, `Name`). A noun of the adjectival class has, in that place, the
  form after *ein* (`der/die Angestellte, ein Angestellter, die
  Angestellten`). A noun without a plural has `die Milch (kein Plural)`; a
  noun without a singular has `die Eltern (nur Plural)`
- adjective, and adverb with comparison: positive; comparative; superlative,
  only when the comparison is irregular (`gern, lieber, am liebsten`).
  Irregular means an umlaut (`alt, älter, am ältesten`) or another stem
  (`gut, besser, am besten`). A dropped e (`dunkel, dunkler`; `teuer,
  teurer`) follows a rule and is regular; the usage helper shows it (S6.3)
- every other part of speech: no inflection line in v1

Where there is nothing to show (an adverb without comparison, an adjective
with regular comparison, a part of speech without an inflection line), there
is no inflection note.

A property with two values (S2.5) shows both, separated by a slash without
spaces: `der/das Joghurt, die Joghurts`; `schwimmen, schwamm, ist/hat
geschwommen`. The slash means "either of these", as it does in the notation
of S2.9, and it is used for nothing else on the line. Genders stand in the
order *der*, *die*, *das*; other values stand with the more usual one first.
Only values in scope are shown (S4.3).

### S7.3 which senses a note covers

One inflection note covers all the lexical units of a lemma that have the same
part of speech and the same paradigm, whatever their patterns. Its group of
numbers lists the numbers of all their chosen senses: `sich(A) freuen auf+A -
1` and `sich(A) freuen über+A - 2` share the inflection note `freuen - 1, 2`,
while `hängen` (*hing*) and `etw(A) hängen` (*hängte*) have one each.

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

In the deck the order is: sense note 1, inflection note `1, 2`, sense note 2,
sense note 3, inflection note `3` (S3.2).

## S8 deck

- the cards of S6 and S7 are in an `.apkg` package that imports correctly into
  Anki, in the order of S3.2
- every card has a stable identity: the Anki GUID of a sense note is derived
  from the permanent id of its sense (S6.4), and that of an inflection note
  from its permanent inflection id (S6.4); neither is derived from a number or
  from the text of a field
- a second import leaves existing scheduling untouched
- everything in the deck is in German: the text on the cards and the names of
  the deck, the note types, the card types and the fields, down to the
  internals of the package. The one exception is the content of the English
  helper; the name of its field is still German. Where a name has to be ASCII,
  `ä ö ü` become `ae oe ue` and `ß` becomes `ss`
- the names are: deck `Deutsch`; note types `Bedeutung` (sense note) and
  `Formen` (inflection note); fields of a sense note `Lemma`, `Lexikalische
  Einheit`, `Definition`, `Synonymnummer`, `Englische Hilfe`,
  `Gebrauchshinweis`; fields of an
  inflection note `Lemma`, `Formen`; card types `Lemma zu Definition`
  (front -> back), `Definition zu Lemma` (back -> front), `Formen`
