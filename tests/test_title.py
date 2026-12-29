"""The title: the jerboa, the words, the two choices, and the ways in and out.

    python3 tests/test_title.py     (after make) a minute or two

Every frame of it that is looked at is one of the six pictures of tools/title.py, dot by dot and colour by colour, from
what the display chip is sent and when. All six are seen, and all the words. Fire and RESET begin what was chosen.
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_game import Game, POKE, ROM, SYM, report      # noqa: E402
import data, title                                      # noqa: E402, E401
from ink import DOES, TELLS                             # noqa: E402

GRP0, GRP1, COLUP0, COLUP1, COLUBK = 0x1B, 0x1C, 0x06, 0x07, 0x09
PICS = [["".join(map(str, r)) for r in title.picture(n)] for n in range(6)]


def said(n, chosen=0):
    a, b = title.SAY[n]
    return a or title.OPTIONS[chosen], b


class Title(Game):
    def lit(self):
        self.until(lambda: self.z("room") == 0 and not self.z("clearing") and self.z("tlight") == len(title.HUE), 200)

    def shown(self):
        """-> the 63 rows of dots, and each row's two colours, of one frame"""
        lines, write, m = {}, self.m.write, self.m

        def spy(addr, v):
            if not addr & 0x1080:
                lines.setdefault(m.clk // 76, []).append((m.clk % 76, addr & 0x3F, v))
            write(addr, v)
        m.write = spy
        self.frame()
        del m.write
        rows = [w for _, w in sorted(lines.items())]
        rows = [([(c, r, v) for c, r, v in w if r in (GRP0, GRP1)], [(c, v) for c, r, v in w if r in (COLUP0, COLUP1, COLUBK)]) for w in rows]
        rows = [w for w in rows if len(w[0]) == 6][:126]
        assert len(rows) == 126, len(rows)
        assert {tuple((c, r) for c, r, _ in g) for g, _ in rows[::2]} == {((22, GRP0), (29, GRP1), (40, GRP0), (47, GRP1), (50, GRP0), (57, GRP1))}
        assert {tuple((c, r) for c, r, _ in g) for g, _ in rows[1::2]} == {((10, GRP0), (17, GRP1), (43, GRP0), (50, GRP1), (53, GRP0), (60, GRP1))}
        dots, ink = [], []
        for (a, tint), (b, none) in zip(rows[::2], rows[1::2]):
            assert [c for c, _ in tint] == [3, 10, 13] and tint[1][1] == tint[2][1] and not none
            dots.append("".join(f"{x:08b}{y:08b}" for (_, _, x), (_, _, y) in zip(a, b)))
            ink.append((tint[1][1], tint[0][1]))
        return dots, ink


def waits(_):
    """It waits: the pictures, their colours and the words, for as long as it takes to say everything twice."""
    g, out, seen, says = Title(ROM, SYM), [], set(), []
    g.lit()
    hue = [(title.HUE[z], title.BACK[z]) for z in title.ZONE]
    while g.n < 2300:
        dots, ink = g.shown()
        n = g.z("tslice") - g.sym["SL_MENU"]
        assert dots == PICS[n] and ink == hue, (g.n, n)
        seen.add(n)
        if not g.z("whalf"):
            a, b = g.said()
            assert (g.z("ink", 1), g.z("ink")) == (TELLS, DOES)
            if (a, b) not in says[-1:]:
                says.append((a, b))
    out.append((seen == set(range(6)), f"six pictures of the jerboa, each as it is drawn, in its own colours: {sorted(seen)}"))
    k = len(title.SAY)
    out.append((says[:2 * k] == [said(n) for n in range(k)] * 2, f"and the words take turns: {says[:k]}"))
    g.finish(out)
    return out


def ways(k):
    """Both choices, by the stick either way and by SELECT, and in by fire and by RESET."""
    g, out = Title(ROM, SYM), []
    for by_fire in (0, 1):
        g.lit()
        at = g.z("helper")
        assert at == k * by_fire                        # what was chosen before is still chosen
        for way in ("RLS", "LRS")[k]:
            g.press(**({"select": True} if way == "S" else {"stick": way}))
            at = 1 - at
            g.until(lambda: not g.z("whalf"))
            assert g.z("helper") == at and g.said() == said(0, at), (at, g.said())
        if at != k:
            g.press("R")
        dark = set()
        g.press(**({"fire": True} if by_fire else {"reset": True}))
        for f in range(200):
            if g.z("nextroom") != 0xFF or g.z("room"):
                break
            if f % 5 == 0:
                dots, ink = g.shown()
                assert dots in PICS
                dark.add(len({z for z, two in zip(title.ZONE, ink) if two == (0, 0)}))
            else:
                g.frame()
        assert min(dark) == 0 and max(dark) > 15 and len(dark) > 3, dark
        g.until(lambda: g.z("state") == POKE and g.z("room") == 3 and not g.z("clearing") and not g.z("beat"))
        g.until(g.settled)
        assert g.said() == data.SAY[("ASK", "WAKE")[k]], g.said()
        g.frames(20)
        g.press(reset=True)
        g.until(lambda: g.z("room") == 0)
    g.lit()
    out.append((g.z("helper") == k, f"{title.OPTIONS[k]}: chosen by the stick and by SELECT, begun by RESET and by fire, and RESET comes back to it"))
    g.finish(out)
    return out


def alone(part):
    """Left alone before the first mark, the title comes back after two minutes. A row that has begun, and a reading, wait."""
    g, out = Title(ROM, SYM), []
    g.lit()
    g.press(fire=True)
    g.until(lambda: g.z("state") == POKE and g.z("room") == 3 and not g.z("clearing") and not g.z("beat"))
    if part:
        g.press(fire=True)
        if part == 2:
            while g.z("state") != g.sym["S_JUDGE"]:
                g.frame("R")
    n = g.n
    while g.z("room") and g.n < n + 8200:
        g.frame()
    took = (g.n - n) / 60
    out.append((112 < took < 125 if not part else g.z("room") != 0, ("before the first mark, the title is back after two minutes", "a chart that has begun waits", "and so does the Judge")[part] + f" ({took:.0f} seconds)"))
    g.finish(out)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        jobs = [pool.submit(waits, 0)] + [pool.submit(ways, k) for k in range(2)] + [pool.submit(alone, k) for k in range(3)]
        report([r for j in jobs for r in j.result()])
