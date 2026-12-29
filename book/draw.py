"""The drawings, and the sums they and the words are checked by. A figure is a string such as "2112", top row first.

The names, the sums and the cartridge's readings come from tools/, so the book and the cartridge cannot disagree.
"""
import itertools, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import data
import shield as S

KEYS = list(S.NAMES)
small = lambda n: n.title().replace("'S", "'s")
NAME = {k: small(n) for k, n in S.NAMES.items()}
KEY = {n: k for k, n in NAME.items()}
LATIN = {KEY[small(n)]: latin for n, latin, _ in data.table("figures.txt")}
GOOD = {k: 2 if n in S.GOOD else 1 if n in S.NEUTRAL else 0 for k, n in S.NAMES.items()}
WHEN = {2: "dawn", 1: "moon", 0: "dusk"}
FLAT = ["#c83c3c", "#c79a12", "#3f7fd0", "#4f9a35"]      # fire, air, water, earth
INK = "#2a1710"

turned = lambda k: k[::-1]
swapped = lambda k: "".join("21"[int(c) - 1] for c in k)
plus = lambda a, b: "".join("1" if x != y else "2" for x, y in zip(a, b))
dots = lambda k: sum(map(int, k))


def chart(four):
    """All fifteen, from the first four"""
    f = list(four) + ["".join(m[r] for m in four) for r in range(4)]
    for i in range(0, 14, 2):
        f.append(plus(f[i], f[i + 1]))
    return f


def says():
    """What the cartridge says: {place: {figure: sentence}}"""
    out = {}
    for name, place, a, b in data.table("readings.txt"):
        t = (a + " " + b).lower()
        out.setdefault(place, {})[KEY[small(name)]] = ". ".join(s[:1].upper() + s[1:] for s in t.split(". "))
    return out


SAYS = says()
assert {p: len(d) for p, d in SAYS.items()} == {"PAST": 16, "NEXT": 16, "JUDGE": 8, "YOU": 16}
ANSWER = {(S_[0], S_[1]): S_[2].capitalize().replace(". s", ". S").replace(". e", ". E").rstrip(".") for S_ in data.table("answers.txt")}


def answer(f):
    both = GOOD[f[12]] + GOOD[f[13]]
    return ANSWER[["BAD", "NEUTRAL", "GOOD"][GOOD[f[14]]], "BAD" if both < 2 else "GOOD" if both > 2 else "MIXED"]


# the two charts in this book
NELL = chart([KEY[n] for n in ("The Boy", "Great Fortune", "The Meeting", "Red")])
NELL_MARKS = [7, 5, 8, 9, 6, 10, 7, 5, 8, 7, 9, 6, 4, 11, 6, 8]
GEORGE = chart([KEY[n] for n in ("Gain", "Loss", "Joy", "Great Fortune")])
assert ["".join("1" if n % 2 else "2" for n in NELL_MARKS[i:i + 4]) for i in range(0, 16, 4)] == NELL[:4]


def every():
    """Try all 65,536 charts, once, and count what the book talks about"""
    c = {k: Counter() for k in ("judge", "right", "you", "answer")}
    full, people, all16 = [], 0, 0
    for four in itertools.product(KEYS, repeat=4):
        f = chart(four)
        all16 += 1
        c["judge"][f[14]] += 1
        c["right"][f[12]] += 1
        c["you"][plus(f[0], f[14])] += 1
        c["answer"][answer(f)] += 1
        people += "2222" in f
        if len(set(f)) == 15:
            full.append(f)
        # the short way: the left Witness counts the first four, and the right one adds them
        assert f[13] == "".join("1" if dots(m) % 2 else "2" for m in four)
        assert f[12] == plus(plus(four[0], four[1]), plus(four[2], four[3]))
    assert all16 == 65536 and set(c["judge"].values()) == {8192} and len(c["judge"]) == 8 and all(dots(k) % 2 == 0 for k in c["judge"])
    assert set(c["right"].values()) == set(c["you"].values()) == {4096}
    assert len(full) == 16 and all("2222" not in f for f in full)
    return c, full, people


COUNT, FULL, PEOPLE = every()
assert round(100 * PEOPLE / 65536) == 59


def spoiled(f, i, r):
    """The Judge, if row r of figure i (5 to 14) is added wrongly and everything after it is right"""
    g = list(f)
    for j in range(4, 15):
        if j >= 8:
            g[j] = plus(g[2 * (j - 8)], g[2 * (j - 8) + 1])
        if j == i:
            g[j] = g[j][:r] + "21"[int(g[j][r]) - 1] + g[j][r + 1:]
    return g[14]


# one slip anywhere after the first four always leaves the Judge with an odd number of dots, and two on the same road do not
assert all(dots(spoiled(f, i, r)) % 2 for f in (NELL, GEORGE, FULL[0]) for i in range(4, 15) for r in range(4))
# one different mark at the start changes six or seven of the fifteen
CHANGED = {sum(a != b for a, b in zip(f, chart([(m[:r] + "21"[int(m[r]) - 1] + m[r + 1:]) if k == q else m for k, m in enumerate(f[:4])]))) for f in (NELL, GEORGE) for q in range(4) for r in range(4)}
assert CHANGED == {6, 7}
# and both Witnesses are always among them
assert all(f[i] != chart([(m[:r] + "21"[int(m[r]) - 1] + m[r + 1:]) if k == q else m for k, m in enumerate(f[:4])])[i] for f in (NELL, GEORGE) for q in range(4) for r in range(4) for i in (12, 13))


# ------------------------------------------------------------------ pictures

def svg(w, h, body, wide=None, cls="fig"):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" style="width:{wide or w}mm">{body}</svg>'


text = lambda x, y, t, size=3.2, more="": f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" {more}>{t}</text>'


def rows(k, x, y, gap=1.9, step=3.2, r=1.15, ink=None, lit=None):
    """The dots of a figure. x is its middle and y its top row"""
    out = ""
    for i, c in enumerate(k):
        for dx in ([0] if c == "1" else [-gap, gap]):
            out += f'<circle cx="{x + dx:.2f}" cy="{y + i * step:.2f}" r="{r}" fill="{ink or FLAT[i]}"' + (' opacity=".22"' if lit is not None and i not in lit else "") + "/>"
    return out


def figure(k, wide=9, ink=None):
    """A small figure to stand in a line of text or a table"""
    return svg(9, 12, rows(k, 4.5, 1.4, 2.2, 3.05, 1.3, ink), wide, "dots")


def shield(f, upto=15, names=True, wide=116, lit=()):
    """The chart. The first figure is at the top right"""
    X = [108.75 - 14.5 * i for i in range(8)]
    X += [(X[2 * i] + X[2 * i + 1]) / 2 for i in range(4)]
    X += [(X[8] + X[9]) / 2, (X[10] + X[11]) / 2]
    X.append((X[12] + X[13]) / 2)
    Y = [2] * 8 + [23] * 4 + [44] * 2 + [65]
    out = ""
    for c in range(8, upto):
        a, b = 2 * (c - 8), 2 * (c - 8) + 1
        y = Y[c] - 5
        out += f'<path d="M{X[a]} {y}H{X[b]}M{X[c]} {y}v2.4" class="l"/>'
    for i in range(upto):
        if i in lit:
            out += f'<rect x="{X[i] - 5.6}" y="{Y[i] - 2.6}" width="11.2" height="17.6" rx="2" class="lit"/>'
        out += rows(f[i], X[i], Y[i])
        if names:
            out += text(X[i], Y[i] + 13.4, NAME[f[i]].replace("The Dragon's ", "D's ").replace("The ", "").replace(" Fortune", " F."), 2.7)
    return svg(116, {8: 18, 12: 39, 14: 60, 15: 80}[upto], out, wide)


def tally(marks):
    """Rows of marks from right to left, crossed off in twos. The odd one out is large"""
    out = ""
    for r, n in enumerate(marks):
        y = 4 + r * 7
        for i in range(n):
            x = 84 - i * 5.4
            last = n % 2 and i == n - 1
            out += f'<circle cx="{x}" cy="{y}" r="{1.6 if last else 1}" fill="{FLAT[r] if last else "#9a806e"}"/>'
            if i % 2:
                out += f'<path d="M{x} {y + 1.6}q2.7 2.4 5.4 0" class="l"/>'
        out += text(9, y + 1.1, f"{n}, {'odd' if n % 2 else 'even'}", 3.4) + rows("1" if n % 2 else "2", 104, y, 2.2, 0, 1.4, FLAT[r])
    return svg(112, 30, out)


def stack(four):
    """The top row of each of the four, and the figure that they make"""
    out = ""
    for i, k in enumerate(four):
        x = 76 - i * 17
        out += f'<rect x="{x - 5.5}" y="0.6" width="11" height="4.6" rx="1.6" class="lit"/>' + rows(k, x, 2.9, 2.2, 3.5, 1.35, lit=[0]) + text(x, 20.5, ["first", "second", "third", "fourth"][i], 3)
    new = "".join(m[0] for m in four)
    out += text(91, 9.6, "→", 7) + rows(new, 105, 2.9, 2.2, 3.5, 1.35, FLAT[0]) + text(105, 20.5, "fifth", 3)
    return svg(112, 22, out)


def add(a, b, wide=96):
    """Two figures and their sum, a row at a time"""
    c, out = plus(a, b), ""
    for k, x in ((b, 8), (a, 28), (c, 50)):
        out += rows(k, x, 4, 2.6, 5.4, 1.6)
    out += text(18, 13.8, "+", 6) + text(39, 13.8, "=", 6)
    for r in range(4):
        n = int(a[r]) + int(b[r])
        out += text(60, 5.2 + r * 5.4, f"{b[r]} and {a[r]} is {n}. {'Odd, so one' if n % 2 else 'Even, so two'}.", 3.4, 'style="text-anchor:start"')
    return svg(106, 24, out, wide)


def table():
    """Every figure added to every other"""
    ks, c, out = KEYS, 6.75, ""
    cell = lambda k, i, j, ink: rows(k, 3.4 + i * c, 1.35 + j * c, .95, 1.33, .52, ink)
    for i, k in enumerate(ks):
        out += cell(k, i + 1, 0, "#fff") + cell(k, 0, i + 1, "#fff")
    grid = f'<rect x="0" y="0" width="{17 * c}" height="{c}" fill="{INK}"/><rect x="0" y="0" width="{c}" height="{17 * c}" fill="{INK}"/>'
    for j, b in enumerate(ks):
        for i, a in enumerate(ks):
            k = plus(a, b)
            if GOOD[k] != 1:
                grid += f'<rect x="{(i + 1) * c}" y="{(j + 1) * c}" width="{c}" height="{c}" fill="{"#fbe9c4" if GOOD[k] == 2 else "#efd9d4"}"/>'
            out += cell(k, i + 1, j + 1, INK)
    lines = "".join(f'<path d="M0 {n * c}H{17 * c}M{n * c} 0V{17 * c}" stroke="#fff" stroke-width=".25"/>' for n in range(18))
    return svg(17 * c, 17 * c, grid + lines + out, 114)


def empty_chart():
    """A chart to fill in with a pencil"""
    X = [108.75 - 14.5 * i for i in range(8)]
    X += [(X[2 * i] + X[2 * i + 1]) / 2 for i in range(4)] + [94.25 - 14.5 / 2 + 0, 0]
    X[12:] = [(X[8] + X[9]) / 2, (X[10] + X[11]) / 2]
    X.append((X[12] + X[13]) / 2)
    Y = [1] * 8 + [33] * 4 + [65] * 2 + [97]
    out = ""
    for i in range(15):
        out += f'<rect x="{X[i] - 6}" y="{Y[i]}" width="12" height="24" rx="1.5" class="o"/>' + "".join(f'<path d="M{X[i] - 6} {Y[i] + 6 * r}h12" class="d"/>' for r in (1, 2, 3)) + (text(X[i], Y[i] + 28, ["1", "2", "3", "4", "5", "6", "7", "8", "", "", "", "", "past", "next", "the Judge"][i], 3))
    # the first figure again, for the last sum
    out += f'<rect x="{X[0] - 6}" y="97" width="12" height="24" rx="1.5" class="o"/>' + "".join(f'<path d="M{X[0] - 6} {97 + 6 * r}h12" class="d"/>' for r in (1, 2, 3)) + text(X[0], 125, "you", 3)
    return svg(116, 127, out)


if __name__ == "__main__":
    n = sum(COUNT["answer"].values())
    print({k: round(100 * v / n, 1) for k, v in COUNT["answer"].most_common()}, "\npeople in", PEOPLE)
    for who in (NELL, GEORGE):
        print([NAME[k] for k in who], "| you:", NAME[plus(who[0], who[14])], "|", answer(who))
        print([SAYS[p][k] for p, k in zip(("PAST", "NEXT", "JUDGE", "YOU"), (who[12], who[13], who[14], plus(who[0], who[14])))])
    print([NAME[k] for k in FULL[0]])
