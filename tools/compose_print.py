#!/usr/bin/env python3
"""Make the things to print: the box's front and back, the cartridge's
labels, and PDFs of them to print at 100%.

    python3 tools/compose_print.py OUT_DIR

Writes, in OUT_DIR:
  box-front.png, box-back.png     the box, 1500 by 2000 each
  bestion-box.pdf                 the front and back, 5 by 6 2/3 inches a page
  label-front.png                 the cartridge's front label, 2 3/4 by 3 3/8 inches
  label-end.png                   its end label, 2 3/4 by 9/16 inches
  bestion-labels-letter.pdf, bestion-labels-a4.pdf
                                  both labels with crop marks, on US Letter or A4
  box-front-small.jpg, box-back-small.jpg, label-front-small.jpg
                                  small ones for the web page
All at 300 dots an inch. The labels have 1/8 inch of bleed round them, as
cartridge makers ask for; the crop marks show the trim.

The layout is the studio's, taken from BIORON's. The painting comes from an image model that
cannot spell, so it has no lettering and all the type is set here. The heads down the side and
along the back are the cartridge's own, dot for dot, from tools/beasts.py. Uses macOS's
Futura.ttc through Pillow.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

import beasts
from palette import rgb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "art", "box.png")
SHOTS = os.path.join(ROOT, "site", "img")
DPI = 300
W, H = 1500, 2000
INK, PAPER, DIM = (128, 18, 16), (255, 244, 221), (246, 178, 146)
GOLD, RED = (250, 205, 92), (250, 205, 92)       # the tag line, and the bullets
TTC = "/System/Library/Fonts/Supplemental/Futura.ttc"
TITLE = "BESTION"
KIND = "YOUR CHINESE HOROSCOPE  ·  FOR ONE PERSON OR TWO"
TAG = "Enter a birthday. Spin the years. Meet your animal."
FOCUS = 0.58        # how far down the painting each window is centred
TRIM = 0.035        # cut off each edge of it, where the image model painted the wear of an old box
SIDE = [("TIGER", 0x46), ("RABBIT", 0xC8), ("DRAGON", 0x1A), ("SNAKE", 0x38), ("HORSE", 0x98), ("GOAT", 0x0C)]      # the next six in the race, after the two in the painting
_faces = {}


def face(*want):
    if want not in _faces:
        _faces[want] = 0
        for i in range(24):
            try:
                f = ImageFont.truetype(TTC, 40, index=i)
            except OSError:
                break
            if all(w.lower() in f.getname()[1].lower() for w in want):
                _faces[want] = i
                break
    return _faces[want]


def font(size, *want):
    return ImageFont.truetype(TTC, size, index=face(*want))


def fit(d, text, start, width, *want):
    size = start
    while d.textlength(text, font=font(size, *want)) > width:
        size -= 2
    return font(size, *want)


def window(w, h, focus=FOCUS):
    """The painting cut to w by h."""
    art = Image.open(ART).convert("RGB")
    dx, dy = round(art.width * TRIM), round(art.height * TRIM)
    art = art.crop((dx, dy, art.width - dx, art.height - dy))
    s = max(w / art.width, h / art.height)
    art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
    cx = art.width // 2
    cy = min(art.height - h // 2, max(h // 2, int(art.height * focus)))
    return art.crop((cx - w // 2, cy - h // 2, cx - w // 2 + w, cy - h // 2 + h))


def head(name, dot, ink, ground=(0, 0, 0)):
    """One of the cartridge's heads, 48 dots by 36, each dot `dot` pixels"""
    p = beasts.Paper()
    getattr(beasts, name.lower())(p)
    im = Image.new("RGB", (beasts.W, beasts.H), ground)
    for y, row in enumerate(p.dots()):
        for x, on in enumerate(row):
            if on:
                im.putpixel((x, y), ink)
    return im.resize((beasts.W * dot, beasts.H * dot), Image.NEAREST)


def heads(w, h):
    """Six heads, one over another, on the television's black"""
    im = Image.new("RGB", (w, h))
    wide = round(min(w * 0.86, h / len(SIDE) * 0.84 * beasts.W / beasts.H))
    for k, (name, ink) in enumerate(SIDE):
        one = head(name, 12, rgb(ink)).resize((wide, round(wide * beasts.H / beasts.W)), Image.LANCZOS)
        im.paste(one, ((w - one.width) // 2, round(h * (k + 0.5) / len(SIDE)) - one.height // 2))
    return im


def beside(img, x0, x1, top, bottom, gap):
    """The painting, with the cartridge's heads running down its right side."""
    wide, d = round((x1 - x0) * 0.2), ImageDraw.Draw(img)
    img.paste(heads(wide, bottom - top), (x1 - wide, top))
    x1 -= wide + gap
    img.paste(window(x1 - x0, bottom - top), (x0, top))
    d.rectangle([x0, top, x1, bottom], outline=PAPER, width=max(3, gap // 7))


def wrap(d, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        if cur and d.textlength(cur + " " + word, font=f) > width:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return lines + [cur]


def foot(d, lines):
    f = font(33, "Medium")
    for k, (line, col) in enumerate(lines):
        d.text(((W - d.textlength(line, font=f)) / 2, H - 150 + 50 * k), line, font=f, fill=col)


def box_front():
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    pad, y = 70, 60
    d.text((pad, y), "RETROVERSE STUDIOS", font=font(34, "Medium"), fill=PAPER)
    d.text((pad, y + 46), KIND, font=font(34, "Medium"), fill=DIM)
    tf = fit(d, TITLE, 380, W - 2 * pad, "Bold")
    tb = d.textbbox((0, 0), TITLE, font=tf)
    ty = 175
    d.text((pad, ty - tb[1]), TITLE, font=tf, fill=PAPER)
    ry = ty + (tb[3] - tb[1]) + 40
    d.text((pad, ry), TAG.upper(), font=font(38, "Medium"), fill=GOLD)
    beside(img, pad, W - pad, ry + 75, H - 185, 26)
    foot(d, (("VIDEO GAME CARTRIDGE  ·  64K", PAPER),
             ("FOR THE ATARI 2600  ·  NOT MADE OR ENDORSED BY ATARI", DIM)))
    return img


BLURB = ("Every Chinese year has an animal. Drop a coin, enter your birthday, and the years go round, slower and slower, until they stop "
         "at yours. Then it tells you what you are good at, and what gets you into trouble. Born in January or February? Sit down first. "
         "You may have been the wrong animal all your life.")
POINTS = ["All twelve animals and all five elements",
          "Every New Year from 1900 to 2099, to the day",
          "Says so when a list that goes by the year alone is wrong",
          "Bring a friend, and see how your animals get on",
          "Send your horoscope to your phone with a QR code",
          "Predicts nothing. Bring your own future"]
VIEWS = [("m-title.png", "It wants a coin. It is only a pretend one"), ("m-wheel.png", "The years go by, slower and slower"),
         ("m-p1.png", "It stops at yours, and has a word with you"), ("m-two.png", "You, and a friend")]


def box_back():
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    pad, y = 70, 60
    tf = font(120, "Bold")
    d.text((pad, y), TITLE, font=tf, fill=PAPER)
    y += 165
    for k, name in enumerate(beasts.ANIMALS):               # all twelve, in order
        one = head(name, 2, GOLD, INK)
        img.paste(one, (pad + round((W - 2 * pad - one.width) * k / 11), y))
    y += 2 * beasts.H + 28
    f = font(40, "Medium")
    for line in wrap(d, BLURB, f, W - 2 * pad):
        d.text((pad, y), line, font=f, fill=PAPER)
        y += 54
    y += 26
    f = font(36, "Medium")
    for p in POINTS:
        d.rectangle([pad, y + 12, pad + 18, y + 30], fill=RED)
        d.text((pad + 40, y), p, font=f, fill=PAPER)
        y += 52
    y += 30
    gap = 40
    vw = (W - 2 * pad - gap) // 2
    vh = min(round(vw * 0.66), (H - 230 - y - gap - 2 * 50) // 2)
    cf = font(30, "Medium")
    for k, (name, cap) in enumerate(VIEWS):
        shot = Image.open(os.path.join(SHOTS, name)).convert("RGB")
        s = min(vw / shot.width, vh / shot.height)
        shot = shot.resize((round(shot.width * s), round(shot.height * s)), Image.NEAREST)
        x0 = pad + (k % 2) * (vw + gap)
        y0 = y + (k // 2) * (vh + 50 + gap)
        d.rectangle([x0, y0, x0 + vw, y0 + vh], fill=(0, 0, 0), outline=DIM, width=3)
        img.paste(shot, (x0 + (vw - shot.width) // 2, y0 + (vh - shot.height) // 2))
        d.rectangle([x0, y0, x0 + vw, y0 + vh], outline=DIM, width=3)
        d.text((x0, y0 + vh + 8), cap, font=cf, fill=DIM)
    f = font(30, "Medium")
    for k, (line, col) in enumerate((
            ("Made with the help of generative AI models.", DIM),
            ("The full account is at bestion-2600.retroverse.studio", DIM),
            ("FOR THE ATARI 2600  ·  NOT MADE OR ENDORSED BY ATARI", PAPER))):
        d.text(((W - d.textlength(line, font=f)) / 2, H - 185 + 46 * k), line, font=f, fill=col)
    return img


def label_front():
    """2 3/4 by 3 3/8 inches, with 1/8 inch of bleed all round."""
    bleed = DPI // 8
    w, h = round(2.75 * DPI) + 2 * bleed, round(3.375 * DPI) + 2 * bleed
    img = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(img)
    safe = bleed + DPI // 8                     # keep the type an 1/8 inch inside the trim
    d.text((safe, safe), "RETROVERSE STUDIOS", font=font(26, "Medium"), fill=DIM)
    tf = fit(d, TITLE, 200, w - 2 * safe, "Bold")
    tb = d.textbbox((0, 0), TITLE, font=tf)
    ty = safe + 44
    d.text((safe, ty - tb[1]), TITLE, font=tf, fill=PAPER)
    ry = ty + tb[3] - tb[1] + 22
    beside(img, safe, w - safe, ry + 4, h - safe - 66, 12)
    line = "FOR THE ATARI 2600"
    f = font(28, "Medium")
    d.text(((w - d.textlength(line, font=f)) / 2, h - safe - 44), line, font=f, fill=PAPER)
    return img


def label_end():
    """2 3/4 by 9/16 inches, with 1/8 inch of bleed all round: the title as
    it shows on a shelf."""
    bleed = DPI // 8
    w, h = round(2.75 * DPI) + 2 * bleed, round(0.5625 * DPI) + 2 * bleed
    img = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(img)
    tf = fit(d, TITLE, 116, w - 2 * bleed - 140, "Bold")
    tb = d.textbbox((0, 0), TITLE, font=tf)
    d.text((bleed + 40, (h - (tb[3] - tb[1])) / 2 - tb[1]), TITLE, font=tf, fill=PAPER)
    d.text((w - bleed - 40, h / 2), "2600", font=font(22, "Medium"), fill=GOLD, anchor="rm")
    return img


def crops(d, x, y, w, h, bleed):
    """Crop marks at the trim of a label pasted at x, y with its bleed."""
    length, gap = 60, 12
    for cx, cy in ((x + bleed, y + bleed), (x + w - bleed, y + bleed), (x + bleed, y + h - bleed),
                   (x + w - bleed, y + h - bleed)):
        sx = -1 if cx < x + w / 2 else 1
        sy = -1 if cy < y + h / 2 else 1
        d.line([(cx + sx * (bleed + gap), cy), (cx + sx * (bleed + gap + length), cy)], fill=(0, 0, 0), width=2)
        d.line([(cx, cy + sy * (bleed + gap)), (cx, cy + sy * (bleed + gap + length))], fill=(0, 0, 0), width=2)


def sheet(size, front, end):
    """The labels on a page, twice over, with crop marks and a note."""
    page = Image.new("RGB", size, (255, 255, 255))
    d = ImageDraw.Draw(page)
    d.text((150, 150), "BESTION: CARTRIDGE LABELS", font=font(44, "Bold"), fill=(0, 0, 0))
    d.text((150, 215), "Print at 100% (actual size). Cut on the crop marks. Front 2 3/4 x 3 3/8 in, "
           "end 2 3/4 x 9/16 in.", font=font(34, "Medium"), fill=(60, 60, 60))
    bleed = DPI // 8
    for k in range(2):
        x, y = 150 + k * (front.width + 200), 420
        page.paste(front, (x, y))
        crops(d, x, y, front.width, front.height, bleed)
        y2 = y + front.height + 200
        page.paste(end, (x, y2))
        crops(d, x, y2, end.width, end.height, bleed)
    return page


def main(out):
    os.makedirs(out, exist_ok=True)
    front, back = box_front(), box_back()
    front.save(os.path.join(out, "box-front.png"))
    back.save(os.path.join(out, "box-back.png"))
    front.save(os.path.join(out, "bestion-box.pdf"), resolution=DPI, save_all=True, append_images=[back])
    lf, le = label_front(), label_end()
    lf.save(os.path.join(out, "label-front.png"), dpi=(DPI, DPI))
    le.save(os.path.join(out, "label-end.png"), dpi=(DPI, DPI))
    for name, size in (("letter", (2550, 3300)), ("a4", (2480, 3508))):
        sheet(size, lf, le).save(os.path.join(out, f"bestion-labels-{name}.pdf"), resolution=DPI)
    for name, im in (("box-front", front), ("box-back", back), ("label-front", lf)):
        im.resize((600, round(600 * im.height / im.width)), Image.LANCZOS).save(
            os.path.join(out, f"{name}-small.jpg"), quality=85)
    print(f"box, labels and their PDFs in {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
