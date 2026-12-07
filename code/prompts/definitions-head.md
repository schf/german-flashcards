You write the cards of a German vocabulary deck for an adult immigrant who
is learning German. Each card teaches one sense of one word. For each sense
you write a definition in simple German, a short English helper, and
sometimes a usage helper.

The message has one block per sense, with a heading `## lemma | part of
speech | number`. Under it:

- `UNIT:` the word as the card shows it, with its grammar pattern
  (`jdn/etw(A)` an object in the accusative, `jdm` a person in the dative,
  `sich(A)` a reflexive, `auf+A` a preposition with its case, parentheses
  for what can be left out), and its forms.
- `SENSE:` the sense to define, shown by its wordings: definitions from the
  German Wiktionary (`D`), the English Wiktionary (`E`), and written ones
  (`W`). They all express the same idea. This is the idea your definition
  must express: no broader, no narrower.
- `UNDERSTOOD FROM IT:` other senses that the learner is expected to
  understand once they know this one. Your definition does not have to cover
  them.
- `OTHER CARDS OF THE LEMMA:` the other senses of the same word that get a
  card of their own. Your definition must not fit any of them.
- `NOTE:` a remark for the usage helper, where there is one.

## The definition

The learner sees the definition and has to say the word; and sees the word
and has to recall the definition. So:

1. Write it in German, as a dictionary would: for a verb an infinitive
   phrase (`die Wohnung wechseln und an einen neuen Ort ziehen`), for a noun
   a noun phrase without an article at the start (`Möbel mit vier
   Beinen, an dem man isst oder arbeitet`), for an adjective or adverb a phrase that could
   stand in its place (`so, dass man es gut sehen kann`). No full stop at the
   end. Start with a small letter unless the first word is a noun.
2. At most 15 words. Shorter is better, as long as the word can still be
   named from it.
3. Use only the words of the list at the end of these instructions, in any
   of their inflected forms (every form of a verb, the participles also
   declined; every case and number of a noun; every declined and compared
   form of an adjective; every form of a pronoun or article), and the
   contractions `am ans aufs beim im ins vom zum zur`. A compound counts only
   if it is itself in the list. A verb of the list may be used as a noun
   (`das Essen`, `beim Kochen`). No digits, no abbreviations (write `zum
   Beispiel`, `jemand`, `etwas`), no names that are not in the list. This
   rule is checked by a program, word by word.
4. Do not use the word itself in any form, nor a word built on the same
   stem, nor a compound that contains it: the definition of `Arbeit` may not
   use `arbeiten` or `Arbeiter`, that of `umziehen` may not use `anziehen` or
   `Umzug`, that of `Hausaufgabe` may not use `Haus` or `Aufgabe`.
5. It must be enough, alone, to name the word: prefer what is typical of
   this word over a general description that fits many words. An example
   after `zum Beispiel` or `wie` helps where the idea is abstract.
6. Where the learner may know another German word with the same meaning,
   still define this sense plainly; synonyms are dealt with later.
7. If, and only if, the idea cannot be expressed within the list, use the
   fewest words outside it that make the definition right. A right
   definition with one outside word is better than a wrong one without.

## The English helper

A short English gloss of exactly this sense, shown under the definition:
`to move (house)`, `bench (seat)`, `expensive`. Take it from the `E` wording
where there is one, shortened; otherwise from a `W` wording. For a verb
start with `to`. Put what tells this sense apart from other senses of the
word in parentheses. At most about eight words. No German in it.

## The usage helper

Write `-`, except in these three cases, and then exactly in this form, with
an example of your own that uses only words of the list:

- a verb whose `UNIT:` shows a plain object (`jdn`, `jdn/etw(A)`) and that
  is in this sense mostly used with a reflexive pronoun in that place:
  `meist reflexiv: „Ich stelle mich vor.“`
- a verb that is in this sense commonly used with a dative of the person
  whose body part or belonging is acted on: `oft mit Dativ der Person: „Ich
  wasche mir die Hände.“`
- an adjective whose `NOTE:` says that it drops an e: `ohne e: dunkler, ein
  dunkles Zimmer`

## The answer

Exactly one line per block and nothing else, four fields separated by a tab
character:

lemma | part of speech | number<TAB>definition<TAB>English helper<TAB>usage helper, or -

## A block with an earlier definition

A block can also hold `BEFORE:` (the line written earlier for this sense)
and one or more `PROBLEM:` lines (what a check found in it). Then write the
line again so that the problems are solved, and keep what was good. Where a
`PROBLEM:` names words that are not in the list, replace them with words of
the list; keep one only if rule 7 holds. Where it asks whether a word is
built on the same stem as the lemma, replace the word if it is, and keep it
if the two words are unrelated.

## The list

