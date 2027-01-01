"""Check the cartridge against tools/model.py.

    python3 tests/test_game.py            (after make)
    JOBS=4 python3 tests/test_game.py     (four games at once; the default is one for each processor, up to eight)

Drives the ROM with the joystick in the kit's cycle-exact 6507, and reads the picture it makes. Some birthdays are
entered as a player would, and the whole wheel watched. For every year from 1900 to 2099, six birthdays are put into
the RAM: the first and last days of the year, and the days on each side of the New Year and of the start of spring. The
cartridge's sums for each must be the model's. For enough of them to meet every line it can say, every page is read.
Then two people: every beast with every beast, and every element with every element, page by page, and the menu between.
The QR code is compared with tools/qr.py, square by square, and after it the same menu comes back.
Then the stick, the ways back, buttons at random, and the checks every kit cartridge owes: every frame 262
lines, no stray read or write, the stack clear of the variables.
"""
import calendar, datetime, os, random, sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model                                    # noqa: E402
import qr                                       # noqa: E402
from beasts import ANIMALS, beast               # noqa: E402
from data import INKS, MED, logo, med           # noqa: E402
from ink import DOES, OTHER, TELLS              # noqa: E402
from font import G, uncells                     # noqa: E402
from labtest import Lab, report                 # noqa: E402

GLYPH = {tuple(rows): ch for ch, rows in G.items()}
MEDIUM = {tuple(map(tuple, med(ch))): ch for ch in reversed(MED)}   # reversed: 0 and O are one shape, read as 0
PICTURE = {tuple(tuple([False] * 24 + row + [False] * 24) for row in beast(a)): a for a in ANIMALS}
PICTURE.update({tuple(tuple(r + s) for r, s in zip(beast(a), beast(b))): f"{a}, {b}" for a in ANIMALS for b in ANIMALS})
PICTURE[tuple(map(tuple, logo()))] = "LOGO"
PICTURE[((False,) * 96,) * 36] = ""
ROM, SYM = (os.path.join(ROOT, "build", "bestion." + e) for e in ("bin", "sym"))
D, DAY = datetime.date, datetime.timedelta(1)
FIRST, LAST = D(model.FIRST, 1, 1), D(model.LAST, 12, 31)
DATE, SPIN, READ, MENU = 0, 2, 3, 4
GOLD = 0x20
WHO = ("WHEN WERE YOU BORN?", "WHEN WERE THEY BORN?")
TITLE, DATES, HOW, QR = range(4)                 # the rooms
PHONE, FRIEND, AGAIN, ANOTHER = 1, 2, 3, 4       # the menu


def plain(s):
    return " ".join(s.split())


class Game(Lab):
    def __init__(self):
        super().__init__(ROM, SYM)
        self.quick()

    def quick(self):
        """Jump over the picture's rows, which take 152 cycles each whatever is drawn, but for one frame in 25, which is run in full to
        see that the jump lands where the kernel does. The kit's waits for the timer are cut short by whole turns of
        their loop. NUMERON's."""
        m, step, top, end = self.m, self.m.step, self.sym["NuS"] & 0xFFFF, self.sym["HiOff"] & 0xFFFF
        due = [None]
        fixed = m.rom[-2048:]
        waits = {0xF800 + i for i in range(2040) if fixed[i:i + 4] == b"\xAD\x84\x02\x30" and fixed[i + 5:i + 7] == b"\xD0\xF9"}
        assert len(waits) == 2, "the kit's two waits for the timer"

        def quick():
            if m.pc == top and due[0] is None:
                due[0] = m.clk + (m.y + 1) * 152 + 2
                if self.n % 25:
                    m.clk, m.pc, m.a, m.y = due[0], end, 0, 0xFF
                    due[0] = None
            elif m.pc == end:
                assert m.clk == due[0] or due[0] is None, "the rows did not take 152 cycles each"
                due[0] = None
            elif m.pc in waits:                 # lda INTIM, bmi, bne: 9 cycles a turn, and nothing else happens
                left = m._timer_expires_at() - m.clk
                if m.t_armed and left > 300:
                    m.clk += (left - 200) // 9 * 9
            step()
        m.step = quick

    def until(self, what, limit=900):
        for _ in range(limit):
            if what():
                return
            self.frame()
        raise AssertionError("a test has lost its way")

    # -------------------------------------------------------------- what is on the screen
    def grid(self):
        lit = self.picture()
        return [[(x, y) in lit for x in range(96)] for y in range(80)]

    def screen(self):
        """(top line, middle line, picture, [four small lines]), as words."""
        g = self.grid()

        def small(top):
            cell = [tuple("".join("#" if v else "." for v in g[top + r][c * 4:c * 4 + 4]) for r in range(5)) for c in range(24)]
            return plain(uncells("".join(GLYPH.get(c, "?") for c in cell)))
        middle = "".join(MEDIUM.get(tuple(tuple(g[8 + r][c * 8:c * 8 + 8]) for r in range(10)), "?") for c in range(12)).strip()
        return small(0), middle, PICTURE.get(tuple(map(tuple, g[20:56])), "?"), [small(r) for r in (56, 62, 68, 74)]

    def drawn(self):
        return not any(self.z(v) for v in ("dl", "lhalf", "du")) and self.z("dg") == self.z("dgend") and self.z("dm") == self.z("dmend")

    # -------------------------------------------------------------- playing it
    def ask(self):
        while self.z("room") == TITLE:
            self.coin()
        self.until(lambda: self.z("room") == DATES and self.z("state") == DATE and not self.z("clearing") and self.z("mon"))
        self.until(self.drawn)

    def coin(self):
        """From the title, to the birthday."""
        self.frames(12)                         # it may be only just switched on
        self.until(lambda: not self.z("clearing"))
        self.press(fire=True)
        self.until(lambda: self.z("room") == DATES and not self.z("clearing"))

    def set(self, d):
        """The date on show to d, with the stick, the shorter way round. The month first, so that the day has its whole range."""
        goal = {1: ("mon", d.month, 12), 2: ("yr", d.year - 1900, 200), 0: ("eday", d.day, calendar.monthrange(d.year, d.month)[1])}
        for f in (1, 2, 0, 2):
            while self.z("field") != f:
                self.press("R" if self.z("field") < f else "L")
            name, want, n = goal[f]
            up = (want - self.z(name)) % n
            stick = "U" if up <= n - up else "D"
            left = lambda: min((want - self.z(name)) % n, (self.z(name) - want) % n)    # noqa: E731
            if left() > 12:
                while left() > 2:
                    self.frame(stick)
                self.frames(2)
            while self.z(name) != want:
                self.press(stick)

    def poke(self, d):
        """A birthday straight into the RAM, and fire until the wheel begins."""
        self.ask()
        self.given(d)

    def given(self, d):
        """The same, when a birthday is being asked for already."""
        for name, v in (("day", d.day), ("eday", d.day), ("mon", d.month), ("yr", d.year - 1900)):
            self.m.ram[self.sym[name] & 0x7F] = v
        while self.z("state") == DATE:
            self.press(fire=True)

    def day(self):
        return D(1900 + self.z("yr"), self.z("mon"), self.z("eday"))

    def sums(self, d):
        """What is wrong with the sums for a birthday, or None"""
        y, ny, sp = model.year_of(d), model.NEWYEAR[d.year], model.SPRING[d.year]
        want = ((y - 4) % 12, (y - 4) % 10, y - 1875, (d < ny) + 2 * ((d < ny) != (d < sp)))
        got = tuple(self.z(v) for v in ("beast", "stem", "cyr", "flags"))
        return None if got == want else f"{d}: beast, stem, year and flags {got}, not {want}"

    def land(self):
        """Stop the wheel, and wait for the first page."""
        self.until(lambda: self.z("state") == SPIN)
        while self.z("state") == SPIN:
            self.press(fire=True)
        self.until(self.drawn)

    def reading(self, d):
        """Every page for a birthday. -> what is wrong, or None"""
        y, pages = model.year_of(d), model.pages(d)
        for i, page in enumerate(pages):
            self.until(self.drawn)
            want = (plain(model.top(d)), model.animal(y).replace("O", "0"), model.animal(y), [plain(x) for x in page])
            got = self.screen()
            if got != want or self.z("page") != i:
                return f"{d}, page {i}: {got}, not {want}"
            self.press("R")
        return None if self.z("page") == len(pages) - 1 else f"{d}: a page too many"


    def reading_two(self, d, e):
        """The three pages for two birthdays, as `reading`."""
        a, b = (model.animal(model.year_of(x)) for x in (d, e))
        title = model.TWO[model.relation(ANIMALS.index(a), ANIMALS.index(b))][0]
        pages = model.pages_two(d, e)
        for i, page in enumerate(pages):
            self.until(self.drawn)
            want = (model.top_two(d, e), title.replace("O", "0"), f"{a}, {b}", [plain(x) for x in page])
            got = self.screen()
            if got != want or self.z("page") != i:
                return f"{d} and {e}, page {i}: {got}, not {want}"
            self.press("R")
        return None if self.z("page") == len(pages) - 1 else f"{d} and {e}: a page too many"

    def menu(self, pick):
        """From the last page, or the menu, line `pick` of it, 1 to 4, and fire. -> was the menu right?"""
        if self.z("state") != MENU:
            self.press(fire=True)
        self.until(self.drawn)
        ok = self.z("state") == MENU and self.screen()[0] == model.HOWTO and self.screen()[3] == model.MENU and self.z("pick") == 1
        for i in range(1, pick + 1):
            if i > 1:
                self.press("D")
            self.frames(6)
            ok = ok and [self.z("zc", self.sym["Z_LINE"] + k) for k in range(4)] == [DOES if k + 1 == i else OTHER for k in range(4)] and self.z("zc", self.sym["Z_HEAD"]) == DOES
        self.press(fire=True)
        return ok

    def phone(self, d, e=None):
        """From the last page: the QR code, square by square against tools/qr.py, and the same menu after it. -> what is wrong, or None"""
        self.until(self.drawn)
        was = self.screen()
        if not self.menu(PHONE):
            return f"{d} and {e}: the menu, before the code"
        self.until(lambda: self.z("room") == QR and not self.z("clearing") and self.z("qready") and self.z("qstep") == self.sym["QS_DONE"], 300)
        self.frames(3)
        n = qr.SIZES[qr.VERSION][0]
        shown, found = bytes(self.m.e3ram[self.sym["RAM_QR"]][:6 * n]), ""
        for spots in qr.path(qr.VERSION):           # the bits, off the picture
            for y, x in spots:
                k, bit = qr.strip(qr.VERSION, x)
                found += str(int(bool(shown[k * n + n - 1 - y] & bit) ^ ((y + x) % 2 == 0)))
        key = [int(ch) for ch in f"{int(found[len(qr.FIXED) + 14:][:10], 2):03d}"]
        self.link = qr.message(d, e, key)
        if shown != bytes(qr.picture(qr.VERSION, qr.bestion(self.link))):
            return f"the QR code for {d} and {e}"
        self.press(**({"fire": True} if self.n % 2 else {"select": True}))
        self.until(lambda: self.z("room") == DATES and not self.z("clearing") and self.z("state") == MENU)
        self.until(self.drawn)
        self.frames(12)
        now = self.screen()
        if now != (model.HOWTO, was[1], was[2], model.MENU):
            return f"{d} and {e}, after the code: {now}"
        return None

    link = None

    def friend(self):
        """Until a friend's birthday is asked for."""
        self.until(lambda: self.z("state") == DATE and not self.z("clearing"))
        self.until(self.drawn)
        return self.screen()[0] == WHO[1]


# ------------------------------------------------------------------ the games
def played(d):
    """A birthday entered with the stick, the whole wheel, and the pages with fire."""
    g, out = Game(), []
    g.ask()
    out.append((g.screen() == ("WHEN WERE YOU BORN?", "1 JAN 1980", "LOGO", ["UP, DOWN CHANGE IT", "LEFT, RIGHT MOVE", "FIRE GO ON", ""]), "the first screen"))
    g.set(d)
    got = g.screen()[1]
    out.append((got == f"{d.day} {model.MONTHS[d.month - 1]} {d.year}".replace("O", "0"), f"{d} on the screen: {got}"))
    g.press(fire=True)
    y = model.year_of(d)
    seen, when = [], []
    while g.z("state") != READ:
        g.frame()
        if g.z("state") == SPIN and g.drawn():
            s = g.screen()
            if not seen or seen[-1] != s[1:3]:
                seen.append(s[1:3])
                when.append(g.n)
    want = [(str(v), model.animal(v)) for v in range(y - 24, y + 1)]
    out.append((seen == want, f"{d}: the wheel goes from {want[0]} to {want[-1]}" + ("" if seen == want else f"; NOT: {seen}")))
    waits = [b - a for a, b in zip(when, when[1:])]
    out.append((min(waits) >= 6 and waits[-1] > 20 and waits[1:] == sorted(waits[1:]), f"{d}: slower and slower, from {waits[1]} frames a beast to {waits[-1]}"))
    g.until(g.drawn)
    g.frames(12)
    hue = {g.z("zc", i) & 0xF0 for i in range(18)}
    out.append((hue == {INKS[model.ELEMENTS[(y - 4) % 10 // 2]]}, f"{d}: in its element's colour"))
    bad = g.reading(d)
    out.append((bad is None, f"{d}: every page" + (f"; NOT: {bad}" if bad else "")))
    n = len(model.pages(d))
    for i in reversed(range(n - 1)):
        g.press("L")
        bad = bad or (g.z("page") != i)
    g.press("L")
    out.append((g.z("page") == 0 and not bad, f"{d}: and back to the first with the stick"))
    for i in range(1, n):
        g.press(fire=True)
        bad = bad or (g.z("page") != i)
    phone = g.phone(d)
    out.append((phone is None, f"{d}: the QR code, and back to the menu" + (f"; NOT: {phone}" if phone else "")))
    menu = g.menu(ANOTHER)
    g.ask()
    out.append((menu and not bad and g.day() == d and g.screen()[0] == WHO[0], f"{d}: fire turns the pages, and after the last is the menu, which asks again, with the same birthday"))
    g.finish(fin := [])
    return out, fin, g.n


def years(part):
    """The days on each side of everything, in some of the years."""
    g, bad, n = Game(), [], 0
    for y in part:
        for d in sorted({D(y, 1, 1), model.NEWYEAR[y] - DAY, model.NEWYEAR[y], model.SPRING[y] - DAY, model.SPRING[y], D(y, 12, 31)}):
            g.poke(d)
            bad += [b for b in [g.sums(d)] if b]
            g.press(select=True)
            n += 1
    g.finish(fin := [])
    return [(not bad, f"{part[0]} to {part[-1]}: the sums for {n} birthdays" + (f"; NOT: {bad[:4]}" if bad else ""))], fin, g.n


def readings(days):
    g, bad = Game(), []
    for d in days:
        g.poke(d)
        g.land()
        bad += [b for b in [g.reading(d)] if b]
        g.press(select=True)
    g.finish(fin := [])
    return [(not bad, f"every page for {len(days)} birthdays from {min(days)} to {max(days)}" + (f"; NOT: {bad[:3]}" if bad else ""))], fin, g.n


def pairs(first):
    """Beast number `first` with each of the twelve, the friend's elements from `elements`."""
    g, bad, met = Game(), [], set()
    mine = [y for y in range(1901, 2099) if (y - 4) % 12 == first]
    q = random.Random(first)
    d = D(q.choice(mine), 6, 15)
    g.poke(d)
    g.land()
    bad += [b for b in [g.reading(d)] if b]
    for b in range(12):
        # elements go round by fives while the beasts go by twelves, so that twelve friends meet all those there can be
        e = D(next(y for y in range(1901 + b * 12, 2100) if (y - 4) % 12 == b and (y - 4) % 10 // 2 == (b // 2 + first) % 5), 6, 15)
        if not g.menu(FRIEND) or not g.friend():
            bad.append(f"{d}: the menu, before {e}")
        g.given(e)
        bad += [s for s in [g.sums(e)] if s]
        g.land()
        bad += [s for s in [g.reading_two(d, e), g.phone(d, e) if b % 3 == first % 3 else None] if s]
        met.add((model.element(model.year_of(d)), model.element(model.year_of(e))))
    if not g.menu(AGAIN):
        bad.append("the menu, at the end")
    bad += [s for s in [g.reading(d)] if s]             # yours again, every page
    g.finish(fin := [])
    return [(not bad, f"{ANIMALS[first]} with each of the twelve, and then alone again" + (f"; NOT: {bad[:3]}" if bad else ""))], fin, g.n, met


def elements(mine):
    """Element number `mine` with each of the five."""
    g, bad, met = Game(), [], set()
    d = D(1984 + mine * 2, 6, 15)
    g.poke(d)
    g.land()
    bad += [b for b in [g.reading(d)] if b]
    for k in range(5):
        e = D(1985 + k * 2, 6, 15)
        g.menu(FRIEND), g.friend()
        g.given(e)
        g.land()
        bad += [s for s in [g.reading_two(d, e)] if s]
        met.add((mine, k))
    g.finish(fin := [])
    return [(not bad, f"{model.ELEMENTS[mine]} with each of the five elements" + (f"; NOT: {bad[:3]}" if bad else ""))], fin, g.n, met


def together(_):
    """Two people from the title on, with the stick."""
    g, out = Game(), []
    a, b = D(1985, 2, 5), D(1991, 7, 3)
    g.until(lambda: g.z("room") == TITLE and not g.z("clearing"))
    g.frames(12)
    g.press("R")
    g.until(lambda: not g.z("tdraw"))
    g.frames(2)
    out.append((g.screen()[3][2:] == ["YOU AND A FRIEND", "LEFT: JUST YOU"], f"right, on the title: {g.screen()[3][2:]}"))
    g.press("L")
    g.frames(20)
    out.append((g.screen()[3][2:] == ["JUST YOU", "RIGHT: YOU AND A FRIEND"], "left: just you"))
    g.press("R")
    g.ask()
    first = g.screen()[0]
    g.set(a)
    g.press(fire=True)
    g.land()
    s = g.screen()
    out.append((first == WHO[0] and s[2] == "RAT" and s[3][3] == model.SOON, f"yours first, and only its first page: {s[3]}"))
    g.press("R")
    out.append((g.z("page") == 0, "which is the only one"))
    g.press(fire=True)
    out.append((g.friend() and g.day() == D(1980, 1, 1), "then theirs, from 1 January 1980"))
    g.set(b)
    g.press(fire=True)
    g.land()
    g.frames(12)
    out.append(({g.z("zc", i) & 0xF0 for i in range(18)} == {GOLD}, "the two of you are gold"))
    bad = g.reading_two(a, b)
    out.append((bad is None, "the three pages" + (f"; NOT: {bad}" if bad else "")))
    for i in (1, 0, 0):
        g.press("L")
        bad = bad or g.z("page") != i
    g.press("R"), g.press("R")
    out.append((not bad and g.menu(FRIEND) and g.friend() and g.day() == b, "back with the stick, and then another friend, from the last one's birthday"))
    g.press(select=True)
    g.until(lambda: g.z("state") == DATE and g.z("dl") == 0 and g.screen()[0] == WHO[0])
    out.append((g.day() == a, "SELECT, while a friend's is asked for: yours"))
    for _ in range(2):
        g.press(reset=True)
        g.until(lambda: g.z("room") == TITLE)
        g.frames(20)
    out.append((g.screen()[3][2:] != ["YOU AND A FRIEND", "LEFT: JUST YOU"], "RESET: the title, for one"))
    g.ask()
    g.poke(a)
    g.land()
    out.append((g.reading(a) is None, "and the whole reading for one"))
    g.press(fire=True)
    g.until(g.drawn)
    g.press("U")
    top = g.z("pick")
    for _ in range(5):
        g.press("D")
    out.append(((top, g.z("pick")) == (1, 4), "the menu stops at each end"))
    g.press(fire=True)
    g.ask()
    out.append((g.day() == a, "another birthday, from yours"))
    g.poke(a)
    g.land()
    g.reading(a)
    bad = g.phone(a)
    g.menu(PHONE)
    g.until(lambda: g.z("room") == QR and g.z("qready"))
    g.press(reset=True)
    g.until(lambda: g.z("room") == TITLE)
    g.ask()
    out.append((not bad and g.screen()[0] == WHO[0] and g.day() == D(1980, 1, 1), "RESET, from the QR code: the title, and then somebody new"))
    g.finish(fin := [])
    return out, fin, g.n


def ways(_):
    g, out = Game(), []
    g.ask()
    g.set(D(2000, 2, 29))
    g.press("U")                                # the year: 2001 has no 29th
    out.append((g.day() == D(2001, 2, 28), f"a year on from 29 February 2000: {g.day()}"))
    g.press("D")
    out.append((g.day() == D(2000, 2, 29), "and back"))
    g.set(LAST)
    g.press("U")
    out.append((g.day() == D(1900, 12, 31), "after 2099, 1900"))
    g.press("L"), g.press("U")
    out.append((g.day() == D(1900, 1, 31), "after December, January"))
    g.press("L"), g.press("U")
    out.append((g.day() == D(1900, 1, 1), "after the 31st, the 1st"))
    g.press("D")
    out.append((g.day() == D(1900, 1, 31), "and before it"))
    g.poke(D(1985, 10, 19))
    g.until(lambda: g.z("state") == SPIN and g.z("spin") < 20)
    g.press(select=True)
    g.ask()
    out.append((g.day() == D(1985, 10, 19) and g.screen()[2] == "LOGO", "SELECT, from the wheel"))
    g.poke(D(1985, 10, 19))
    g.land()
    g.frames(5)
    for _ in range(70):
        g.frame(fire=True)
    g.ask()
    out.append((g.screen()[:3] == ("WHEN WERE YOU BORN?", "19 0CT 1985", "LOGO"), "fire held: the birthday again"))
    g.poke(D(1985, 10, 19))
    g.land()
    for _ in range(3):
        g.press("R")
    g.press(select=True)
    g.ask()
    out.append((g.day() == D(1985, 10, 19), "SELECT, from the reading"))
    g.press(reset=True)
    g.until(lambda: g.z("room") == TITLE)
    g.ask()
    out.append((g.day() == D(1980, 1, 1), "RESET: the title, and the next person starts from 1 January 1980"))
    g.finish(fin := [])
    return out, fin, g.n


def mash(seed):
    g, q = Game(), random.Random(seed)
    g.ask()
    while g.n < 2500:
        stick, fire = q.choice(["", "", "U", "D", "L", "R"]), q.random() < .3
        for _ in range(q.choice((1, 3, 8, 30))):
            g.frame(stick, fire, reset=q.random() < .001, select=q.random() < .001)
    g.finish(fin := [])
    return [], fin, g.n


def chosen():
    """Birthdays that between them have every page there can be: every year's edges, in an order, while they add a new page."""
    met, out = set(), []
    edges = [d for y in range(model.FIRST, model.LAST + 1) for d in
             (model.NEWYEAR[y] - DAY, model.NEWYEAR[y], model.SPRING[y] - DAY, model.SPRING[y])]
    random.Random(1977).shuffle(edges)
    for d in edges:
        lines = {x for p in model.pages(d) for x in p}
        if not lines <= met:
            met |= lines
            out.append(d)
    every = {x for d in edges for p in model.pages(d) for x in p}
    assert met == every
    return out, len(every)


def main():
    days, lines = chosen()
    stick = [D(1977, 9, 11), D(1985, 2, 5), D(1900, 1, 1), D(2099, 12, 31)]
    jobs = int(os.environ.get("JOBS", min(8, os.cpu_count() or 1)))
    results, frames, count = [], [], 0
    with ProcessPoolExecutor(jobs) as ex:
        two = [ex.submit(pairs, a) for a in range(12)] + [ex.submit(elements, a) for a in range(5)]
        fs = [ex.submit(played, d) for d in stick] + [ex.submit(years, range(y, y + 20)) for y in range(1900, 2100, 20)]
        fs += [ex.submit(readings, days[i::8]) for i in range(8)] + [ex.submit(ways, 0)] + [ex.submit(mash, s) for s in range(4)]
        met = set().union(*(f.result()[3] for f in two))
        fs += two + [ex.submit(together, 0)]
        for f in fs:
            out, fin, n = f.result()[:3]
            results += out
            frames += fin
            count += n
    results.append((True, f"those pages have all {lines} different lines the model can say of a birthday"))
    results.append((len(met) == 25, f"{len(met)} of the 25 pairs of elements"))
    results.append((all(ok for ok, _ in frames), f"{len(fs)} games, {count} frames: 262 lines a frame, reads and writes in bounds, stack clear"
                    + "".join("; " + t for ok, t in frames if not ok)))
    report(results)


if __name__ == "__main__":
    main()
