"""Write what the cartridge needs from shield.py: python3 tools/data.py OUTDIR"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qr                       # noqa: E402
import shield as S              # noqa: E402
from font import cells          # noqa: E402
from ink import TELLS, ink             # noqa: E402

BIT = lambda x: ([0x10 << x, 0] if x < 4 else [0x80 >> (x - 4), 1] if x < 12 else [1 << (x - 12), 2])


def square(x):
    """A playfield square 0 to 39: its bit, and which of the six bytes of a line it is in"""
    bit, byte = BIT(x % 20)
    return bit, byte + 3 * (x // 20)


# White tells you something, and it is the upper line. Yellow is what the stick and fire do, and it is the lower one.
LOOK, STEP = "FIRE: STOP AND LOOK", "FIRE: GO ON  STICK: STEP"
SAY = {
    "ASK": ("ASK A YES OR NO QUESTION", "FIRE: POKE SOME MARKS"),
    "WAKE": ("ASK A YES OR NO QUESTION", "FIRE: WAKE THE JERBOA"),     # after ASK: the same, if the jerboa is to do it
    "POKE": ("STOP, AND THE ROW ENDS", "FIRE: POKE SOME MARKS"),     # after a row, the upper line is counted()
    "WOKEN": ("NOBODY IS COUNTING.", "THE JERBOA HAS IT NOW."),       # and after POKE. There is nothing to do
    "SAND": ("YOUR FOUR FIGURES", LOOK),
    "STACK": ("REDS, RIGHT ON TOP", LOOK),       # a Daughter: the same row of all four Mothers
    "STACK1": ("YELLOWS, RIGHT ON TOP", LOOK),
    "STACK2": ("BLUES, RIGHT ON TOP", LOOK),
    "STACK3": ("GREENS, RIGHT ON TOP", LOOK),
    "ADD": ("ADD PAIRS: ODD 1, EVEN 2", LOOK),
    "PAUSE": ("PAUSED.", STEP),
    "22": ("2 + 2 = 4, EVEN: 2 DOTS", STEP),      # the figure on the left, then the one on the right
    "21": ("2 + 1 = 3, ODD: 1 DOT", STEP),
    "12": ("1 + 2 = 3, ODD: 1 DOT", STEP),
    "11": ("1 + 1 = 2, EVEN: 2 DOTS", STEP),
    "SEND": ("THAT IS YOUR READING.", "< SEND TO MY PHONE >"),    # what next, in End's order
    "AGAIN": ("THAT IS YOUR READING.", "< READ IT AGAIN >"),
    "SUMS": ("THAT IS YOUR READING.", "< LOOK AT THE SUMS >"),
    "NEW": ("THAT IS YOUR READING.", "< A NEW QUESTION >"),
}
SUM = ("ONE MORE SUM:", "THE JUDGE (LEFT), ADDED", "TO YOUR FIRST FIGURE.")
PLACE_INK = [0x9A, 0xCA, 0x3A, 0x6A]     # blue, green, orange and violet: PAST, NEXT, the Judge and YOU
FULL = 16                       # marks a row can hold


def counted(n):
    return f"{n} MARK{'S' if n > 1 else ''}, " + ("ODD: 1 DOT" if n % 2 else "EVEN: 2 DOTS")


def table(path):
    rows = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "words", path)).read().splitlines()
    return [[x.strip() for x in r.split("|")] for r in rows if r and r[0] != "#"]


def readings():
    """(figure, place): its three lines"""
    return {(r[0], r[1]): (f"{r[1]}: {r[0]}", r[2], r[3]) for r in table("readings.txt")}


def answers():
    return {(r[0], r[1]): r[2] for r in table("answers.txt")}


def number(key):
    """A figure's number in the cartridge: a bit for each row, the top one the highest, and 1 for one dot"""
    return int(key.replace("2", "0"), 2)


def line(text):
    c = cells(text)
    assert len(c) <= 24, (text, len(c))
    left = (24 - len(c)) // 2
    return (" " * left + c).ljust(24)


def quoted(s):
    """dasm reads the font's special characters best as numbers"""
    return ",".join(f"${ord(ch):02X}" for ch in s)


def row(values):
    return "        .byte " + ",".join(f"${v:02X}" for v in values) + "\n"


def main(out):
    with open(os.path.join(out, "shield.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit.\n")
        f.write("Middle\n" + row(S.MIDDLE) + "Level\n" + row(S.LEVEL))
        f.write("SqBit\n" + row(square(x)[0] for x in range(40)) + "SqByte\n" + row(square(x)[1] for x in range(40)))
        f.write("Bottom\n" + row(S.bottom(lv, r) for lv in range(4) for r in range(4)))
        forks = []
        for child_level in range(1, 4):
            lit = [0] * 6
            for c, (a, b) in S.PARENTS.items():
                if S.LEVEL[c] == child_level:
                    for x in range(S.MIDDLE[b], S.MIDDLE[a] + 1):
                        bit, byte = square(x)
                        lit[byte] |= bit
            forks += lit
        f.write("Forks\n" + row(forks))
        f.write("ForkAt\n" + row(S.bottom(lv, 3) - 3 for lv in range(3)))
        # the words: each a pair of lines, then the eight Judges by their number, top row the highest bit
        f.write(f"SAYS = {len(SAY)}\n")
        for i, k in enumerate(SAY):
            f.write(f"SAY_{k} = {i}\n")
        pairs = list(SAY.values())
        assert all(ink(a) == TELLS and (ink(b) != TELLS) == (k != "WOKEN") for k, (a, b) in SAY.items())
        judged = {number(k): n for k, n in S.NAMES.items() if k in S.judges()}
        for n in range(16):
            f.write(f"; judge {n}: {judged.get(n, 'never')}\n")
        order = sorted(judged)
        f.write("JudgeSay\n" + row(len(SAY) + order.index(n) if n in judged else 0 for n in range(16)))
        pairs += [(f"JUDGE: {judged[n]}", "FIRE: READ IT") for n in order]
        f.write("SayLo\n        .byte " + ",".join(f"<(Said+{48 * i})" for i in range(len(pairs))) + "\n")
        f.write("SayHi\n        .byte " + ",".join(f">(Said+{48 * i})" for i in range(len(pairs))) + "\n")
        f.write("SayUp\n" + row(ink(a) for a, b in pairs) + "SayDown\n" + row(ink(b) for a, b in pairs))
        # and the second line for a row of 1 to 16 marks, two of them a pair
        marks = 48 * len(pairs)
        pairs += [(counted(n), counted(n + 1)) for n in range(1, FULL, 2)]
        # and the nine answers
        replies = answers()
        kinds = [(j, w) for j in ("BAD", "NEUTRAL", "GOOD") for w in ("BAD", "MIXED", "GOOD")]
        assert sorted(replies) == sorted(kinds)
        ans = 48 * len(pairs)
        told = [replies[k] for k in kinds] + [""]
        pairs += [(told[i], told[i + 1]) for i in range(0, 10, 2)]
        more = 48 * len(pairs)
        pairs += [SUM[:2], (SUM[2], "")]
    by = {number(k): n for k, n in S.NAMES.items()}
    read = readings()
    order_all = [(by[n], p) for p in ("PAST", "NEXT") for n in range(16)] + [(judged[n], "JUDGE") for n in order] + [(by[n], "YOU") for n in range(16)]
    assert sorted(order_all) == sorted(read)
    for part in (0, 1):
        with open(os.path.join(out, f"words{part}.inc"), "w") as f:
            f.write("; made by tools/data.py from words/readings.txt. Do not edit. 28 readings, three lines each.\n")
            for k in order_all[28 * part:28 * part + 28]:
                f.write("".join(f"        .byte {quoted(line(t))} ; {t}\n" for t in read[k]))
    with open(os.path.join(out, "readtab.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit.\n")
        f.write("JudgeNo\n" + row(order.index(n) if n in judged else 0 for n in range(16)))
        f.write("Good\n" + row(S.good(tuple(n >> (3 - r) & 1 for r in range(4))) for n in range(16)))
        f.write("PlaceInk\n" + row(PLACE_INK) + "AllInk\n" + row([TELLS] + PLACE_INK[::-1]))
        f.write("BigLow\n" + row(S.BIGLOW) + "BigDots\n")
        for one in (1, 0):
            lit = [0] * 6
            for left in S.BIGSQ[one]:
                for x in range(left, left + 4):
                    bit, byte = square(x)
                    lit[byte] |= bit
            f.write(row(lit))
        f.write("SideDots\n")
        for side in S.SIDESQ:
            for one in (0, 1):
                lit = [0] * 6
                for left in side[one]:
                    for x in (left, left + 1):
                        bit, byte = square(x)
                        lit[byte] |= bit
                f.write(row(lit))
        for half, mark in (("Lo", "<"), ("Hi", ">")):
            f.write(f"Sum{half}\n        .byte " + ",".join(f"{mark}(Said+{more + 24 * n})" for n in range(3)) + "\n")
            f.write(f"Ans{half}\n        .byte " + ",".join(f"{mark}(Said+{ans + 24 * n})" for n in range(9)) + "\n")
    with open(os.path.join(out, "sandtab.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit. The sand's own copies.\n")
        told = [48 * list(SAY).index(k) for k in ("POKE", "WOKEN")]         # the upper lines, and then the lower ones
        for half, mark in (("Lo", "<"), ("Hi", ">")):
            f.write(f"SdTell{half}\n        .byte " + ",".join(f"{mark}(Said+{n + d})" for d in (0, 24) for n in told) + "\n")
        f.write("SdTellInk\n" + row(ink(SAY[k][1]) for k in ("POKE", "WOKEN")))
        f.write("SdBit\n" + row(square(x)[0] for x in range(40)) + "SdByte\n" + row(square(x)[1] for x in range(40)))
        f.write("SdBottom\n" + row(S.bottom(lv, r) for lv in range(4) for r in range(4)))
        for half, mark in (("Lo", "<"), ("Hi", ">")):
            f.write(f"SdSay{half}\n        .byte " + ",".join(f"{mark}(Said+{marks + 24 * n})" for n in range(FULL)) + "\n")
    with open(os.path.join(out, "say.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit. The words: 24 characters a line, two lines at a time.\nSaid\n")
        for a, b in pairs:
            f.write(f"        .byte {quoted(line(a))} ; {a}\n        .byte {quoted(line(b))} ; {b}\n")
    with open(os.path.join(out, "colours.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit. The colour of each line of the shield, the lowest first.\n")
        f.write("Plain\n" + row(S.colours()) + "InSand\n" + row(S.colours(S.WHITE))
                + f"BIGLINES = {S.BIGLINES}\nBig\n" + row(S.big_colours()))


if __name__ == "__main__":
    qr.tables(sys.argv[1])
    main(sys.argv[1])
