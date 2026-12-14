"""The paths of the project, and the reading and writing of its tables.

A table is a text file with one row per line and a tab between two columns;
its first line names the columns. No value holds a tab or a line break, and
none is quoted.
"""

import csv
from collections.abc import Iterable, Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "tables"
BUILD = ROOT / "build"
WORD_LIST = ROOT / "data/word-list/word-list.tsv"
LOCKED = ROOT / "data/numbering/numbering.tsv"
WAITING = ROOT / ".work/incoming/numbering/numbering.tsv"

Row = dict[str, str]


def read(path: Path) -> list[Row]:
    """The rows of a table."""
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def write(path: Path, head: Sequence[str], rows: Iterable[Sequence[str]]) -> None:
    """Write a table with the columns `head`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(head) + "\n")
        for row in rows:
            f.write("\t".join(row) + "\n")
