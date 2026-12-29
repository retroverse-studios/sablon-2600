"""The beginner's book: how to do geomancy, and what each of the sixteen figures is supposed to mean.

    python3 book/make.py [--keep]      writes site/sablon-book.pdf (88 pages of A5) and site/print/book-small.jpg

The words are in figures.txt and pages.py, the sums and the drawings in draw.py, and the sand in sand.py. The figures,
the rules and the cartridge's own readings come from tools/ and words/, so the book and the cartridge cannot disagree.
Needs Pillow, numpy, fonttools with brotli, pypdf, Chrome (set CHROME to its path if it is elsewhere), pdftotext and
pdftoppm. It fails if a page does not fit, if any words are missing from the PDF, or if a page is not where the text
says it is. --keep writes the PDF to /tmp even if a page does not fit, to look at.
"""
import base64, html, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

from fontTools.ttLib import TTFont
from PIL import Image
from pypdf import PdfReader, PdfWriter

import pages, sand
from draw import GOOD, KEYS, LATIN, NAME, WHEN, figure, swapped, turned

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "site", "sablon-book.pdf")
FONTS = os.path.join(ROOT, "site", "fonts")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PAGES = 88
FIELDS = ["means", "is", "good", "bad", "asked", "tracks"]


def words():
    out = {}
    for block in re.split(r"^# ", open(os.path.join(HERE, "figures.txt"), encoding="utf8").read(), flags=re.M)[1:]:
        k, *lines = block.strip().split("\n")
        out[k] = d = dict(line.split(": ", 1) for line in lines)
        assert list(d) == FIELDS, k
    assert list(out) == KEYS
    return out


WORDS = words()


def curl(t):
    """Straight quotes in the files, printers' quotes on the page. Tags are left alone."""
    parts = re.split(r"(<[^>]+>)", t)
    for k in range(0, len(parts), 2):
        shut = k and parts[k - 1].startswith("</")      # a quote straight after </i> ends what was said
        p = re.sub(r'([\s(])"' if shut else r'(^|[\s(])"', r"\1“", parts[k]).replace('"', "”").replace("'", "’")
        # a short sum stays on one line
        parts[k] = re.sub(r"(?<![\d,.])\d[\d,]*(?: [+×=−] \d[\d,]*){1,5}", lambda m: m[0].replace(" ", "\u00a0"), p)
    return "".join(parts)


def two(k, d):
    """The two pages of a figure: the sand, and the words"""
    q, a = d["asked"].split(" | ")
    kind = ["A bad one", "Either way", "A good one"][GOOD[k]]
    up, out = turned(k), swapped(k)
    over = "It is the same upside down." if up == k else f"Upside down, it is {NAME[up]}."
    over = f"Upside down or inside out, it is {NAME[up]}." if up == out else f"{over} Inside out, it is {NAME[out]}."
    return [
        (f"p{k}", "plate", f'<img src="PLATE{k}" alt="{NAME[k]}, poked in the sand">'),
        (f"w{k}", "words", f"""<h2>{NAME[k]}</h2><p class="part"><i>{LATIN[k]}</i> &nbsp;·&nbsp; {d['means']} &nbsp;·&nbsp; {kind}</p>
<div class="side">{figure(k, 17)}<p>{d['is']}</p></div>
<h3>Good for</h3><p>{d['good']}</p><h3>Not so good for</h3><p>{d['bad']}</p>
<div class="asked"><p><b>{q}</b></p><p>{a}</p></div>
<h3>The tracks</h3><p>{d['tracks']}</p>
<p class="kin">{figure(up, 6)}{figure(out, 6) if out != up else ""}<span>{over} {'It can be the Judge.' if sum(map(int, k)) % 2 == 0 else 'It can never be the Judge.'}</span></p>"""),
    ]


def book():
    out = pages.before({k: d["means"] for k, d in WORDS.items()})
    for k, d in WORDS.items():
        out += two(k, d)
    out += pages.after()
    at = {i: n + 1 for n, (i, _, _) in enumerate(out)}
    assert len(at) == len(out) and all(at[f"p{k}"] % 2 == 0 for k in KEYS)      # the sand faces its words
    contents = '<ul class="contents">' + "".join(f'<li><a href="#{i}"><span>{t}</span><i></i><b>{at[i]}</b></a></li>' for i, t in pages.CONTENTS) + "</ul>"
    body = "".join(f'<section class="{c}" id="{i}" data-n="{at[i]}">{curl(t.replace("@CONTENTS@", contents))}</section>\n' for i, c, t in out)
    return out, at, re.sub(r"@(\w+)@", lambda m: f'<a href="#{m[1]}">{at[m[1]]}</a>', body)


def b64(b, kind):
    return f"data:{kind};base64," + base64.b64encode(b if isinstance(b, bytes) else open(b, "rb").read()).decode()


CSS = """
@page { size: 148mm 210mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; }
body { font: 11.2pt/15.2pt 'AS', sans-serif; color: #2a1710; --ink: #8a4a14; --pale: #fbf1df; --line: #e3cfae; }
section { width: 148mm; height: 210mm; padding: 16mm 16mm 19mm; break-after: page; position: relative; overflow: hidden; }
section:last-child { break-after: auto; }
section::after { content: attr(data-n); position: absolute; bottom: 9mm; left: 0; right: 0; text-align: center; font: 9.5pt 'LL'; color: #a08a74; }
h1, h2, h3 { font-family: 'LL', serif; font-weight: 400; color: var(--ink); }
h2 { font-size: 20.5pt; line-height: 25pt; margin-bottom: 3mm; } h3 { font-size: 12.8pt; line-height: 17pt; margin: 3.4mm 0 .6mm; }
p { margin-bottom: 2.3mm; } a { color: inherit; text-decoration: none; } p a { text-decoration: underline; text-decoration-color: #cfae82; text-underline-offset: 2px; }
.part { color: #8b7261; font-size: 11pt; margin: -2.4mm 0 3.4mm; }
ul, ol { margin: 0 0 2.4mm 5.6mm; } li { margin-bottom: 1.1mm; } ul { list-style: none; } ul li { position: relative; }
ul:not([class]) > li::before, ul.steps > li::before { content: ''; position: absolute; left: -4.6mm; top: 2mm; width: 1.5mm; height: 1.5mm; border-radius: 50%; background: var(--ink); }
ul.steps li { margin-bottom: 1.9mm; }
table { border-collapse: collapse; } td, th { text-align: left; vertical-align: top; }
.plain { width: 100%; margin: 1.5mm 0 3.2mm; font-size: 10.6pt; line-height: 13.6pt; } .plain td, .plain th { border-bottom: .25mm solid var(--line); padding: 1.1mm 2.5mm 1.1mm 0; } .plain th { color: var(--ink); white-space: nowrap; }
.plain .dots { vertical-align: middle; } .rule th { white-space: normal; width: 24%; } .rows4 th { font: 13pt 'LL'; width: 22mm; } .planets { font-size: 10.2pt; line-height: 12.4pt; } .planets td, .planets th { padding: .7mm 2mm .7mm 0; }
.two td, .two th { width: 50%; } .houses td:nth-child(odd) { width: 8mm; color: var(--ink); font-weight: 700; } .houses td:nth-child(2) { width: 44%; } .marks td { vertical-align: middle; }
.odds td { padding: .9mm 2mm .9mm 0; } .odds td:first-child { width: 42mm; } .odds i { display: block; height: 3mm; margin-top: .9mm; background: #c98d4e; border-radius: 1mm; } .odds td:last-child { text-align: right; white-space: nowrap; } .xor td, .xor th { width: 50%; }
.fig, .dots { display: block; } .fig { max-width: 100%; margin: 2mm auto 3mm; } .dots { display: inline-block; vertical-align: -1.5mm; }
.fig text { text-anchor: middle; font-family: 'AS'; fill: #6b5140; } .fig .l { fill: none; stroke: #b98a55; stroke-width: .3; stroke-linecap: round; } .fig .lit { fill: #f8e3bf; } .fig .o { fill: none; stroke: #b98a55; stroke-width: .35; } .fig .d { fill: none; stroke: #dcc4a0; stroke-width: .25; }
.line4 { display: flex; justify-content: center; gap: 10mm; margin: 2.4mm 0 3.4mm; } .couples, .eight { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2.4mm 2mm; margin: 2mm 0 3mm; text-align: center; } .eight { grid-template-columns: repeat(4, 1fr); } .couples .dots { margin: 0 1.4mm; } small { display: block; font-size: 8.6pt; line-height: 11pt; color: #6b5140; margin-top: 1mm; }
.cover, .plate, .back, .sixteen { padding: 0; } .cover::after, .plate::after, .back::after, .sixteen::after, .mine::after { content: none; } .plate img, .cover img, .back img { position: absolute; inset: 0; width: 148mm; height: 210mm; display: block; }
.cover p { position: absolute; left: 0; right: 0; text-align: center; font-family: 'LL'; color: #3a1a14; } .cover .sub { top: 67mm; font-size: 21pt; line-height: 26pt; } .cover .by { bottom: 11mm; font-size: 14pt; }
.sixteen { background: #32180f; color: #f3dcb8; display: flex; align-items: center; padding: 0 22mm; } .sixteen h2 { color: #f4cf5c; font-size: 34pt; line-height: 40pt; } .sixteen .part { color: #d9b98c; margin-top: 0; }
.mine { display: flex; align-items: center; text-align: center; } .mine > div { width: 100%; } .line { border-bottom: .3mm solid #c9a878; height: 13mm; margin: 0 6mm 8mm; } .mine .line + h2 { margin-top: 12mm; }
.contents { margin: 0; } .contents li { margin: 0 0 3.5mm; } .contents li a { display: flex; align-items: baseline; gap: 2mm; font-size: 12pt; } .contents li i { flex: 1; border-bottom: .3mm dotted #c3a986; } .contents li b { color: var(--ink); }
.glance ul { margin: 0; } .glance li { display: flex; align-items: center; gap: 4mm; border-bottom: .25mm solid var(--line); padding: .4mm 0; margin: 0; } .glance li::before { content: none !important; } .glance .dots { vertical-align: 0; } .glance span { flex: 1; } .glance b { color: var(--ink); } .glance i { font-style: normal; color: #8b7261; }
.words h2 { font-size: 25pt; line-height: 30pt; } .words .part { margin-top: -2mm; } .side { display: flex; gap: 6mm; align-items: center; margin: 2mm 0 1mm; } .side .dots { flex: none; } .side p { margin: 0; font-size: 11.8pt; line-height: 16pt; }
.asked { background: var(--pale); border-left: 1mm solid var(--ink); padding: 2.6mm 4mm .6mm; margin: 4.4mm 0; } .asked p { margin-bottom: 1.6mm; } .kin { display: flex; gap: 3mm; align-items: center; border-top: .25mm solid var(--line); padding-top: 3mm; margin-top: 5mm; font-size: 10.2pt; line-height: 13.4pt; color: #6b5140; } .kin .dots { flex: none; }
.sayings ul { margin: 0; } .sayings li { display: flex; gap: 3.4mm; align-items: center; border-bottom: .25mm solid var(--line); padding: .42mm 0; margin: 0; font-size: 10.5pt; line-height: 12.6pt; } .sayings li::before { content: none !important; } .sayings .dots { flex: none; } .sayings b { color: var(--ink); } .sayings.judge li { padding: 2.6mm 0; font-size: 11.2pt; line-height: 15pt; } .sayings.judge i { color: #6b5140; }
.tale p { margin-bottom: 2.2mm; }
.six { display: grid; grid-template-columns: repeat(2, 1fr); gap: 6mm 7mm; margin-top: 4mm; } .blank { width: 100%; } .blank td { border: .25mm solid #d5b98f; height: 9.4mm; } .blank td:last-child { width: 11mm; } .blank .n td { height: 8mm; border: 0; border-bottom: .25mm solid #d5b98f; width: auto; }
.marks16 .blank { margin-bottom: 4.4mm; } .marks16 .blank td { height: 9mm; } .marks16 .blank td:last-child { width: 14mm; }
.people { width: 100%; } .people td, .people th { border: .25mm solid #d5b98f; } .people td { height: 7.6mm; } .people th { color: var(--ink); font-size: 9.6pt; padding: .8mm 1.5mm; } .people th:nth-child(2) { width: 23mm; } .people th:nth-child(3) { width: 21mm; } .people th:nth-child(4), .people th:nth-child(5) { width: 11mm; }
.words-list dt, dl.words dt { color: var(--ink); font-weight: 700; margin-top: 1.8mm; } .sums .fig { margin: 1.5mm auto 2.5mm; } .fine { font-size: 9.6pt; line-height: 12.8pt; } #about p { margin-bottom: 1.8mm; font-size: 10.4pt; line-height: 13.6pt; } #about .fine { font-size: 9.4pt; line-height: 12.2pt; }
"""


def page(body, font):
    with ProcessPoolExecutor(4) as many:
        for k, p in zip(KEYS, many.map(sand.plate, KEYS, [WHEN[GOOD[k]] for k in KEYS])):
            body = body.replace(f'"PLATE{k}"', f'"{b64(p, "image/jpeg")}"')
        front, back = many.submit(sand.cover, font), many.submit(sand.cover, font, True)
        put = lambda i, im, more="": re.subn(rf'(id="{i}" data-n="\d+">)', lambda m: m[1] + f'<img src="{b64(im, "image/jpeg")}" alt="">' + more, body, count=1)[0]
        body = put("cover", front.result(), '<p class="sub">Digging things up</p><p class="by">A book for beginners</p>')
        body = put("back", back.result())
    face = lambda name, path, more="": f"@font-face {{ font-family: '{name}'; src: url({b64(path, 'font/woff2')}); {more} }}\n"
    css = face("LL", os.path.join(FONTS, "limelight-latin-400-normal.woff2")) + "".join(face("AS", os.path.join(FONTS, f"alegreya-sans-latin-{w}-normal.woff2"), f"font-weight: {w};") for w in (400, 700)) + face("AS", os.path.join(HERE, "fonts", "alegreya-sans-latin-400-italic.woff2"), "font-style: italic;")
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SABLON: digging things up, a book for beginners</title><style>{css}{CSS}</style></head><body>{body}</body></html>'


plain = lambda t: re.sub(r"[\s-]+", "", html.unescape(re.sub("<[^>]+>", "", t)))


def main():
    out, at, body = book()
    with tempfile.TemporaryDirectory() as tmp:
        font = os.path.join(tmp, "ll.ttf")
        f = TTFont(os.path.join(FONTS, "limelight-latin-400-normal.woff2"))
        f.flavor = None
        f.save(font)
        src, new = os.path.join(tmp, "b.html"), os.path.join(tmp, "b.pdf")
        # a page that is too long is found by looking, as the page itself would hide it
        spill = """<script>document.fonts.ready.then(() => { for (const s of document.querySelectorAll('section')) { if (s.matches('.cover, .plate, .back')) continue; const b = s.getBoundingClientRect(), foot = b.bottom - 53, side = b.right - 40; let low = 0, wide = 0; for (const e of s.querySelectorAll('*')) { const r = e.getBoundingClientRect(); low = Math.max(low, r.bottom); wide = Math.max(wide, r.right); } if (low > foot || wide > side) document.title += ` | ${s.id} ${Math.round(low - foot)} ${Math.round(wide - side)}`; } });</script>"""
        text = page(body, font)
        open(src, "w", encoding="utf8").write(text.replace("</body>", spill + "</body>"))
        run = lambda *a: subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/p", *a, "file://" + src], check=True, capture_output=True, text=True, timeout=170).stdout
        title = re.search(r"<title>(.*?)</title>", run("--dump-dom", "--virtual-time-budget=4000"))[1]
        if " | " in title:
            print("These stick out (down and to the side, in dots):" + title.split("|", 1)[1])
            if "--keep" not in sys.argv:
                sys.exit(1)
        open(src, "w", encoding="utf8").write(text)
        run("--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={new}")
        if "--keep" in sys.argv:
            open("/tmp/sablon-book.pdf", "wb").write(open(new, "rb").read())
        said = [plain(p) for p in subprocess.run(["pdftotext", new, "-"], capture_output=True, text=True, check=True).stdout.split("\f")[:-1]]
        if len(said) != PAGES or len(out) != PAGES:
            sys.exit(f"{len(said)} pages in the PDF and {len(out)} written, not {PAGES}")
        for n, (i, c, t) in enumerate(out):
            for s in re.findall(r"<(?:p|h2|h3|dd|li)(?: [^>]*)?>(.*?)</(?:p|h2|h3|dd|li)>", re.sub(r"@(\w+)@", lambda m: str(at.get(m[1], "")), curl(t)), flags=re.S):
                for part in re.split(r"(?<=[.!?]) ", re.sub("<[^>]+>", "", s)):
                    if plain(part) not in said[n]:
                        sys.exit(f"Not on page {n + 1}, {i}: {part}")
        w = PdfWriter(clone_from=PdfReader(new))
        w.page_layout = "/TwoPageRight"             # opens as a book: the cover, and then two pages at a time
        for p in w.pages:                           # Chrome rounds the paper up to 420 points and the ink down to 559 pixels, which leaves a white line
            p.mediabox.right = p.cropbox.right = 559 * .75
        w.write(OUT)
        subprocess.run(["pdftoppm", "-r", "150", "-f", str(at["sixteen"]), "-l", str(at["sixteen"]), "-png", "-singlefile", OUT, tmp + "/edge"], check=True)
        edge = Image.open(tmp + "/edge.png").convert("L")
        if max(edge.getpixel((edge.width - 2, edge.height // 2)), edge.getpixel((edge.width // 2, edge.height - 2))) > 60:
            sys.exit("The colour does not reach the edge of the page: something sticks out")
        print(f"{os.path.relpath(OUT, ROOT)}: {PAGES} pages, {os.path.getsize(OUT) / 1e6:.1f} MB")
        open_book(at["p2211"], tmp)


def open_book(n, tmp):
    """The picture of the open book, for the page of things to print"""
    subprocess.run(["pdftoppm", "-r", "130", "-f", str(n), "-l", str(n + 1), "-png", OUT, tmp + "/o"], check=True)
    a, b = [Image.open(os.path.join(tmp, f)).convert("RGB").resize((700, 993), Image.LANCZOS) for f in sorted(os.listdir(tmp)) if f.startswith("o-")]
    m = Image.new("RGB", (1400, 993))
    m.paste(a, (0, 0)), m.paste(b, (700, 0))
    for x in range(-30, 30):                        # the fold
        s = m.crop((700 + x, 0, 701 + x, 993))
        m.paste(s.point(lambda v: int(v * (0.82 + 0.18 * abs(x) / 30))), (700 + x, 0))
    m.resize((1000, 709), Image.LANCZOS).save(os.path.join(ROOT, "site", "print", "book-small.jpg"), quality=84)


if __name__ == "__main__":
    main()
