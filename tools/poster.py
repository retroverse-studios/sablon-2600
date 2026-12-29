#!/usr/bin/env python3
"""A poster of the sixteen figures, and their pictures for the manual.

    python3 tools/poster.py OUT_DIR

Writes, in OUT_DIR:
  sablon-poster-a3.pdf    all sixteen, with what each means, and how to do it all with a pencil. A3, and it prints well at A2
  poster-small.jpg        a small one for the web page
and site/img/fig-*.svg, a small picture of each figure for the manual.

The figures and their colours are the cartridge's, from tools/shield.py, and the names are in its own lettering. What
each means comes from words/figures.txt. They go in pairs: in all but the first two pairs, one is the other upside down.
Chrome makes the PDF, so every dot stays sharp at any size. Needs Pillow, Chrome and pdftoppm.
"""
import base64, os, subprocess, sys, tempfile

from PIL import Image

import data, shield as S
from how import glyph
from palette import rgb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SITE = "sablon-2600.retroverse.studio"
NIGHT, SAND, GOLD, PAPER, INK, SOFT = "#32180f", "#c98d4e", "#f4cf5c", "#fbf3e4", "#2a1710", "#7a5a44"
FLAT = ["#c83c3c", "#dcae1e", "#3f7fd0", "#4f9a35"]         # fire, air, water, earth: the cartridge's four, for white paper
MORE = {r[0]: r[1:] for r in data.table("figures.txt")}


def picture(key):
    """A figure as the cartridge draws it large, on black: 192 by 200"""
    im, ink = Image.new("RGB", (192, 200)), S.big_colours()
    low = S.BIGLOW[3]
    for r, one in enumerate(key):
        for left in S.BIGSQ[int(one == "1")]:
            for y in range(S.BIGDOT):
                line = S.BIGLOW[r] + y
                top = 2 * (S.BIGLOW[0] + S.BIGDOT - 1 - line)
                im.paste(rgb(ink[line]), ((left - 14) * 16, top, (left - 10) * 16, top + 2))
    assert low >= 0
    return im


def dots(rows, colour, dot):
    """Rows of # and . as an SVG, each dot `dot` mm wide"""
    w, h = len(rows[0]), len(rows)
    path = "".join(f"M{x} {y}h1v1h-1z" for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#")
    return (f'<svg width="{w * dot:.3f}mm" height="{h * dot * 8 / 7:.3f}mm" viewBox="0 0 {w} {h}" preserveAspectRatio="none" '
            f'shape-rendering="crispEdges"><path fill="{colour}" d="{path}"/></svg>')


def line(text):
    """A line in the cartridge's lettering, 5 rows, the letters set close together"""
    return [".".join(p) for p in zip(*map(glyph, text))]


def figure(key, size="", ground=""):
    """A figure as an SVG, 12 by 12.5"""
    h = "".join(f'<rect x="{x}" y="{r * 3.25}" width="4" height="2.75" fill="{FLAT[r]}"/>' for r, one in enumerate(key) for x in ([4] if one == "1" else [0, 8]))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 14 14.5" {size}>{ground}{h}</svg>'


def fonts():
    out = ""
    for name, weight, f in (("Alegreya Sans", 400, "alegreya-sans-latin-400-normal"), ("Alegreya Sans", 700, "alegreya-sans-latin-700-normal")):
        with open(os.path.join(ROOT, "site", "fonts", f + ".woff2"), "rb") as b:
            out += f"@font-face {{ font-family:'{name}'; font-weight:{weight}; src:url(data:font/woff2;base64,{base64.b64encode(b.read()).decode()}); }}"
    return out


STEPS = [("POKE", "Ask something you can answer with a yes or a no. Make sixteen rows of marks, right to left, without counting."),
         ("COUNT", "An odd row is one dot and an even row is two. Four rows make a figure. That gives you four."),
         ("STACK", "Take the top row of all four, the right one on top. That is figure five. The other rows make six, seven and eight."),
         ("ADD", "Add them in pairs, a row at a time. Odd is one dot, even is two. Four figures, then two, then the Judge.")]


def poster():
    h = "".join(f'<div class="c">{figure(k, "class=f")}{dots(line(n), INK, .62)}<i>{MORE[n][0]}</i><p>{MORE[n][1]}</p></div>' for k, n in S.NAMES.items())
    how = "".join(f"<div>{dots(line(t), GOLD, .8)}<p>{p}</p></div>" for t, p in STEPS)
    return f"""<style>{fonts()} @page {{ size:297mm 420mm; margin:0; }} body {{ margin:0; }} svg {{ display:block; }} p {{ margin:0; }}
main {{ width:297mm; height:420mm; background:{NIGHT}; color:{PAPER}; font:400 4.1mm/1.25 'Alegreya Sans'; display:flex; flex-direction:column; align-items:center; justify-content:space-between; box-sizing:border-box; padding:12mm 0 9mm; overflow:hidden; -webkit-print-color-adjust:exact; }}
.b {{ display:grid; grid-template-columns:repeat(4,65mm); gap:3mm; }}
.c {{ background:{PAPER}; color:{INK}; border-radius:1.6mm; height:75mm; display:flex; flex-direction:column; align-items:center; box-sizing:border-box; padding:5mm 4mm 0; text-align:center; }}
.f {{ height:36mm; margin-bottom:3mm; }} .c i {{ color:{SOFT}; margin:1.6mm 0 .8mm; font-size:4.3mm; }} .c p {{ line-height:1.2; text-wrap:balance; }}
.h {{ display:grid; grid-template-columns:repeat(4,61mm); gap:7mm; }} .h p {{ margin-top:2.4mm; }}
footer {{ display:flex; flex-direction:column; align-items:center; gap:2.2mm; color:{SAND}; }}</style>
<main>{dots(line("SABLON"), GOLD, 3)}<div class="b">{h}</div><div class="h">{how}</div>
<footer>{dots(line("RED IS FIRE, YELLOW IS AIR, BLUE IS WATER, GREEN IS EARTH. IT PREDICTS NOTHING."), PAPER, .5)}{dots(line(SITE.upper()), SAND, .5)}</footer></main>"""


def chrome(html, out):
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "page.html")
        with open(page, "w") as f:
            f.write('<!doctype html><meta charset="utf-8">' + html)
        for go in (1, 2, 3):                                # a busy computer can make it give up
            try:
                return subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={d}/profile",
                                       f"--print-to-pdf={out}", "file://" + page], check=True, capture_output=True, timeout=60)
            except subprocess.SubprocessError:
                if go == 3:
                    raise


def main(out):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    for key in S.NAMES:
        with open(os.path.join(ROOT, "site", "img", f"fig-{key}.svg"), "w") as f:
            f.write(figure(key, 'width="56" height="58"', f'<rect x="-1" y="-1" width="14" height="14.5" rx="1" fill="{PAPER}"/>'))
    pdf = os.path.join(out, "sablon-poster-a3.pdf")
    chrome(poster(), pdf)
    got = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, check=True).stdout
    assert int(got.split("Pages:")[1].split()[0]) == 1, got
    big = os.path.join(out, "poster-big")
    subprocess.run(["pdftoppm", "-singlefile", "-scale-to-x", "1400", "-scale-to-y", "-1", "-png", pdf, big], check=True)
    im = Image.open(big + ".png").convert("RGB")
    im.resize((700, round(im.height / 2)), Image.LANCZOS).save(os.path.join(out, "poster-small.jpg"), quality=85)
    os.remove(big + ".png")
    print(f"the poster in {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
