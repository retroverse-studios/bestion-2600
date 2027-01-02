# BESTION for the Atari 2600. `make` builds the cartridge; `make test` checks
# it. The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := bestion
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc $(KIT)/src/*.inc)

all: $(ROM)

$(GEN)/font.inc: tools/font.py $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) tools/font.py $@
$(GEN)/words.inc: tools/data.py tools/beasts.py tools/font.py tools/model.py tools/ink.py tools/newyears.txt words/beasts.txt words/two.txt
	@mkdir -p $(GEN)
	$(PY) tools/data.py $(GEN)

$(GEN)/title_say.inc: tools/title.py tools/data.py tools/font.py tools/ink.py
	@mkdir -p $(GEN)
	$(PY) tools/title.py $(GEN)
$(GEN)/how_pic.inc: tools/how.py tools/qr.py tools/font.py words/how.txt
	@mkdir -p $(GEN)
	$(PY) tools/how.py $@

$(GEN)/qr_base.inc: tools/qr.py
	@mkdir -p $(GEN)
	$(PY) tools/qr.py $(GEN)

$(ROM): $(SRC) $(GEN)/qr_base.inc $(GEN)/font.inc $(GEN)/words.inc $(GEN)/title_say.inc $(GEN)/how_pic.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 65536 ]; then echo "FAIL: ROM is $$size bytes, not 65536"; exit 1; fi

# `make -j2 test` runs the two small ones together, and then the big one, which uses every processor by itself.
TESTS := how title game
DATA := site/report/data.js
$(DATA): tools/web_data.py tools/model.py tools/qr.py tools/beasts.py tools/newyears.txt words/beasts.txt words/two.txt
	$(PY) tools/web_data.py $@
test: $(TESTS:%=test-%) test-report
	$(PY) $(KIT)/tools/vendor.py --check .
	$(PY) tools/manual.py --check
test-game: | test-how test-title
$(TESTS:%=test-%): test-%: $(ROM)
	$(PY) tests/test_$*.py

# The web page's readings. Needs Node.
test-report: $(ROM) $(DATA)
	node tests/test_report.mjs

# The copy that Switchbox plays. Test first, and commit it.
site/$(NAME).bin: $(ROM)
	cp $< $@
site: site/$(NAME).bin $(DATA)

# The manual and the other documents as pages, and the manual's PDF. Needs Node, pandoc, Chrome and the studio's landing-kit beside this folder.
pages:
	$(PY) tools/manual.py
	node ../landing-kit/pages.mjs
	node ../landing-kit/pages.mjs check

# The book for beginners. It takes about five seconds. Needs Chrome, pypdf, pdftotext, pdftoppm and a Chinese font.
book:
	$(PY) book/make.py

# The box, the labels and the poster. It takes about five seconds. Needs Pillow, Chrome, pdftotext, pdftoppm, macOS's Futura and a Chinese font.
print:
	$(PY) tools/compose_print.py site/print
	$(PY) tools/poster.py site/print

.PHONY: all site pages book print test test-report $(TESTS:%=test-%)
.DELETE_ON_ERROR:
