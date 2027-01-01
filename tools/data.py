"""Make the cartridge's pictures, words and tables, in build/gen/.

    python3 tools/data.py OUTFOLDER

pics0.inc, pics1.inc   the opening picture (96 dots by 36 rows), and the twelve beasts (48 by 36), six to a slice
years.inc    for each year from 1900: the day of its New Year in the low six bits, counted from 1 January, and the
             start of spring in the top two, counted from 3 February
words.inc    the general lines of small words, 24 cells each, and the letters of the middle line (8 by 10)
says0.inc, says1.inc   the lines about the beasts, and about the elements and the calendar
says2.inc    the lines about two people
tables.inc   the addresses the program looks up, and the beasts' names
names.inc    the names of the lines, and the colours
A picture is stored a column of 8 dots at a time, bottom row first, as the kernel counts.
"""
import datetime, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model  # noqa: E402
from beasts import ANIMALS, beast  # noqa: E402
from font import cells  # noqa: E402
from ink import DOES, OTHER, TELLS  # noqa: E402

H = 36
# The middle line's letters: 7 dots by 5, each row drawn twice. NUMERON's, with an H, a K and an X.
MED = {
    "0": ".#####. ##...## ##...## ##...## .#####.", "1": "..###.. .####.. ...##.. ...##.. .######",
    "2": "######. .....## .#####. ##..... #######", "3": "######. .....## ..####. .....## ######.",
    "4": "##...## ##...## ####### .....## .....##", "5": "####### ##..... ######. .....## ######.",
    "6": ".#####. ##..... ######. ##...## .#####.", "7": "####### .....## ....##. ...##.. ...##..",
    "8": ".#####. ##...## .#####. ##...## .#####.", "9": ".#####. ##...## .###### .....## .#####.",
    " ": "....... ....... ....... ....... .......", "A": "..###.. .##.##. ##...## ####### ##...##",
    "B": "######. ##...## ######. ##...## ######.", "C": ".###### ##..... ##..... ##..... .######",
    "D": "######. ##...## ##...## ##...## ######.", "E": "####### ##..... #####.. ##..... #######",
    "F": "####### ##..... #####.. ##..... ##.....", "G": ".###### ##..... ##..### ##...## .######",
    "H": "##...## ##...## ####### ##...## ##...##", "I": ".###### ...##.. ...##.. ...##.. .######",
    "J": ".....## .....## .....## ##...## .#####.", "K": "##...## ##..##. #####.. ##..##. ##...##",
    "L": "##..... ##..... ##..... ##..... #######", "M": "##...## ###.### ##.#.## ##...## ##...##",
    "N": "##...## ###..## ##.#.## ##..### ##...##", "O": ".#####. ##...## ##...## ##...## .#####.",
    "P": "######. ##...## ######. ##..... ##.....", "R": "######. ##...## ######. ##..##. ##...##",
    "S": ".###### ##..... .#####. .....## ######.", "T": ".###### ...##.. ...##.. ...##.. ...##..",
    "U": "##...## ##...## ##...## ##...## .#####.", "V": "##...## ##...## ##...## .##.##. ..###..",
    "X": "##...## .##.##. ..###.. .##.##. ##...##", "Y": "##...## .##.##. ..###.. ...##.. ...##..",
}
MED_ORDER = "".join(MED)

# The opening picture's name, 5 by 7.
BIG = {
    "B": "####. #...# #...# ####. #...# #...# ####.", "E": "##### #.... #.... ####. #.... #.... #####",
    "S": ".#### #.... #.... .###. ....# ....# ####.", "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "I": "##### ..#.. ..#.. ..#.. ..#.. ..#.. #####", "O": ".###. #...# #...# #...# #...# #...# .###.",
    "N": "#...# ##..# ##..# #.#.# #..## #..## #...#",
}
PAW = ["..#.#...", "..#.#...", "#..#..#.", "#.###.#.", "..###...", ".#####..", ".##.##.."]

# The general lines. DATE's four are what the stick does.
GENERAL = [
    ("BLANK", ""), ("BORN", "WHEN WERE YOU BORN?"), ("HELP1", "UP, DOWN  CHANGE IT"), ("HELP2", "LEFT, RIGHT  MOVE"),
    ("HELP3", "FIRE  GO ON"), ("ON", model.ON), ("NEXT", model.NEXT), ("SOON", model.SOON), ("FRIEND", "WHEN WERE THEY BORN?"),
    ("WHAT", "WHAT NEXT?"), *((f"MENU{i + 1}", x) for i, x in enumerate(model.MENU)), ("CAME", model.CAME), ("COUNT", model.COUNT),
    *((f"SPRING{d}", model.spring_on(datetime.date(2000, 2, d))) for d in (3, 4, 5)), ("YEAR", "0000: THE YEAR OF THE"),
]
SAYS0 = [x for a in ANIMALS for x in model.WORDS[a]] + [model.would_be(a) for a in ANIMALS]
JAN = datetime.date(2001, 1, 1)
SAYS1 = [x for e in model.ELEMENTS for x in model.WORDS[e]] + [model.pair(1984 + i) for i in range(10)] + \
        [model.mat_says(a) for a in ANIMALS] + [model.not_a(a) for a in ANIMALS] + \
        [model.new_year(JAN + datetime.timedelta(20 + i)) for i in range(31)]
SAYS2 = [x for _, ls in model.TWO for x in ls] + [model.elements(a, b)[0] for a in range(5) for b in range(5)] + \
        model.FEEDS + model.CHECKS + [model.SAME] + model.SO
SAY0 = {"GOOD": 0, "WOULD": 72}                                          # where each part of a slice begins
SAY1 = {"ELEMENT": 0, "PAIR": 15, "MAT": 25, "NOT": 37, "NEWYEAR": 49}
SAY2 = {"REL": 0, "ELEMENTS": 30, "FEEDS": 55, "CHECKS": 60, "SAME": 65, "SO": 66, "AND": 71}
assert len(SAYS2) == SAY2["AND"]
INKS = {"WOOD": 0xC0, "FIRE": 0x30, "EARTH": 0x10, "METAL": 0x00, "WATER": 0x90}      # and the wheel is red, as paper-cuts are
PAPER = 0x40


def line(text):
    """A line's 24 cells, in the middle."""
    t = cells(text)
    assert len(t) <= 24, text
    return (" " * ((24 - len(t)) // 2) + t).ljust(24)


def two_names(a):
    """One line for each beast: as the first of two in its left half, and as the second in its right. AND is over the middle."""
    left, right = cells(a + " AN"), cells("D " + a)
    assert max(len(left), len(right)) <= 12, a
    return left.rjust(12) + right.ljust(12)


def med(ch):
    return [[c == "#" for c in row + "."] for row in MED[ch].split() for _ in range(2)]


def logo():
    """The name, over a line of paw prints."""
    g = [[False] * 96 for _ in range(H)]
    for i, ch in enumerate("BESTION"):
        for r, row in enumerate(BIG[ch].split()):
            for c, v in enumerate(row):
                if v == "#":
                    for y in range(3):
                        g[r * 3 + y][7 + i * 12 + c * 2] = g[r * 3 + y][8 + i * 12 + c * 2] = True
    for i in range(8):
        for r, row in enumerate(PAW):
            for c, v in enumerate(row):
                if v == "#":
                    g[24 + r + (4 if i % 2 else 0)][2 + i * 12 + c] = True
    return g


def columns(grid):
    """A picture's bytes: each column of 8 dots, bottom row first."""
    return [sum(0x80 >> i for i in range(8) if row[x + i]) for x in range(0, len(grid[0]), 8) for row in reversed(grid)]


def year_byte(y):
    new, spring = (d.timetuple().tm_yday - 1 for d in (model.NEWYEAR[y], model.SPRING[y]))
    assert 20 <= new <= 50 and 33 <= spring <= 35, y
    return new | (spring - 33) << 6


def bytes_(f, vals):
    for i in range(0, len(vals), 16):
        f.write("        .byte " + ",".join(f"${v:02X}" for v in vals[i:i + 16]) + "\n")


def table(f, name, exprs):
    """The addresses exprs as two tables, low bytes and high."""
    for half, op in (("Lo", "<"), ("Hi", ">")):
        f.write(f"{name}{half}\n")
        for i in range(0, len(exprs), 12):
            f.write("        .byte " + ",".join(f"{op}({e})" for e in exprs[i:i + 12]) + "\n")


def main(out):
    def new(name):
        f = open(os.path.join(out, name), "w")
        f.write("; made by tools/data.py. Do not edit.\n")
        return f
    lines = lambda f, ls: [bytes_(f, [ord(c) for c in line(x)]) for x in ls]
    for k in range(2):
        with new(f"pics{k}.inc") as f:
            f.write(f"Beasts{k}\n")
            for a in ANIMALS[k * 6:k * 6 + 6]:
                bytes_(f, columns(beast(a)))
            if k == 0:
                f.write("Logo\n")
                bytes_(f, columns(logo()))
                f.write("Blank   ds 36\n")
    with new("years.inc") as f:
        f.write("YearTab\n")
        bytes_(f, [year_byte(y) for y in range(model.FIRST, model.LAST + 1)])
    with new("words.inc") as f:
        lines(f, [x for _, x in GENERAL])
        f.write("Med\n")
        for ch in MED_ORDER:
            bytes_(f, columns(med(ch)))
    with new("says0.inc") as f:
        lines(f, SAYS0)
    with new("says1.inc") as f:
        lines(f, SAYS1)
    with new("says2.inc") as f:
        lines(f, SAYS2)
        for a in ANIMALS:
            bytes_(f, [ord(c) for c in two_names(a)])
    with new("names.inc") as f:
        for i, (name, _) in enumerate(GENERAL):
            f.write(f"W_{name} = {i}\n")
        for part in (SAY0, SAY1, SAY2):
            for name, i in part.items():
                f.write(f"L_{name} = {i}\n")
        f.write(f"C_TELLS = ${TELLS:02X}\nC_DOES = ${DOES:02X}\nC_OTHER = ${OTHER:02X}\nC_PAPER = ${PAPER:02X}\nM_BLANK = {MED_ORDER.index(' ')}\n")
    with new("tables.inc") as f:
        table(f, "Med", [f"Med+{i * 10}" for i in range(len(MED_ORDER))])
        table(f, "Beast", [f"$F000+{i % 6 * 6 * H}" for i in range(12)])
        table(f, "Logo", [f"Logo+{c * H}" for c in range(12)])
        f.write("YearHalf\n")
        bytes_(f, [ord(c) for c in line(GENERAL[-1][1])[:12]])
        f.write("Mon3\n")
        for m in model.MONTHS:
            bytes_(f, [MED_ORDER.index(c) for c in m])
        f.write("NameAt                        ; each beast's name in NameCh, and then the five titles for two, one after another, each ended by $FF\n")
        at, chars = [], []
        names = ANIMALS + [t for t, _ in model.TWO]
        for a in names:
            at.append(len(chars))
            chars += [MED_ORDER.index(c) for c in a] + [0xFF]
        bytes_(f, at)
        f.write("NameCol\n")
        bytes_(f, [(12 - len(a)) // 2 for a in names])
        f.write("NameCh\n")
        bytes_(f, chars)
        f.write("ElemInk\n")
        bytes_(f, [INKS[e] for e in model.ELEMENTS])


if __name__ == "__main__":
    main(sys.argv[1])
