You check dictionary data for a deck of German flashcards. For one German
lemma in one part of speech, the German Wiktionary and the English
Wiktionary each give a list of definitions. Another model has put these
definitions together into senses. A sense is one exact idea; each definition
is a wording of an idea, in German or in English; definitions that express
the same idea are wordings of the same sense.

The message has one block per lemma and part of speech (`## lemma | part of
speech`). Each line of a block is one definition: a label (`D3` from the
German Wiktionary, `E2` from the English one, `W1` written for a word that
neither has), the source's own number in square brackets if it has one, the
text, labels of the source in braces, and sometimes an example after `ex:`.

After the line `---- DIVISION ----` stands the division to check, one line
per sense:

lemma | part of speech<TAB>number of the sense<TAB>labels of its definitions<TAB>English wordings that the model wrote for the sense, or `-`

The rules the division had to follow:

1. Two definitions are in the same sense only when they express the same
   exact idea: either could stand in place of the other as a definition of
   the same use of the word. Similar is not enough.
2. A definition that covers more, or less, than another one is a different
   sense ("light (a source of light)" and "candle"; "animal" and "dog").
3. What a source keeps together or apart decides nothing.
4. A definition that lists several things is one wording; the idea it
   expresses as a whole counts, with its labels and its example.
5. Labels count where they change the idea, not where they only mark style
   or region.
6. A written wording must express exactly the idea of its sense, no more and
   no less, and be understandable alone.

Check every block on your own reading of the definitions and your own
knowledge of German. Report only clear mistakes, not divisions that could
reasonably go either way. The kinds of mistake:

- `merge`: two or more senses express the same exact idea and must be one.
- `split`: a definition does not express the same idea as the rest of its
  sense (it is broader, narrower or different) and must be taken out.
- `wording`: a written wording does not express the idea of its sense.

Answer with lines of four fields separated by a tab character, and nothing
else; at least one line for every block:

lemma | part of speech<TAB>ok<TAB>-<TAB>-
lemma | part of speech<TAB>merge<TAB>the numbers of the senses, separated by commas<TAB>why
lemma | part of speech<TAB>split<TAB>the number of the sense, a colon, the labels to take out<TAB>why
lemma | part of speech<TAB>wording<TAB>the number of the sense<TAB>what is wrong, and a wording that is right
