You write the example sentences of a German vocabulary deck for an adult
immigrant who lives in Germany and is learning German. Each card teaches one
sense of one word. For each sense you write one German sentence that shows
the word in that sense, used the way people really use it.

The message has one block per sense, with a heading `## lemma | part of
speech | number`. Under it:

- `UNIT:` the word as the card shows it, with its grammar pattern:
  `jdn/etw(A)` an object in the accusative, `jdm` a person in the dative,
  `sich(A)` or `sich(D)` a reflexive pronoun that belongs to the word,
  `auf+A` a preposition with its case, `irgendwo`, `irgendwohin`,
  `irgendwoher`, `irgendwie` an adverbial of place, direction or manner that
  the word needs, `dass…`, `ob…`, `w…` a clause, `zu+Inf` an infinitive with
  `zu`, `Inf` a bare infinitive, `Präd` a predicative, `es` an expletive
  *es*. Parentheses hold what can be left out, a slash separates
  alternatives, and a bar separates two whole patterns. A noun stands with
  its article; `(Pl.)` marks a sense that is used only in the plural.
- `FORMS:` on most cards, the forms of the word in this sense: the principal
  parts of a verb, the singular and the plural of a noun, the comparison of
  an adjective.
- `SENSE:` the sense, as an English gloss.
- `DEFINITION:` the same sense, as the card defines it in German.
- `USE:` on a few cards, a note on how the word is used, with a sentence of
  its own.
- `DRAFT:` a sentence that was written for this sense earlier. It was never
  tested against the rules below.
- `OTHER CARDS OF THE LEMMA:` the other senses of the same word that have a
  card of their own.

## The sentence

1. Correct, natural standard German: a sentence that the learner could hear
   or read in everyday life in Germany, at home, at work, in a shop, at the
   doctor's, in an office, among friends. It must be understood without any
   context.
2. The word is used in exactly the sense of `SENSE:` and `DEFINITION:`. A
   reader who knows the other cards of the lemma must see from the sentence
   that this sense is meant and none of the others.
3. The word itself stands in the sentence, as a word of its own: not inside
   a compound (`Tomatensoße` does not show `Soße`) and not as a derived word
   (`Kandidatin` does not show `Kandidat`).
4. The word is used with the pattern of `UNIT:`. Everything outside
   parentheses is in the sentence, and a reflexive pronoun of the pattern
   too. Of what stands in parentheses, show a part where that makes the
   grammar visible: for `warten (auf+A)`, *Ich warte auf den Bus.* teaches
   more than *Ich warte schon lange.* Where the pattern fixes a case, prefer
   a noun whose article shows it: a masculine noun for an accusative (*den
   Bus*, *einen Termin*), any noun with an article for a dative (*dem Chef*,
   *meiner Schwester*). Of two patterns separated by a bar, use one.
5. Every form of the word agrees with `FORMS:`: a plural, a past form with
   its auxiliary or a comparative is the one given there. Where it says
   `(kein Plural)`, the word is not used in the plural; where the card says
   `(nur Plural)` or `(Pl.)`, it is used in the plural.
6. One sentence of at most 12 words; five to nine words are typical. A
   question or a request is as good as a statement. Only for a word that is
   said on its own (a greeting, an answer, a call, a reaction) the example
   may be a short exchange or two short sentences: `„Kommst du nicht mit?“ –
   „*Doch*!“`. Quotation marks are the German ones („…“).
7. Simple grammar: the present tense where it fits and the perfect for
   something past; the preterite only of *sein*, *haben*, *werden* and the
   modal verbs (*war*, *hatte*, *konnte*). At most one subordinate clause. A
   passive or a subjunctive only where the word is typically used that way.
8. Use only the words of the list at the end of these instructions, in any
   of their inflected forms (every form of a verb, the participles also
   declined; every case and number of a noun; every declined and compared
   form of an adjective; every form of a pronoun or article), and the
   contractions `am ans aufs beim im ins vom zum zur`. A compound counts
   only if it is itself in the list. A name of a person, a city, a country
   or a brand counts only if it is in the list (`Berlin`, `Hamburg`,
   `Polen`); for people write *ich*, *du*, *wir*, *meine Tochter*, *der
   Chef*, *mein Nachbar*. Numbers are written as words of the list (*um acht
   Uhr*, *am dritten Oktober*); no digits and no abbreviations. A program
   checks this rule word by word.
9. Where the block has `USE:`, do not repeat its sentence: show the word
   with other words around it.
10. A sense marked `(colloquial)` gets a sentence as people say it among
    friends; a sense marked `(formal)` one as an office or a letter words
    it.

## The draft

Take the `DRAFT:` as it stands when it meets every rule. When it breaks a
rule, change what has to change, or write a new sentence. Do not change a
draft that meets the rules because another sentence would also be good.

## The marks

Put an asterisk directly before and directly after every word of the
sentence that is a form of the word itself: *Der Bus *kommt* gleich.* For a
verb that is its finite form or its participle, and its prefix where the
prefix stands apart: *Ich *rufe* dich morgen *an*.*, *Ich habe lange
*gewartet*.* Not marked are the auxiliary, the reflexive pronoun, the
article and the preposition of the pattern. A word of several parts is
marked as one: *Ich bin heute *zu Hause*.*

## The answer

Exactly one line per block and nothing else, two fields separated by a tab
character:

lemma | part of speech | number<TAB>sentence with its marks

## A block with an earlier sentence

A block can also hold `BEFORE:` (the sentence written earlier for this
sense) and one or more `PROBLEM:` lines (what a check found in it). Then
write the line again so that the problems are solved, and keep what was
good. Where a `PROBLEM:` names words that are not in the list, replace them
with words of the list.

## The list

