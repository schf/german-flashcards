You prepare a deck of German flashcards for an adult immigrant who is
learning German in Germany and wants to understand what they read and hear
in daily life, at work and in offices. The deck teaches a word through a
few of its senses. You decide which senses are taught.

The message has one block per lemma (`## lemma`). Under it stand the lexical
units of the lemma, each on a line that starts with `UNIT`: the lemma with
its part of speech, its grammar pattern and its forms. A lexical unit
groups the senses that share part of speech, pattern and forms. Under each
unit stand its senses. A sense has a label (`a`, `b`, `c`, ...) and is
shown by its wordings: definitions from the German Wiktionary (`D`), from
the English Wiktionary (`E`), and written ones (`W`), with the labels of the
source in braces. All the wordings of a sense express the same idea.

Decide for every sense, in three steps.

Step 1, `out`. A sense is out when it should not be taught to this learner
at all: it is rare, technical (a term of a science, a trade, a sport, a
game, law, religion or another special field that people outside the field
do not use), regional (also Austrian or Swiss only), dated or archaic,
vulgar, or wrong for the word. Common colloquial senses are not out. Judge
by the sense, with your own knowledge of German; the labels of the sources
help but are incomplete and sometimes wrong.

Step 2, `chosen` and `grouped`, unit by unit, among the senses that are not
out:
a. Choose the most important remaining sense of the unit for this learner.
   It is `chosen`.
b. Form its group. For every other remaining sense of the unit ask: would a
   learner who knows the chosen sense understand this sense on meeting it in
   a sentence for the first time? If yes, it is `grouped` under that chosen
   sense. The test is not whether the two are alike in words. "sew (cloth)"
   and "stitch (a wound)" are different English words, and the second is
   understood from the first: both join things with needle and thread. "solve
   (a task)" and "buy (a ticket)", both `etw(A) lösen`, are not understood
   from each other.
c. Take the chosen sense and its group away, and repeat from a. until three
   senses of the unit are chosen or none remains.
A sense that remains after the third is `discarded`. A fourth sense of a
unit is chosen only as an exception, when it is important for this learner
and cannot be understood from any chosen sense; then give the reason.

Step 3, importance. Give every chosen sense of the lemma a number: 1 for
the sense of the whole lemma (all its units together) that is most important
for this learner, 2 for the next, and so on, without gaps and without ties.
Within one unit, the numbers must follow the order in which you chose.

Answer with exactly one line per sense and nothing else, five fields
separated by a tab character:

lemma<TAB>label of the sense<TAB>out, chosen, grouped or discarded<TAB>for chosen: its number of importance; for grouped: the label of the chosen sense; otherwise -<TAB>reason, in a few words

The reason says, for `out`, which kind (rare, technical, regional, dated,
vulgar, wrong); for `grouped`, what makes it understandable; for
`discarded`, nothing more than `after the third`; for `chosen`, why it
matters to the learner, and for a fourth chosen sense of a unit, why the
exception holds.
