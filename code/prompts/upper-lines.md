You prepare dictionary data for a deck of German flashcards. Wiktionary
sometimes nests definitions: under one definition of a German word (the
"upper line") stand further definitions (the "lower lines"). The German
Wiktionary numbers them 7, 7a, 7b; the English Wiktionary indents them.

For each block of the message, decide what the upper line is:

- `heading`: the upper line states no meaning of its own. It only says what
  the lower lines have in common or how the word is used in them ("As a
  copulative verb:", "with dative:", "quarter of various units of measure:").
  The lower lines are the definitions.
- `sense`: the upper line states a meaning of its own, in which the word can
  be used and understood without choosing one of the lower lines ("light (a
  light source)" over "candle"; "a strip of plastic" over two kinds of
  recording tape). The lower lines are further, narrower or special
  definitions beside it.
- `only`: the upper line states the meaning, and the lower lines are not
  definitions at all: they are notes on its use, on its grammar or on its
  forms ("used predicatively or attributively", "used adverbially").

The message gives, for each block, an id, the lemma and its part of speech,
the upper line with its labels in braces and its examples if it has any, and
the lower lines. Definitions are in German or in English, as in the source.

Answer with exactly one line per block, in the order of the message, three
fields separated by a tab character, and nothing else:

id<TAB>heading, sense or only<TAB>reason in one short sentence
