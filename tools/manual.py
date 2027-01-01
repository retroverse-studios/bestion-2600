"""The tables in MANUAL.md, from the same sums as the cartridge.

    python3 tools/manual.py            writes them into MANUAL.md
    python3 tools/manual.py --check    stops if the manual no longer agrees

Each stands between two comments that name it. It also checks the numbers that the manual's sentences use.
"""
import datetime, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as m  # noqa: E402

FILE = os.path.join(m.ROOT, "MANUAL.md")
NAMES, NUMBERS = [x.capitalize() for x in m.ANIMALS], range(12)
YEARS = range(m.FIRST, m.LAST + 1)


def table(head, rows):
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in [head, ["---"] * len(head), *rows])


def date(d):
    return f"{d.day} {m.MONTHS[d.month - 1].capitalize()}"


def who(i, r):
    return " and ".join(NAMES[j] for j in NUMBERS if m.relation(i, j) == r)


TABLES = {
    "beasts": table(["You", "Good friends", "A fine pair", "Opposite"], [[f"**{NAMES[i]}**", who(i, 1), who(i, 2), who(i, 3)] for i in NUMBERS]),
    "remainders": table(["Left over", "Animal", "Left over", "Animal"],
                        [[r, f"**{NAMES[(r - 4) % 12]}**", r + 6, f"**{NAMES[(r + 2) % 12]}**"] for r in range(6)]),
    "elements": table(["Last digit", "Yang", "Yin"], [[f"**{m.ELEMENTS[i].capitalize()}**", (2 * i + 4) % 10, (2 * i + 5) % 10] for i in range(5)]),
    "years": table(["", *range(10)], [[f"**{t}**", *(date(m.NEWYEAR[t + i]) for i in range(10))] for t in range(m.FIRST, m.LAST, 10)]),
}


def sentences(text):
    """What the manual says in words."""
    one, day = datetime.timedelta(1), datetime.date(m.FIRST, 1, 1)
    days = early = spring = 0
    while day.year <= m.LAST:
        y = m.year_of(day)
        days, early, spring = days + 1, early + (y != day.year), spring + (day.year - (day < m.SPRING[day.year]) != y)
        day += one
    assert 9.5 < days / early < 10.6, "one birthday in ten"
    assert 45 < days / spring < 55, "one birthday in fifty"
    flat = [(m.NEWYEAR[y].month, m.NEWYEAR[y].day) for y in YEARS]
    assert (min(flat), max(flat)) == ((1, 21), (2, 20)), "between 21 January and 20 February"
    flat = [(m.SPRING[y].month, m.SPRING[y].day) for y in YEARS]
    assert (min(flat), max(flat)) == ((2, 3), (2, 5)), "the start of spring"
    at = lambda y: (m.NEWYEAR[y] - datetime.date(y, 1, 1)).days
    far = [at(y + 19) - at(y) for y in YEARS if y + 19 <= m.LAST]
    odd = {y for y in YEARS if all(abs(at(z + 19) - at(z)) > 1 for z in (y, y - 19) if m.FIRST <= z and z + 19 <= m.LAST)}
    assert odd == {1985} and sum(abs(x) > 1 for x in far) == 2, (odd, far)
    move = {at(y + 1) - at(y) for y in YEARS if y < m.LAST}
    assert all(-13 <= x <= -9 or 17 <= x <= 21 for x in move), move
    for born, name, left, pair in ((datetime.date(1977, 9, 11), "SNAKE", 9, "FIRE, YIN"), (datetime.date(1985, 2, 5), "RAT", 4, "WOOD, YANG")):
        y = m.year_of(born)
        assert (m.animal(y), y % 12, m.pair(y)) == (name, left, pair) and f"{y} is {y // 12} lots of 12" in text, born
    n = [sum(m.relation(i, j) == r for i in NUMBERS for j in NUMBERS) // 12 for r in range(5)]
    said = re.findall(r"^\| (?:The same place|Four steps|One of the six|Six steps|Anything else).*\| (\d) \|$", text, re.M)
    assert n == list(map(int, said)), (n, said)
    return sorted(set(abs(x) for x in far)), sorted(move)


if __name__ == "__main__":
    old = new = open(FILE).read()
    for name, rows in TABLES.items():
        new, n = re.subn(rf"<!-- {name} -->.*?<!-- /{name} -->", lambda _: f"<!-- {name} -->\n\n{rows}\n\n<!-- /{name} -->", new, flags=re.S)
        assert n == 1, name
    found = sentences(new)
    if "--check" in sys.argv:
        if new != old:
            sys.exit("MANUAL.md's tables do not agree with the cartridge's sums: run tools/manual.py")
        print("  ok  the manual's four tables and the numbers in its sentences agree with the cartridge's sums")
    else:
        open(FILE, "w").write(new)
        print(*found)
