"""Write what the cartridge needs from shield.py: python3 tools/data.py OUTDIR"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shield as S              # noqa: E402
from font import cells          # noqa: E402
from ink import ink             # noqa: E402

BIT = lambda x: ([0x10 << x, 0] if x < 4 else [0x80 >> (x - 4), 1] if x < 12 else [1 << (x - 12), 2])


def square(x):
    """A playfield square 0 to 39: its bit, and which of the six bytes of a line it is in"""
    bit, byte = BIT(x % 20)
    return bit, byte + 3 * (x // 20)


SAY = {
    "TITLE": ("SABLON", "FIRE: MAKE YOUR MARKS"),
    "POKE": ("FIRE: POKE SOME MARKS", "STOP, AND THE ROW ENDS"),
    "SAND": ("YOUR FOUR FIGURES", "FIRE: STOP AND LOOK"),
    "STACK": ("STACK THE RED ROWS", "THE RIGHT ONE ON TOP"),       # a Daughter: the same row of all four Mothers
    "STACK1": ("STACK THE YELLOW ROWS", "THE RIGHT ONE ON TOP"),
    "STACK2": ("STACK THE BLUE ROWS", "THE RIGHT ONE ON TOP"),
    "STACK3": ("STACK THE GREEN ROWS", "THE RIGHT ONE ON TOP"),
    "ADD": ("ADD EACH PAIR TOGETHER", "ODD IS ONE, EVEN IS TWO"),
    "PAUSE": ("PAUSED. FIRE: GO ON", "STICK: BACK OR FORWARD"),
    "22": ("2 + 2 = 4", "EVEN, SO TWO DOTS"),      # the figure on the left, then the one on the right
    "21": ("2 + 1 = 3", "ODD, SO ONE DOT"),
    "12": ("1 + 2 = 3", "ODD, SO ONE DOT"),
    "11": ("1 + 1 = 2", "EVEN, SO TWO DOTS"),
}
FULL = 16                       # marks a row can hold


def counted(n):
    return f"{n} MARK{'S' if n > 1 else ''}, " + ("ODD: 1 DOT" if n % 2 else "EVEN: 2 DOTS")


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
        judged = {int(k.replace("2", "0"), 2): n for k, n in S.NAMES.items() if k in S.judges()}
        for n in range(16):
            f.write(f"; judge {n}: {judged.get(n, 'never')}\n")
        order = sorted(judged)
        f.write("JudgeSay\n" + row(len(SAY) + order.index(n) if n in judged else 0 for n in range(16)))
        pairs += [("THE JUDGE IS", judged[n]) for n in order]
        f.write("SayLo\n        .byte " + ",".join(f"<(Said+{48 * i})" for i in range(len(pairs))) + "\n")
        f.write("SayHi\n        .byte " + ",".join(f">(Said+{48 * i})" for i in range(len(pairs))) + "\n")
        f.write("SayUp\n" + row(ink(a) for a, b in pairs) + "SayDown\n" + row(ink(b) for a, b in pairs))
        # and the second line for a row of 1 to 16 marks, two of them a pair
        marks = 48 * len(pairs)
        pairs += [(counted(n), counted(n + 1)) for n in range(1, FULL, 2)]
    with open(os.path.join(out, "sandtab.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit. The sand's own copies.\n")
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
        f.write("Plain\n" + row(S.colours(False)) + "Lit\n" + row(S.colours(True))
                + "InSand\n" + row(S.colours(False, S.WHITE)))


if __name__ == "__main__":
    main(sys.argv[1])
