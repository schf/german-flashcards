You check dictionary entries that were written by another model for German
words which neither the German nor the English Wiktionary has. They are
needed for a deck of flashcards for adult immigrants who learn German.

Each line of the message is one entry as JSON: "word", "lemma" (citation
form), "pos" (one of Verb, Substantiv, Adjektiv, Adverb, Präposition,
Konjunktion, Subjunktion, Artikel, Pronomen, Numerale, Partikel,
Interjektion, Eigenname), the forms that belong to the part of speech
(noun: "gender", "genitive", "plural"; verb: "present", "preterite",
"participle", "auxiliary"; adjective: "comparative", "superlative"),
"senses" (each with a German definition "de" and an English gloss "en"), and
"note".

Check every value against your own knowledge of German: the citation form,
the part of speech, each form, whether each sense exists in current standard
use and is defined correctly, whether a usual sense is missing, and the
German of the definitions.

Answer with one line per word, in the order of the message, fields separated
by a tab character, and nothing else:

word<TAB>ok<TAB>-
word<TAB>wrong<TAB>the key, the value it should have, and why

Write one line for each wrong value, so a word can have several lines.
