"""Play the cartridge by its joystick and compare it with tools/shield.py.

    python3 tests/test_game.py          (after make) under a minute

In the kit's cycle-exact 6507. Marks are poked in the sand, a chosen number in each row, and the
rows, the words and the figures compared with what the rules give. The chart is then watched, or stopped
and stepped back and forward at any moment, and at every stop the figures, every line of the picture, the
white dots and the words are compared. The reading is turned forward and back, and all eight Judges, all 56
readings and all nine answers must come up. The QR code is compared square by square with tools/qr.py. Then the kit's checks:
every frame 262 lines, no stray read or write, the stack clear.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools")]
from labtest import Lab, report  # noqa: E402
import data, qr, shield as S     # noqa: E402, E401
from font import G, uncells      # noqa: E402

ROM, SYM = (os.path.join(ROOT, "build", "sablon." + e) for e in ("bin", "sym"))
GLYPH = {tuple(rows): ch for ch, rows in G.items()}
CLEAN, _, POKE, SAND, RUN, JUDGE, READ, ALL, END = range(9)
TURNS, STEPS = 8, 36
bits = lambda v: tuple(v >> (3 - r) & 1 for r in range(4))


def light(out, x, lines):
    bit, byte = data.square(x)
    for y in lines:
        out[y][byte] |= bit


def seen_at(step):
    """Which rows are on the chart after so many steps: a set of (figure, row)"""
    out = {(f, r) for f in range(4) for r in range(4)}
    out |= {(4 + n // 2, n % 2 * 2 + i) for n in range(min(step, TURNS)) for i in range(2)}
    return out | {(8 + n // 4, n % 4) for n in range(step - TURNS)}


def picture(figs, seen):
    """The shield's RAM: six bytes for each of its lines, the lowest first"""
    out = [[0] * 6 for _ in range(S.LINES)]
    for f, r in seen:
        low = S.bottom(S.LEVEL[f], r)
        for x in S.squares(f, figs[f][r]):
            light(out, x, range(low, low + S.DOT))
    for c, (a, b) in S.PARENTS.items():
        low = S.bottom(S.LEVEL[c] - 1, 3)
        for x in range(S.MIDDLE[b], S.MIDDLE[a] + 1):
            light(out, x, (low - 2, low - 3))
    return out


def sand(rows):
    """The same for rows of so many marks: joined in twos, and what is left over on the left"""
    out = [[0] * 6 for _ in range(S.LINES)]
    for n, marks in enumerate(rows):
        low = S.bottom(n // 4, n % 4)
        for i in range(marks):
            light(out, 38 - 4 * (i // 2) - i % 2, range(low + 1, low + 5))
        for x in ([2] if marks % 2 else [1, 3]):
            light(out, x, range(low, low + S.DOT))
        if n in (3, 7, 11):                     # a line under a finished figure
            for x in range(1, 39):
                light(out, x, (low - 2, low - 3))
    return out


def source(step):
    """The two rows that a step is made from: (figure, row) twice"""
    if step < TURNS:
        return [(step % 2 * 2 + i, step // 2) for i in range(2)]
    c, r = 8 + (step - TURNS) // 4, (step - TURNS) % 4
    return [(p, r) for p in S.PARENTS[c]]


def white(figs, step):
    """Where the white dots are when a stopped chart has done so many steps: for each sprite its line, its place and its shape"""
    if not step:
        return None
    return [(S.bottom(S.LEVEL[f], r), 4 * S.MIDDLE[f] - 5, 0x30 if figs[f][r] else 0xCC) for f, r in source(step - 1)]


def stack(daughter):
    return data.SAY["STACK" + (str(daughter) if daughter else "")]


READINGS, ANSWERS = data.readings(), data.answers()


def reading(figs):
    """The four places: (figure, its three lines); and the answer"""
    four = [(f, READINGS[S.name(f), p]) for f, p in zip(S.places(figs), S.PLACES)]
    return four, ANSWERS[S.answer(figs)]


def large(fig):
    out = [[0] * 6 for _ in range(S.LINES)]
    for r, one in enumerate(fig):
        for left in S.BIGSQ[one]:
            for x in range(left, left + 4):
                light(out, x, range(S.BIGLOW[r], S.BIGLOW[r] + S.BIGDOT))
    return out


def summed(want):
    """The page with the sum: the large figure, and beside it the Judge and the first figure"""
    out = large(S.places(want)[3])
    for side, fig in zip(S.SIDESQ, (want[14], want[0])):
        for r, one in enumerate(fig):
            for left in side[one]:
                for x in (left, left + 1):
                    light(out, x, range(S.BIGLOW[r], S.BIGLOW[r] + S.BIGDOT))
    return out


SUM = 9                         # the page before the fourth place
PAGES = [0, 1, 2, SUM, 3, 4]


def covering():
    """A few charts that have between them every reading and every answer"""
    rng, want, out = random.Random(1), set(READINGS) | set(ANSWERS), []
    has = lambda c: {(S.name(f), p) for f, p in zip(S.places(c), S.PLACES)} | {S.answer(c)}
    while want:
        best = max((S.chart([tuple(rng.randint(0, 1) for _ in range(4)) for _ in range(4)]) for _ in range(300)), key=lambda c: len(has(c) & want))
        want -= has(best)
        out.append(best)
    return out


def words(figs, step):
    if step <= TURNS:
        return stack(max(0, step - 1) // 2)
    a, b = (1 if figs[f][r] else 2 for f, r in source(step - 1))
    return data.SAY[f"{b}{a}"]


class Game(Lab):
    def until(self, what, limit=1600):
        for _ in range(limit):
            if what():
                return
            self.frame()
        raise AssertionError("never happened")

    def settled(self):
        return not (self.z("whalf") or self.z("qn") or self.z("land") or self.z("moving"))

    def begin(self, jerboa=0):
        """From the title into the sand"""
        self.until(lambda: self.z("room") == 0 and not self.z("clearing") and self.z("tlight") == self.sym["TI_ZONES"])
        if self.z("helper") != jerboa:
            self.press("R")
        self.press(fire=True)
        self.until(lambda: self.z("state") == POKE and self.z("room") == 3 and not self.z("clearing"))

    def said(self, rows=(67, 74)):
        lit = self.picture()
        out = []
        for row in rows:
            cell = [tuple("".join("#" if (c * 4 + i, row + r) in lit else "." for i in range(4)) for r in range(5)) for c in range(24)]
            out.append(uncells("".join(GLYPH.get(c, "?") for c in cell)).strip())
        return tuple(out)

    def figs(self):
        return [self.z("figs", i) for i in range(15)]

    def ram(self):
        return self.m.e3ram[self.sym["RAM_SHIELD"]]

    def drawn(self):
        ram = self.ram()
        return [[ram[b * 128 + y] for b in range(6)] for y in range(S.LINES)]

    def check(self, bad, want, step, stopped=False, saying=None):
        """The figures, the picture, the white dots and the words"""
        self.until(self.settled)
        seen = seen_at(step)
        for f, v in enumerate(self.figs()):
            if bits(v) != want[f] or bits(v >> 4) != tuple(int((f, r) in seen) for r in range(4)):
                bad.append(f"step {step}: figure {f} is {v:02X}")
        if self.drawn() != picture(want, seen):
            bad.append(f"step {step}: the picture")
        ram, dots = self.ram()[768:1024], white(want, step) if stopped else None
        for n in range(2):
            col = [0] * 128
            if dots:
                low, x, shape = dots[n]
                col[low:low + S.DOT] = [shape] * S.DOT
                if self.z("flyx", 2 + n) != x:
                    bad.append(f"step {step}: white dot {n} at {self.z('flyx', 2 + n)}, not {x}")
            if [ram[n * 128 + y] for y in range(S.LINES)] != col[:S.LINES]:
                bad.append(f"step {step}: the white dots")
        saying = saying or (words(want, step) if stopped else None)
        if saying and self.said() != tuple(saying):
            bad.append(f"step {step}: says {self.said()}, not {saying}")

    def page(self, bad, want, place):
        """A page of the reading: places 0 to 3, SUM, or 4 for the last"""
        four, answer = reading(want)
        self.until(lambda: self.z("state") == (ALL if place == 4 else READ))
        self.until(lambda: self.z("half") == (26 if place == 4 else 6) and (place == 4 or not self.z("bigq")))
        if place == 4:
            told, wants = self.said([1 + 6 * i for i in range(13)]), tuple(t for f, ls in four for t in ls) + (answer,)
            ink = [data.TELLS] + data.PLACE_INK[::-1]
        elif place == SUM:
            told, wants, ink = self.said((60, 67, 74)), data.SUM, [data.TELLS] * 2 + [data.PLACE_INK[3]]
            if self.drawn() != summed(want):
                bad.append("the page with the sum")
        else:
            told, wants, ink = self.said((60, 67, 74)), four[place][1], [data.TELLS] * 2 + [data.PLACE_INK[place]]
            if self.drawn() != large(four[place][0]):
                bad.append(f"the large {S.name(four[place][0])}")
        if told != wants:
            bad.append(f"page {place}: {told}, not {wants}")
        if [self.z("ink", i) for i in range(len(ink))] != ink:
            bad.append(f"page {place}: its colours")

    def ending(self, bad, want, choice):
        """The chart again, and what next"""
        self.until(lambda: self.z("state") == END and self.z("room") == 3 and not self.z("clearing"))
        self.check(bad, want, STEPS, saying=data.SAY[["SEND", "AGAIN", "SUMS", "NEW"][choice]])

    def phone(self, bad, want):
        """The QR code, against tools/qr.py"""
        self.until(lambda: self.z("room") == 1 and not self.z("clearing") and self.z("qready") and self.z("qstep") == self.sym["QS_DONE"], 300)
        self.frames(3)
        n = qr.SIZES[qr.VERSION][0]
        shown, found = bytes(self.m.e3ram[self.sym["RAM_QR"]][:6 * n]), ""
        for spots in qr.path(qr.VERSION):           # the bits, off the picture
            for y, x in spots:
                k, bit = qr.strip(qr.VERSION, x)
                found += str(int(bool(shown[k * n + n - 1 - y] & bit) ^ ((y + x) % 2 == 0)))
        key = [int(ch) for ch in f"{int(found[len(qr.FIXED) + 14:][:10], 2):03d}"]
        four = [int("".join(map(str, f)), 2) for f in want[:4]]
        text = qr.message(four, key)
        if qr.reading(text) != four or shown != bytes(qr.picture(qr.VERSION, qr.sablon(text))):
            bad.append(f"the QR code for {four}")

    def end_of_row(self, n):
        self.until(lambda: self.z("row") > n or self.z("state") != POKE)


def mothers_for(judge, rng):
    while True:
        m = [tuple(rng.randint(0, 1) for _ in range(4)) for _ in range(4)]
        if S.name(S.chart(m)[14]) == judge:
            return m


def poke(g, rng, bad, mothers):
    """Sixteen rows of marks that make these figures"""
    g.until(lambda: g.z("state") == POKE and not g.z("beat"))
    g.until(g.settled)
    if g.said() != data.SAY["ASK"]:
        bad.append(f"sand: {g.said()}")
    done = []
    for n in range(16):
        one = mothers[n // 4][n % 4]
        marks = rng.choice([1, 3, 5] if one else [2, 4])
        if n == 5:
            marks = 15 if one else 16       # a full row ends by itself
        for _ in range(marks):
            g.frames(rng.randint(0, 2))
            g.frame(fire=True)
            g.frame(fire=True)
            g.frame()
            g.frame()
        if marks < 16 and n % 5:
            g.press("D")                    # or by waiting
        if n < 15:
            g.end_of_row(n)
        else:
            g.until(lambda: g.z("beat") > 20)
        done.append(marks)
        if n == 0:
            g.until(g.settled)
            if g.said()[1] != data.SAY["POKE"][1]:
                bad.append(f"after a row: {g.said()}")
        g.until(g.settled)
        if n in (0, 5, 10, 15) and g.drawn() != sand(done):
            bad.append(f"the sand after {done}")
        if g.said()[0] != data.counted(marks):
            bad.append(f"{marks} marks: {g.said()}")


def step_about(g, rng, bad, want):
    """Stop the chart anywhere, and go back and forward in it"""
    g.until(lambda: g.z("state") == RUN)
    g.frames(rng.randint(60, 500))
    g.press(fire=True)
    if g.z("paused") != 0x80:
        bad.append("fire did not stop it")
    g.until(lambda: not g.z("whalf"))
    if g.said() != data.SAY["PAUSE"]:
        bad.append(f"stopped: {g.said()}")
    was = g.z("step"), g.z("moving")
    g.frames(40)
    if (g.z("step"), g.z("moving")) != was:
        bad.append("it went on while it was stopped")
    g.press("L")                            # takes away what was half done, or the last step
    step = was[0] if was[1] else max(0, was[0] - 1)
    for n in range(10):
        rest = lambda: g.z("paused") == 0x80 and g.settled()
        g.until(rest)
        if g.z("step") != step:
            bad.append(f"at step {g.z('step')}, not {step}")
            step = g.z("step")
        g.check(bad, want, step, stopped=True)
        if rng.random() < 0.45 or step == STEPS:
            g.press("L")
            step = max(0, step - 1)
        elif rng.random() < 0.3:
            for _ in range(rng.randint(30, 90)):
                g.frame("R")
            g.frame()
            if g.z("state") == JUDGE:
                return
            step = g.z("step")
        else:
            g.press("R")
            step += 1
    g.press(fire=True)
    g.frames(rng.randint(0, 200))


COVER = covering()


def play(seed):
    """Two charts. In the first the marks are chosen, and the chart is watched or stepped through; in the second
    the stick is held to the right for all of it, or the jerboa pokes the sand."""
    rng, g, bad = random.Random(seed), Game(ROM, SYM), []
    judge = sorted(k for k in S.judges())[seed]
    g.frames(rng.randint(1, 260))
    g.begin()
    mothers = mothers_for(S.NAMES[judge], rng)
    want = S.chart(mothers)
    poke(g, rng, bad, mothers)
    if seed < 2:
        for d in range(4):
            g.until(lambda: g.z("step") == 2 * d and g.z("state") == RUN, 900)
            g.until(lambda: not g.z("whalf"))
            if g.said() != stack(d):
                bad.append(f"stacking {d}: {g.said()}")
        g.until(lambda: g.z("step") == TURNS, 900)
        g.until(lambda: not g.z("whalf"))
        if g.said() != data.SAY["ADD"]:
            bad.append(f"adding: {g.said()}")
    else:
        step_about(g, rng, bad, want)
        while g.z("state") != JUDGE:
            g.frame("R")
    g.until(lambda: g.z("state") == JUDGE, 1600)
    g.check(bad, want, STEPS, saying=(f"JUDGE: {S.NAMES[judge]}", "FIRE: READ IT"))
    g.press("L")                            # from the Judge, back into the sums
    g.until(lambda: not g.z("whalf"))
    g.check(bad, want, STEPS - 1, stopped=True)
    g.press("R")
    g.until(lambda: g.z("paused") == 0x80 and g.settled())
    g.check(bad, want, STEPS, stopped=True)
    g.press(fire=True)
    g.until(lambda: g.z("state") == JUDGE)
    g.until(g.settled)
    g.press(fire=True)
    for place in PAGES:
        g.page(bad, want, place)
        if place != 4:
            g.press("R") if (place + seed) % 2 else g.press(fire=True)
    for place in PAGES[-2::-1]:
        g.press("L")
        g.page(bad, want, place)
    g.press("L")                            # and out of the front of it, to the chart
    g.until(lambda: g.z("state") == JUDGE)
    g.check(bad, want, STEPS, saying=(f"JUDGE: {S.NAMES[judge]}", "FIRE: READ IT"))
    g.press(fire=True)
    for place in PAGES:
        g.until(lambda: g.z("state") in (READ, ALL) and not g.z("half") & 0x80)
        g.press(fire=True)                  # without waiting for the page to be drawn
    g.ending(bad, want, 0)
    g.press(fire=True)
    g.phone(bad, want)
    if seed % 4 == 1:
        g.press(reset=True)                 # from the code, the title
    else:
        g.press(fire=True)
        g.ending(bad, want, 0)
        if seed % 4 == 0:                   # to the sums, and the reading again from there
            g.press("L")
            g.ending(bad, want, 3)
            g.press("L")
            g.ending(bad, want, 2)
            g.press(fire=True)
            g.until(lambda: g.z("paused") == 0x80 and g.settled())
            g.check(bad, want, STEPS, stopped=True)
            g.press("L")
            g.until(g.settled)
            g.check(bad, want, STEPS - 1, stopped=True)
            g.press(reset=True)
        elif seed % 4 == 2:
            g.press("R")
            g.ending(bad, want, 1)
            g.press(fire=True)
            g.page(bad, want, 0)
            g.press(reset=True)
        else:
            g.press("L")
            g.ending(bad, want, 3)
            g.press(fire=True)
    jerboa = seed % 4 < 2                   # after RESET. A new question comes straight here, and the choice is what it was
    if seed % 4 != 3:
        g.begin(jerboa)
    g.until(lambda: g.z("state") == POKE and not g.z("beat"))
    if jerboa:
        g.until(g.settled)
        if g.said() != data.SAY["WAKE"]:
            bad.append(f"the jerboa: {g.said()}")
        g.press(fire=True)
        g.until(lambda: g.z("row") == 1)
        g.until(g.settled)
        if g.said()[1] != data.SAY["WOKEN"][1]:
            bad.append(f"the jerboa, woken: {g.said()}")
    for _ in range(4000):
        g.frame("" if jerboa else "R")
        if g.z("state") == JUDGE:
            break
    second = S.chart([bits(v) for v in g.figs()[:4]])
    g.check(bad, second, STEPS, saying=(f"JUDGE: {S.name(second[14])}", "FIRE: READ IT"))
    g.press(fire=True)
    for place in PAGES[:-1]:
        g.page(bad, second, place)
        g.press("R")
    for c in COVER[seed - 2::6] if seed > 1 else []:                # every reading there is, by changing the chart behind the last page
        g.until(lambda: g.z("state") == ALL)
        g.press("L")
        g.until(lambda: g.z("state") == READ)
        for f, fig in enumerate(c):
            g.m.ram[(g.sym["figs"] & 0x7F) + f] = 0xF0 | int("".join(map(str, fig)), 2)
        g.press("R")
        g.page(bad, c, 4)
    results = []
    g.finish(results)
    return bad, [S.NAMES[judge], S.name(second[14])], g.n, [t for ok, t in results if not ok]


if __name__ == "__main__":
    with ProcessPoolExecutor(min(8, os.cpu_count() or 2)) as pool:
        done = list(pool.map(play, range(8)))
    bad = [b for d in done for b in d[0]]
    seen = {n for d in done for n in d[1]}
    kit = [t for d in done for t in d[3]]
    report([(not bad, f"{sum(len(d[1]) for d in done)} charts agree with the rules, figures, picture and words" + (f"; NOT: {bad[:4]}" if bad else "")),
            (len(seen) == 8, f"all eight Judges came up ({len(seen)})"),
            (True, f"{len(READINGS)} readings and {len(ANSWERS)} answers, on {len(COVER)} charts"),
            (not kit, f"{sum(d[2] for d in done):,} frames, all 262 lines, nothing out of bounds, the stack clear" + (f"; NOT: {kit[:4]}" if kit else ""))])
