"""Play the cartridge by its joystick and compare it with tools/shield.py.

    python3 tests/test_game.py          (after make) well under a minute

In the kit's cycle-exact 6507. Charts are played through, some to the end and some
hurried with fire at any moment, and the fifteen figures, every line of the
picture and the words are compared with what the rules give. All eight Judges must come
up. Then the kit's checks: every frame 262 lines, no stray read or write, the stack clear.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools")]
from labtest import Lab, report  # noqa: E402
import data, shield as S         # noqa: E402, E401
from font import G, uncells      # noqa: E402

ROM, SYM = (os.path.join(ROOT, "build", "sablon." + e) for e in ("bin", "sym"))
GLYPH = {tuple(rows): ch for ch, rows in G.items()}
CLEAN, TITLE, SAND, TURN, ADD, JUDGE = range(6)
bits = lambda v: tuple(v >> (3 - r) & 1 for r in range(4))


def picture(figs):
    """The shield's RAM: six bytes for each of its lines, the lowest first"""
    out = [[0] * 6 for _ in range(S.LINES)]
    for f, fig in enumerate(figs):
        for r, one in enumerate(fig):
            for x in S.squares(f, one):
                bit, byte = data.square(x)
                for i in range(S.DOT):
                    out[S.bottom(S.LEVEL[f], r) + i][byte] |= bit
    for c, (a, b) in S.PARENTS.items():
        for x in range(S.MIDDLE[b], S.MIDDLE[a] + 1):
            bit, byte = data.square(x)
            for i in (2, 3):
                out[S.bottom(S.LEVEL[c] - 1, 3) - i][byte] |= bit
    return out


class Game(Lab):
    def until(self, what, limit=1600):
        for _ in range(limit):
            if what():
                return
            self.frame()
        raise AssertionError("never happened")

    def settled(self):
        return not (self.z("whalf") or self.z("qn") or self.z("land") or self.z("moving"))

    def said(self):
        lit = self.picture()
        out = []
        for row in (67, 74):
            cell = [tuple("".join("#" if (c * 4 + i, row + r) in lit else "." for i in range(4)) for r in range(5)) for c in range(24)]
            out.append(uncells("".join(GLYPH.get(c, "?") for c in cell)).strip())
        return tuple(out)

    def figs(self):
        return [self.z("figs", i) for i in range(15)]

    def check(self, bad, words):
        self.until(self.settled)
        v = self.figs()
        want = S.chart([bits(x) for x in v[:4]])
        if [bits(x) for x in v] != want or any(x >> 4 != 15 for x in v):
            bad.append(f"figures {v}")
        ram = self.m.e3ram[self.sym["RAM_SHIELD"]]
        if [[ram[b * 128 + y] for b in range(6)] for y in range(S.LINES)] != picture(want):
            bad.append(f"the picture of {v}")
        if any(ram[768:1024][b * 128 + y] for b in range(2) for y in range(S.LINES)):
            bad.append("a sliding dot was left behind")
        name = S.name(want[14])
        if words and self.said() != ("THE JUDGE IS", name):
            bad.append(f"words {self.said()}, not {name}")
        return name


def play(seed):
    """Six charts, the first watched to the end and the others hurried"""
    rng, g, bad, seen = random.Random(seed), Game(ROM, SYM), [], []
    g.until(lambda: g.z("state") == TITLE)
    g.check(bad, False)
    if g.said() != data.SAY["TITLE"]:
        bad.append(f"title {g.said()}")
    g.frames(rng.randint(1, 260))
    for n in range(6):
        g.press(fire=True)
        if g.z("state") != SAND:
            bad.append("fire did not begin a chart")
        if n == 0:
            for state, words in ((TURN, "TURN"), (ADD, "ADD")):
                g.until(lambda: g.z("state") == state)
                g.until(lambda: not g.z("whalf"))
                if g.said() != data.SAY[words]:
                    bad.append(f"{words}: {g.said()}")
            g.until(lambda: g.z("state") == JUDGE)
        else:
            g.frames(rng.randint(0, 420 if n < 5 else 900))
            if g.z("state") != JUDGE:
                g.press(fire=True)
        if g.z("state") != JUDGE:
            bad.append("no Judge")
        seen.append(g.check(bad, True))
        g.frames(rng.randint(0, 60))
    g.press(reset=True)
    if g.z("state") != SAND:
        bad.append("RESET did not begin a chart")
    results = []
    g.finish(results)
    return bad, seen, g.n, [t for ok, t in results if not ok]


if __name__ == "__main__":
    with ProcessPoolExecutor(min(6, os.cpu_count() or 2)) as pool:
        done = list(pool.map(play, range(6)))
    bad = [b for d in done for b in d[0]]
    seen = {n for d in done for n in d[1]}
    kit = [t for d in done for t in d[3]]
    report([(not bad, f"{sum(len(d[1]) for d in done)} charts agree with the rules, figures, picture and words" + (f"; NOT: {bad[:4]}" if bad else "")),
            (len(seen) == 8, f"all eight Judges came up ({len(seen)})"),
            (not kit, f"{sum(d[2] for d in done):,} frames, all 262 lines, nothing out of bounds, the stack clear" + (f"; NOT: {kit[:4]}" if kit else ""))])
