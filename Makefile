# Developer shortcuts. Nothing here is needed to use testcard.
PYTHON ?= python3
RUN = PYTHONPATH=src $(PYTHON) -m testcard

.PHONY: test lint gallery docs check clean

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests

lint:
	ruff check src tests

# The images in the README and docs/patterns.md: SVG, drawn from the code
# like everything else (tests/test_gallery.py checks they are current).
gallery:
	rm -f docs/gallery/*.svg
	$(RUN) all -s 480x270 -f svg --name '{pattern}.{format}' -o docs/gallery
	$(RUN) all -s 320x180 --columns 8 --contact-sheet docs/contact-sheet.svg

docs:
	$(RUN) --markdown > docs/patterns.md

check: lint test

clean:
	rm -rf build dist src/*.egg-info result
	find . -name __pycache__ -prune -exec rm -rf {} +
