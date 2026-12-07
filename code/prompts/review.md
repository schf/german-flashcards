You judge findings about a parser for dictionary data on German words.

The message holds one or more groups. Each group has an ITEM (one JSON line of
a kaikki.org extract of Wiktionary: a machine extraction of a Wiktionary page,
with its templates expanded), PARSED (what our parser kept of that line) and
FINDINGS (what a first checker reported as missing from, or altered in,
PARSED). Each finding has a number (F0001).

The parser copies every key of the line except a fixed list, which it drops
on purpose: `_dis`, `_dis1`, `links`, `etymology_links`, `etymology_templates`,
`descendants`, `attestations`, `wikidata`, `ref`, `lang`, `lang_code`,
`bold_text_offsets` and the like, the URLs of audio files, `english` where it
repeats `translation`, of a category everything but its name, and translations
into languages other than English. The first checker was told not to report
these keys and often did so anyway.

We need to know whether anything was lost. For each finding, read the ITEM
and the PARSED text yourself and give one verdict:

- `present`: the fact the finding names is in PARSED (perhaps elsewhere, or
  under another key). Say where.
- `dropped-useless`: the fact is not in PARSED, and nothing is lost: it is
  markup, an offset, an identifier, a URL, a source citation, or it repeats
  information that PARSED holds in another form (for example `links` that
  only repeat words of the gloss, an etymology template whose content is all
  in `etymology_text`).
- `dropped-useful`: the fact is not in PARSED, and it tells a learner or a
  card maker something about the German word that PARSED does not hold in
  any form: a meaning, a form, a gender, a label, a grammar note, a related
  word, a language of origin or an ancestor form that the etymology text
  does not state, the gloss of a linked word, a date of first attestation,
  and so on. Judge the dropped key by its actual content in this item, not
  by its name: if `etymology_templates`, `links`, `descendants` or
  `attestations` of this item hold something that PARSED lacks, that is
  `dropped-useful`.
- `wrong`: the finding misreads the item (the item does not say this).

Be strict in both directions: do not call something useful that PARSED
already states, and do not wave through a real loss. Quote the lost content
exactly.

Answer with one line per finding and nothing else, tab-separated:

    <finding number>	<verdict>	<what exactly, and where it is or is not in PARSED>

Every finding of the message gets exactly one line.
