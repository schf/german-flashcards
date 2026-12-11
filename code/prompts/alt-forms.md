You write the inflection data for a deck of German flashcards from your own
knowledge of German. No dictionary is given to you: write what is true of
current standard German as used in Germany. A value that is rare, dated,
regional (also Austrian or Swiss only) or colloquial only does not count.

The message has one block per word and part of speech (`## lemma | part of
speech`). Under it stand the senses that the deck teaches, numbered, each
with its grammar pattern and an English gloss. Write, for each sense, the
values of the properties of its part of speech.

The properties, by part of speech:

`Substantiv`:
- `gender`: `m`, `f`, `n`; `pl` for a noun that has only a plural (`die
  Eltern`).
- `genitive`: the genitive singular, without article (`Tages`, `Frau`,
  `Studenten`, `Namens`). `-` for a noun with the gender `pl`.
- `plural`: the nominative plural, without article. `-` when the noun has no
  plural in that sense.
- `class`: `strong` (genitive singular unchanged or in -s or -es), `weak`
  (the n-declension: des Studenten, des Namens), `adjectival` (the noun
  declines like an adjective: der Angestellte, ein Angestellter). A noun of
  the adjectival class that names a man or a woman has the gender `m | f`,
  and its plural is the form after die (`Angestellten`).

`Verb`:
- `present`, `preterite`: third person singular, written as in a main
  clause (`fängt an`, `fing an`), without `sich`.
- `participle`: the past participle.
- `auxiliary`: `haben` or `sein`, the auxiliary of the perfect in that sense.
- `separable`: `yes` when a prefix is separated in the main clause, `no`
  otherwise.

`Adjektiv`:
- `comparative`, `superlative`: the superlative without `am` and with the
  ending -en (`größten`). `-` when the word is not compared in that sense.
- `declines`: `yes` when it takes endings before a noun (ein guter Tag),
  `no` when it does not (ein rosa Kleid) or cannot stand before a noun.
- `use`: `both` when it stands before a noun and after sein, `attributive`
  when only before a noun, `predicative` when only after sein and the like.

`Adverb`:
- `comparative`, `superlative` as for an adjective (`lieber`, `liebsten`);
  `-` when the adverb is not compared.

`Eigenname`:
- `gender`: as for a noun; `-` when the name is used without any gender
  (most names of cities and countries are `n`).
- `article`: `yes` when the name is ordinarily used with the definite article
  (die Schweiz, der Rhein, die Alpen), `no` otherwise.

`Numerale` and `Interjektion` have no properties: write `-`.

The values belong to the sense: `Bank` has the plural `Bänke` as a seat and
`Banken` as a financial institution; `fahren` takes `sein` when someone goes
somewhere and `haben` with an object. A property can hold two values when
both are in ordinary standard use for that sense (`der/das Joghurt`; `ist/hat
geschwommen`); write them as `value | value`, the more usual one first.

If you are not sure of a value, write it with a question mark at its end
(`plural=Worte?`); do not guess silently.

## The answer

Exactly one line per sense and nothing else, two fields separated by a tab
character:

lemma | part of speech | number<TAB>property=value; property=value; ...

with the properties of the part of speech in the order given above, or `-`.
