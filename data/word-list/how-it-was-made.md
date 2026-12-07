# How the word list was made

This file outlines how the word list, `word-list.tsv`, was made, for anyone who
wants to build a similar one. Its licence and its sources are in `LICENSE` and
`ATTRIBUTION.md`, at the base of the repository.

The list holds 3,213 German base forms in learning order, for working-age adults
who have moved to Germany, from the first weeks up to about B1 and the
naturalisation test. It started from the vocabulary of *Deutsch im Blick* (2nd
ed., 2017, Zsuzsanna Abrams, COERLL, The University of Texas at Austin, CC BY
4.0). Most steps were done with Claude Opus 5.5.

## 1. Words taken from the course

1.1. The book was converted to text with its structure kept: chapter and
activity headings, and the vocabulary lists as tables. Some lists are
four-column tables, read column by column.

1.2. A model read one whole chapter at a time and recorded each word at the
first place where a task makes the learner use it: answer, fill in, choose,
write or say it. A word that only appears in a text a task is built on (a
reading, a dialogue, a song) did not count there. Function words counted. Every
entry of the chapter's vocabulary lists got a row.

1.3. A script checked that every recorded form stands at the place given, and
that every vocabulary-list entry was recorded. Each word was reduced to its base
form and kept at its first occurrence. This gave 4,212 base forms in book order.

## 2. Adaptation to the audience

2.1. What an adult in Germany does not need was removed:

- university and student life;
- pronunciation and alphabet drill words (`Xylofon`, `Teichfisch`);
- exercise language with no use outside the book (`Wortigel`);
- words tied to one reading text (fairy tales, legends, one city's sights);
- niche words;
- redundant forms: feminine `-in` nouns whose masculine is present (a later step
  can make them), nouns that only name the act of a verb (`Schwimmen`), number
  compounds, variants and synonyms.

The exercise language of German exams (`ankreuzen`, `ergänzen`) and the history
needed for the naturalisation test were kept. About a third of the course words
went.

2.2. The cuts were read again against open frequency data (`wordfreq`, CC BY-SA
4.0), looking at every common word that had been cut. Some came back (`Kampf`,
`Kamera`).

## 3. Words the course does not teach

3.1. Missing words were sought by hand, area by area: closed word classes
(connectors, time words, prepositions); daily life (registration, residence,
renting, bins, banking, work and pay, health insurance, daycare and school,
emergencies, transport); the naturalisation test (`Grundgesetz`, `Bundesrat`,
the federal states); countries and languages of origin.

3.2. Frequency data served only to find candidates, never to place a word.

3.3. The Goethe-Institut word lists are not openly licensed, so the list was
compared with them in a way that copied nothing: a separate agent made the
comparison and returned only a short alphabetical sample of missing words, with
no levels and no order.

3.4. Names that change were checked: the benefit has been `Grundsicherung` since
July 2026, not `Bürgergeld`.

About 485 words were added in all.

## 4. Order: a spiral

4.1. Every word got a stage and a situation.

- Stages: first weeks; everyday life; independence (work, authorities, the
  tests); extension.
- Sixteen situations, always in this order: greetings and basics; numbers and
  time; language, origin and the language course; family, people and feelings;
  authorities and documents; housing; food; shopping, money and clothes;
  transport and town; health and emergencies; work; school and training; free
  time and holidays; phone, computer and media; nature and weather; society,
  politics and history.

4.2. The list is sorted by stage, then by situation, then by the course order.
Every situation thus comes back once per stage, at a higher level each time.

4.3. Each added word stands right after a related word (`Kasse` after
`bezahlen`). Words that name no subject got a situation by meaning: connectors
and particles went to the language course, beside the grammar terms; time and
quantity words to numbers; place words to transport; opinion words to people.

4.4. Inside a block, a simple word comes before its compound (`Woche` before
`Wochenende`), and closed sets (months, ordinals) stand in natural order.

## 5. Words for definitions

5.1. The list is meant to define a larger list in simple German, so it needs the
words definitions are made of: classes (`Tier`, `Gerät`, `Behälter`), materials
(`Holz`, `Metall`, `Stoff`), shape and properties (`rund`, `hart`, `nass`),
senses, measures (`Länge`, `messen`), purpose and cause (`Zweck`, `Ursache`),
processes and states. The missing ones were added where a learner meets them
anyway: materials with the furniture, `hart` and `weich` with food.

5.2. This was tested before any definition was written. For a few hundred random
words beyond the list, only the class and two to four features were written
down, and the feature words the list lacked were counted: 8.6 % at first, 3.4 %
after the fixes, mostly rare words.

5.3. About 55 grammar terms (`Dativ`, `Nebensatz`, `Konjunktiv`) stand in the
language-course situation, for later grammar cards.

## 6. Blind test

6.1. Readers that knew nothing about the list were given it bare and asked what
it is and how it was likely made, with the unedited list as a control. On the
control they found exactly where words had been inserted. On early drafts of
this list they found traces too: general words under a topic that did not fit
them, sets in alphabetical batches, incomplete sets. These were fixed and the
list tested again.

6.2. In the final test the open question found no trace of editing. The spiral
itself stays visible, on purpose.

## 7. Limits

7.1. Every cut, stage and situation is one model's judgment, checked by hand and
by the blind test only. No learner data was used.

7.2. Inside a block the order is the course's own, with its alphabetical runs.

7.3. Left to later steps: articles, plurals and other grammar information;
feminine forms; words with several senses (`Bank`, `Gericht`).

7.4. Known gaps: `Huhn`, `Pfeffer`, `Mikrowelle`, `Matratze`, `Flur`, and the
nationality nouns of the main countries of origin.
