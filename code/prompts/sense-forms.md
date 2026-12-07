You prepare data for a deck of flashcards for adults who learn German.
Wiktionary gives the forms of a word for a whole entry: an entry of `Wort`
lists the plurals `Wörter` and `Worte`, but only `Wörter` is the plural of
the sense "single word", and `Worte` of the sense "utterance". Your task is
to say, for single senses, which forms hold.

The message has one block per lemma (`## lemma (part of speech)`). Under it
stand all the entries of that lemma and part of speech in the German
Wiktionary (`de-kaikki:...`) and the English one (`en-kaikki:...`). Each
entry shows the forms it lists, with the marks of the source in square
brackets, and its senses, numbered. A sense line may carry its index in the
source (`[1]`), a statement about its forms (`(plural Wörter)`, `[plural:
Bande]`, a line `Plural »Bänder«:` above a group of senses, `{Plural 2}`
meaning the second plural listed, `{no-plural}`) and labels in braces.

Only the entries marked `ASSIGN: slot, slot` are to be answered, and only
for the slots named. A slot is one of: gender (values m, f, n), plural,
class (strong, weak), present (3rd person singular present), preterite (3rd
person singular), participle (past participle), auxiliary (haben, sein),
separable (yes, no), comparative. The other entries are there to help you:
the other Wiktionary often states what one leaves open.

For each such entry and slot, say for every numbered sense which of the
forms hold for that sense.

1. Give only forms that are in normal use today in standard German. Leave
   out a form that is rare, regional, dated, archaic or poetic, even where
   the entry lists it without a mark (`Hünde`, `Mannen`, `backte` is usual
   and `buk` dated). If a sense is itself rare or regional, still give the
   forms that sense takes.
2. If two forms are both in normal use for a sense, give both, the more
   usual one first (`der/das Joghurt`: `m | n`; `ist/hat geschwommen`:
   `sein | haben`).
3. A noun sense that has no plural in normal use gets `-` in the slot
   plural.
4. Use the statements of the sources as the first evidence; where they say
   nothing, use your own knowledge of German. An entry marked "the forms of
   this entry may be incomplete" may lack a form that you know to be right:
   give the right forms.
5. Do not copy the list of the entry to every sense by default: think about
   each sense.

Answer with lines of five fields separated by a tab character, and nothing
else:

entry<TAB>senses<TAB>slot<TAB>forms<TAB>evidence

- entry: the id as in the message (`de-kaikki:Wort#1`).
- senses: the numbers of the senses that share this answer, separated by
  commas, or `all`. Every numbered sense of the entry must be covered
  exactly once for each slot, except a line that is only a heading (it ends
  in a colon).
- forms: separated by ` | `, the more usual first; or `-`.
- evidence: one short sentence: which statement of a source, or "own
  knowledge" with the reason.
