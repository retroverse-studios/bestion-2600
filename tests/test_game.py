"""Check the cartridge against tools/model.py.

    python3 tests/test_game.py            (after make)
    JOBS=4 python3 tests/test_game.py     (four games at once; the default is one for each processor, up to eight)

Drives the ROM with the joystick in the kit's cycle-exact 6507, and reads the picture it makes. Some birthdays are
entered as a player would, and the whole wheel watched. For every year from 1900 to 2099, six birthdays are put into
the RAM: the first and last days of the year, and the days on each side of the New Year and of the start of spring. The
cartridge's sums for each must be the model's. For enough of them to meet every line it can say, every page is read.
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
from beasts import ANIMALS, beast               # noqa: E402
from data import INKS, MED, logo, med           # noqa: E402
from font import G, uncells                     # noqa: E402
from labtest import Lab, report                 # noqa: E402

GLYPH = {tuple(rows): ch for ch, rows in G.items()}
MEDIUM = {tuple(map(tuple, med(ch))): ch for ch in reversed(MED)}   # reversed: 0 and O are one shape, read as 0
PICTURE = {tuple(tuple([False] * 24 + row + [False] * 24) for row in beast(a)): a for a in ANIMALS}
PICTURE[tuple(map(tuple, logo()))] = "LOGO"
PICTURE[((False,) * 96,) * 36] = ""
ROM, SYM = (os.path.join(ROOT, "build", "bestion." + e) for e in ("bin", "sym"))
D, DAY = datetime.date, datetime.timedelta(1)
FIRST, LAST = D(model.FIRST, 1, 1), D(model.LAST, 12, 31)
DATE, SPIN, READ = 0, 2, 3
TITLE, DATES = 0, 1                               # the rooms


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
    g.press(fire=True)
    g.ask()
    out.append((not bad and g.day() == d, f"{d}: fire turns the pages, and after the last asks again, with the same birthday"))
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
        fs = [ex.submit(played, d) for d in stick] + [ex.submit(years, range(y, y + 20)) for y in range(1900, 2100, 20)]
        fs += [ex.submit(readings, days[i::8]) for i in range(8)] + [ex.submit(ways, 0)] + [ex.submit(mash, s) for s in range(4)]
        for f in fs:
            out, fin, n = f.result()
            results += out
            frames += fin
            count += n
    results.append((True, f"those pages have all {lines} different lines the model can say of a birthday"))
    results.append((all(ok for ok, _ in frames), f"{len(fs)} games, {count} frames: 262 lines a frame, reads and writes in bounds, stack clear"
                    + "".join("; " + t for ok, t in frames if not ok)))
    report(results)


if __name__ == "__main__":
    main()
