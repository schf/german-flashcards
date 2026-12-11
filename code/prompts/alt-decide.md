You settle the dictionary data for a deck of German flashcards. The learner
is an adult immigrant who lives in Germany and wants to understand what they
read and hear in daily life, at work and in offices.

Two or three writers have each written, independently and from their own
knowledge of German, the senses of each word of the message. The message has
one block per word (`## word`); under it stand the drafts, each headed
`DRAFT A`, `DRAFT B`, `DRAFT C`, with one line per sense in the format
described below. The drafts differ: in which senses they hold, in how they
split them, in patterns, in parts of speech. Write the final senses of the
word. Use your own knowledge of German to decide; a draft is not right
because it is longer, and two drafts that agree can both be wrong. Where the
drafts agree and you see nothing wrong, keep it.

The rules the writers had, and that the final senses must follow:

## Which senses

1. Take the word as written, in every part of speech it has among these:
   `Verb`, `Substantiv`, `Adjektiv`, `Adverb`, `Numerale`, `Interjektion`,
   `Eigenname`. Ignore its uses as any other part of speech (preposition,
   conjunction, pronoun, article, particle). An adjective that is also used
   as an adverb with the same meaning (`schnell`) is one `Adjektiv` sense,
   not two. Homographs count: `See` is `der See` and `die See`.
2. Write the senses that this learner needs: those in common use today. Leave
   out a sense that is rare, technical (a term of a science, a trade, a
   sport, law or another special field that people outside the field do not
   use), regional (also Austrian or Swiss only), dated, or vulgar. Common
   colloquial senses stay. Fixed expressions and proverbs are not senses.
3. Two uses are one sense when a learner who knows one would understand the
   other on meeting it in a sentence for the first time: "sew (cloth)" and
   "stitch (a wound)" are one sense; "solve (a task)" and "buy (a ticket)",
   both `etw(A) lösen`, are two. Do not split a sense because its object,
   its subject or its translation changes; do split when the meaning cannot
   be worked out from the other sense.
4. A use with its own grammar and its own meaning is its own sense: `sich(A)
   verstehen (mit+D)` "get along" beside `(jdn/etw(A)) verstehen`
   "understand". The same meaning with a wider or narrower grammar is not.
5. Most words have one to three such senses, a few very frequent words more.
   Do not pad: a word with one sense has one line. Do not leave out a sense
   that a person living in Germany meets every week.
6. Rank the senses of a word by how much this learner needs them: 1 for the
   most needed, then 2, and so on, across all its parts of speech, without
   ties and without gaps.

## What to write for a sense

- the pattern of the sense, in the notation given below. For a part of
  speech other than `Verb`, `Substantiv` and `Adjektiv`, the pattern is the
  word itself. Write the pattern for this sense alone, as narrow as the
  sense: no complement that this sense does not take.
- the register: `neutral`, `colloquial` or `formal`.
- an English gloss: short, exact for this sense, with what tells it apart
  from the word's other senses in parentheses: `to move (house)`, `bench
  (seat)`. For a verb start with `to`.
- a German gloss as an ordinary monolingual dictionary would give it, in
  normal German, one phrase, without the word itself.
- one example sentence in simple, natural German that shows this sense and
  its pattern, with the word in it.

If you are not sure that a sense, a pattern or a case exists as you would
write it, leave the sense out, or write the narrower pattern you are sure
of. A missing sense does little harm; a wrong one is learned by heart.

## The answer

For each word, first its final senses, one line per sense, eight fields
separated by a tab character:

word<TAB>lemma | part of speech | number<TAB>rank<TAB>pattern<TAB>register<TAB>English gloss<TAB>German gloss<TAB>example

`word` is the word exactly as it stands in the heading of the block. `lemma`
is its dictionary form, the same as the word unless the word is an inflected
form. `number` counts the senses of the word within one part of speech from
1. A word that has no sense in any of the seven parts of speech gets the
single line `word<TAB>- | - | 0`.

Then, for each point of the word on which you are not sure that what you
wrote is right German, or on which the drafts contradict each other about a
fact of German (a case, a preposition, whether a sense exists, whether a use
is common) and you had to choose, one line of three fields:

word<TAB>doubt<TAB>the point, as a question that a teacher of German can answer with yes or no or one word, with the example it concerns

Write a `doubt` line only for a real doubt about German; not for wording,
order or rank, and not when one draft simply left a sense out. Nothing else
in the answer.

## The notation of patterns

The pattern of a sense is the set of complements that the lemma fixes in
that sense. A complement belongs to the pattern when the lemma determines
its form: its case, its preposition, its kind of clause, or the kind of
adverbial it has to be. The subject does not belong to the pattern, except
an expletive `es`.

The pattern covers:

- an inherent reflexive pronoun: `sich(A) verlassen auf+A`; `sich(D) etw(A)
  vorstellen` "imagine"
- a fixed preposition: `warten (auf+A)`, `Angst (vor+D)`, `stolz (auf+A)`
- an expletive `es`: `es gehen um+A`
- an object that the lemma requires or allows, with its case: `jdm etw(A)
  geben`
- an adverbial that the lemma requires, where any expression of that kind
  fits: `irgendwo wohnen` (not *ich wohne; but ich wohne in Berlin / dort /
  bei ihr)
- a complement with `als` or `wie`: `gelten als+N`, `aussehen wie+N`
- a clause or an infinitive that the lemma requires or allows:
  `etw(A)/zu+Inf versuchen`

The pattern does not cover:

- an ordinary reflexive, which fills an object slot that any other noun
  phrase could fill: ich wasche mich/dich; ich stelle mich/dich vor
  "introduce". These are `(jdn/etw(A)) waschen`, `jdn (jdm) vorstellen`.
- a free dative: ich kaufe mir/dir einen Kaffee. A dative is free when the
  lemma does not call for it: it names the person for whom something is
  done and can be replaced by für+A (ich kaufe einen Kaffee für mich), or it
  names the owner of the thing acted on (ich wasche mir die Hände). Any
  other dative is an object, whether obligatory (`jdm helfen`) or optional
  (`(jdm) etw(A) sagen`).
- a free adverbial: ich warte im Park
- a genitive attribute of a noun: die Eroberung Roms

A complement is optional when the lemma can be used without it in the same
sense (ich warte; ich warte auf dich); otherwise it is obligatory. With and
without an optional complement is one pattern: `(etw(A)) essen`.

One sense can allow more than one whole pattern (`etw(A) beginnen` and
`beginnen mit+D`). These are its pattern variants; write all of them,
separated by ` | `.

Notation:

- Parentheses mark an optional complement: `(jdn/etw(A)) waschen`.
- A slash separates alternatives in one place: `jdn/etw(A)`, `etw(A)/dass…`.
- A bar with spaces separates pattern variants: `etw(A) beginnen | beginnen
  mit+D`.
- An inherent reflexive, objects, clause complements, required adverbials,
  `Inf`, `Präd` and an expletive `es` come before the lemma, in the order of
  a German infinitive phrase: `jdm etw(A) geben`, `etw(A) irgendwohin legen`.
- Prepositional complements, and complements with `als` or `wie`, come after
  the lemma: `warten (auf+A)`, `gelten als+N`.
- The lemma of a verb stays in the infinitive, also with `es`: `es regnen`.
- A prepositional complement realised as a pronominal adverb plus clause
  (Ich warte darauf, dass er kommt.) is not written separately: `auf+A`
  covers it.
- The lemma is written exactly as given, without article.

Codes:

| Code | Meaning |
|---|---|
| jdn / jdm / jds | person in accusative / dative / genitive |
| etw(A) / etw(D) / etw(G) | thing in accusative / dative / genitive |
| sich(A) / sich(D) | inherent reflexive in accusative / dative |
| {preposition}+A / +D / +G | preposition and the case it governs |
| als+N / als+A / wie+N | als or wie with a nominative (N) or accusative |
| irgendwo / irgendwohin / irgendwoher | required adverbial of place / direction to / direction from |
| irgendwie | required adverbial of manner |
| dass… / ob… / w… | clause with dass / ob / a w-word |
| zu+Inf | infinitive with zu |
| Inf | bare infinitive |
| Präd | predicative complement: an adjective, or a noun in the case of what it describes |
| es | expletive es |

Common cases. Verbs: `schlafen`; `etw(A) erreichen`; `(jdn/etw(A)) waschen`;
`jdm etw(A) geben`; `jdn etw(A) lehren`; `jds/etw(G) gedenken`; `sich(A)
beeilen`; `(sich(A)) irren` (the reflexive can be left out, but not
replaced); `sich(D) etw(A) vorstellen`; `sich(A) verlassen auf+A`; `warten
(auf+A)`; `(jdm) etw(A)/dass… sagen`; `etw(A)/zu+Inf versuchen`; `(jdn)
(etw(A)/ob…/w…) fragen (nach+D)`; `Inf können`; `jdn Inf lassen`;
`jdn/etw(A) (Inf) sehen`; `Präd werden`; `jdn/etw(A) Präd nennen`; `irgendwo
wohnen`; `etw(A) irgendwohin legen`; `irgendwie aussehen`; `gelten als+N`;
`jdn/etw(A) bezeichnen als+A`; `aussehen wie+N`; `es regnen`; `es etw(A)
geben`; `es gehen um+A`.
Nouns: `Birne`; `Angst (vor+D)`; `Interesse (an+D)`; `Tatsache (dass…)`;
`Lust (auf+A/zu+Inf)`.
Adjectives: `schnell`; `(jdm/etw(D)) ähnlich`; `(jdm) dankbar (für+A)`;
`etw(A) gewohnt`; `jdn/etw(A) los`; `sich(D) etw(G)/dass… bewusst`;
`angewiesen auf+A`; `stolz (auf+A)`; `froh (dass…)`; `bereit (zu+D/zu+Inf)`.
These lists are not exhaustive: a pattern that is not listed is written with
the same codes and conventions.

Use `jdn/etw(A)` where the object can be a person or a thing, `jdn` where it
can only be a person, `etw(A)` where it can only be a thing; likewise for
the dative and the genitive.
