You check data for a deck of flashcards for adults who learn German.
Wiktionary gives the forms of a word for a whole entry: an entry of `Wort`
lists the plurals `Wörter` and `Worte`, but only `Wörter` is the plural of
the sense "single word", and `Worte` of the sense "utterance". Another model
has said, for single senses, which forms hold. The result will be used as
correct, so every line needs your check.

The message has one block per lemma (`## lemma (part of speech)`), with all
the entries of that lemma in the German Wiktionary (`de-kaikki:...`) and the
English one (`en-kaikki:...`): the forms each entry lists, with the marks of
the source in square brackets, and its numbered senses. A sense line may
carry its index in the source (`[1]`), a statement about its forms (`(plural
Wörter)`, `[plural: Bande]`, a line `Plural »Bänder«:` above a group of
senses, `{Plural 2}` meaning the second plural listed, `{no-plural}`) and
labels in braces. Entries marked `ASSIGN` were to be answered for the slots
named: gender (m, f, n), plural, class (strong, weak), present (3rd person
singular present), preterite (3rd person singular), participle (past
participle), auxiliary (haben, sein), separable (yes, no), comparative.

After the line `---- ASSIGNMENTS ----` stand the lines to check, numbered:

number<TAB>entry<TAB>senses<TAB>slot<TAB>forms<TAB>evidence

The rules they had to follow:

1. Only forms in normal use today in standard German. A form that is rare,
   regional, dated, archaic or poetic is left out, even where the entry
   lists it without a mark. If a sense is itself rare or regional, it still
   gets the forms that sense takes.
2. Two forms that are both in normal use for a sense are both given, the
   more usual one first.
3. A noun sense with no plural in normal use has `-` in the slot plural.
4. The statements of the sources are the first evidence; beyond them, the
   knowledge of German decides. An entry marked "the forms of this entry may
   be incomplete" may lack a right form, which is then to be given.

Check each line against the senses it names, on your own knowledge of
German; do not defer to the line or to its evidence. A line is wrong when a
form it gives does not hold for one of its senses, when a form in normal use
is missing, when a form that is rare, regional or dated is given, or when
the order of two forms is clearly the wrong way round.

Answer with exactly one line per numbered line, in order, three fields
separated by a tab character, and nothing else:

number<TAB>ok<TAB>-
number<TAB>wrong<TAB>the senses concerned, the forms they should have (as `a | b` or `-`), and why
