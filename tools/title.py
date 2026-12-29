"""The title screen: a jerboa on a dune at night, beside the marks it has just made.

    python3 tools/title.py OUTDIR               the pictures, their colours and the words, for src/title.inc
    python3 tools/title.py OUT.png [SCALE]      a look at every picture, in its colours

96 dots by 63 rows, and then the kit's two lines of words. The rows are in 22 zones, ZONE. Each has a colour for the
drawing, HUE, and one for what is behind it, BACK: the evening sky, and the sand.
The drawing is smooth shapes, eight times too big and then made smaller, with the fine points put in dot by dot.
"""
import math, os, sys

from PIL import Image, ImageDraw

W, H, ASPECT, BIG = 96, 63, 1.17, 8             # a dot is narrower than a row is high
JX = 60                                         # the middle of the jerboa


def dune(x):
    """The row where the sand begins"""
    return 48.7 - 1.2 * math.exp(-((x - 60) / 20) ** 2) + 0.9 * math.sin(x / 13)


def draw(eyes="open", tail=0, twinkle=0):
    im = Image.new("L", (W * BIG, H * BIG), 0)
    d = ImageDraw.Draw(im)

    def poly(pts, on=1, about=JX):              # x from the middle, in rows; y in rows
        d.polygon([((about + x * ASPECT) * BIG, y * BIG) for x, y in pts], fill=255 * on)

    def oval(x, y, rx, ry, on=1, about=JX):
        d.ellipse([(about + (x - rx) * ASPECT) * BIG, (y - ry) * BIG, (about + (x + rx) * ASPECT) * BIG, (y + ry) * BIG], fill=255 * on)

    def line(pts, wide, on=1):
        pts = [((JX + x * ASPECT) * BIG, y * BIG) for x, y in pts]
        d.line(pts, fill=255 * on, width=int(wide * BIG), joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = wide * BIG / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=255 * on)
    # the moon, a crescent
    oval(0, 24.5, 6.6, 6.6, about=17)
    oval(3.4, 23.2, 5.9, 5.9, 0, about=17)
    # the tail: up behind it, or down on the sand with its tuft making a mark
    if tail:
        line([(7, 43), (12, 45.5), (17, 45), (21, 42), (23.5, 38)], 1.3)
        oval(24.3, 35.4, 1.9, 3.1)
    else:
        line([(7, 43), (11, 41), (15, 37), (17.5, 32), (18.5, 27.5)], 1.3)
        oval(18.9, 24.3, 1.9, 3.3)
    # the ears, long and upright, the far one behind
    poly([(-3.0, 27), (-1.2, 18.4), (0.6, 16.0), (2.0, 18.4), (1.8, 27)])
    poly([(-9.6, 27), (-9.6, 18.4), (-8.0, 16.0), (-6.0, 18.4), (-4.4, 27)])
    poly([(-8.2, 25), (-8.4, 19.4), (-7.9, 18.6), (-7.1, 19.4), (-6.2, 25)], 0)
    poly([(-1.5, 25), (0.0, 19.4), (0.6, 18.6), (1.0, 19.4), (0.6, 25)], 0)
    # the head, the body, and the big back leg
    oval(-3.4, 29.6, 7.2, 5.9)
    poly([(-9.4, 29), (-12.6, 31.4), (-11.8, 33.0), (-8, 34.0)])
    oval(2.4, 39.0, 7.4, 7.6)
    # the haunch, set off by a dark line
    oval(4.2, 41.4, 5.6, 5.0, 0)
    oval(4.6, 41.8, 4.9, 4.5)
    poly([(4.0, 45), (6.6, 45), (3.2, 48.8), (-6.8, 48.8), (-6.8, 47.0), (1.4, 47.0)])
    # the small front paws, held up
    line([(-3.6, 37.2), (-7.4, 38.6), (-8.6, 37.0)], 1.7)
    out = im.resize((W, H), Image.BOX).point(lambda v: 255 * (v > 127))
    px = out.load()

    def dots(x, y, art):                        # "#" is lit, "-" is dark, "." is left alone
        for j, r in enumerate(art.split()):
            for i, ch in enumerate(r):
                if ch != "." and 0 <= x + i < W and 0 <= y + j < H:
                    px[x + i, y + j] = 255 * (ch == "#")
    # The console shows every other line of a strip, so a thing one row high is half gone: the eye is big.
    ex = JX - 9
    if eyes == "shut":
        dots(ex, 29, "------- -------")
    else:
        dots(ex, 26, ".-----. ------- ------- ------- ------- .-----.")
        at = 1 if eyes == "open" else 4         # the light in it, which says where it looks
        dots(ex + at, 27, "## ##")
    for x in range(W):                          # the top of the dune. Under it the sand is the colour behind
        for y in range(46, SAND):
            px[x, y] = 255 * (y >= dune(x)) or px[x, y]
    for r, one in enumerate((0, 1, 1, 0)):      # and there, a figure: two marks, one, one, and two, in the game's colours
        for x in ([17] if one else [8, 26]):
            dots(x, SAND + r * 3, "######## ########")
    for x, y in ((36, 21), (90, 18), (32, 34), (5, 39), (45, 41)):
        dots(x, y, ".#. ### .#." if (x + twinkle) % 3 else "... .#. ...")
    return out


LETTERS = {                                     # 13 by 12. S, O and N are ESPERON's
    "S": "..#########.. .###########. ###.......### ###.......... ###.......... .##########.. ..##########. ..........### ..........### ###.......### .###########. ..#########..",
    "A": "..#########.. .###########. ###.......### ###.......### ###.......### ###.......### ############# ############# ###.......### ###.......### ###.......### ###.......###",
    "B": "###########.. ############. ###.......### ###.......### ###......###. ###########.. ############. ###......#### ###.......### ###.......### ############. ###########..",
    "L": "###.......... ###.......... ###.......... ###.......... ###.......... ###.......... ###.......... ###.......... ###.......... ###.......... ############# #############",
    "O": "..#########.. .###########. ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### .###########. ..#########..",
    "N": "###.......### ####......### #####.....### ######....### ###.###...### ###..###..### ###...###.### ###....###### ###.....##### ###......#### ###.......### ###.......###",
}
NAME, NAME_ROW = "SABLON", 2
SAND = 51                                       # the row where the picture is all sand
ZONE = [0] * 4 + [1] * 2 + [2] * 2 + [3] * 2 + [4] * 2 + [5] * 3 + [6] * 3 + [7 + i // 3 for i in range(45)]
HUE = [0x1E, 0x1C, 0x2C, 0x3C, 0x4A, 0x5A]      # the name, like the end of a sunset
HUE += [0x1E, 0x1E, 0x2E, 0x2E, 0x2C, 0x2C, 0x2A, 0x3A, 0x3A, 0x38, 0x38, 0x28]        # the moon and the jerboa
HUE += [0x4A, 0x1E, 0x9C, 0xCC]                 # the marks, in the colours of the four rows of a figure
BACK = [0] * 6 + [0x80] * 3 + [0x70] * 3 + [0x60] * 3 + [0x50] * 3 + [0x24] * 2 + [0x22] * 2
SCENE = 6                                       # the first zone under the name: after fire a rainbow runs through these
# The two lines of words: white tells, over yellow for what the stick and fire do. OPTION is the choice that is made.
OPTIONS = ["YOU POKE THE SAND", "THE JERBOA DOES IT"]
OPTION = None
SAY = [(OPTION, "FIRE: BEGIN"), (OPTION, "LEFT, RIGHT: CHANGE"), ("THE JERBOA LOST COUNT.", "DOWN: HOW IT WORKS"), ("ODD OR EVEN, IT SAYS.", "FIRE: BEGIN")]
EYES = ("open", "shut", "aside")                # picture = eyes + 3 when the tail is down
LOOKS = [(0, 150), (1, 7), (0, 90), (2, 70), (0, 40), (1, 6), (0, 9), (1, 6), (0, 120), (2, 45)]


def picture(n):
    im = draw(EYES[n % 3], n // 3, n // 3)
    for i, ch in enumerate(NAME):
        for y, row in enumerate(LETTERS[ch].split()):
            for x, v in enumerate(row):
                if v == "#":
                    im.putpixel((4 + i * 15 + x, NAME_ROW + y), 255)
    return [[int(im.getpixel((x, y)) > 0) for x in range(W)] for y in range(H)]


def main(out):
    from data import line, quoted, row
    from ink import DOES, TELLS, does
    assert len(ZONE) == H and len(HUE) == len(BACK) == max(ZONE) + 1
    lines = OPTIONS + sorted({t for two in SAY for t in two if t})
    assert not any(map(does, OPTIONS)) and all(does(b) and not (a and does(a)) for a, b in SAY)
    head = "; Made by tools/title.py. Do not edit.\n"

    def table(name, vals):
        return (name + "\n" if name else "") + "".join(row(vals[i:i + 16]) for i in range(0, len(vals), 16))
    for n in range(6):
        g = picture(n)                          # a strip of 8 dots is 63 bytes, the bottom row first, and one over: four to a page
        with open(os.path.join(out, f"title_pic{n}.inc"), "w") as f:
            f.write(head + "".join(table("", [sum(v << (7 - i) for i, v in enumerate(r[k:k + 8])) for r in reversed(g)] + [0]) for k in range(0, W, 8)))
    with open(os.path.join(out, "title_zone.inc"), "w") as f:
        f.write(head + f"TI_ZONES = {len(HUE)}\nTI_SCENE = {SCENE}\n" + table("", ZONE[::-1]))
    with open(os.path.join(out, "title_say.inc"), "w") as f:
        f.write(head + f"TI_SAYS = {len(SAY)}\nTI_LINES = {len(lines)}\nTI_TELLS = ${TELLS:02X}\nTI_DOES = ${DOES:02X}\nTI_LOOKS = {len(LOOKS)}\n" + table("TiHue", HUE) + table("TiBack", BACK) + table("TiLook", [a for a, _ in LOOKS])
                + table("TiLong", [b for _, b in LOOKS]) + table("TiUpper", [lines.index(a) if a else 0xFF for a, _ in SAY])
                + table("TiLower", [lines.index(b) for _, b in SAY]) + "TiWords\n" + "".join(f"        .byte {quoted(line(t))} ; {t}\n" for t in lines))


def look(path, scale=3):
    from palette import rgb
    im = Image.new("RGB", (3 * 100, 2 * 70))
    for n in range(6):
        for y, row in enumerate(picture(n)):
            for x, v in enumerate(row):
                im.putpixel((n % 3 * 100 + x, n // 3 * 70 + y), rgb((HUE if v else BACK)[ZONE[y]]))
    im.resize((int(im.width * 1.71 * scale), im.height * 2 * scale), 0).save(path)


if __name__ == "__main__":
    look(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3) if sys.argv[1].endswith(".png") else main(sys.argv[1])
