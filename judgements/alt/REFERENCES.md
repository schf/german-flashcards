# References behind the check of the alternative source

The senses, patterns and forms in this folder were written by workers
without a dictionary (plan D6). They were then checked against the
references below. A reference is used to compare and to name candidates; no
text of a reference stands in the deck. All files were fetched on
13 December 2026 (the OpenThesaurus dump on 12 December) and lie under
`build/reference/`, each in a folder of its own; `code/reference.py` turns
them into tables.

| Reference | Address | Licence | Table | Used for |
|---|---|---|---|---|
| Word lists of the Goethe-Institut for the examinations A1, A2 and B1 (PDF) | `https://www.goethe.de/pro/relaunch/prf/de/A1_SD1_Wortliste_02.pdf`, `.../Goethe-Zertifikat_A2_Wortliste.pdf`, `.../Goethe-Zertifikat_B1_Wortliste.pdf` | copyright of the Goethe-Institut; offered for download | `goethe.tsv`, 2,852 rows | article and plural of nouns, principal parts and auxiliary of verbs; whether a noun is given as singular only; whether a sense has an example of its own |
| Ding, the German-English dictionary of TU Chemnitz, as packaged by Debian (`trans-de-en` 1.9-10) | `https://deb.debian.org/debian/pool/main/d/ding/trans-de-en_1.9-10_all.deb` | GPL, version 2 or later | `ding.tsv`, 1,838 rows | gender and plural of nouns, principal parts and auxiliary of verbs |
| E-VALBU, the valency dictionary of the Leibniz-Institut für Deutsche Sprache (grammis, "Wörterbuch zur Verbvalenz") | `https://grammis.ids-mannheim.de/verbvalenz` | not stated on the pages fetched | `evalbu.tsv`, 2,959 rows; 2,989 pages, one request every two seconds | principal parts and auxiliary of verbs; the readings of a verb beside its patterns (461 of the 677 entries of the dictionary belong to 388 verbs of the final senses; 385 of them are among the 560 verbs of the deck) |
| OpenThesaurus, text version | `https://www.openthesaurus.de/export/OpenThesaurus-Textversion.zip` | LGPL 2.1 or CC BY-SA 4.0, at the user's choice | `openthesaurus.tsv`, 3,404 pairs | pairs of lemmas of the deck that stand in one set of synonyms: candidates, which a worker and then the reader decide |
| Wiktionary, German and English edition (the reference of spec S9, plan D2 to D5) | see `docs/PLAN.md`, D2 | CC BY-SA 4.0 | `build/lexical-units.tsv`, `build/forms.tsv` | the paradigms of a lemma beside the forms of the drafts (`forms-status.tsv`, `forms-vs-wiktionary.tsv`, `wiktionary-flags.tsv`) |

Not used: dwds.de, duden.de, corpora.uni-leipzig.de, korrekturen.de and
ftp.tu-chemnitz.de. Their `robots.txt` shuts out the automated clients of AI
companies.

How a reference enters a decision:

- `forms-status.tsv` puts every value of the two drafts of the forms beside
  what Wiktionary holds (`code/alt_check.py forms`), in the last column.
  What the other references hold decided the state of a value with it and is
  not kept in the repository.
- The reader read every word with these states and wrote the decisions to
  `fixes.tsv`; the note of a row names the reference it rests on.
- The basis of a value in `forms-checked.tsv` is the state it had
  (`confirmed`, `unconfirmed`, `conflict`, `settled`), or `reader` where a
  row of `fixes.tsv` set it. The values with the basis `missing` or `open`
  belong to properties that no card shows (how an adjective is used, whether
  it declines).
