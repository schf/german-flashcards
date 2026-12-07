#!/usr/bin/env python3
"""D3.5: the words that a strong model names from its own knowledge as
belonging on the closed list (their forms differ by sense, or vary), whatever
the data shows. Named by Claude Fable 5.2 on 2026-12-06, unchecked. Only the
candidates that are in the word list are kept; `in_data` says whether the
entries already put the word on the list (build/closed-list.tsv).
Writes build/closed-list-knowledge.tsv."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"

K = {
 "gender": """See Band Leiter Kiefer Steuer Teil Gehalt Schild Tor Joghurt
  Liter Meter Keks Gummi Virus Laptop Blog Radio Cola Bonbon E-Mail Kaugummi
  Ketchup Prospekt Erbe Verdienst Moment Golf Heide Mark Mast Tau Bund Bauer
  Flur Harz Laster Pony Kristall Maß Marsch Curry Gelee Spray Event Paprika
  Sakko Filter Gulasch Yoga Silvester Bereich Dschungel Knäuel Poster App
  SMS Single Otter Mangel Koppel Wehr Service Ekel Militär Gefallen Junge
  Morgen Stift Lama Kiwi Biotop Kondom Modem Radar Raster Viadukt Zepter
  Barock Pyjama Katheder Sims Zubehör Break Limit Match Level Fakt Nutella
  Kompromiss""",
 "plural": """Wort Bank Mutter Strauß Band Mann Block Park Balkon Ballon Stock
  Bogen Wagen Laden Kasten Lager Tuch Rat Thema Komma Pizza Konto Risiko
  Visum Atlas Globus Kaktus Saldo Espresso Cello Tempo Lexikon Mal Licht
  Ding Land Ort Bau Druck Sau Schild Tor Gesicht Hahn Schal Test Lift
  Karussell Parfüm Aroma Motor Ski Monitor General Kran Kragen Magen Index
  Kodex Klima Schema Trauma Solo Etikett Jackett Kotelett Denkmal Muttermal
  Bund Dorn Faden Effekt Wasser Mund Bösewicht Onkel Kumpel Mädel Kerl Junge
  Karton Waggon Krokus Scheit Pastor Otter Bauer Sporn See Stück Fräulein
  Tropf Datum Mineral Bonus Kabarett Klosett""",
 "auxiliary": """fahren fliegen laufen schwimmen reiten ziehen treten stoßen
  brechen reißen biegen stehen sitzen liegen tanzen rudern segeln starten
  landen joggen trocknen heilen schmelzen zerbrechen abbrechen verderben
  frieren einziehen ausziehen umziehen folgen stürzen rollen tropfen
  schießen spritzen tauen surfen paddeln tauchen bummeln flattern verbrennen
  wechseln einbrechen ausbrechen abfahren anfahren ausschlagen abziehen
  irren altern rosten faulen reifen angehen abbiegen jagen eilen gären
  passieren""",
 "conjugation or prefix": """hängen erschrecken wenden senden wiegen schaffen
  bewegen schleifen weichen backen hauen saugen melken winken stecken
  glimmen spalten salzen quellen schwellen schmelzen löschen pflegen
  schallen sieden triefen weben gären scheren mahlen wachsen übersetzen
  umfahren durchbrechen überziehen unterstellen umgehen überlegen
  umschreiben übertreten wiederholen durchschauen umstellen übergehen""",
 "comparative": """gesund nass glatt schmal blass fromm krumm karg rot bang""",
}


def main():
    words = {r["word"] for r in csv.DictReader(
        open(ROOT / "data/word-list/word-list.tsv"), delimiter="\t")}
    data = {}
    for r in csv.DictReader(open(BUILD / "closed-list.tsv"), delimiter="\t"):
        if r["pos"] not in ("name", "Nachname", "Toponym", "Vorname",
                            "Eigenname"):
            data.setdefault(r["lemma"], set()).update(r["varies"].split(","))
    rows = []
    for kind, text in K.items():
        for w in sorted(set(text.split())):
            if w in words:
                rows.append((w, kind, ",".join(sorted(data.get(w, []))) or "-"))
    with open(BUILD / "closed-list-knowledge.tsv", "w") as f:
        f.write("word\tkind\tin_data\n")
        for r in sorted(rows):
            f.write("\t".join(r) + "\n")
    named = {r[0] for r in rows}
    new = {r[0] for r in rows if r[2] == "-"}
    print("named and in the word list:", len(named), "; not on the list by "
          "data:", len(new), "; on the list by data:", len(named - new))
    print("data list, names left out:", len(data), "; union:",
          len(set(data) | named))
    print(" ".join(sorted(new)))


if __name__ == "__main__":
    main()
