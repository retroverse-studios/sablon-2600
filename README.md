# SABLON

A geomancy toy for the Atari 2600. Tap some marks in the sand without counting them. Odd or even makes one dot or two, four rows of dots make a figure, and the figures add up until one is left: the Judge.

**[Its page](https://sablon-2600.retroverse.studio/)**, where the machine is still under a dust sheet.

**Status, 2026-12-29:** it can be built and played as far as the Judge. You poke sixteen rows of marks in the sand, and the console makes four figures of them, makes four more by stacking their rows, adds them up in pairs and shows the Judge. The readings are still to come. See the [brief](BRIEF.md) for the plan and the [journal](JOURNAL.md) for how it goes.

## Building it

`make` builds `build/sablon.bin`, which needs dasm and Python. `make test` checks it. It is a 3E cartridge, and an emulator may have to be told so: `stella -bs 3E build/sablon.bin`.

## Playing it

In Stella the space bar is fire, and the arrow keys are the stick.

- **In the sand.** Tap fire to poke marks. Stop, and the row ends by itself after three quarters of a second, or at once if you push the stick down. Hold the stick to the right to have the console do the poking.
- **In the chart.** Fire stops it, and starts it again. The stick to the left goes back a step and to the right goes on a step, with the sum in words and white dots on the two rows it was made from. Hold it to go quickly. From the Judge, the stick to the left goes back into the sums.
- **At the Judge.** Fire begins again, and so does RESET at any time: F2 in Stella (Fn+F2 on a Mac laptop).

The sums are exact, and the console does them. The meanings belong to the tradition. It is for fun: there is no scientific evidence that it tells anybody anything, and nothing here predicts anything.

## The family

SABLON is one of the Fortune Machines, with [NUMERON](https://github.com/retroverse-studios/numeron-2600), [ASTRON](https://github.com/retroverse-studios/astron-2600), [ARCANON](https://github.com/retroverse-studios/arcanon-2600), [HEXON](https://github.com/retroverse-studios/hexon-2600) and [ESPERON](https://github.com/retroverse-studios/esperon-2600), which can be played now. [RUNON](https://github.com/retroverse-studios/runon-2600) and [BIORON](https://github.com/retroverse-studios/bioron-2600) are planned with it.

## The page

`site/` is the page. It is written by `tools/soon.py` in [fortune-machines](https://github.com/retroverse-studios/fortune-machines), so change it there.

## Who made this, and how

SABLON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

## Licence

MIT. See [`LICENSE`](LICENSE).
