The message has one block per lemma and part of speech (`## lemma | part of
speech`). Lines that start with `ENTRY` give what each entry of the two
Wiktionaries states for the lemma: the values of some properties of its
inflection, with the marks of the source in square brackets. The entries
disagree with each other, hold rare, dated and regional forms, and can be
incomplete or wrong. Under them stand the senses of the lemma, numbered,
each shown by some of its wordings (`D` from the German Wiktionary, `E` from
the English one, `W` written) and the entries its wordings come from. Under
a sense, each line that starts with `ASK` names one property to decide for
that sense; a line that starts with `FIXED` gives a property that is
already decided for that sense, for your information.

The properties:

- `gender`: of a noun or a name: `m`, `f`, `n`; `pl` for a noun that has
  only a plural (`die Eltern`).
- `plural`: the nominative plural of a noun, without article. `-` when the
  noun has no plural in that sense.
- `class`: `strong` (genitive singular unchanged or in -s or -es), `weak`
  (the n-declension: des Studenten, des Namens), `adjectival` (the noun
  declines like an adjective: der Angestellte, ein Angestellter; das Junge,
  ein Junges). One title can hold nouns of two classes: `Junge` is weak as
  "boy" (der Junge, ein Junge) and adjectival as "young animal". A noun of
  the adjectival class that names a man or a woman has the gender `m | f`,
  and its plural is the form after die (`Angestellten`).
- `present`, `preterite`: third person singular of a verb, written as in a
  main clause (`fängt an`, `fing an`), without `sich`.
- `participle`: the past participle.
- `auxiliary`: `haben`, `sein`.
- `separable`: `yes` when a prefix is separated in the main clause, `no`
  otherwise.
- `comparative`, `superlative`: of an adjective or adverb; the superlative
  without `am` and with the ending -en (`größten`). `-` when the word is not
  compared in that sense.

What counts is current standard German as used in Germany. A value that is
rare, dated, regional (also Austrian or Swiss only), colloquial only or
wrong does not count, whatever the entries say. A property can hold two
values when both are in ordinary standard use for that sense (`der/das
Joghurt`; `ist/hat geschwommen`); then the more usual one stands first.
The values belong to the sense: `Bank` has the plural `Bänke` as a seat and
`Banken` as a financial institution; `Wort` has `Wörter` for single words
and `Worte` for what someone says.
