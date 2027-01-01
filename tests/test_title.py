"""The title screen, and the ways in and out of it.

    python3 tests/test_title.py     (after make) under a minute

What the display chip is sent is compared with tools/title.py, dot by dot, for all 15 pictures, and the colour of every
row. Then what fire does, in order; the words; RESET from every room; and two minutes of nobody touching anything.
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]
import title                                                    # noqa: E402
from ink import DOES, TELLS                                     # noqa: E402
from labtest import report                                      # noqa: E402
from test_game import D, DATES, SPIN, TITLE, Game              # noqa: E402
from test_how import COLUP0, COLUP1, GRP0, GRP1, How            # noqa: E402


class Title(Game):
    sent = How.sent

    def shown(self):
        """One frame of the title: its 63 rows of dots as strips, and their colours."""
        lines = [w for w in self.sent() if sum(r in (GRP0, GRP1) for _, r, _ in w) == 6][:126]
        assert len(lines) == 126, len(lines)
        dots, ink = [], []
        for y in range(63):
            even, odd = ([v for _, r, v in lines[y * 2 + k] if r in (GRP0, GRP1)] for k in (0, 1))
            dots.append([v for two in zip(even, odd) for v in two])
            c = [(at, v) for at, r, v in lines[y * 2] if r in (COLUP0, COLUP1)]
            assert len({v for _, v in c}) == 1 and max(at for at, _ in c) < 24
            ink.append(c[0][1])
        return dots, ink

    def which(self, dots):
        for n, p in enumerate(PICTURES):
            if p == dots:
                return n
        raise AssertionError("a picture that is not one of the 15")

    def to(self, room, limit=200):
        self.until(lambda: self.z("room") == room and not self.z("clearing") and self.z("nextroom") & 0x80, limit)


PICTURES = [[[sum(v << (7 - i) for i, v in enumerate(r[k:k + 8])) for k in range(0, 96, 8)] for r in title.picture(n)] for n in range(len(title.PICTURES))]
INK = [title.HUE[z] for z in title.ZONE]


def lit():
    g, out = Title(), []
    g.to(TITLE)
    steps, bad = [], 0
    for i in range(60):                             # it lights from the ground up
        dots, ink = g.shown()
        n = sum(1 for c in ink if c)
        steps.append(n)
        bad += ink[63 - n:] != INK[63 - n:] or any(ink[:63 - n])
    out.append((not bad and steps == sorted(steps) and steps[-1] == 63, "the light comes up from the ground, and every row has its colour"))
    order = []
    for i in range(100):
        n = g.which(g.shown()[0])
        if not order or order[-1] != n:
            order.append(n)
    out.append((all((a + 1) % title.TURN == b for a, b in zip(order, order[1:])) and len(set(order)) == title.TURN, f"the wheel turns: {order[:9]}"))
    said = set()
    for _ in range(900):
        g.frame()
        if not g.z("tdraw"):
            said.add(tuple(g.screen()[3][2:]))
            assert (g.z("zc", 23), g.z("zc", 24)) == (TELLS, DOES)
    out.append((said == set(title.SAY), f"{len(said)} pairs of words, white over yellow"))
    g.press("R")                                    # for two: the other pair takes its place
    said = set()
    for _ in range(900):
        g.frame()
        if not g.z("tdraw"):
            said.add(tuple(g.screen()[3][2:]))
            assert (g.z("zc", 23), g.z("zc", 24)) == (TELLS, DOES)
    out.append((said == {title.TWO if p[0] == "JUST YOU" else p for p in title.SAY}, "and the pair for two in place of the one for one"))
    for name, keys in (("fire", {"fire": True}), ("SELECT", {"select": True})):
        g.press(reset=True)
        g.frames(3)
        g.to(TITLE)
        g.frames(50)
        g.press(**keys)
        order = []
        for _ in range(150):
            if g.z("room") != TITLE or g.z("clearing") or not g.z("nextroom") & 0x80:
                break
            n = g.which(g.shown()[0])
            if n >= title.TURN and order[-1:] != [n]:
                order.append(n)
        g.to(DATES)
        g.ask()
        ok = order == ([8, 9, 10, 11, 12, 13, 14] if name == "fire" else [])
        out.append((ok and g.screen()[:3] == ("WHEN WERE YOU BORN?", "1 JAN 1980", "LOGO"), f"{name}: pictures {order}, and then the birthday"))
    g.finish(out)
    return out


def ways(where):
    """RESET, from the birthday, the wheel or the reading"""
    g, out = Title(), []
    g.ask()
    if where != "birthday":
        g.poke(D(1991, 7, 3))
        g.until(lambda: g.z("state") == SPIN)
    if where == "reading":
        g.land()
    g.press(reset=True)
    g.frames(3)
    g.to(TITLE)
    g.frames(50)
    dots, ink = g.shown()
    out.append((g.which(dots) < title.TURN and ink == INK and g.z("idle") <= 1, f"RESET, from the {where}: the title, whole"))
    g.ask()
    out.append((g.screen()[:3] == ("WHEN WERE YOU BORN?", "1 JAN 1980", "LOGO"), "and from there the birthday, as new"))
    g.finish(out)
    return out


def alone(where):
    """Nobody touches it: two minutes, with the picture's rows jumped over."""
    g, out = Title(), []
    g.ask()
    if where == "reading":
        g.poke(D(1991, 7, 3))
        g.land()
    g.press("D")
    g.frames(2)
    n = 0
    while g.z("room") == DATES and n < 9000:
        g.frame()
        n += 1
    g.to(TITLE)
    out.append((6800 < n < 7300, f"nobody touches it, on the {where}: the title after {n / 60:.0f} seconds"))
    g.finish(out)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        jobs = [pool.submit(lit)] + [pool.submit(ways, w) for w in ("birthday", "wheel", "reading")] + [pool.submit(alone, w) for w in ("birthday", "reading")]
        report([r for j in jobs for r in j.result()])
