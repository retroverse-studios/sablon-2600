# SABLON for the Atari 2600. `make` builds the cartridge; `make test` checks it.
# The framework is the lab kit, copied into kit/: see kit/KIT.md.
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
KIT := kit
ROM := build/sablon.bin
GEN := build/gen
SRC := $(wildcard src/*.asm src/*.inc $(KIT)/src/*.inc)

all: $(ROM)

$(GEN)/font.inc: tools/font.py $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	python3 tools/font.py $@

$(GEN)/shield.inc: tools/data.py tools/shield.py tools/font.py tools/ink.py tools/qr.py words/readings.txt words/answers.txt
	@mkdir -p $(GEN)
	python3 tools/data.py $(GEN)

$(GEN)/title_say.inc: tools/title.py tools/data.py tools/font.py tools/ink.py
	@mkdir -p $(GEN)
	python3 tools/title.py $(GEN)

$(GEN)/how_pic.inc: tools/how.py tools/font.py tools/qr.py words/how.txt
	@mkdir -p $(GEN)
	python3 tools/how.py $@

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/shield.inc $(GEN)/title_say.inc $(GEN)/how_pic.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/sablon.lst -sbuild/sablon.sym
	@size=$$(wc -c < $@); if [ $$size -ne 32768 ]; then echo "FAIL: ROM is $$size bytes, not 32768"; exit 1; fi

# the words of the page that the QR code opens
site/report/data.js: tools/web_data.py tools/data.py tools/shield.py words/readings.txt words/answers.txt words/figures.txt
	python3 tools/web_data.py

test: $(ROM) site/report/data.js
	python3 $(KIT)/tools/vendor.py --check .
	python3 tests/test_shield.py
	node tests/test_report.mjs
	python3 tests/test_title.py
	python3 tests/test_how.py
	python3 tests/test_game.py

# The things to print, and the pages made from the documents. Needs Pillow, Node, pandoc, Chrome, pdftoppm and the
# studio's landing-kit beside this folder.
site: $(ROM) site/report/data.js
	cp $(ROM) site/sablon.bin
	node tests/test_report.mjs
	python3 tools/poster.py site/print
	python3 tools/compose_print.py site/print
	node ../landing-kit/pages.mjs
	node ../landing-kit/pages.mjs check

# The book for beginners. It takes about ten seconds. Needs numpy, fonttools and pypdf as well, and pdftotext.
book:
	python3 book/make.py

clean:
	rm -rf build

.PHONY: all test site book clean
.DELETE_ON_ERROR:
