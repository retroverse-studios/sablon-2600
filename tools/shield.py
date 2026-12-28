"""The shield, in whole numbers: what the cartridge must agree with.

A figure is four rows, top to bottom, of one dot or two. Here a row is 1 for one
dot (odd) and 0 for two (even), so adding two figures is the exclusive or of each
row. Sixteen bits, the four Mothers, decide everything else.
"""

# Top row to bottom row, 1 for one dot and 2 for two. The patterns were compared
# with two published lists on 2026-12-29: BRIEF.md, "Where the facts came from".
NAMES = {
    "1111": "THE ROAD", "2222": "THE PEOPLE", "1221": "THE PRISON", "2112": "THE MEETING",
    "2211": "GREAT FORTUNE", "1122": "LESSER FORTUNE", "2121": "GAIN", "1212": "LOSS",
    "1222": "JOY", "2221": "SORROW", "1211": "THE GIRL", "1121": "THE BOY",
    "2212": "WHITE", "2122": "RED", "2111": "THE DRAGON'S HEAD", "1112": "THE DRAGON'S TAIL",
}

# Where each figure is: its middle, in the 40 squares of the playfield, and its level.
# 0-3 the Mothers, right to left as the old charts have them, 4-7 the Daughters,
# 8-11 the Nieces, 12 and 13 the Witnesses, 14 the Judge.
MIDDLE = [37, 32, 27, 22, 17, 12, 7, 2, 34, 24, 14, 4, 29, 9, 19]
LEVEL = [0] * 8 + [1] * 4 + [2] * 2 + [3]
PARENTS = {c: (2 * (c - 8), 2 * (c - 8) + 1) for c in range(8, 15)}


def chart(mothers):
    """Fifteen figures, each a tuple of four 1s and 0s, from the four Mothers"""
    f = [tuple(m) for m in mothers]
    f += [tuple(m[r] for m in f[:4]) for r in range(4)]
    for c in range(8, 15):
        a, b = PARENTS[c]
        f.append(tuple(x ^ y for x, y in zip(f[a], f[b])))
    return f


def name(figure):
    return NAMES["".join("1" if r else "2" for r in figure)]


def judges():
    """Every Judge there can be: the figures with an even number of dots"""
    return [k for k in NAMES if sum(map(int, k)) % 2 == 0]


# The screen: 121 lines, the top one numbered 120. Levels are 31 lines apart and rows 7: six of dot and one dark.
LINES, STEP, ROW, DOT = 121, 31, 7, 6


def bottom(level, row):
    """The lowest line of a row of dots"""
    return LINES - DOT - level * STEP - row * ROW


def squares(figure, row_is_one):
    """Which squares of the playfield a row of this figure lights"""
    m = MIDDLE[figure]
    return [m] if row_is_one else [m - 1, m + 1]


# Fire, air, water, earth, from the top row down: the shade of each of a dot's six lines, the lowest first.
HUES = [0x40, 0x10, 0x90, 0xD0]
SHADE = [0x04, 0x06, 0x08, 0x0A, 0x0C, 0x0A]
FORK = 0xF4                     # the lines that join two figures to the one below


WHITE = 0x0C                    # and in the sand, the line under a finished figure


# The meaning of each, by the usual lists: 0 bad, 1 neutral, 2 good. The lists give some of them exceptions.
GOOD = {"GREAT FORTUNE", "LESSER FORTUNE", "GAIN", "JOY", "THE GIRL", "WHITE", "THE DRAGON'S HEAD"}
NEUTRAL = {"THE PEOPLE", "THE MEETING"}


def good(figure):
    return 2 if name(figure) in GOOD else 1 if name(figure) in NEUTRAL else 0


PLACES = ["PAST", "NEXT", "JUDGE", "YOU"]


def places(c):
    """The four figures that are read, from a whole chart: the right Witness, the left one, the Judge, and the sixteenth"""
    return [c[12], c[13], c[14], tuple(x ^ y for x, y in zip(c[0], c[14]))]


def answer(c):
    """The Judge and the two Witnesses, each BAD, NEUTRAL or MIXED, or GOOD"""
    both = good(c[12]) + good(c[13])
    return ["BAD", "NEUTRAL", "GOOD"][good(c[14])], "BAD" if both < 2 else "GOOD" if both > 2 else "MIXED"


# The large figure: 107 lines, four rows 26 apart, each dot 22 lines high and four squares wide.
BIGLINES, BIGSTEP, BIGDOT = 107, 26, 22
BIGLOW = [84 - BIGSTEP * r for r in range(4)]
BIGSQ = {1: [18], 0: [14, 22]}
SIDESQ = [{1: [5], 0: [3, 7]}, {1: [33], 0: [31, 35]}]      # and beside it, two squares wide, the two it is made from


def big_colours():
    out = [0] * BIGLINES
    for r in range(4):
        for i in range(BIGDOT):
            out[BIGLOW[r] + i] = HUES[r] | [4, 4, 6, 6, 6, 8, 8, 8, 8, 10, 10, 10, 10, 10, 12, 12, 12, 12, 14, 14, 12, 10][i]
    return out


def colours(line=FORK):
    out = [0] * LINES
    for level in range(4):
        for row in range(4):
            for i in range(DOT):
                out[bottom(level, row) + i] = HUES[row] | SHADE[i]
        if level < 3:
            for i in (2, 3):
                out[bottom(level, 3) - i] = line
    return out
