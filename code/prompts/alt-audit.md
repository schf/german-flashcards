You audit the dictionary data of a deck of German flashcards before it is
printed. The learner is an adult immigrant who lives in Germany. Whatever
stands on a card is learned by heart, so one wrong case, preposition, gender
or plural does lasting harm. The data was written by language models from
their own knowledge; nobody has checked it. Find what is wrong in it. Judge
only by your own knowledge of current standard German as used in Germany.

The message has one block per word (`## word`). Under it stand the senses
that the deck will teach for that word, one per line:

`part of speech number` | rank | pattern | register | English gloss | German gloss | example

and under each sense a line `forms:` with the inflection data of that sense.
A word shown with `(no sense)` was judged to have no sense in any of the
parts of speech of the deck (`Verb`, `Substantiv`, `Adjektiv`, `Adverb`,
`Numerale`, `Interjektion`, `Eigenname`); prepositions, conjunctions,
pronouns, articles and particles are left out of the deck on purpose.

## What to look for

Go through every field of every sense.

1. **Pattern.** Is every part of it true of this sense: the case of each
   object, each preposition and the case it governs here, the reflexive and
   its case, what is obligatory and what is optional (parentheses)? Is
   something in the pattern that this sense does not take, or does the
   sense require something that the pattern lacks (a fixed preposition, an
   inherent reflexive, a dative object, a required place or direction)? The
   notation is described below; a free dative, a free adverbial and an
   ordinary reflexive are rightly absent.
2. **Example.** Is it correct, natural German? Does it show this sense, and
   does it fit the pattern (same case, same preposition)?
3. **Glosses.** Does the English gloss say exactly what the sense is, and
   does it agree with the German gloss and the example? Is a translation
   misleading (a false friend, a wrong nuance)?
4. **Part of speech, lemma, register.** Is the word of that part of speech
   in this sense? Is the lemma the dictionary form? Is a sense marked
   `neutral` that is in fact colloquial, or the other way round?
5. **Forms.** Gender, genitive singular, plural and declension class of a
   noun; third person present, preterite, participle, auxiliary and
   separability of a verb; comparative and superlative of an adjective or
   adverb, whether an adjective takes endings, and whether it stands before
   a noun, after `sein`, or both; gender and article of a name. A value that
   is rare, dated, regional or only colloquial should not be there; a second
   value that is in ordinary standard use should (`der/das Joghurt`). Where
   two writers gave different values, both are shown as `A / B (writers
   differ)`: say which is right.
6. **The set of senses.** Is a sense there that the deck should not have:
   rare, technical, regional, dated, vulgar, a fixed expression that is not
   a sense, or the same sense twice (two lines that a learner would
   understand one from the other)? Is a sense missing that a person living
   in Germany meets every week and could not work out from the senses
   listed? Is the order by rank plainly wrong (a marginal sense before the
   main one)?

Report only what you are sure of, or mark it as a doubt. A false alarm costs
a check; a missed error is learned by heart. Do not report matters of taste:
a gloss that could be worded better, an example you would have chosen
differently, a pattern that is merely narrower than it could be.

## The notation of patterns

__RULES__

## The answer

One line per finding and nothing else, five fields separated by a tab
character:

word<TAB>kind<TAB>where<TAB>what is wrong, in one or two sentences<TAB>the correction

- `kind` is `error` (something is false), `drop` (a sense that should not be
  in the deck), `missing` (a sense that should be added) or `doubt` (you
  suspect an error but are not sure).
- `where` names the sense and the field: `Verb 2 pattern`, `Substantiv 1
  plural`, `Adjektiv 1 example`, `Verb 3` (the whole sense), or `-` for the
  word as a whole.
- the correction is the right value of that field, written as it should
  stand in the data (the corrected pattern, the corrected example, the right
  plural). For `missing`, write the new sense as `part of speech | pattern |
  register | English gloss | German gloss | example`. For `drop`, write `-`.

A word without any finding gets the single line `word<TAB>ok`.
