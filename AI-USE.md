# How AI was used

SABLON is made with the help of generative AI models. This page says what they did, what I did, and how the work is checked. It covers the work up to 2026-12-29: a brief, a page that plays the cartridge, the cartridge from the title to the reading, the manual, a book for beginners, and the things to print.

## What generative AI models did

- **The brief.** Looked up the history, suggested the name and how it could work on the console, and wrote [`BRIEF.md`](BRIEF.md).
- **The cartridge so far.** Wrote the program, the tables, the 56 readings and other words on the screen, the sounds and the tests. Drew the title picture, the jerboa on its dune, as shapes in a program.
- **The QR code and the page it opens.** Wrote the program that draws the code, which came from the other Fortune Machines, and the report page with its words and its tests.
- **The manual.** Looked up the history and wrote it.
- **The book for beginners.** Looked up more of the history, wrote the words, and wrote the program that lays out its pages, draws the charts and draws the sand. No image model was used for it.
- **The box, the labels and the poster.** An image model painted the picture for the box and the labels, and [`art/README.md`](art/README.md) has the words it was given. A language model wrote those words, picked the picture from 20, and wrote the programs that do the lettering and draw the poster.
- **The trailer.** Wrote the words and the program that plays the cartridge for it. An image model painted its three pictures, and [`art/README.md`](art/README.md) has the words. Other models made the voice and the music. It was made with [Trailerwright](https://github.com/retroverse-studios/trailerwright).
- **The front page.** Wrote the words, the HTML, the styles and the script. An image model painted the cabinet and the dust sheets, from descriptions that a language model wrote.
- **The documents.** Wrote the README, the journal and this page.

## What I did

I asked what could follow NUMERON, ASTRON and ARCANON. When this one was suggested I asked for a brief, and I agreed to the name. I asked for every one to work on the Atari 2600. I chose this one to be built next, from three that were waiting. I tried the first chart, found it too fast, and suggested that fire should stop it and the stick go back and forward. I asked for a line between the figures in the sand, and I saw that the words about the second four figures were wrong. I asked why the Judge is added to the first figure, why it all goes from right to left, and for the history to be in the manual. I asked for the box art, the label and the poster, and said that the dust sheet on its page could come off. I asked for a book for beginners.

I have followed the Atari 2600 scene for years and I am not an expert on this machine. The people who worked out how to program it are.

## The song

*Marks in the Sand*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the cartridge's manual, its readings and README, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

The cartridge is built with [dasm](https://dasm-assembler.github.io/), on the 3E way of switching memory, which other people designed. On the page it runs in [6502.ts](https://github.com/6502ts/6502.ts), an emulator by Christian Speckner. The fonts on the page are Limelight, by Eben Sorkin, and Alegreya Sans, by Juan Pablo del Peral. Geomancy came to Europe from the Arab world, where it is *ʿilm al-raml*, the science of the sand. The brief lists where the facts came from.

## How the work is checked

- I play every game in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. This one is still being built. I plan to try it on an UnoCart and a Wi-Fi cartridge too.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- One program works out all 65,536 charts and finds that only eight figures can be the Judge, each from 8,192 charts. Another plays the cartridge by its joystick. It pokes chosen numbers of marks, stops the chart and steps back and forward in it, and compares the figures, every line of the picture and the words with the rules. It turns the pages of the reading, and sees all 56 readings and all nine answers. It also checks that every frame is 262 lines long. Two more compare the title and the page about how it works with their drawings, dot by dot.
- The QR code is compared square by square with one made by a second program, and a free decoder read it from a picture of the screen. The report page is compared with the cartridge's rules on 3,000 readings.
- The book is made from the same lists and sums as the cartridge. It is not made if a page is too long, if a sentence is missing from it, or if one of the numbers in it is wrong: every chart was tried for those. [`book/TO-CHECK.md`](book/TO-CHECK.md) lists what was left out because no good source was found.
- A program opened the pages at four screen sizes and looked for errors. It switched the cartridge on there and had a whole reading, with the page's own buttons, from the title to the QR code and back.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/sablon-2600/issues) or send a pull request.

## The project history

Commits that a model helped with carry a `Co-Authored-By` line. So far that is all of them.
