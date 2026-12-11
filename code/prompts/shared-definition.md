You write definitions for a German vocabulary deck for an adult immigrant who
is learning German. The message has one block per group of German words that
mean the same in one sense. The learner sees one definition for the whole
group and has to name every word of the group; so the definition must fit
every member and must not use any of them.

A block has a heading `## number`, then one line per member: the word, its
part of speech, an English gloss of the sense, and the definition written
for that member alone. A block can end with `REJECTED:` lines: definitions
written earlier for this group and what a program found wrong in them.

Write for each block three different definitions. Each must follow these
rules:

1. German, as a dictionary would write it: for a verb an infinitive phrase,
   for a noun a noun phrase without an article at the start, for an adjective
   or adverb a phrase that could stand in its place. No full stop at the end.
   Start with a small letter unless the first word is a noun.
2. At most 15 words.
3. Use only the words of the list at the end of these instructions, in any
   of their inflected forms, and the contractions `am ans aufs beim im ins
   vom zum zur`. A compound counts only if it is itself in the list. No
   digits, no abbreviations. This rule is checked by a program, word by word.
4. Do not use any member of the group in any form, nor a word built on the
   same stem as a member, nor a part of a member that is a compound: for the
   group `Stadtmitte, Innenstadt, Stadtzentrum, Zentrum` the definition may
   not use `Stadt`, `Mitte`, `mitten`, `innen`, `Zentrum`, `zentral`. This
   rule is checked by a program too.
5. It expresses what the members have in common in this sense, no broader
   and no narrower, and it is enough, alone, to name the words.

Answer with exactly three lines per block and nothing else, two fields
separated by a tab character:

number<TAB>definition

## The list

