PYTHON ?= python3
XELATEX ?= xelatex
PANDOC ?= pandoc
GIMP ?= gimp
SITE := bible
PDF_DIR := build/pdf
DICTIONARIES := phrases.dict words.dict
ILLUSTRATIONS := $(wildcard *.xcf)
IMAGES := $(ILLUSTRATIONS:%.xcf=build/images/%.png)

.DELETE_ON_ERROR:
.PHONY: all site web rawhtml pdf clean test
all: site
site web rawhtml: $(SITE)/index.html
pdf: $(PDF_DIR)/bible.pdf

bible.pkl dictionaries.pkl &: PerformTranslation.py PolariBible.py kjv12.txt $(DICTIONARIES)
	$(PYTHON) PerformTranslation.py $(if $(JOBS),--jobs $(JOBS))

# Export in one GIMP invocation. Remove existing outputs before running so that
# a batch error cannot leave behind a mixture of old and newly exported images.
$(IMAGES) &: $(ILLUSTRATIONS) build_tools/export-illustrations.scm
	mkdir -p build/images
	rm -f $(IMAGES)
	$(GIMP) --new-instance --no-interface --batch-interpreter=plug-in-script-fu-eval \
		-b '(load "build_tools/export-illustrations.scm")' -b '(gimp-quit 0)'
	@for image in $(IMAGES); do test -s "$$image" || exit 1; done

$(PDF_DIR)/bible.tex: bible.pkl dictionaries.pkl $(IMAGES) introduction.txt \
		PickleToLaTeX.py CreateIntroductionTex.py GetBuildInfo.py PolariBible.py
	mkdir -p $(PDF_DIR)
	cp introduction.txt dictionaries.pkl $(IMAGES) $(PDF_DIR)/
	cd $(PDF_DIR) && $(PYTHON) ../../CreateIntroductionTex.py
	cd $(PDF_DIR) && $(PYTHON) ../../GetBuildInfo.py
	cd $(PDF_DIR) && $(PYTHON) ../../PickleToLaTeX.py ../../bible.pkl

$(PDF_DIR)/bible.pdf: $(PDF_DIR)/bible.tex
	cd $(PDF_DIR) && $(XELATEX) -halt-on-error -interaction=nonstopmode bible.tex
	cd $(PDF_DIR) && $(XELATEX) -halt-on-error -interaction=nonstopmode bible.tex

# Retain the optional EPUB target for readers who build it locally.
bible.epub: $(PDF_DIR)/bible.tex
	cd $(PDF_DIR) && $(PANDOC) --toc-depth=2 -o ../../$@ bible.tex

$(SITE)/index.html: bible.pkl dictionaries.pkl $(PDF_DIR)/bible.pdf $(IMAGES) \
		BuildWebsite.py introduction.txt site/style.css site/reader.js
	$(PYTHON) BuildWebsite.py

test:
	$(PYTHON) -m unittest discover -s tests

clean:
	rm -rf build $(SITE)
	rm -f bible.pkl dictionaries.pkl bible.epub
