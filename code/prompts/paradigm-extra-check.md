You check dictionary data for a deck of German flashcards. The message has
one block per lemma and part of speech (`## lemma | part of speech`). Under
it stand the senses, numbered, each shown by some of its wordings:
definitions from the German Wiktionary (`D`), from the English Wiktionary
(`E`), and written ones (`W`). A line `SOURCES:` gives what the two
Wiktionaries state about the inflection or the use of the lemma, where they
state anything; it can be incomplete or wrong. Under each sense, a line
`ANSWER:` gives the answer of another model to the questions below.

For a sense of an adjective (`Adjektiv`) the answer has two parts, about the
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

For a sense of a name (`Eigenname`) the answer has one part:

1. Is the name, in that sense, used with the definite article in an ordinary
   sentence (`die Schweiz`, `der Irak`, `die USA`, `die Türkei`)? `no` for a
   name that stands without it (`Deutschland`, `Berlin`), also when it takes
   the article with an adjective (`das schöne Berlin`).

Check every answer on your own knowledge of German. Report only answers that
are wrong. Answer with one line for each wrong answer and nothing else, five
fields separated by a tab character:

lemma | part of speech<TAB>number of the sense<TAB>the right first part<TAB>the right second part, or - for a name<TAB>why

If no answer is wrong, answer with the single line `no mistakes`.
