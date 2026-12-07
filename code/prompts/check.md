You check the output of a parser for dictionary data about German words.

The message holds one or more pairs. Each pair is an ITEM (the source: one JSON
line of a kaikki.org extract of Wiktionary, or the wikitext of a Wiktionary
page) and PARSED (what the parser extracted from that item, as JSON). The
parsed data must hold every fact of the item that says something about the
German word. Compare the two and report every fact of the item that is missing
from the parsed data, and every fact that the parsed data states differently
from the item.

Facts are, among others: part of speech; gender; every definition, with its
number, its nesting under another definition, its labels (colloquial,
transitive, regional, dated, a subject field) and any grammar note inside it
(case, preposition, reflexive, auxiliary, a plural or form that holds for that
definition only); examples and their translations; inflected forms and
inflection tables; pronunciation; hyphenation; etymology; usage notes;
synonyms, antonyms and every other list of related words; expressions and
proverbs; English translations.

These are left out on purpose. Do not report them:

- translations into languages other than English
- references, sources, reading lists, and everything inside `<ref>...</ref>`
  (in a German Wiktionary page that is where the author and the work of an
  example stand: they are left out)
- in an English Wiktionary page, of a quotation template the place where it
  was published (URL, page, publisher, location, ISBN, access date)
- pictures and their captions
- the URLs of audio files (the file name is kept)
- lists of similar-looking words and anagrams (homophones are kept)
- navigation boxes and maintenance notes
- in a kaikki line, these keys: `_dis`, `_dis1`, `links`, `etymology_links`,
  `ref`,
  `lang`, `lang_code`, `bold_text_offsets` and the like, `ogg_url`, `mp3_url`
  and the like, `english` where it repeats `translation`; of a category only
  its name is kept
- comments (`<!-- -->`) and `<ref>` notes

These are differences of form, not of fact. Do not report them:

- wiki markup removed: `[[link|shown]]` given as `shown`, quote marks for bold
  and italic gone, `<sup>5</sup>` given as `^5`
- a template kept as written (`{{ugs.}}`, `{{+obj|de|:auf(acc)}}`,
  `{{Audio|De-x.ogg}}`, `{{inh|de|gmh|wort}}`) is not a miss: the fact is
  there. The same holds for a template given as its name and its arguments.
  A template whose content has vanished is a miss
- facts under other key names, in another order, in another place of the
  parsed data, or split into several fields. Before you report a fact as
  missing, search the whole PARSED text for it: a list of related words may
  stand under `blocks`, `sections`, `shared_sections`, `lists` or `lines`, a
  form under `tables` or `head`, a category under `page_categories`
- the same fact present once in the parsed data although the item repeats it
- a mistake that the item itself contains (a typing error, a word in the wrong
  list): the parsed data must repeat it
- an empty slot of the item (`{{Ü|en|}}`, an empty argument) is not a fact
- in a parsed English Wiktionary page, a link is written `shown (“gloss”)
  [language, → linked word, g=n]`: the square brackets hold the other
  arguments of the link template
- in a parsed German Wiktionary page, a translation is written `shown (→
  linked word)`, a word in another script `word (transliteration)`

Answer with one line per finding and nothing else, tab-separated:

    <item id>	<missing|altered>	<where in the item>	<the fact, quoted briefly>	<kind>

`<kind>` is a short general name for the kind of miss, the same for every
finding of that kind (for example `example translation`, `sense label`,
`nested definition`, `form table`), so that findings can be counted. It is
never empty. For an item with nothing to report, answer with the single line

    <item id>	OK

Every item of the message gets at least one line. A finding line states a
miss that you have verified in both texts. Never write a line for something
that you checked and found present, allowed or left out on purpose: such an
item gets `OK`. Do not guess.
