"""The cartridge's sums and what it says, in Python. The cartridge is checked against this.

    python3 tools/model.py 1985-02-05        prints every page for a birthday

A Chinese year begins at the New Year, 21 January to 20 February, and goes by one of twelve animals and one of five
elements. tools/newyears.txt has the dates. Animals go round every 12 years, elements hold for two years each, and the
two together come round every 60. 1984 began one: the Rat, and wood.

Two people: what is between their beasts is how far apart they stand on the wheel, and between their elements, whether one
feeds the other or keeps it in check.

    python3 tools/model.py 1985-02-05 1991-07-03       prints the pages for two
"""
import datetime, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beasts import ANIMALS  # noqa: E402
from font import cells  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
ELEMENTS = ["WOOD", "FIRE", "EARTH", "METAL", "WATER"]
FIRST, LAST = 1900, 2099                # the birthdays it knows
NEWYEAR, SPRING = {}, {}
for _l in open(os.path.join(ROOT, "tools", "newyears.txt")):
    if _l[0] != "#":
        _y, _n, _s = _l.split()
        NEWYEAR[int(_y)], SPRING[int(_y)] = datetime.date.fromisoformat(_n), datetime.date.fromisoformat(_s)


def words():
    """words/beasts.txt: {name: [three lines, or two lots of three]}"""
    out = {}
    for block in open(os.path.join(ROOT, "words", "beasts.txt")).read().split("\n\n"):
        ls = [x for x in block.strip().splitlines() if x and x[0] != "#"]
        if not ls:
            continue
        out[ls[0]] = [x for x in ls[1:] if x != "-"]
        assert len(out[ls[0]]) == (6 if ls[0] in ANIMALS else 3), ls[0]
        for x in ls[1:]:
            assert len(cells(x)) <= 24, f"{ls[0]}: {x} is {len(cells(x))} cells"
    assert list(out) == ANIMALS + ELEMENTS
    return out


WORDS = words()


def two():
    """words/two.txt: [(title, [six lines])], by relation"""
    out = []
    for block in open(os.path.join(ROOT, "words", "two.txt")).read().split("\n\n"):
        ls = [x for x in block.strip().splitlines() if x and x[0] not in "#-"]
        if ls:
            assert len(ls) == 7 and len(ls[0]) <= 12, ls[0]
            assert all(len(cells(x)) <= 24 for x in ls), [x for x in ls if len(cells(x)) > 24]
            out.append((ls[0], ls[1:]))
    assert len(out) == 5
    return out


TWO = two()
FEEDS = [f"{a} FEEDS {b}." for a, b in zip(ELEMENTS, ELEMENTS[1:] + ELEMENTS[:1])]      # each feeds the next, and
CHECKS = ["WOOD BREAKS UP EARTH.", "FIRE MELTS METAL.", "EARTH HOLDS WATER BACK.", "METAL CUTS WOOD.", "WATER PUTS OUT FIRE."]      # checks the one after
SAME = "THE SAME ELEMENT."
SO = ["NOBODY IS IN CHARGE.", "THEY OWE YOU A BISCUIT.", "GO GENTLY WITH THEM.", "HOLD YOUR GROUND.", "SAY THANK YOU."]


def relation(a, b):
    """Of two beasts, by number: 0 the same, 1 four steps apart, 2 one of the six pairs, 3 opposite, 4 none of these."""
    d = (b - a) % 12
    return 0 if d == 0 else 1 if d in (4, 8) else 2 if (a + b) % 12 == 1 else 3 if d == 6 else 4


def element(y):
    return (y - 4) % 10 // 2


def elements(a, b):
    """The three lines about two elements, yours first."""
    d = (b - a) % 5
    return [f"YOU {ELEMENTS[a]}, THEY {ELEMENTS[b]}", [SAME, FEEDS[a], CHECKS[a], CHECKS[b], FEEDS[b]][d], SO[d]]


def year_of(d):
    """The Chinese year a day is in, by the number of the year it mostly shares."""
    return d.year - (d < NEWYEAR[d.year])


def animal(y):
    return ANIMALS[(y - 4) % 12]


def a(name):
    return ("AN " if name[0] in "AEIOU" else "A ") + name


def short(d):
    return f"{d.day} {MONTHS[d.month - 1]}"


def mat_says(name): return f"SOME LISTS SAY {name}"
def new_year(d): return f"NEW YEAR WAS ON {short(d)}"
def pair(y): return f"{ELEMENTS[(y - 4) % 10 // 2]}, {'YIN' if y % 2 else 'YANG'}"
def not_a(name): return f"YOU ARE NOT {a(name)}"
def would_be(name): return f"YOU WOULD BE {a(name)}"
def spring_on(d): return f"ON {short(d)} THAT YEAR. THEN"


ON, NEXT, SOON = "FIRE: READ ON", "FIRE: WHAT NEXT?", "FIRE: NOW YOUR FRIEND"
HOWTO = "UP, DOWN, THEN FIRE"
MENU = ["SEND TO MY PHONE", "YOU AND A FRIEND", "YOUR READING AGAIN", "ANOTHER BIRTHDAY"]
CAME = "YOU CAME BEFORE IT, SO"
COUNT = "SOME START IN SPRING,"


def pages(d):
    """Every page for a birthday: a list of the four small lines."""
    y, ny, sp = year_of(d), NEWYEAR[d.year], SPRING[d.year]
    early = d < ny
    name = animal(y)
    out = [[pair(y), mat_says(animal(d.year)) if early else new_year(ny), "", ON]]
    out += [WORDS[name][:3] + [ON], WORDS[name][3:] + [ON], WORDS[ELEMENTS[(y - 4) % 10 // 2]] + [ON]]
    if early:
        out.append([new_year(ny), CAME, not_a(animal(d.year)), ON])
    by_spring = d.year - (d < sp)
    if by_spring != y:
        out.append([COUNT, spring_on(sp), would_be(animal(by_spring)), ON])
    out[-1][3] = NEXT
    return out


def pages_two(d, e):
    """Every page for two birthdays, yours first."""
    y, z = year_of(d), year_of(e)
    says = TWO[relation((y - 4) % 12, (z - 4) % 12)][1]
    return [says[:3] + [ON], says[3:] + [ON], elements(element(y), element(z)) + [NEXT]]


def top_two(d, e):
    return f"{animal(year_of(d))} AND {animal(year_of(e))}"


def top(d):
    return f"{year_of(d)}: THE YEAR OF THE"


if __name__ == "__main__":
    day = datetime.date.fromisoformat(sys.argv[1])
    print(top(day), animal(year_of(day)))
    shown = pages(day)
    if sys.argv[2:]:
        day2 = datetime.date.fromisoformat(sys.argv[2])
        print(top_two(day, day2), "/", TWO[relation(*((year_of(x) - 4) % 12 for x in (day, day2)))][0])
        shown = pages_two(day, day2)
    for p in shown:
        print("\n".join("   " + x for x in p) + "\n")
