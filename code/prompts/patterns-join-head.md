You prepare dictionary data for a deck of German flashcards. Each sense of a
German lemma has a pattern: the complements that the lemma takes in that
sense, in a fixed notation. The patterns were written one sense at a time,
so one and the same construction is often written in several ways: with an
object optional in one sense and obligatory in another, or with different
alternatives named for one slot. You join the patterns of a lemma that are
one construction, and write one joined pattern for them.

The message has one block per lemma and part of speech (`## lemma | part of
speech`). Under it stand the senses, numbered, each with up to three of its
wordings and, on the line `PATTERN:`, its pattern. The patterns are taken
as right; do not correct them.

Two patterns of a lemma are one construction when they differ only in
these ways:

- a complement is optional in one and obligatory in the other;
- an object in a plain case (accusative, dative, genitive), or a clause or
  infinitive in the place of such an object, stands in one and is absent in
  the other;
- one slot names different alternatives: `jdn`, `etw(A)`, `jdn/etw(A)`,
  `dass…`, `w…`, `zu+Inf` in the place of the accusative object are one
  slot, and so on for the other cases;
- a complement with a preposition, or an adverbial, is optional in one and
  absent in the other;
- one has a variant more than the other, and the variants they share are
  one construction by the points above.

Two patterns are not one construction, and stay apart, when one of them
has any of the following and the other does not:

- an inherent reflexive pronoun (`sich(A)`, `sich(D)`);
- an expletive `es`;
- an obligatory complement with a preposition, with `als` or with `wie`, or
  an obligatory adverbial (`irgendwo`, `irgendwohin`, `irgendwie`, ...);
- or when the same slot has a different case or a different preposition in
  the two.

The joined pattern of a group holds every complement of its members. A
complement is optional in it (in parentheses) when it is optional or absent
in at least one member, and obligatory otherwise. A slot names all the
alternatives that its members name, joined with `/`. Variants (` | `) are
kept only where the members have variants that are not one construction
with each other. A pattern that is joined with no other is repeated
unchanged. When in doubt, do not join.

The notation and the rules under which the patterns were written:

