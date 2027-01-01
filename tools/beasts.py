"""The twelve beasts, 48 dots by 36, drawn by a program in the manner of a paper-cut: one shape, with the light cut out of it.

    python3 tools/beasts.py OUT.png      a sheet of all twelve, for looking at

Each is drawn eight times too big, on a sheet 48 by 36, and a dot is lit if more than half of it is paper.
`on` adds paper and `off` cuts it away, in the order written. Needs Pillow.
"""
import sys
from PIL import Image, ImageDraw

W, H, Z = 48, 36, 8
ANIMALS = ["RAT", "OX", "TIGER", "RABBIT", "DRAGON", "SNAKE", "HORSE", "GOAT", "MONKEY", "ROOSTER", "DOG", "PIG"]


class Paper:
    def __init__(self):
        self.im = Image.new("L", (W * Z, H * Z), 0)
        self.d = ImageDraw.Draw(self.im)

    def _s(self, pts):
        return [(x * Z, y * Z) for x, y in pts]

    def oval(self, x, y, rx, ry, on=1):
        self.d.ellipse([(x - rx) * Z, (y - ry) * Z, (x + rx) * Z, (y + ry) * Z], fill=255 * on)

    def poly(self, *pts, on=1):
        self.d.polygon(self._s(pts), fill=255 * on)

    def line(self, *pts, w=2, on=1):
        self.d.line(self._s(pts), fill=255 * on, width=int(w * Z), joint="curve")
        for x, y in pts:
            self.oval(x, y, w / 2, w / 2, on)

    # the same on both sides of the middle, x = 24
    def ovals(self, dx, y, rx, ry, on=1):
        self.oval(24 - dx, y, rx, ry, on), self.oval(24 + dx, y, rx, ry, on)

    def polys(self, *pts, on=1):
        self.poly(*pts, on=on), self.poly(*[(48 - x, y) for x, y in pts], on=on)

    def lines(self, *pts, w=2, on=1):
        self.line(*pts, w=w, on=on), self.line(*[(48 - x, y) for x, y in pts], w=w, on=on)

    def dots(self):
        s = self.im.resize((W, H), Image.BOX)
        return [[s.getpixel((x, y)) > 127 for x in range(W)] for y in range(H)]


def rat(p):
    p.ovals(13, 9, 8.5, 8.5); p.ovals(13, 9.5, 5, 5, 0)
    p.poly((11, 14), (37, 14), (35, 23), (27, 33), (21, 33), (13, 23)); p.oval(24, 15, 13, 8)
    p.ovals(6, 17, 2, 2.4, 0); p.ovals(5.5, 16.4, .8, .8)
    p.oval(24, 30, 2.6, 1.8, 0)
    p.lines((17, 27), (5, 24), w=1); p.lines((17, 29), (5, 30.5), w=1)


def ox(p):
    p.lines((15, 11), (7, 11), (3, 7), (3.5, 1.5), w=4.4)
    p.polys((13, 12), (4, 15), (3.5, 18), (8, 20), (15, 18))
    p.poly((13, 8), (35, 8), (34, 22), (32, 27), (16, 27), (14, 22)); p.oval(24, 28, 11, 7.5)
    p.ovals(6, 16, 1.7, 2.2, 0)
    p.ovals(4.5, 27.5, 1.8, 1.5, 0); p.line((20, 32), (28, 32), w=1, on=0)
    p.poly((24, 9), (27, 12.5), (24, 16), (21, 12.5), on=0)


def tiger(p):
    p.ovals(13, 6.5, 6, 6); p.ovals(13, 7, 3, 3, 0)
    p.oval(24, 19, 18.5, 15.5)
    for y, x in ((7, 4), (10, 3), (13, 4)):                             # the mark of a king, on its brow
        p.line((24 - x, y), (24 + x, y), w=1.2, on=0)
    p.line((24, 7), (24, 13), w=1.2, on=0)
    p.polys((3, 13), (11, 15.6), (3, 16.4), on=0); p.polys((3, 20), (11.5, 21.4), (3, 23.2), on=0); p.polys((6, 27.4), (13.5, 26), (9, 30.6), on=0)
    p.polys((13.6, 15.4), (21, 19.6), (15.6, 20.4), on=0); p.ovals(6.2, 18.5, .9, .9)
    p.poly((20, 22.4), (28, 22.4), (24, 26), on=0); p.line((24, 25), (24, 28), w=1.1, on=0); p.lines((24, 28.4), (20.4, 30.6), (17, 29), w=1.2, on=0)


def rabbit(p):
    p.poly((14, 18), (11, 3), (14, 0), (18, 1), (22, 16)); p.poly((34, 18), (37, 3), (34, 0), (30, 1), (26, 16))
    p.poly((16, 14), (14, 4), (16, 3), (19, 13), on=0); p.poly((32, 14), (34, 4), (32, 3), (29, 13), on=0)
    p.oval(24, 24.5, 13.5, 11)
    p.ovals(6.5, 22, 1.9, 2.5, 0); p.ovals(6, 21.2, .8, .8)
    p.poly((22, 26), (26, 26), (24, 28.4), on=0); p.line((24, 28), (24, 30), w=1, on=0); p.lines((24, 30), (20, 31.5), w=1.1, on=0)
    p.lines((14, 28), (5, 26), w=1); p.lines((14, 30), (5, 31.5), w=1)


def dragon(p):
    p.lines((19, 9), (15, 5), (14.5, .8), w=2.4); p.lines((15.4, 5.4), (9, 3), w=2)
    p.polys((15, 8), (6, 6.6), (10, 11.4), (1.6, 12.4), (7.6, 16.6), (1.6, 20.6), (9, 21), (6.4, 26), (17, 23))
    p.poly((14, 8), (34, 8), (36, 16), (31, 23), (17, 23), (12, 16))
    p.oval(24, 27, 11, 7)
    p.polys((13, 11.6), (21.6, 15.6), (20, 18.6), (14.6, 17.4), on=0); p.ovals(6.2, 15.8, 1.2, 1.3)
    p.ovals(4.6, 24, 1.9, 1.5, 0)
    p.lines((24, 29.6), (18, 29.6), (14.6, 27.6), w=1.2, on=0)
    p.polys((17.6, 29.6), (20.6, 29.6), (19.1, 33), on=0)
    p.lines((13, 27), (7, 28.6), (4, 33), (6, 35), w=1.3)
    p.poly((21, 33), (27, 33), (24, 36))


def snake(p):
    p.oval(24, 29.5, 20, 6); p.oval(24, 25.5, 11.5, 1.3, 0); p.line((8, 30.5), (16, 32.6), (32, 32.6), (40, 30.5), w=1.2, on=0)
    p.oval(24, 22.5, 14, 5); p.line((14, 23.6), (24, 25.4), (34, 23.6), w=1.2, on=0)
    p.line((26, 21), (32, 16), (30, 10), (22, 8), w=6.5)
    p.oval(17, 7, 9, 5.6); p.oval(15, 5.4, 1.6, 1.6, 0); p.line((8.5, 9), (17, 9.6), w=1, on=0)
    p.line((9, 8.5), (3.5, 10), w=1.1); p.line((3.5, 10), (1, 8.4), w=1); p.line((3.5, 10), (1, 12.4), w=1)
    p.line((41, 27), (45, 22), (43, 18), w=2)


def horse(p):
    p.poly((27, 4), (29, 0), (32, 5), (40, 14), (44, 36), (20, 36), (24, 24), (15, 28), (8, 30), (4, 27), (5, 22), (17, 9), (24, 4))
    p.oval(8, 26, 4.6, 4)
    p.oval(20, 12.5, 1.8, 1.7, 0); p.oval(7, 24.6, 1.1, 1.1, 0); p.line((5, 28.4), (11, 27), w=1, on=0)
    for a, b in (((30, 6), (35, 12)), ((32.5, 12), (38, 19)), ((33.5, 19), (40, 26)), ((34, 26), (41, 33))):
        p.line(a, (b[0] - 3, b[1] - 4), b, w=1.5, on=0)
    p.line((25, 23), (28, 17), w=1.1, on=0)


def goat(p):
    p.lines((19, 9), (12, 3), (5, 5), (3, 12), (7, 16), (10, 13), w=3.4)
    p.polys((15, 14), (6, 19), (7, 22), (16, 19))
    p.poly((15, 8), (33, 8), (32, 20), (28, 29), (20, 29), (16, 20)); p.oval(24, 10, 8.5, 5)
    p.poly((20, 27), (28, 27), (26, 32), (24, 36), (22, 32))
    p.ovals(5, 16, 2, 1.7, 0); p.ovals(5, 16, 1.1, .55)
    p.lines((24, 25.8), (21.4, 23.8), w=1.1, on=0); p.line((24, 25.6), (24, 27.6), w=1, on=0)
    p.ovals(2.6, 8, 1.2, 1.2, 0)


def monkey(p):
    p.ovals(17, 17, 6, 6.6); p.ovals(17, 17, 2.8, 3.4, 0)
    p.oval(24, 18, 15.5, 16.5); p.poly((21, 3), (24, 0), (27, 3))
    p.ovals(5.2, 15, 6.2, 6, 0); p.oval(24, 26, 10, 7, 0)
    p.ovals(5, 15.4, 2.2, 2.7); p.ovals(1.8, 22, .9, .9)
    p.line((17.5, 26), (20, 28.6), (24, 29.4), (28, 28.6), (30.5, 26), w=1.5)


def rooster(p):
    p.poly((13, 9), (10.5, 2.6), (15.6, 5), (17.4, 0), (21.4, 4), (25.4, .4), (27, 5.6), (32, 4), (30, 11))
    p.oval(20.5, 13, 8.5, 7.4)
    p.poly((14, 9.6), (3, 14), (13.4, 14.6)); p.poly((13.4, 15.2), (6, 17.4), (15, 18.6))
    p.poly((17, 14), (28.6, 9.6), (36, 19), (46, 36), (12, 36), (17.4, 27))
    p.oval(12.6, 23.6, 2.6, 4)
    p.line((16.4, 19), (16.4, 27), w=1.2, on=0)
    p.oval(19, 11.6, 2.1, 2.1, 0); p.oval(18.6, 11.6, .9, .9)
    for a, b, c in (((25, 15), (24, 23), (19.6, 30)), ((29, 16), (30, 24), (26, 32)), ((33, 20), (36, 27), (34.6, 33))):
        p.line(a, b, c, w=1.2, on=0)


def dog(p):
    p.oval(24, 17, 12.5, 14); p.oval(24, 27, 8.6, 8)
    p.polys((15, 4), (8, 5), (3, 14), (4, 24), (9, 26), (13, 18))
    p.lines((14.2, 7), (13, 18), (9.6, 25), w=1.2, on=0)
    p.ovals(5.2, 15, 1.9, 2.2, 0); p.ovals(4.8, 14.4, .8, .8)
    p.oval(24, 22, 3.6, 2.5, 0); p.line((24, 24), (24, 27.6), w=1.1, on=0); p.lines((24, 27.6), (20, 29.6), (17.6, 28), w=1.2, on=0)
    p.poly((22.4, 30.6), (25.6, 30.6), (25.4, 33), (24, 34), (22.6, 33), on=0)


def pig(p):
    p.polys((15, 8), (5, 1), (4, 10), (9, 16)); p.polys((12, 9), (7, 5), (7, 10), (10, 13), on=0)
    p.oval(24, 20, 17.5, 15)
    p.ovals(9, 15, 1.8, 2.1, 0)
    p.oval(24, 23, 9, 6.6, 0); p.oval(24, 23, 7.6, 5.2); p.ovals(3, 23, 1.5, 2.2, 0)
    p.line((18.5, 32), (24, 33), (29.5, 32), w=1.1, on=0)


def beast(name):
    p = Paper()
    globals()[name.lower()](p)
    return p.dots()


if __name__ == "__main__":
    gap, up = 6, 5
    sheet = Image.new("RGB", (4 * (W + gap) * up, 3 * (H + gap) * up * 8 // 7), (0, 0, 0))
    for i, name in enumerate(ANIMALS):
        im = Image.new("RGB", (W, H))
        im.putdata([(210, 50, 40) if v else (0, 0, 0) for row in beast(name) for v in row])
        sheet.paste(im.resize((W * up, H * up * 8 // 7), Image.NEAREST), ((i % 4 * (W + gap) + gap // 2) * up, (i // 4 * (H + gap) + gap // 2) * up * 8 // 7))
    sheet.save(sys.argv[1])
