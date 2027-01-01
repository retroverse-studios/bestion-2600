"""The title screen: the machine itself. It has a beast's ears, a wheel for a face, and a roar.

    python3 tools/title.py OUTDIR               the pictures, their colours and the words, for src/title.inc
    python3 tools/title.py OUT.png [SCALE]      a look at every picture, in its colours

96 dots by 63 rows, and then two lines of words. The rows are in zones, ZONE, each with a colour, HUE. PICTURES says
what is in each picture: the wheel turns, the lantern swings and the eyes look about for as long as nobody presses fire.
Then a coin comes down on the slot, a frame at a time, and the machine roars. BIORON's, with another picture.
"""
import math, os, sys

from PIL import Image, ImageDraw

W, H, ASPECT, BIG = 96, 63, 1.17, 8             # a dot is narrower than a row is high
TURN = 8                                        # pictures until everything is back where it began
COINS = (5.2, 3.6, 1.7, 0.9)                    # how wide the coin is as it turns on its edge, and then it has gone in
ROAR = (2, 4, 6)                          # and then the mouth, wider and wider
PICTURES = [(k, 0, 0) for k in range(TURN)] + [(0, c, 0) for c in COINS] + [(2 + 2 * k, 0, r) for k, r in enumerate(ROAR)]


def draw(turn=0, coin=0, roar=0):
    im = Image.new("L", (W * BIG, H * BIG), 0)
    d = ImageDraw.Draw(im)

    def box(x0, y0, x1, y1, r=0, on=1):
        d.rounded_rectangle([x0 * BIG, y0 * BIG, x1 * BIG - 1, y1 * BIG - 1], r * BIG, fill=255 * on)

    def oval(x, y, r, on=1, wide=None):
        w = r if wide is None else wide
        d.ellipse([(x - w * ASPECT) * BIG, (y - r) * BIG, (x + w * ASPECT) * BIG, (y + r) * BIG], fill=255 * on)

    def line(*pts, w=1.2, on=1):
        d.line([(x * BIG, y * BIG) for x, y in pts], fill=255 * on, width=int(w * BIG), joint="curve")
    swing = math.sin(2 * math.pi * turn / TURN)
    # a beast's ears, and the cabinet between them
    for x in (20, 76):
        oval(x, 22.5, 6.4)
        oval(x, 22.5, 3.2, 0)
    box(8, 25, 88, 59, 3)
    box(12, 59, 20, 62), box(76, 59, 84, 62)
    # the wheel, with twelve pegs going round it
    oval(48, 39.5, 19.2)
    oval(48, 39.5, 17.4, 0)
    for k in range(12):                         # whole dots, so that every peg is the same
        a = 2 * math.pi * (k + turn / TURN) / 12
        x, y = round(48 + 14.9 * math.cos(a) * ASPECT - 1.5), round(39.5 + 14.9 * math.sin(a) - 1.5)
        box(x, y, x + 3, y + 3)
    oval(48, 39.5, 12.1)
    # its face
    for x in (41, 55):
        oval(x, 35.6, 3.4, 0)
        oval(x + 1.3 * swing * (not roar), 35.6, 1.5)
    d.polygon([(46 * BIG, 39 * BIG), (50 * BIG, 39 * BIG), (48 * BIG, 41.4 * BIG)], fill=0)
    if roar:
        box(48 - roar, 42, 48 + roar, 43 + roar, 2, 0)
        for x in (48 - roar + 1, 48 + roar - 3):    # two teeth, once there is room
            if roar > 3:
                box(x, 42, x + 2, 41 + roar // 2)
                box(x + (x < 48), 41 + roar // 2, x + 1 + (x < 48), 42 + roar // 2)
    else:
        line((42, 44), (45, 46.4), (48, 43.6), (51, 46.4), (54, 44), w=1.2, on=0)
        line((48, 41), (48, 44), w=1, on=0)
    # a lantern on the left, and the slot for the coin on the right
    box(10, 29, 24, 55, 2, 0)
    x = 17 + 1.8 * swing
    line((17, 29), (x, 36), w=1)
    oval(x, 41, 5, 1, 3.8)
    line((x - 4, 41), (x + 4, 41), w=.9, on=0)
    line((x + .4 * swing, 46), (x + .8 * swing, 51.5), w=1)
    if coin:
        oval(79, 38, 6.6, 0, coin + 1.2)
        oval(79, 38, 5.4, 1, coin)
        if coin > 3:
            box(78, 35, 80, 41, 0, 0)
    else:
        box(78, 33, 80, 43, 0, 0)
    oval(79, 50, 3.2, 0)
    oval(79, 50, 2.1)
    return im.resize((W, H), Image.BOX).point(lambda v: 255 * (v > 127))


LETTERS = {                                     # 11 by 12, BIORON's made narrower. E, S and T are new
    "B": "#########.. ##########. ###.....### ###.....### ###....###. #########.. ##########. ###....#### ###.....### ###.....### ##########. #########..",
    "E": "########### ########### ###........ ###........ ###........ #########.. #########.. ###........ ###........ ###........ ########### ###########",
    "S": "..#######.. .#########. ###.....### ###........ ####....... .########.. ..########. .......#### ........### ###.....### .#########. ..#######..",
    "T": "########### ########### ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###....",
    "I": "########### ########### ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ########### ###########",
    "O": "..#######.. .#########. ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### .#########. ..#######..",
    "N": "###.....### ####....### #####...### ######..### ###.##..### ###.###.### ###..##.### ###..###### ###...##### ###....#### ###.....### ###.....###",
}
NAME, NAME_ROW = "BESTION", 2
ZONE = [0] * 4 + [1] * 2 + [2] * 2 + [3] * 2 + [4] * 2 + [5] * 3 + [6] * 5 + [7] * 5 + [8] * 4 + [9] * 4 + [10] * 4 + [11] * 4 + [12] * 4 + [13] * 4 + [14] * 4 + [15] * 4 + [16] * 3 + [17] * 3
HUE = [0x2E, 0x2C, 0x2A, 0x3A, 0x38, 0x36]      # the name, in gold going down to red
HUE += [0x36, 0x38, 0x46, 0x48, 0x4A, 0x4A, 0x4A, 0x48, 0x48, 0x46, 0x46, 0x36]        # the cabinet, in red lacquer

SCENE = 6                                       # the first zone under the name: once the coin is in, a rainbow runs through these
# The two lines of words: white tells, over yellow for what the stick and fire do.
SAY = [("YOUR CHINESE HOROSCOPE", "FIRE: DROP A COIN"), ("JUST YOU", "RIGHT: YOU AND A FRIEND"), ("THE TWELVE ANIMALS", "DOWN: HOW IT WORKS"), ("IT IS ONLY FOR FUN.", "FIRE: DROP A COIN")]
TWO = ("YOU AND A FRIEND", "LEFT: JUST YOU")    # in place of the second pair, when it is for two
AFTER = [(8, 9), (9, 6), (10, 6), (11, 7), (0, 10), (12, 8), (13, 8), (14, 16)]     # after fire: a picture, and frames of it
SPIN = 6                                        # frames of each picture before that


def picture(n):
    im = draw(*PICTURES[n])
    for i, ch in enumerate(NAME):
        for y, row in enumerate(LETTERS[ch].split()):
            for x, v in enumerate(row):
                if v == "#":
                    im.putpixel((3 + i * 13 + x, NAME_ROW + y), 255)
    return [[int(im.getpixel((x, y)) > 0) for x in range(W)] for y in range(H)]


def main(out):
    from data import line
    from ink import DOES, TELLS, does
    assert len(ZONE) == H and len(HUE) == max(ZONE) + 1 <= 23
    pairs = SAY + [TWO]
    lines = sorted({t for two in pairs for t in two})
    assert all(does(b) and not does(a) for a, b in pairs) and len(lines) * 24 <= 256
    head = "; Made by tools/title.py. Do not edit.\n"

    def table(name, vals):
        return (name + "\n" if name else "") + "".join("        .byte " + ",".join(f"${v:02X}" for v in vals[i:i + 16]) + "\n" for i in range(0, len(vals), 16))
    for n in range(len(PICTURES)):              # a strip of 8 dots is 63 bytes, the bottom row first, and one over: four to a page
        g = picture(n)
        with open(os.path.join(out, f"title_pic{n}.inc"), "w") as f:
            f.write(head + "".join(table("", [sum(v << (7 - i) for i, v in enumerate(r[k:k + 8])) for r in reversed(g)] + [0]) for k in range(0, W, 8)))
    with open(os.path.join(out, "title_pics.inc"), "w") as f:
        f.write(head + "; Pictures 1 to 14, two to a slice, each with its copy of the kernel\n")
        for n in range(1, len(PICTURES), 2):
            f.write(f"        org [SL_MENU+{n // 2 + 1}] * $800\n        rorg $F000\n        TITLE_PIC\n        include \"title_pic{n}.inc\"\n"
                    f"        TITLE_KERNEL $F500\n        ALIGN 256\n        include \"title_pic{n + 1}.inc\"\n")
    with open(os.path.join(out, "title_zone.inc"), "w") as f:
        f.write(head + table("", ZONE[::-1]))
    with open(os.path.join(out, "title_say.inc"), "w") as f:
        f.write(head + f"TI_ZONES = {len(HUE)}\nTI_SCENE = {SCENE}\nTI_SAYS = {len(SAY)}\nTI_LINES = {len(lines)}\nTI_TURN = {TURN}\nTI_SPIN = {SPIN}\nTI_AFTERS = {len(AFTER)}\n"
                f"TI_TELLS = ${TELLS:02X}\nTI_DOES = ${DOES:02X}\n" + table("TiHue", HUE) + table("TiShow", [a for a, _ in AFTER]) + table("TiLong", [b for _, b in AFTER])
                + table("TiUpper", [lines.index(a) * 24 for a, _ in pairs]) + table("TiLower", [lines.index(b) * 24 for _, b in pairs])
                + "TiWords\n" + "".join(table("", [ord(c) for c in line(t)]) for t in lines))


def look(path, scale=3):
    from palette import rgb
    n = len(PICTURES)
    im = Image.new("RGB", (5 * 100, (n + 4) // 5 * 70), "#222")
    for n in range(n):
        for y, row in enumerate(picture(n)):
            for x, v in enumerate(row):
                im.putpixel((n % 5 * 100 + x, n // 5 * 70 + y), rgb(HUE[ZONE[y]] if v else 0))
    im.resize((int(im.width * 1.71 * scale), im.height * 2 * scale), 0).save(path)


if __name__ == "__main__":
    look(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3) if sys.argv[1].endswith(".png") else main(sys.argv[1])
