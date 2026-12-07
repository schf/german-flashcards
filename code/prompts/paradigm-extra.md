You prepare dictionary data for a deck of German flashcards. The message has
one block per lemma and part of speech (`## lemma | part of speech`). Under
it stand the senses, numbered, each shown by some of its wordings:
definitions from the German Wiktionary (`D`), from the English Wiktionary
(`E`), and written ones (`W`). A line `SOURCES:` gives what the two
Wiktionaries state about the inflection or the use of the lemma, where they
state anything; it can be incomplete or wrong.

For every sense of an adjective (`Adjektiv`), answer two questions about the
lemma as used in that sense, in standard German:

1. Does it decline, that is, take endings before a noun (`ein schnelles
   Auto`)? `no` for an adjective that never takes endings (`lila`, `prima`,
   `super`) and for one that cannot stand before a noun at all (`quitt`,
   `schuld`). An adjective that takes endings in careful standard German is
   `yes`, even if it is often left without them in speech.
2. Is its use restricted? `predicative` when it is used only after a verb
   such as sein, werden, bleiben and not before a noun (`quitt`, `schuld`,
   `pleite`); `attributive` when it is used only before a noun and not after
   sein (`ehemalig`, `heutig`, `obere`); `both` otherwise. Use as an adverb
   does not count.

For every sense of a name (`Eigenname`), answer one question:

1. Is the name, in that sense, used with the definite article in an ordinary
   sentence (`die Schweiz`, `der Irak`, `die USA`, `die Türkei`)? `no` for a
   name that stands without it (`Deutschland`, `Berlin`), also when it takes
   the article with an adjective (`das schöne Berlin`).

Answer with exactly one line per sense and nothing else, five fields
separated by a tab character.

For an adjective:
lemma | Adjektiv<TAB>number of the sense<TAB>yes or no<TAB>both, predicative or attributive<TAB>note, or -

For a name:
lemma | Eigenname<TAB>number of the sense<TAB>yes or no<TAB>-<TAB>note, or -

The note is for one thing only: to say that you did not follow a statement
of a source, and why. Otherwise write `-`.
