# SABLON

A geomancy toy for the Atari 2600. Tap some marks in the sand without counting them. Odd or even makes one dot or two, four rows of dots make a figure, and the figures add up until one is left: the Judge.

**[Play it in your browser](https://sablon-2600.retroverse.studio/)**, or [download the cartridge](https://sablon-2600.retroverse.studio/sablon.bin).

**Status, 2026-12-29:** it can be built and played, from the title to a whole reading. You poke sixteen rows of marks in the sand, and the console makes four figures of them, makes four more by stacking their rows, adds them up in pairs, shows the Judge and reads it. A QR code takes the reading to a phone. There is a [manual](MANUAL.md), and [a poster, a box and labels to print](https://sablon-2600.retroverse.studio/print.html). Its page plays it in a browser. There is [a book for beginners](https://sablon-2600.retroverse.studio/sablon-book.pdf) too, in 88 pages, for doing it with a stick or a pencil. See the [brief](BRIEF.md) for the plan and the [journal](JOURNAL.md) for how it goes.

## Building it

`make` builds `build/sablon.bin`, which needs dasm and Python. `make test` checks it, and needs Node for the report page. `make site` copies the cartridge to the page, and makes the things to print and the document pages. It is a 3E cartridge, and an emulator may have to be told so: `stella -bs 3E build/sablon.bin`.

## Playing it

In Stella the space bar is fire, and the arrow keys are the stick.

- **On the title.** Left and right choose who pokes the sand, you or the jerboa. Down is a page about how it works. Fire begins.
- **In the sand.** Tap fire to poke marks. Stop, and the row ends by itself after three quarters of a second, or at once if you push the stick down. Hold the stick to the right to have the console do the poking. If you chose the jerboa, one tap wakes it and it does the rest.
- **In the chart.** Fire stops it, and starts it again. The stick to the left goes back a step and to the right goes on a step, with the sum in words and white dots on the two rows it was made from. Hold it to go quickly. From the Judge, the stick to the left goes back into the sums.
- **The reading.** At the Judge, fire turns to the reading, a page for each of four figures, and fire or the stick to the right turns the pages. To the left turns back, as far as the chart. The last page has all of it, and an answer to your question.
- **What next?** Left and right choose: send it to a phone, read it again, look at the sums, or ask a new question. RESET goes back to the title at any time: F2 in Stella (Fn+F2 on a Mac laptop).

## The reading

| Place | Which figure | What it is about |
| --- | --- | --- |
| PAST | the right Witness | what is behind the question |
| NEXT | the left Witness | what is in front of it |
| JUDGE | the Judge | the answer |
| YOU | the Judge and your first figure, added | how it leaves you |

The first figure is the usual one to add, because in the old books it stands for whoever is asking. The cartridge shows that sum on a page before YOU. Some readers add another figure, picked for what the question is about.

**Send to my phone** draws a QR code. It opens [the report page](https://sablon-2600.retroverse.studio/report.html), which shows the whole chart, what each of the four figures usually means, and the answer. You can write down your question there, save the reading, print it, delete it, or keep an archive. You can also put in marks that you made on paper. No server gets it: the figures are in the part of the link after the #, and a browser keeps that part to itself. They are scrambled, so nobody reads them at a glance, but whoever has the link can open it.

The answer in a few words comes from an old rule about good and bad figures. A good Judge with good Witnesses is an easy yes. With bad ones it comes the hard way. A bad Judge with good Witnesses does not last. The words are in [`words/`](words/), and which figures count as good is in [`tools/shield.py`](tools/shield.py).

The sums are exact, and the console does them. The meanings belong to the tradition. It is for fun: there is no scientific evidence that it tells anybody anything, and nothing here predicts anything.

## The bigger one

[SABLON for the web](https://sablon.retroverse.studio/) lets you tap out the marks on the page of an old book, and opens this cartridge's readings too. It is [a project of its own](https://github.com/retroverse-studios/sablon).

## The family

SABLON is one of the Fortune Machines, with [NUMERON](https://github.com/retroverse-studios/numeron-2600), [ASTRON](https://github.com/retroverse-studios/astron-2600), [ARCANON](https://github.com/retroverse-studios/arcanon-2600), [HEXON](https://github.com/retroverse-studios/hexon-2600), [ESPERON](https://github.com/retroverse-studios/esperon-2600), [RUNON](https://github.com/retroverse-studios/runon-2600) and [BIORON](https://github.com/retroverse-studios/bioron-2600). All eight can be played.

## The page

`site/report.html` and `site/report/` are the page for readings, and `site/print.html` is the page of things to print. The manual, the journal and the other documents are made into pages from their markdown by the studio's landing-kit. `site/index.html` is written by hand.

## The book

`make book` writes `site/sablon-book.pdf`. The words are in `book/figures.txt` and `book/pages.py`, and the sand is drawn by `book/sand.py`. The names, the sums and the cartridge's readings come from `tools/` and `words/`, so the book and the cartridge cannot disagree. It stops if a page is too long, or if a sentence about the sums is no longer true. [`book/TO-CHECK.md`](book/TO-CHECK.md) lists what was left out for want of a good source.

## Who made this, and how

SABLON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

## Licence

The code and the cartridge are under the MIT licence ([`LICENSE`](LICENSE)). The words, pictures, documents and things to print are under CC BY-NC-SA 4.0 ([`LICENSE-DOCS`](LICENSE-DOCS)).
