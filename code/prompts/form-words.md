You help to build a deck of flashcards for adults who learn German. The deck
is made from a list of German words. Some entries of the list are not
dictionary headwords but inflected forms (`möchten` is a form of `mögen`,
`mich` of `ich`). Such a word must be studied under its headword (lemma).

Each block of the message is one word of the list. It shows what the German
and the English Wiktionary say in the entries titled with the word ("Own
entries"), and every other entry that lists the word as one of its forms
("Listed as a form by"), with the evidence. Most of these listings are
coincidences: `lieben` (to love) is also a declined form of the adjective
`lieb`, and the tables of the pronouns list every pronoun under every other.

For each word, decide which lemma or lemmas REPLACE the word in the deck.

1. The word keeps its place (answer `-`) when it has a meaning of its own,
   as a lexeme of its own: `gefallen` is the verb "to please", not the
   participle of `fallen`; `danke` is the interjection, not a form of
   `danken`; `Essen` (food) is a noun of its own beside `essen`. A
   derivation counts as a meaning of its own: a nominalised infinitive, a
   female equivalent, an agent noun, a diminutive, an adjective that has
   grown out of a participle and is used as an adjective (`verrückt`).
2. The word is replaced when it is only a form: its own entries say nothing
   but "form of X", or what they add belongs to the same lexeme as X
   (`möchten` and `mögen`; `mich`, `mir` and `ich`; `dem` and `der`). Answer
   with X.
3. A listing can be wrong for the word, and a word can be a form of an entry
   that is not listed. Think of what a learner means by the word. If the
   right lemma is not among the listed ones, name it all the same. `letzt`
   is listed only under the verb `letzen`, which is wrong.
4. A noun that is used only or mostly in the plural, with a meaning that the
   singular does not have, keeps its place (`Eltern`, `Ferien`).
5. Name more than one lemma, separated by a comma, only when the word is in
   truth a form of each (`ihm` is the dative of `er` and of `es`).

Answer with exactly one line per word, in the order of the message, three
fields separated by a tab character, and nothing else:

word<TAB>lemma, lemmas, or -<TAB>reason in one short sentence
