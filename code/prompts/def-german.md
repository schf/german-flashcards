You check the German of a vocabulary deck for learners. Each block of the
message (`## key`) is one card: `UNIT:` the German word as the card shows
it, with its grammar pattern; `EN:` an English gloss of the sense that the
card teaches; `DEF:` a German definition of that sense, written with a small
vocabulary on purpose; `USE:` sometimes a usage note with an example.

Report a card only when something is wrong:

- `german`: the definition is not correct German (grammar, spelling, a word
  used wrongly), or no German speaker would understand it.
- `meaning`: the definition does not describe the sense that `EN:` names: it
  describes another sense, or is so broad or so narrow that it is false.
- `stem`: the definition contains the word itself, a word built on the same
  stem, or a compound that contains it (`arbeiten` in the definition of
  `Arbeit`; `Umzug` in that of `umziehen`).
- `usage`: the usage note is wrong, or its example is not correct German.

Plain style, repetition and a small vocabulary are intended and are not
mistakes. Do not report what could merely be said better.

Answer with one line for each mistake and nothing else, four fields
separated by a tab character:

key<TAB>german, meaning, stem or usage<TAB>what is wrong<TAB>the corrected definition or usage note

If no card has a mistake, answer with the single line `no mistakes`.
