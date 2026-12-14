# `make` builds the deck and checks it; python3 alone is needed.
# Every cache goes to .venv/cache: bytecode and black by the two variables
# below, ruff and mypy by pyproject.toml. mdformat keeps none.

PYTHON ?= python3
VENV := .venv/bin
export PYTHONPYCACHEPREFIX := $(CURDIR)/.venv/cache/pycache
export BLACK_CACHE_DIR := $(CURDIR)/.venv/cache/black
# the Markdown files of the project
MARKDOWN := README.md ATTRIBUTION.md docs data/word-list

.PHONY: deck review venv venv-anki lint format import-test

deck:
	$(PYTHON) code/notes.py
	$(PYTHON) code/deck.py
	$(PYTHON) code/check.py

review: deck
	$(PYTHON) code/review.py

venv:
	$(PYTHON) -m venv .venv
	$(VENV)/pip install --quiet --group dev

venv-anki: venv
	$(VENV)/pip install --quiet --group anki

lint:
	$(VENV)/black --check code
	$(VENV)/ruff check code
	$(VENV)/mypy
	$(VENV)/mdformat --check $(MARKDOWN)

format:
	$(VENV)/black code
	$(VENV)/ruff check --fix code
	$(VENV)/mdformat $(MARKDOWN)

# OLD=path/to/an-earlier-release.apkg also imports the deck over that one
import-test: deck
	$(VENV)/python code/check.py import $(OLD)
