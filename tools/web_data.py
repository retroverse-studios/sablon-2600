"""What the web page needs to give the cartridge's own readings.

    python3 tools/web_data.py                       writes site/report/data.js
    python3 tools/web_data.py --cases 300           readings and what is right for them, for tests/test_report.mjs

The words are the cartridge's, from the files it is built from. It has only capitals; the page has small letters too.
"""
import json, os, random, re, sys

import data, qr, shield as S

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BITS = [tuple(n >> (3 - r) & 1 for r in range(4)) for n in range(16)]


def small(text):
    """A capital at the start of each sentence, and for I."""
    t = re.sub(r"\bi\b", "I", text.lower())
    return re.sub(r"(^|[.?!] )([a-z])", lambda m: m[1] + m[2].upper(), t)


def title(name):
    return " ".join(w.capitalize() for w in name.split())


def says(name, place):
    return small(" ".join(data.readings()[name, place][1:])) if (name, place) in data.readings() else None


def everything():
    more = {r[0]: r[1:] for r in data.table("figures.txt")}
    names = [S.name(b) for b in BITS]
    kinds = ("BAD", "NEUTRAL", "GOOD"), ("BAD", "MIXED", "GOOD")
    return {"names": [title(n) for n in names], "latin": [more[n][0] for n in names], "means": [more[n][1] for n in names],
            "good": [S.good(b) for b in BITS], "says": [[says(n, p) for n in names] for p in S.PLACES],
            "answers": [[small(data.answers()[j, w]) for w in kinds[1]] for j in kinds[0]], "middle": S.MIDDLE, "level": S.LEVEL}


def cases(count):
    rng, out = random.Random(5), []
    for _ in range(count):
        four, key = [rng.randrange(16) for _ in range(4)], [rng.randrange(10) for _ in range(3)]
        c = S.chart([BITS[m] for m in four])
        places = S.places(c)
        num = lambda f: int("".join(map(str, f)), 2)
        out.append({"code": qr.message(four, key), "key": key, "four": four, "chart": [num(f) for f in c], "places": [num(f) for f in places],
                    "names": [S.name(f) for f in places], "says": [" ".join(data.readings()[S.name(f), p][1:]) for f, p in zip(places, S.PLACES)],
                    "answer": data.answers()[S.answer(c)]})
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["--cases"]:
        print(json.dumps(cases(int(sys.argv[2]))))
    else:
        with open(os.path.join(ROOT, "site", "report", "data.js"), "w") as f:
            f.write("// Made by tools/web_data.py from the cartridge's own words. Do not edit.\nexport default "
                    + json.dumps(everything(), ensure_ascii=False, indent=0) + ";\n")
