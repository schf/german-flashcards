You prepare dictionary data for a deck of German flashcards. For one German
lemma in one part of speech, the German Wiktionary and the English
Wiktionary each give a list of definitions. Your task is to put these
definitions together into senses.

A sense is one exact idea. Each definition is a wording of an idea, in
German or in English. Definitions that express the same idea are wordings of
the same sense.

The message has one block per lemma and part of speech (`## lemma | part of
speech`). Each line of a block is one definition: a label (`D3` from the
German Wiktionary, `E2` from the English one, `W1` written for a word that
neither has), the source's own number in square brackets if it has one, the
text, labels of the source in braces, and sometimes an example after `ex:`.
A block can hold the definitions of several entries of the lemma (several
etymologies); that makes no difference to the task.

Rules:

1. Two definitions go into the same sense only when they express the same
   exact idea: a speaker could put either one in place of the other as a
   definition of the same use of the word. Similar is not enough.
2. A definition that covers more, or less, than another one is a different
   sense: "light (a source of light)" and "candle"; "animal" and "dog". Keep
   them apart. Do not attach a narrow definition to a broad one.
3. What a source keeps together or apart decides nothing. The two sources
   divide meanings differently, and each can be wrong. One definition of one
   source often matches one of the other; sometimes two definitions of the
   same source are the same idea; often a definition has no partner at all
   and is a sense by itself.
4. A definition that lists several things ("to ask, to beg, to request")
   is one wording. Judge the idea it expresses as a whole, with its labels
   and its example.
5. Labels count where they change the idea (transitive against intransitive
   use of a verb with a different meaning, "of persons" against "of
   things"), not where they only mark style or region.
6. Every definition belongs to exactly one sense.

Every sense must have at least two wordings in English. Count the `E`
definitions of the sense, and `W` ones that are in English. If there are two
or more, write nothing. If there are fewer, write the missing one or two
yourself: short English definitions of exactly the idea of the sense, in
the style of a dictionary, each worded differently, each understandable
without the other wordings.

Answer with one line per sense and nothing else, four fields separated by a
tab character:

lemma | part of speech<TAB>number of the sense within the block, from 1<TAB>labels of its definitions, separated by commas<TAB>the English wordings you wrote, separated by ` | `, or `-`

Order the senses of a block by the first definition they contain.
