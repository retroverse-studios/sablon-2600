# SABLON

A geomancy toy for the Atari 2600. Tap some marks in the sand without counting them. Odd or even makes one dot or two, four rows of dots make a figure, and the figures add up until one is left: the Judge.

**[Its page](https://sablon-2600.retroverse.studio/)**, where the machine is still under a dust sheet.

**Status, 2026-12-29:** the first screen can be built and played. Fire makes four figures of dots, and the console turns them, adds them up in pairs and shows the Judge. The marks in the sand and the readings are still to come. See the [brief](BRIEF.md) for the plan and the [journal](JOURNAL.md) for how it goes.

## Building it

`make` builds `build/sablon.bin`, which needs dasm and Python. `make test` checks it. It is a 3E cartridge, and an emulator may have to be told so: `stella -bs 3E build/sablon.bin`. The space bar is fire: it begins a chart, and pressed again it hurries it. F2 is RESET (Fn+F2 on a Mac laptop).

The sums are exact, and the console does them. The meanings belong to the tradition. It is for fun: there is no scientific evidence that it tells anybody anything, and nothing here predicts anything.

## The family

SABLON is one of the Fortune Machines, with [NUMERON](https://github.com/retroverse-studios/numeron-2600), [ASTRON](https://github.com/retroverse-studios/astron-2600), [ARCANON](https://github.com/retroverse-studios/arcanon-2600), [HEXON](https://github.com/retroverse-studios/hexon-2600) and [ESPERON](https://github.com/retroverse-studios/esperon-2600), which can be played now. [RUNON](https://github.com/retroverse-studios/runon-2600) and [BIORON](https://github.com/retroverse-studios/bioron-2600) are planned with it.

## The page

`site/` is the page. It is written by `tools/soon.py` in [fortune-machines](https://github.com/retroverse-studios/fortune-machines), so change it there.

## Who made this, and how

SABLON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

## Licence

MIT. See [`LICENSE`](LICENSE).
