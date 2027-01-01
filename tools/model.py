"""The cartridge's sums and what it says, in Python. The cartridge is checked against this.

    python3 tools/model.py 1985-02-05        prints every page for a birthday

A Chinese year begins at the New Year, 21 January to 20 February, and goes by one of twelve animals and one of five
elements. tools/newyears.txt has the dates. Animals go round every 12 years, elements hold for two years each, and the
two together come round every 60. 1984 began one: the Rat, and wood.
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


def year_of(d):
    """The Chinese year a day is in, by the number of the year it mostly shares."""
    return d.year - (d < NEWYEAR[d.year])


def animal(y):
    return ANIMALS[(y - 4) % 12]


def a(name):
    return ("AN " if name[0] in "AEIOU" else "A ") + name


def short(d):
    return f"{d.day} {MONTHS[d.month - 1]}"


def mat_says(name): return f"PLACEMATS SAY {name}"
def new_year(d): return f"NEW YEAR WAS ON {short(d)}"
def pair(y): return f"{ELEMENTS[(y - 4) % 10 // 2]}, {'YIN' if y % 2 else 'YANG'}"
def not_a(name): return f"YOU ARE NOT {a(name)}"
def would_be(name): return f"YOU WOULD BE {a(name)}"
def spring_on(d): return f"ON {short(d)} THAT YEAR. THEN"


ON, NEXT = "FIRE: READ ON", "FIRE: ANOTHER BIRTHDAY"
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


def top(d):
    return f"{year_of(d)}: THE YEAR OF THE"


if __name__ == "__main__":
    day = datetime.date.fromisoformat(sys.argv[1])
    print(top(day), animal(year_of(day)))
    for p in pages(day):
        print("\n".join("   " + x for x in p) + "\n")
