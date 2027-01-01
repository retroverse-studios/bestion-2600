"""The drawings, and the sums that they and the words are checked by.

The dates, the animals, who gets on with whom and what the cartridge says come from tools/ and words/, so the book and the
cartridge cannot disagree. The twelve heads are the cartridge's own, with smooth edges. The cat is new.
"""
import datetime as dt, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import beasts
import model as M

A = [a.title() for a in M.ANIMALS]
E = [e.title() for e in M.ELEMENTS]
HAN = dict(zip(A, "鼠牛虎兔龍蛇馬羊猴雞狗豬"))
SAY = dict(zip(A, "shǔ niú hǔ tù lóng shé mǎ yáng hóu jī gǒu zhū".split()))
STEMS, BRANCHES = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
TINT = ["#3f8a47", "#cf3a22", "#b9821a", "#7f858f", "#2b6ba6"]          # wood, fire, earth, metal, water
RED, DEEP, GOLD, CREAM = "#b3211b", "#7c130f", "#f0b545", "#fff4dd"
DAY = lambda d: f"{d.day} {d:%b}"
new = M.NEWYEAR
of = lambda d: (M.year_of(d) - 4) % 12
pair = lambda y: f"{E[M.element(y)].lower()} {A[(y - 4) % 12]}"
NELL, GEORGE, DAD, ROY, PELL = dt.date(1988, 4, 26), dt.date(1985, 10, 19), dt.date(1952, 5, 19), dt.date(1967, 1, 30), dt.date(1944, 1, 10)

# when each month of the Sun begins, in China. From 1920 to 2040 it is this day, or the one before or after it
MONTHS = [("Tiger", 4, 2), ("Rabbit", 5, 3), ("Dragon", 5, 4), ("Snake", 5, 5), ("Horse", 6, 6), ("Goat", 7, 7), ("Monkey", 7, 8), ("Rooster", 8, 9), ("Dog", 8, 10), ("Pig", 7, 11), ("Rat", 7, 12), ("Ox", 5, 1)]


def sentence(ls):
    """Three lines of capitals, as the cartridge has them, in small letters"""
    t = " ".join(ls).lower()
    t = ". ".join(s[:1].upper() + s[1:] for s in t.split(". "))
    return re.sub(rf"\b([Tt]he) ({'|'.join(A)})\b", lambda m: m[1] + " " + m[2].title(), t, flags=re.I)


SAYS = {a.title(): (sentence(w[:3]), sentence(w[3:])) for a, w in M.WORDS.items()}


def with_(k):
    """Good friends, the pair and the opposite of an animal, from the cartridge's own sums"""
    r = [[j for j in range(12) if M.relation(k, j) == n] for n in range(5)]
    return [A[j] for j in r[1]], A[r[2][0]], A[r[3][0]]


class Svg(beasts.Paper):
    """The same hands as the cartridge's pictures, drawing shapes that stay sharp"""
    def __init__(self):
        self.out = []

    def oval(self, x, y, rx, ry, on=1):
        self.out.append(f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" fill="var(--{"on" if on else "off"})"/>')

    def poly(self, *pts, on=1):
        self.out.append(f'<polygon points="{" ".join(f"{x:g},{y:g}" for x, y in pts)}" fill="var(--{"on" if on else "off"})"/>')

    def line(self, *pts, w=2, on=1):
        self.out.append(f'<polyline points="{" ".join(f"{x:g},{y:g}" for x, y in pts)}" fill="none" stroke="var(--{"on" if on else "off"})" stroke-width="{w:g}" stroke-linecap="round" stroke-linejoin="round"/>')


def cat(p):
    """Wet. It is on the last page"""
    p.polys((9, 20), (8, 1), (22, 9)); p.polys((11.4, 11), (11, 5.4), (16.4, 9), on=0)
    p.oval(24, 20, 16, 13.4)
    p.polys((13.4, 15.6), (20.6, 15.6), (20.4, 19.4), (17, 21), (13.8, 19.4), on=0); p.ovals(6.4, 17.2, 1.1, 1.7)
    p.poly((22.2, 23.4), (25.8, 23.4), (24, 25.4), on=0); p.line((24, 25), (24, 27), w=.9, on=0); p.lines((24, 27), (20.6, 29), w=1, on=0)
    p.lines((14, 24), (3, 22.6), w=.9); p.lines((14, 26.4), (3.6, 28.6), w=.9)
    for x, y in ((7, 33), (15, 35.4), (24, 36.4), (33, 35.4), (41, 33)):      # drips
        p.poly((x, y - 2.6), (x + 1.1, y), (x - 1.1, y)); p.oval(x, y + .2, 1.1, 1.2)


def symbols():
    out = ""
    for n in A + ["Cat"]:
        p = Svg()
        cat(p) if n == "Cat" else getattr(beasts, n.lower())(p)
        out += f'<symbol id="s{n}" viewBox="0 0 48 36" overflow="visible">{"".join(p.out)}</symbol>'
    return f'<svg width="0" height="0" style="position:absolute">{out}</svg>'


def head(n, x, y, w, on=RED, off="#fff"):
    """A head w wide with its middle at x, y, inside another drawing"""
    return f'<use href="#s{n}" x="{x - w / 2:.2f}" y="{y - w * .375:.2f}" width="{w:.2f}" height="{w * .75:.2f}" style="--on:{on};--off:{off}"/>'


def icon(n, mm=11, on=RED, off="#fff"):
    return f'<svg class="icon" viewBox="-1 -1 50 38" style="width:{mm}mm;height:{mm * .76:.2f}mm">{head(n, 24, 18, 48, on, off)}</svg>'


def on_circle(r, k, n=12, cx=0, cy=0):
    t = math.tau * k / n
    return cx + r * math.sin(t), cy - r * math.cos(t)


def lace(r, paper, cut, n=36):
    """A round of cut paper: a scalloped edge, and a row of petals cut out of it"""
    o = f'<circle r="{r}" fill="{paper}"/>'
    for k in range(n):
        x, y = on_circle(r, k, n)
        o += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{math.pi * r / n * .98:.2f}" fill="{paper}"/>'
        a, f = 360 * k / n, r / 50
        o += f'<g transform="rotate({a:.2f})"><path d="M0 {-r * .985:.2f} q{1.5 * f:.2f} {2.6 * f:.2f} 0 {5.2 * f:.2f} q{-1.5 * f:.2f} {-2.6 * f:.2f} 0 {-5.2 * f:.2f}z" fill="{cut}"/></g>'
    return o + f'<circle r="{r * .86:.2f}" fill="none" stroke="{cut}" stroke-width="{r * .012:.2f}"/>'


def plate(k):
    """The left-hand page of an animal: its head, and its years"""
    n = A[k]
    rows = [y for y in range(1924, 2044) if (y - 4) % 12 == k]
    cells = "".join(f'<div><b>{y}</b><span>{DAY(new[y])} to {DAY(new[y + 1] - dt.timedelta(1))} {y + 1}</span><i>{E[M.element(y)].lower()}</i></div>' for y in rows)
    return f"""<svg class="round" viewBox="-60 -60 120 120">{lace(52, CREAM, RED)}{head(n, 0, 0, 68, RED, CREAM)}</svg>
<h2>{n} <span class="han">{HAN[n]}</span></h2><div class="years">{cells}</div>"""


def wheel(kind=None, size=92, names=True, blank=False, mid=""):
    """The twelve in a ring, going the way of the clock. kind: friends, pairs, opposites"""
    o = ""
    P = [on_circle(31, k) for k in range(12)]
    L = lambda a, b, c, w=.7: f'<line x1="{P[a][0]:.2f}" y1="{P[a][1]:.2f}" x2="{P[b][0]:.2f}" y2="{P[b][1]:.2f}" stroke="{c}" stroke-width="{w}"/>'
    if kind == "friends":
        for k in range(4):
            o += "".join(L(a, b, TINT[[4, 2, 0, 1][k]], .9) for a, b in ((k, k + 4), (k + 4, k + 8), (k + 8, k)))
    for a in range(12):
        for b in range(a + 1, 12):
            if kind == "pairs" and M.relation(a, b) == 2 or kind == "opposites" and M.relation(a, b) == 3:
                o += L(a, b, GOLD if kind == "pairs" else "#9a8f83", 1.1)
    if not blank:
        o += f'<circle r="31" fill="none" stroke="#e6cdb8" stroke-width=".4"/>' if not kind else ""
    for k in range(12):
        x, y = on_circle(40.5, k)
        if blank:
            o += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="9.6" fill="#fff" stroke="#d9a98e" stroke-width=".4"/>' + head(A[k], x, y - 4.2, 8.4)
            o += f'<line x1="{x - 7.6:.2f}" y1="{y + 4.8:.2f}" x2="{x + 7.6:.2f}" y2="{y + 4.8:.2f}" stroke="#d9a98e" stroke-width=".3"/>'
        else:
            o += head(A[k], x, y, 13)
            if names:
                o += f'<text x="{x:.2f}" y="{y + 8.4:.2f}" text-anchor="middle" font-size="3.5">{A[k]}</text>'
    return f'<svg class="fig" viewBox="-51.5 {-51 if blank else -49} 103 {102 if blank else 100}" style="width:{size}mm">{o}{mid}</svg>'


def cover_art(back=False):
    """A wheel cut out of gold paper, on red. On the back, whoever is not on it"""
    o = f'<rect width="148" height="210" fill="{RED}"/>'
    for y in range(-1, 22):                                                 # a lattice, as on a window
        for x in range(-1, 16):
            o += f'<path d="M{x * 10 + 5 * (y % 2)} {y * 10} m0 -3.6 q2 1.6 3.6 3.6 q-1.6 2 -3.6 3.6 q-2 -1.6 -3.6 -3.6 q1.6 -2 3.6 -3.6z" fill="none" stroke="{DEEP}" stroke-width=".35" opacity=".55"/>'
    if back:
        return f'<svg class="full" viewBox="0 0 148 210">{o}<g transform="translate(74 92)">{lace(40, GOLD, DEEP)}{head("Cat", 0, -1, 46, DEEP, GOLD)}</g></svg>'
    o += f'<g transform="translate(74 112)">{lace(61, GOLD, DEEP, 48)}<circle r="27" fill="{DEEP}"/>'
    o += "".join(head(A[k], *on_circle(39.6, k), 15.4, DEEP, GOLD) for k in range(12))
    o += "".join(f'<path d="M0 -25.6 L1.2 -23 L-1.2 -23z" transform="rotate({30 * k})" fill="{GOLD}"/>' for k in range(12))
    o += f'<g>{head("Dragon", 0, 0, 34, GOLD, DEEP)}</g></g>'
    return f'<svg class="full" viewBox="0 0 148 210">{o}</svg>'


def river(n, last):
    """Along the foot of every page: flick them, and the race goes by"""
    at = lambda k: -7 + 3.72 * (n - 3) - 11 * k
    pale, water = "#dd9f90", "#f4e2d6"
    o, top = "", 11.2
    x = at(0)
    order = [("Ox", 0, 0), ("Tiger", 1, 0), ("Rabbit", 2, -.8), ("Dragon", 3, -2.6), ("Snake", 4, 0), ("Horse", 4.9, 0), ("Goat", 6.1, -1.4), ("Monkey", 6.9, -1.4), ("Rooster", 7.7, -1.4), ("Dog", 9, 0), ("Pig", 10, .4)]
    for a, k, up in order:
        if -8 < at(k) < 156:
            o += head(a, at(k), top + up - .6, 8, pale)
    hop = max(0, min(1, (x - 112) / 20))
    o += head("Rat", x + 10 * hop, top - 5.2 - 3 * math.sin(math.pi * hop) + 4 * hop, 4.6, pale)
    wave = "".join(f" q2 {-1.3 if k % 2 else 1.3} 4 0" for k in range(40))
    o += f'<path d="M-4 {top + 1.5} {wave} V20 H-4z" fill="{water}"/>'
    raft = at(6.9)
    if -20 < raft < 168:
        o += f'<rect x="{raft - 13}" y="{top + .9}" width="26" height="1.4" rx=".7" fill="{pale}"/>'
    return f'<svg class="river" viewBox="0 0 148 16">{o}</svg>'


def elements():
    """Round the outside each feeds the next. Across the middle, each checks another"""
    P = [on_circle(30, k, 5) for k in range(5)]
    o = '<defs>' + "".join(f'<marker id="m{i}" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L6 3L0 6z" fill="{c}"/></marker>' for i, c in enumerate(("#8a5a3c", "#b9aa9c"))) + '</defs>'
    def arrow(a, b, r, i, dash=""):
        (x, y), (u, v) = P[a], P[b]
        d = math.hypot(u - x, v - y)
        return f'<line x1="{x + (u - x) * r / d:.2f}" y1="{y + (v - y) * r / d:.2f}" x2="{u - (u - x) * r / d:.2f}" y2="{v - (v - y) * r / d:.2f}" stroke="{("#8a5a3c", "#b9aa9c")[i]}" stroke-width="{(1, .7)[i]}" {dash} marker-end="url(#m{i})"/>'
    for k in range(5):
        o += arrow(k, (k + 2) % 5, 9.4, 1, 'stroke-dasharray="2 1.2"') + arrow(k, (k + 1) % 5, 9.4, 0)
    for k, (x, y) in enumerate(P):
        o += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="8" fill="{TINT[k]}"/><text x="{x:.2f}" y="{y + 1.4:.2f}" text-anchor="middle" font-size="4.3" style="fill:#fff;font-weight:700">{E[k]}</text>'
    return f'<svg class="fig" viewBox="-42 -39.5 84 73.5" style="width:78mm">{o}</svg>'


def clock():
    """The day in twelve, with midnight at the top"""
    o = f'<circle r="27" fill="{CREAM}" stroke="#e0b9a0" stroke-width=".4"/>'
    o += f'<path d="M{-27 * math.cos(0):.2f} 0 A27 27 0 0 1 27 0z" fill="#3b2a4d" opacity=".16"/>'
    for k in range(12):
        x, y = on_circle(38, k)
        u, v = on_circle(27, k - .5)
        w, z = on_circle(23, k - .5)
        a, b = on_circle(19.4, k - .5)
        o += head(A[k], x, y, 13.4) + f'<line x1="{u:.2f}" y1="{v:.2f}" x2="{w:.2f}" y2="{z:.2f}" stroke="#8a5a3c" stroke-width=".5"/>'
        o += f'<text x="{a:.2f}" y="{b + 1.3:.2f}" text-anchor="middle" font-size="3.8">{(2 * k - 1) % 24}</text>'
    o += '<text y="-6.4" text-anchor="middle" font-size="3.6" style="fill:#7b6a5c">midnight</text><text y="9" text-anchor="middle" font-size="3.6" style="fill:#7b6a5c">noon</text>'
    return f'<svg class="fig" viewBox="-47 -45.5 94 91" style="width:88mm">{o}</svg>'


def grid():
    """Everybody with everybody"""
    sign = {0: '<circle r="1.1" fill="#b9aa9c"/>', 1: f'<circle r="2.3" fill="{TINT[0]}"/>', 2: f'<path d="M0 -2.9L2.9 0L0 2.9L-2.9 0z" fill="{GOLD}"/>', 3: f'<path d="M-2 -2L2 2M2 -2L-2 2" stroke="{RED}" stroke-width="1" stroke-linecap="round"/>', 4: ""}
    o = ""
    for k in range(12):
        c = 15 + 8 * k
        o += head(A[k], c, 5, 7) + head(A[k], 5, c, 7)
        o += f'<line x1="11" x2="107" y1="{c - 4}" y2="{c - 4}" stroke="#ead8c8" stroke-width=".25"/><line y1="11" y2="107" x1="{c - 4}" x2="{c - 4}" stroke="#ead8c8" stroke-width=".25"/>'
        for j in range(12):
            o += f'<g transform="translate({15 + 8 * j} {c})">{sign[M.relation(k, j)]}</g>'
    o += '<path d="M107 11V107H11" fill="none" stroke="#ead8c8" stroke-width=".25"/>'
    key = lambda n: f'<svg viewBox="-3.5 -3.5 7 7" style="width:4.6mm;height:4.6mm;vertical-align:-1.1mm">{sign[n]}</svg>'
    return f'<svg class="fig" viewBox="0 0 108 108" style="width:106mm">{o}</svg><p class="key">{key(1)} good friends &nbsp; {key(2)} a fine pair &nbsp; {key(3)} opposites &nbsp; {key(0)} the same</p>'


def years_table():
    o = '<table class="ny"><tr><th></th>' + "".join(f"<th>{d}</th>" for d in range(10)) + "</tr>"
    for y in range(1900, 2100, 10):
        o += f"<tr><th>{y}</th>" + "".join(f'<td{" class=feb" if new[y + d].month == 2 else ""}>{DAY(new[y + d])}</td>' for d in range(10)) + "</tr>"
    return o + "</table>"


def sixty_table():
    o = '<table class="sixty"><tr><th></th>' + "".join(f'<th style="color:{TINT[e]}">{E[e]}</th>' for e in range(5)) + "</tr>"
    for k in range(12):
        o += f"<tr><th>{A[k]}</th>"
        for e in range(5):
            ys = [y for y in range(1924, 2044) if (y - 4) % 12 == k and M.element(y) == e]
            assert len(ys) == 2 and ys[1] - ys[0] == 60
            o += f"<td>{ys[0]} <i>{ys[1]}</i></td>"
        o += "</tr>"
    return o + "</table>"
