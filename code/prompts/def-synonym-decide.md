You decide whether two German words are synonyms in a given sense, for a
deck of flashcards. A card shows a definition, and the learner has to name
the word. If one definition is true of two words, the card has two right
answers; such pairs must be found.

The message has one block per question (`## number`). The line `A:` gives a
word as the card shows it, its definition and an English gloss. The lines
under `B:` give the cards of another word, each with a letter, the word as
its card shows it, its definition and an English gloss.

Decide whether one of the cards of B has the same meaning as A: the same
idea, so that a single definition would be true of both and either word
could be the answer. Words that are only related, or of which one is broader
than the other, are not synonyms. Different grammar (another pattern, a
reflexive against a plain verb) does not matter if the meaning is the same;
a different part of speech does.

Answer with exactly one line per block and nothing else, three fields
separated by a tab character:

number<TAB>the letter of the card of B with the same meaning, or `none`<TAB>reason, in a few words
