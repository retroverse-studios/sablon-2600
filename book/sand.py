"""The sand: a picture for each figure, poked into a patch of it, with the tracks of the jerboa who was there first.

The sand is a map of heights. Wind ripples and grains go on it, and then every poke and footprint is a dent with a rim.
Light comes in low from one side and shows them. It is dawn for the good figures, dusk for the bad ones, and moonlight
for the two that go either way.
"""
import io, math

import numpy as np
from PIL import Image, ImageFilter

WIDE, HIGH = 1240, 1759         # A5 at 212 dots to the inch
Y, X = np.mgrid[0:HIGH, 0:WIDE].astype(np.float32)
# the shade, the middle and the light of the sand, and where the light comes from
TIME = {"dawn": ((52, 24, 34), (214, 138, 78), (255, 232, 176), 205), "dusk": ((30, 14, 40), (158, 80, 80), (255, 186, 132), 318), "moon": ((10, 14, 34), (84, 98, 134), (222, 232, 248), 230)}


def cloud(r, size, seed_shape=None):
    """Smooth lumps about `size` dots across, from -1 to 1"""
    h, w = max(3, HIGH // size + 3), max(3, WIDE // size + 3)
    small = Image.fromarray((r.random((h, w)) * 255).astype(np.uint8))
    a = np.asarray(small.resize((WIDE, HIGH), Image.BICUBIC), np.float32)
    return (a - a.mean()) / (a.std() * 2.2 + 1e-6)


class Sand:
    def __init__(self, seed, ripples=1.0):
        self.r = np.random.default_rng(seed)
        bend = cloud(self.r, 420) * 60 + cloud(self.r, 150) * 14
        u = Y * .94 + X * .24 + bend
        wave = np.sin(u / 7.4)
        self.h = ripples * (wave * 1.0 + .35 * np.sin(u / 3.7 + 1)) * (0.72 + .28 * cloud(self.r, 260)) * 1.5 + cloud(self.r, 300) * 9
        self.pit = np.zeros_like(self.h)        # how dark it is down there

    def _box(self, x, y, rad):
        x0, x1, y0, y1 = int(max(0, x - rad)), int(min(WIDE, x + rad + 1)), int(max(0, y - rad)), int(min(HIGH, y + rad + 1))
        return None if x1 <= x0 or y1 <= y0 else (slice(y0, y1), slice(x0, x1))

    def smooth(self, x, y, rx, ry, much=1.0):
        """A patch brushed flat, for the figure to go on"""
        d = ((X - x) / rx) ** 4 + ((Y - y) / ry) ** 4
        k = much / (1 + np.exp(np.clip((d - 1) * 5, -50, 50)))
        flat = np.asarray(Image.fromarray(self.h).resize((WIDE // 40, HIGH // 40), Image.BOX).resize((WIDE, HIGH), Image.BICUBIC), np.float32)
        self.h = self.h * (1 - k) + flat * k

    def dent(self, x, y, a, b=None, turn=0, deep=10, rim=.32):
        """A push into the sand, a by b dots, and what it pushed up round the edge"""
        b = b or a
        s = self._box(x, y, max(a, b) * 2.1)
        if s is None:
            return
        dx, dy = X[s] - x, Y[s] - y
        c, n = math.cos(turn), math.sin(turn)
        d = np.sqrt(((dx * c + dy * n) / a) ** 2 + ((-dx * n + dy * c) / b) ** 2)
        way, p, q = np.arctan2(dy, dx), *self.r.random(2) * 6.3
        d = d * (1 + .025 * np.sin(way * 2 + p) + .02 * np.sin(way * 3 + q))      # nobody pokes a perfect circle
        bowl = -deep * np.clip(1 - d ** 2.6, 0, 1) ** .8
        self.h[s] += bowl + deep * rim * np.exp(-((d - 1.16) / .24) ** 2)
        if deep > 20:
            self.pit[s] = np.maximum(self.pit[s], np.clip(1 - d ** 3, 0, 1) * min(1, deep / 46))

    def mound(self, x, y, a, high):
        s = self._box(x, y, a * 2)
        if s:
            self.h[s] += high * np.exp(-(((X[s] - x) ** 2 + (Y[s] - y) ** 2) / a ** 2) ** 1.6)

    def groove(self, pts, wide=6, deep=5):
        """A line drawn with a tail or a stick"""
        for x, y in walk(pts, wide * .7):
            self.dent(x, y, wide, deep=deep * .42, rim=.12)

    def hops(self, pts, step=92, size=1.0, tail=False):
        """The tracks of somebody with two long back feet, who hops, and a tail that comes down between hops"""
        step, size = step * 1.35, size * 1.5
        w = list(walk(pts, step))
        for (x, y), (x2, y2) in zip(w, w[1:]):
            t = math.atan2(y2 - y, x2 - x)
            for side in (-1, 1):
                px, py = x - math.sin(t) * 13 * side * size, y + math.cos(t) * 13 * side * size
                self.dent(px, py, 13 * size, 5.2 * size, t, 9)
                for toe in (-.5, 0, .5):
                    self.dent(px + math.cos(t + toe) * 17 * size, py + math.sin(t + toe) * 17 * size, 3.6 * size, deep=4.5, rim=.2)
            if tail:
                mx, my = (x + x2) / 2, (y + y2) / 2
                self.dent(mx, my, 15 * size, 3 * size, t, 4)

    def light(self, when):
        dark, mid, bright, a = TIME[when]
        gy, gx = np.gradient(self.h + self.r.normal(0, .55, self.h.shape).astype(np.float32))
        lx, ly = math.cos(math.radians(a)), math.sin(math.radians(a))
        s = -(gx * lx + gy * ly)                 # a slope that faces the light is bright
        # shadows reach a little way down-light
        long = np.zeros_like(self.h)
        far = np.pad(self.h, 20, mode="edge")
        for k in (4, 8, 13, 19):
            dx, dy = round(lx * k), round(ly * k)
            up = far[20 + dy:20 + dy + HIGH, 20 + dx:20 + dx + WIDE]
            long = np.maximum(long, up - self.h - k * .33)
        v = .5 - s * .30 - np.clip(long, 0, 9) * .055
        v = v + cloud(self.r, 520) * .045 - self.pit * .30
        edge = ((X - WIDE / 2) / (WIDE * .72)) ** 2 + ((Y - HIGH * .47) / (HIGH * .70)) ** 2
        v = np.clip(np.clip(v, 0, 1) * (1 - .55 * np.clip(edge, 0, 1.3) ** 1.6), 1e-4, 1)
        v = v[..., None]
        d, m, b = (np.array(c, np.float32) for c in (dark, mid, bright))
        out = np.where(v < .5, d + (m - d) * (v / .5) ** .9, m + (b - m) * (np.maximum(v - .5, 0) / .5) ** 1.1)
        return Image.fromarray(np.clip(out + self.r.normal(0, 3.2, out.shape[:2])[..., None], 0, 255).astype(np.uint8))


def walk(pts, step):
    """Points along a curve through pts, step apart"""
    p = np.array(pts, float)
    if len(p) > 2:                               # a smooth curve through them all
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        fine = []
        for i in range(1, len(q) - 2):
            for t in np.linspace(0, 1, 60, endpoint=False):
                a, b, c, d = q[i - 1:i + 3]
                fine.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        p = np.array(fine + [q[-2]])
    out, left = [tuple(p[0])], step
    for a, b in zip(p, p[1:]):
        n = math.dist(a, b)
        while n >= left > 0:
            a = a + (b - a) * left / n
            out.append(tuple(a))
            n, left = math.dist(a, b), step
        left -= n
    return out


MX, TOP, ROW, OUT, POKE = 620, 440, 222, 142, 64     # the figure on the page


def ring(x, y, rx, ry, a=0, b=360, n=40):
    return [(x + rx * math.cos(math.radians(a + (b - a) * i / n)), y + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def road(s): s.hops([(250, 1800), (300, 1300), (235, 800), (330, 350), (290, -60)])
def people(s):
    for k in range(9):
        a, b = s.r.random(2)
        s.hops([(-60, 1700 * a), (400 + 300 * b, 200 + 1300 * b), (1300, 1700 * (1 - a) + 60)] if k % 2 else [(1200 * a, -60), (300 + 500 * b, 800), (1200 * (1 - a), 1820)], 84, .8 + .3 * b)
def prison(s):
    s.groove(ring(MX, 773, 440, 600), 17, 20)
    s.hops(ring(MX, 773, 345, 505, 100, 425), 86)
def meeting(s):
    s.hops([(-60, 1500), (180, 1360), (470, 1440), (560, 1440)], 88)
    s.hops([(1300, 1260), (1080, 1400), (800, 1440), (690, 1440)], 88, 1.15)
def great(s): s.hops([(-40, 1640), (330, 1560), (800, 1500), (1010, 1180), (930, 760), (1010, 330), (1080, -50)], 70)
def lesser(s): s.hops([(130, 1800), (240, 1480), (180, 1010)], 175, 1.1)
def seeds(s, x, y, n, spread):
    for _ in range(n):
        a, b = s.r.normal(0, spread, 2)
        s.mound(x + a, y + b * .6, 12 + 5 * s.r.random(), 9)
def gain(s):
    s.hops([(-60, 1240), (240, 1500), (560, 1540)], 88)
    seeds(s, 800, 1530, 46, 62)
def loss(s):
    s.hops([(420, 1520), (760, 1500), (1010, 1250), (960, 700), (1090, 250), (1300, 90)], 92)
    for x, y in walk([(470, 1560), (800, 1545), (1055, 1270), (1005, 700), (1130, 270)], 175):
        s.mound(x, y, 14, 9)
def joy(s): s.hops([(-50, 1500), (260, 1420), (420, 1580), (250, 1660), (190, 1480), (480, 1400), (790, 1500), (890, 1630), (700, 1660), (680, 1490), (960, 1380), (1070, 1000), (980, 820), (900, 960), (1080, 1000), (1300, 760)], 74, .92)
def sorrow(s):
    p = [(1050, -40), (1010, 500), (1040, 1000), (960, 1420), (700, 1540)]
    s.groove(p, 13, 15); s.hops(p, 44, .95)
def girl(s):
    x, y = 330, 1490
    for k in range(6):
        s.groove(ring(x + 62 * math.cos(k * math.pi / 3), y + 62 * math.sin(k * math.pi / 3), 40, 40, n=24), 9, 12)
    s.groove(ring(x, y, 24, 24, n=20), 9, 12)
    s.hops([(1300, 1650), (900, 1580), (500, 1530)], 88, .9)
def boy(s):
    s.hops([(-60, 330), (190, 520), (170, 900), (230, 1300), (420, 1470)], 150, 1.15)
    s.groove([(440, 1480), (640, 1530), (800, 1535)], 26, 12); s.mound(880, 1540, 62, 17)
def white(s): pass
def red(s):
    for _ in range(46):
        x, y, t = 110 + 1020 * s.r.random(), s.r.choice([190 + 160 * s.r.random(), 1420 + 230 * s.r.random()]), s.r.random() * 6.3
        s.dent(x, y, 34 + 26 * s.r.random(), 7, t, 9)
    s.hops([(1300, 1150), (1010, 1080), (1090, 700), (1000, 420)], 60)
def burrow(s, x, y):
    s.dent(x, y, 120, 84, 0, 60, .2); s.mound(x, y + 128, 92, 12)
def head(s): s.hops([(-60, 1180), (170, 1330), (420, 1560), (690, 1560)], 88); burrow(s, 860, 1500)
def tail(s): burrow(s, 340, 1500); s.hops([(480, 1560), (780, 1590), (1040, 1430), (1120, 1100), (1300, 960)], 88)


SCENE = {"1111": road, "2222": people, "1221": prison, "2112": meeting, "2211": great, "1122": lesser, "2121": gain, "1212": loss,
         "1222": joy, "2221": sorrow, "1211": girl, "1121": boy, "2212": white, "2122": red, "2111": head, "1112": tail}


def plate(key, when):
    s = Sand(int(key) + 7, .12 if key == "2212" else 1)
    s.smooth(MX, TOP + 1.5 * ROW, 262, 470)
    SCENE[key](s)
    if key in ("2222", "1221"):
        s.smooth(MX, TOP + 1.5 * ROW, 232, 440, .9)
    for r, one in enumerate(key):
        for x in ([MX] if one == "1" else [MX - OUT, MX + OUT]):
            s.dent(x + s.r.normal(0, 5), TOP + r * ROW + s.r.normal(0, 5), POKE + s.r.normal(0, 2), POKE * .95, 0, 34, .26)
    out = io.BytesIO()
    s.light(when).filter(ImageFilter.UnsharpMask(1.2, 50, 2)).save(out, "JPEG", quality=78, optimize=True)
    return out.getvalue()


def cover(font, back=False):
    """The name written in the sand with a finger. On the back, only the way out"""
    from PIL import ImageDraw, ImageFont
    s = Sand(31 if back else 30)
    if back:
        s.smooth(MX, 700, 210, 330)
        burrow(s, 300, 1330)
        s.hops([(430, 1390), (700, 1440), (980, 1330), (1090, 1010), (1010, 600), (1090, 240), (1300, 90)], 88)
        for r, one in enumerate("1112"):
            for x in ([MX] if one == "1" else [MX - 95, MX + 95]):
                s.dent(x, 480 + r * 150, 44, 42, 0, 30, .26)
    else:
        s.smooth(MX, 400, 560, 235)
        big = ImageFont.truetype(font, 330)
        m = Image.new("L", (WIDE, HIGH))
        d = ImageDraw.Draw(m)
        x0, y0, x1, y1 = d.textbbox((0, 0), "SABLON", font=big)
        k = (WIDE - 150) / (x1 - x0)
        big = ImageFont.truetype(font, int(330 * k))
        x0, y0, x1, y1 = d.textbbox((0, 0), "SABLON", font=big)
        d.text(((WIDE - x0 - x1) / 2, 400 - (y0 + y1) / 2), "SABLON", font=big, fill=255)
        cut = np.asarray(m.filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
        lip = np.asarray(m.filter(ImageFilter.GaussianBlur(11)), np.float32) / 255
        s.h += lip * 9 - cut * 34
        s.pit = np.maximum(s.pit, cut * .8)
        s.smooth(MX, 1180, 250, 440)
        for r, one in enumerate("2121"):
            for x in ([MX] if one == "1" else [MX - 125, MX + 125]):
                s.dent(x + s.r.normal(0, 4), 895 + r * 190, 57, 54, 0, 34, .26)
        s.hops([(-60, 1690), (180, 1560), (230, 1230), (190, 900), (330, 690)], 88)
    out = io.BytesIO()
    s.light("dawn").filter(ImageFilter.UnsharpMask(1.2, 50, 2)).save(out, "JPEG", quality=78, optimize=True)
    return out.getvalue()


if __name__ == "__main__":
    import sys
    from concurrent.futures import ProcessPoolExecutor
    WHEN = lambda k: "moon" if k in ("2222", "2112") else "dawn" if k in ("2211", "1122", "2121", "1222", "1211", "2212", "2111") else "dusk"
    with ProcessPoolExecutor(3) as many:
        for k, b in zip(SCENE, many.map(plate, SCENE, map(WHEN, SCENE))):
            open(f"{sys.argv[1]}/{k}.jpg", "wb").write(b)
