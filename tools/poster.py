#!/usr/bin/env python3
"""A poster of the twelve animals, with the day that each of their years begins.

    python3 tools/poster.py OUT_DIR

Writes, in OUT_DIR:
  bestion-poster-a3.pdf   twelve cards, each with a head, what the cartridge says of it, and its years from 1924 to 2043. It prints well at A2
  poster-small.jpg        a small one for the web page

They go four to a row, so the three in a column are four years apart, and those are the ones that tradition calls good friends.
The dates, the readings and the lettering are the cartridge's. The heads are too, with smooth edges, from book/draw.py.
Chrome makes the PDF, so everything stays sharp at any size. BIORON's poster lent the rest. Needs Pillow, Chrome, pdftotext,
pdftoppm and a Chinese font: Songti TC, which comes with macOS, or Noto Serif TC.
"""
import base64, os, subprocess, sys, tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "book")]
import model as M                                                                       # noqa: E402
from draw import A, CREAM, DAY, DEEP, E, GOLD, HAN, RED, SAY, SAYS, TINT, head, symbols  # noqa: E402
from how import glyph                                                                   # noqa: E402

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SITE = "bestion-2600.retroverse.studio"
ACROSS, YEARS = 4, range(1924, 2044)                     # two whole rounds of sixty
SOFT = "#f6b292"
assert all(M.relation(k, (k + ACROSS) % 12) == 1 for k in range(12)), "the three in a column are not good friends"


def dots(rows, colour, dot):
    """Rows of # and . as an SVG, each dot `dot` mm wide"""
    w, h = len(rows[0]), len(rows)
    path = "".join(f"M{x} {y}h1v1h-1z" for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#")
    return (f'<svg width="{w * dot:.3f}mm" height="{h * dot * 8 / 7:.3f}mm" viewBox="0 0 {w} {h}" preserveAspectRatio="none" '
            f'shape-rendering="crispEdges"><path fill="{colour}" d="{path}"/></svg>')


def line(text):
    """A line in the cartridge's lettering, 5 rows, the letters set close together"""
    return [".".join(p) for p in zip(*map(glyph, text))]


def fonts():
    out = ""
    for weight in (400, 700):
        with open(os.path.join(ROOT, "site", "fonts", f"alegreya-sans-latin-{weight}-normal.woff2"), "rb") as b:
            out += f"@font-face {{ font-family:'Alegreya Sans'; font-weight:{weight}; src:url(data:font/woff2;base64,{base64.b64encode(b.read()).decode()}); }}"
    return out


def years(k):
    return [y for y in YEARS if (y - 4) % 12 == k]


def card(k):
    n = A[k]
    rows = "".join(f'<p><i style="background:{TINT[M.element(y)]}"></i><b>{y}</b> {DAY(M.NEWYEAR[y])}</p>' for y in years(k))
    return f"""<section><div class="head"><svg viewBox="0 0 48 36">{head(n, 24, 18, 48, CREAM, RED)}</svg></div>
<h2>{dots(line(n.upper()), RED, .95)}<span><span class="han">{HAN[n]}</span> <span class="py">{SAY[n]}</span></span></h2><p class="say">{SAYS[n][0]}</p><div class="years">{rows}</div></section>"""


KEY = ", ".join(f'<b style="color:{c}">{e.lower()}</b>' for e, c in zip(E, ("#7fd08a", "#ff9277", "#f3c65a", "#d5dae2", "#8cc4f5")))
STEPS = [("FIND YOUR YEAR", "Look for the year you were born. The date beside it is the Chinese New Year, the day that the animal’s year begins."),
         ("CHECK THE DAY", "Born in that year, but before that day? Then you belong to the year before, and to the animal before. Many lists forget this."),
         ("FIND YOUR ELEMENT", f"The spot beside your year has its colour: {KEY}. Each one has two years running, and then it is the next one’s turn."),
         ("FIND A FRIEND", "Look up and down. The three animals in a column are said to be the best of friends. If yours are not, blame the poster.")]


def poster():
    how = "".join(f"<div>{dots(line(t), GOLD, .62)}<p>{p}</p></div>" for t, p in STEPS)
    return f"""<style>{fonts()} @page {{ size:297mm 420mm; margin:0; }} html, body {{ margin:0; background:{DEEP}; }} svg {{ display:block; }} p, h2 {{ margin:0; }}
main {{ width:297mm; height:420mm; background:{DEEP}; color:{CREAM}; font:400 4.1mm/1.25 'Alegreya Sans'; display:flex; flex-direction:column; align-items:center; justify-content:space-between; box-sizing:border-box; padding:12mm 0 9mm; overflow:hidden; -webkit-print-color-adjust:exact; }}
header, footer {{ display:flex; flex-direction:column; align-items:center; gap:4mm; }} footer {{ gap:2.2mm; }}
.twelve {{ display:grid; grid-template-columns:repeat({ACROSS},65mm); gap:4mm; }}
section {{ background:{CREAM}; color:#3a1210; border-radius:1.6mm; overflow:hidden; height:93mm; }}
.head {{ background:{RED}; padding:3.4mm 0; }} .head svg {{ width:42mm; height:31.5mm; margin:0 auto; }}
h2 {{ display:flex; justify-content:space-between; align-items:center; margin:3mm 4mm 0; font-weight:400; }}
.han {{ font:700 7mm/1 'Songti TC','Noto Serif TC',serif; color:{RED}; }} .py {{ font:3.3mm/1 'Helvetica Neue',sans-serif; color:#8a5a4a; }}
.say {{ margin:2.2mm 4mm 0; font-size:4.02mm; line-height:1.22; min-height:13.4mm; }}
.years {{ display:grid; grid-template-rows:repeat(5,auto); grid-auto-flow:column; justify-content:space-between; margin:1.6mm 5mm 0 4mm; font-size:3.9mm; line-height:1.2; }} .years i {{ display:inline-block; width:2.4mm; height:2.4mm; border-radius:50%; margin-right:1.4mm; }}
.h {{ display:grid; grid-template-columns:repeat(4,61mm); gap:8mm; }} .h p {{ margin-top:2.2mm; }}</style>
{symbols()}<main><header>{dots(line("BESTION"), GOLD, 2.6)}{dots(line("TWELVE ANIMALS. ONE OF THEM IS YOU."), CREAM, .8)}</header><div class="twelve">{"".join(map(card, range(12)))}</div><div class="h">{how}</div>
<footer>{dots(line("IT IS FOR FUN. IT PREDICTS NOTHING."), CREAM, .5)}{dots(line(SITE.upper()), SOFT, .5)}</footer></main>"""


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


def check(pdf):
    """One page, with every card's words and all 120 dates on it"""
    run = lambda *a: subprocess.run(a, capture_output=True, text=True, check=True).stdout      # noqa: E731
    assert int(run("pdfinfo", pdf).split("Pages:")[1].split()[0]) == 1
    got = "".join(run("pdftotext", "-raw", pdf, "-").split())
    want = [f"{y} {DAY(M.NEWYEAR[y])}" for y in YEARS] + [SAYS[n][0] for n in A]
    lost = [w for w in want if "".join(w.split()) not in got]
    assert not lost, f"not on the poster: {lost[:5]}"


def main(out):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    pdf = os.path.join(out, "bestion-poster-a3.pdf")
    chrome(poster(), pdf)
    check(pdf)
    big = os.path.join(out, "poster-big")
    subprocess.run(["pdftoppm", "-singlefile", "-scale-to-x", "2100", "-scale-to-y", "-1", "-png", pdf, big], check=True)
    im = Image.open(big + ".png").convert("RGB")
    im.crop((0, 0, im.width, im.height - 6)).resize((700, 990), Image.LANCZOS).save(os.path.join(out, "poster-small.jpg"), quality=88)
    os.remove(big + ".png")
    print(f"the poster in {os.path.relpath(out, ROOT)}, with all {len(YEARS)} New Years on it")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
