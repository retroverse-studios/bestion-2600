"""The beginner's book: how to find your animal with a pencil, what it is like, and where the twelve came from.

    python3 book/make.py [--keep]      writes site/bestion-book.pdf (76 pages of A5) and site/print/book-small.jpg

The words are in pages.py and the drawings in draw.py. The dates, the animals and what the cartridge says come from tools/
and words/, so the book and the cartridge cannot disagree. Needs Pillow, pypdf, Chrome (set CHROME to its path if it is
elsewhere), pdftotext, pdftoppm, and a font with Chinese in it: Songti TC, which comes with macOS, or Noto Serif TC. It fails
if a page does not fit or if any words are missing from the PDF. --keep writes the PDF to /tmp/bestion-book.pdf even if a
page does not fit, to look at.
"""
import base64, html, os, re, subprocess, sys, tempfile, unicodedata

from PIL import Image
from pypdf import PdfReader, PdfWriter

import draw, pages

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "site", "bestion-book.pdf")
FONTS = os.path.join(ROOT, "site", "fonts")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PAGES = 76


def curl(t):
    """Straight quotes in the files, printers' quotes on the page. Tags are left alone."""
    parts = re.split(r"(<[^>]+>)", t)
    for k in range(0, len(parts), 2):
        shut = k and parts[k - 1].startswith("</")      # a quote straight after </i> ends what was said
        p = re.sub(r'([\s(])"' if shut else r'(^|[\s(])"', r"\1“", parts[k]).replace('"', "”").replace("'", "’")
        # a short sum stays on one line
        parts[k] = re.sub(r"(?<![\d,.])\d[\d,.]*(?: [+×=−÷] \d[\d,.]*){1,5}", lambda m: m[0].replace(" ", "\u00a0"), p)
    return "".join(parts)


def book():
    out = pages.book()
    at = {i: n + 1 for n, (i, _, _) in enumerate(out)}
    assert len(at) == len(out)
    contents = '<ul class="contents">' + "".join(f'<li><a href="#{i}"><span>{t}</span><i></i><b>{at[i]}</b></a></li>' for i, t in pages.CONTENTS) + "</ul>"
    body = "".join(f'<section class="{c}" id="{i}" data-n="{at[i]}">{"" if c in ("cover", "back", "plate", "divide") else draw.river(at[i], PAGES)}{curl(t.replace("@CONTENTS@", contents))}</section>\n' for i, c, t in out)
    return out, at, re.sub(r"@(\w+)@", lambda m: f'<a href="#{m[1]}">{at[m[1]]}</a>', body)


def b64(b, kind):
    return f"data:{kind};base64," + base64.b64encode(b if isinstance(b, bytes) else open(b, "rb").read()).decode()


CSS = """
@page { size: 148mm 210mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; }
body { font: 11.2pt/15.2pt 'AS', sans-serif; color: #241a16; --ink: #a81f19; --pale: #fdf0dc; --line: #ecd5c2; --soft: #80695b; }
section { width: 148mm; height: 210mm; padding: 15mm 17mm 20mm; break-after: page; position: relative; overflow: hidden; }
section:last-child { break-after: auto; }
section::after { content: attr(data-n); position: absolute; bottom: 14.6mm; left: 0; right: 0; text-align: center; font: 9.5pt/10pt 'LL'; color: var(--soft); }
.river { position: absolute; left: 0; bottom: 0; width: 148mm; height: 16mm; } .full { position: absolute; inset: 0; width: 148mm; height: 210mm; }
.han { font-family: 'Songti TC', 'Noto Serif TC', serif; font-weight: 700; }
.py { font-family: 'Helvetica Neue', 'Noto Sans', sans-serif; font-size: .87em; }
h1, h2, h3 { font-family: 'LL', serif; font-weight: 400; color: var(--ink); }
h2 { font-size: 20.5pt; line-height: 25pt; margin-bottom: 3mm; } h3 { font-size: 12.8pt; line-height: 17pt; margin: 3.2mm 0 .5mm; }
p { margin-bottom: 2.3mm; } a { color: inherit; text-decoration: none; } p a { text-decoration: underline; text-decoration-color: #e0a58e; text-underline-offset: 2px; }
.part { color: var(--soft); font-size: 11pt; margin: -2.4mm 0 3.4mm; }
ul, ol { margin: 0 0 2.4mm 5.6mm; } li { margin-bottom: 1.1mm; } ul { list-style: none; } ul li { position: relative; }
ul:not([class]) > li::before, ul.steps > li::before { content: ''; position: absolute; left: -4.6mm; top: 2mm; width: 1.5mm; height: 1.5mm; border-radius: 50%; background: var(--ink); }
ul.steps li, ol li, ul:not([class]) li { margin-bottom: 1.9mm; }
table { border-collapse: collapse; } td, th { text-align: left; vertical-align: top; }
.plain { width: 100%; margin: 1.5mm 0 3.2mm; font-size: 10.6pt; line-height: 13.6pt; } .plain td, .plain th { border-bottom: .25mm solid var(--line); padding: 1.1mm 2.5mm 1.1mm 0; } .plain th { color: var(--ink); white-space: nowrap; }
.sums { background: var(--pale); } .sums th, .sums td { border: 0; padding: .7mm 2.5mm .7mm 3mm; } .sums th { width: 36mm; } .sums tr:first-child > * { padding-top: 1.6mm; } .sums tr:last-child > * { padding-bottom: 1.6mm; }
.fig { display: block; max-width: 100%; margin: 2mm auto 3mm; } .fig text { font-family: 'AS'; fill: #241a16; } .duo { display: flex; justify-content: space-between; } .duo .fig { margin: 0; } .key { text-align: center; } .icon { display: block; flex: none; }
.left { width: 100%; margin: 2mm 0 3.4mm; text-align: center; } .left td { text-align: center; font-size: 10.4pt; line-height: 13pt; padding: 1.2mm 0; } .left .icon { margin: 0 auto 1mm; } .left b { color: var(--ink); }
.ny { width: 100%; font-size: 8.3pt; line-height: 11pt; margin: 2mm 0 3mm; } .ny th { color: var(--ink); font-size: 8.8pt; } .ny td, .ny th { border-bottom: .2mm solid var(--line); padding: .98mm 0; white-space: nowrap; } .ny td:not(.feb) { color: #8d5a41; } .ny tr:nth-child(5n + 1) > * { border-bottom-color: #c98e70; }
.sixty { width: 100%; margin: 2mm 0 3.4mm; font-size: 10pt; line-height: 12.6pt; } .sixty td, .sixty th { border-bottom: .2mm solid var(--line); padding: .8mm 0; } .sixty i { font-style: normal; color: var(--soft); margin-left: 1mm; } .sixty th:first-child { color: var(--ink); }
.twocol { display: block; } .twocol tbody { display: grid; grid-template-columns: 1fr 1fr; gap: 0 6mm; } .twocol tr { display: flex; border-bottom: .25mm solid var(--line); } .twocol td, .twocol th { border: 0; padding: .7mm 2mm .7mm 0; } .twocol th { width: 17mm; } .twocol td:nth-child(2) { flex: 1; white-space: nowrap; } .twocol td:last-child { color: var(--soft); }
.months td, .months th { vertical-align: middle; } .months td:nth-child(3n + 1) { width: 11mm; padding-right: 2mm; } .months th { width: 15mm; }
.pillars { margin: 1mm auto 2.4mm; text-align: center; font-size: 10.2pt; line-height: 12.6pt; } .pillars td, .pillars th { text-align: center; width: 21mm; } .pillars th { color: var(--ink); } .pillars .han td { font-size: 18pt; line-height: 20pt; background: var(--pale); border: 1mm solid #fff; padding: 1mm 0; }
.plate { padding: 0 14mm; background: #b3211b; color: #fff4dd; text-align: center; } .plate .round { display: block; width: 116mm; height: 116mm; margin: 11mm auto 0; } .plate h2 { color: #f0b545; font-size: 31pt; line-height: 35pt; margin: 1mm 0 3.5mm; } .plate h2 .han { font-size: 28pt; }
.plate::after { color: #f3c9a0; bottom: 6mm; } .years { display: grid; grid-template-columns: 1fr 1fr; gap: 0 7mm; text-align: left; font-size: 9.6pt; line-height: 12pt; } .years div { display: flex; gap: 2mm; padding: .85mm 0; border-bottom: .2mm solid #cf5f4c; } .years b { color: #f0b545; } .years span { flex: 1; white-space: nowrap; } .years i { font-style: normal; color: #f6cfae; }
.animal h2 { margin-bottom: 3mm; } .animal h3 { margin-top: 2.6mm; } .animal p { font-size: 11pt; line-height: 14.3pt; margin-bottom: 1.8mm; } .animal .part { margin-bottom: 2.6mm; } .box { background: var(--pale); border-left: 1.2mm solid #f0b545; padding: 2mm 3.5mm 1.2mm; margin: 2.6mm 0; } .box b { color: var(--ink); } .box p { font-size: 10.6pt; line-height: 13.4pt; margin-bottom: 1mm; } .small { font-size: 9.8pt; line-height: 12.4pt; margin: 2mm 0; } .animal .fine { font-size: 9.8pt; line-height: 12.6pt; margin: 0; color: #5d4a3f; }
.divide { padding-top: 64mm; background: #b3211b; color: #fff4dd; text-align: center; } .divide h2 { color: #f0b545; font-size: 34pt; line-height: 40pt; } .divide .part { color: #f6cfae; margin: 0 0 6mm; } .divide p { font-size: 13pt; line-height: 18pt; } .divide::after { color: #f3c9a0; bottom: 6mm; }
.cover, .back { padding: 0; } .cover::after, .back::after, .mine::after { content: none; }
.cover p { position: absolute; left: 0; right: 0; text-align: center; font-family: 'LL'; color: #fff4dd; } .cover .name { top: 9mm; font-size: 50pt; line-height: 54pt; color: #f0b545; } .cover .sub { top: 30mm; font-size: 18pt; line-height: 23pt; } .cover .by { bottom: 8mm; font-size: 15pt; line-height: 19pt; margin: 0; }
.back p { position: absolute; left: 0; right: 0; top: 143mm; text-align: center; font: 15pt/21pt 'LL'; color: #f0b545; }
.mine { display: flex; align-items: center; text-align: center; } .mine > div { width: 100%; } .line { border-bottom: .3mm solid #d9a98e; height: 13mm; margin: 0 6mm 8mm; } .mine h2 { font-size: 17pt; line-height: 22pt; }
.contents { margin: 0; } .contents li { margin: 0 0 3.2mm; } .contents li a { display: flex; align-items: baseline; gap: 2mm; font-size: 12pt; } .contents li i { flex: 1; border-bottom: .3mm dotted #d3ab95; } .contents li b { color: var(--ink); }
.tale p { margin-bottom: 2mm; }
.people { width: 100%; margin: 2mm 0 3mm; } .people td, .people th { border: .25mm solid #e0bfa8; } .people th { color: var(--ink); font-size: 9.6pt; padding: .8mm 1.5mm; vertical-align: middle; } .people td { height: 10mm; } .people th:nth-child(1) { width: 38mm; } .know th:nth-child(2) { width: 24mm; } .know th:nth-child(3) { width: 21mm; } .know th:nth-child(4) { width: 17mm; } .turns th:nth-child(1) { width: 27mm; } .turns th:nth-child(2) { width: 32mm; } .turns th .icon { display: inline-block; vertical-align: -1.8mm; margin-right: 1mm; } .turns td { height: 11mm; }
.copy { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm 5mm; margin: 3mm 0; } .copy div { display: grid; grid-template-columns: 1fr 1fr; } .copy .han { font-size: 36pt; line-height: 17mm; height: 17.4mm; text-align: center; color: #e2cbbd; font-weight: 400; } .copy .han, .copy i { border: .25mm solid #e0bfa8; } .copy i { border-left: 0; } .copy b { grid-column: 1 / 3; color: var(--ink); font-size: 10.4pt; } .copy small { font-size: 9.6pt; font-weight: 400; color: var(--soft); }
dl.words dt { color: var(--ink); font-weight: 700; margin-top: 1.2mm; } .fine { font-size: 9.6pt; line-height: 12.8pt; } #about p { margin-bottom: 1.8mm; font-size: 10.4pt; line-height: 13.6pt; } #sources .fine { margin-bottom: 1.5mm; line-height: 12.2pt; }
"""


def page(body):
    put = lambda i, t: re.subn(rf'(id="{i}" data-n="\d+">)', lambda m: m[1] + t, body, count=1)[0]
    body = put("cover", draw.cover_art() + '<p class="name">BESTION</p><p class="sub">Coming round again</p><p class="by">A book for beginners</p>')
    body = put("back", draw.cover_art(back=True) + "<p>Nobody woke me up.</p>")
    face = lambda name, path, more="": f"@font-face {{ font-family: '{name}'; src: url({b64(path, 'font/woff2')}); {more} }}\n"
    mine = os.path.join(HERE, "fonts")
    css = face("LL", os.path.join(FONTS, "limelight-latin-400-normal.woff2")) + "".join(face("AS", os.path.join(FONTS, f"alegreya-sans-latin-{w}-normal.woff2"), f"font-weight: {w};") for w in (400, 700))
    css += face("AS", os.path.join(mine, "alegreya-sans-latin-400-italic.woff2"), "font-style: italic;")
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>BESTION: coming round again, a book for beginners</title><style>{css}{CSS}</style></head><body>{draw.symbols()}{body}</body></html>'


# a PDF may hold a Chinese character as the radical that looks the same, and NFKC turns it back
plain = lambda t: unicodedata.normalize("NFKC", re.sub(r"[\s-]+", "", html.unescape(re.sub("<[^>]+>", "", t))))


def main():
    out, at, body = book()
    with tempfile.TemporaryDirectory() as tmp:
        src, new = os.path.join(tmp, "b.html"), os.path.join(tmp, "b.pdf")
        # a page that is too long is found by looking, as the page itself would hide it
        spill = """<script>document.fonts.ready.then(() => { for (const s of document.querySelectorAll('section')) { if (s.matches('.cover, .back, .plate, .divide')) continue; const b = s.getBoundingClientRect(), foot = b.bottom - 72, side = b.right - 55; let low = 0, wide = 0; for (const e of s.querySelectorAll('*')) { if (e.closest('.river')) continue; const r = e.getBoundingClientRect(); low = Math.max(low, r.bottom); wide = Math.max(wide, r.right); } if (low > foot || wide > side) document.title += ` | ${s.id} ${Math.round(low - foot)} ${Math.round(wide - side)}`; } });</script>"""
        text = page(body)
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
            open("/tmp/bestion-book.pdf", "wb").write(open(new, "rb").read())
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
        subprocess.run(["pdftoppm", "-r", "150", "-f", str(PAGES), "-l", str(PAGES), "-png", "-singlefile", OUT, tmp + "/edge"], check=True)
        edge = Image.open(tmp + "/edge.png").convert("L")
        if max(edge.getpixel((edge.width - 2, edge.height // 2)), edge.getpixel((edge.width // 2, edge.height - 2))) > 90:
            sys.exit("The colour does not reach the edge of the page: something sticks out")
        print(f"{os.path.relpath(OUT, ROOT)}: {PAGES} pages, {os.path.getsize(OUT) / 1e6:.1f} MB")
        open_book(at["p4"], tmp)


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
