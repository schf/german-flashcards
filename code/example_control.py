#!/usr/bin/env python3
"""D13: a control of the German check of the examples.

Usage: example_control.py OUTDIR

Takes one message of the German check (40 cards, written by
code/example_checks.py) and writes three copies of it to OUTDIR, each with
four of its sentences replaced by a sentence with one mistake. The copies
are sent to the check as it runs (Opus 5.5, high effort, the prompt of
build/work/examples-german/system.md); the check passes the control when its
replies name the twelve cards below and no other card.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "build/work/examples-german/msgs/0040.txt"
# copy -> {card: (sentence with a mistake, the mistake)}
SEEDS = {
    "A": {
        "aufpassen | Verb | 2":
            ("Kannst du heute Abend für die Kinder *aufpassen*?",
             "pattern: the verb takes auf+A"),
        "Station | Substantiv | 2":
            ("An der nächsten *Station* steigen wir in den Bus um.",
             "meaning: the stop, where the card teaches the ward"),
        "passieren | Verb | 1":
            ("Was hat dir gestern *passiert*?",
             "form: the auxiliary is sein"),
        "Seife | Substantiv | 1":
            ("Wasch dir die Hände bei *Seife*!",
             "german: the preposition"),
    },
    "B": {
        "Koffer | Substantiv | 1":
            ("Ich packe heute Abend mein *Koffer*.",
             "german: the ending of the accusative"),
        "Platz | Substantiv | 4":
            ("Auf dem *Platz* spielen jeden Abend viele Kinder.",
             "meaning: the square, where the card teaches another sense"),
        "Herz | Substantiv | 1":
            ("Mein *Herz* sehr schnell schlägt.",
             "german: the order of the words"),
        "Zahnpasta | Substantiv | 1":
            ("Die *Zahnpasta* ist fasst leer.",
             "german: the spelling"),
    },
    "C": {
        "Brücke | Substantiv | 1":
            ("Wir gehen über der *Brücke* zum anderen Ufer.",
             "german: the case"),
        "umsteigen | Verb | 2":
            ("Viele Leute *steigen* jetzt auf das Fahrrad um.",
             "marks: the separated prefix is not marked"),
        "Haar | Substantiv | 1":
            ("Sie hat lange, schwarze *Haaren*.",
             "form: the plural"),
        "Taschentuch | Substantiv | 1":
            ("Hast du ein *Taschentuch* zu mir?",
             "german: the preposition"),
    },
}


def main(out):
    blocks = SOURCE.read_text().split("\n\n")
    out.mkdir(parents=True, exist_ok=True)
    for name, seeds in SEEDS.items():
        copy, done = [], 0
        for b in blocks:
            key = b.split("\n")[0][3:]
            if key in seeds:
                done += 1
                b = "\n".join("EX: " + seeds[key][0] if x.startswith("EX: ")
                              else x for x in b.split("\n"))
            copy.append(b)
        if done != len(seeds):
            sys.exit(f"copy {name}: {done} of {len(seeds)} cards found")
        (out / f"{name}.txt").write_text("\n\n".join(copy))
    print(len(SEEDS), "messages in", out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
