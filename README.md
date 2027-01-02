# BESTION

Your Chinese horoscope, for the Atari 2600. Every Chinese year has an animal. Enter a birthday, watch the years go round, and see which animal they stop at.

**[Play it in your browser](https://bestion-2600.retroverse.studio/)**, and read **[the manual](https://bestion-2600.retroverse.studio/manual.html)**, with [a PDF to print](https://bestion-2600.retroverse.studio/manual.pdf). There is [a book for beginners](https://bestion-2600.retroverse.studio/bestion-book.pdf) too, in 76 pages, for doing it with a pencil, and [a box, labels and a poster](https://bestion-2600.retroverse.studio/print.html) to print. There is a [trailer](https://bestion-2600.retroverse.studio/trailer/bestion.mp4), 52 seconds long.

**Status, 2027-01-02:** finished, and it can be played on its page. It has a title screen and a page on how it works, asks for a birthday, turns the wheel, and gives a short reading for the animal and its element. It also reads two people together, and draws a QR code that sends a reading to a phone. It has a manual, a book for beginners, and a box, labels and a poster to print. The [brief](BRIEF.md) has the plan and the [journal](JOURNAL.md) tells how it goes.

A Chinese year does not begin on 1 January. It begins at the New Year, between 21 January and 20 February, on a different day each time. Somebody born on 5 February 1985 is a Rat, although many lists say 1985 is the Ox. BESTION has the date of every New Year from 1900 to 2099, and says so when those lists are wrong.

It is for fun: there is no scientific evidence that it tells anybody anything, and nothing here predicts anything. Mistakes may remain. If you find one, please [tell us](https://github.com/retroverse-studios/bestion-2600/issues).

## Playing it

[Its page](https://bestion-2600.retroverse.studio/) plays it, and so does [Switchbox](https://switchbox.retroverse.studio/), in The Fortune Machines drawer. Or build it, then open `build/bestion.bin` in [Stella](https://stella-emu.github.io/):

    make
    stella -bs 3E build/bestion.bin

The arrow keys are the stick and the space bar is fire. On the title, fire drops a coin, left and right choose one person or two, and down opens a page on how it works. Down again draws a QR code for the manual.

Up and down change the birthday, left and right move along it, and fire goes on. Fire stops the wheel early. It always stops at your year. Fire or right turns the pages of the reading, and left turns back. After the last page a menu offers to send it to your phone, a friend's birthday, your reading again, or another birthday. Holding fire goes straight to another birthday, and so does SELECT. RESET goes back to the title, and so does leaving it alone for two minutes.

With two people, the wheel turns once for each. Then both animals stand side by side over three pages: what tradition says of the two, something to try, and how your elements get on.

**SEND TO MY PHONE** draws a QR code. A phone's camera opens it on [a page](https://bestion-2600.retroverse.studio/report.html) that lays the whole reading out to keep or print. You can save it in your browser, or print it on one sheet. The birthdays are in the part of the link after the `#`, which a browser does not send to any server. They are scrambled, so nobody reads them at a glance, but whoever has the link can open it.

## How it is built

A 64K cartridge of the 3E kind, with two fifths of it still empty, on the studio's lab kit, which is copied into `kit/`. It needs [dasm](https://dasm-assembler.github.io/), Python 3 and Pillow.

- `words/beasts.txt` has the readings, and `words/two.txt` those for two people.
- `tools/beasts.py` draws the twelve heads, in the manner of paper-cuts.
- `tools/title.py` draws the title, and `tools/how.py` the page on how it works, from `words/how.txt`.
- `tools/qr.py` makes the tables for the QR code, and says how the code is made. `src/qr.inc` does the same on the console.
- `tools/newyears.txt` has the New Year and the start of spring for each year. `tools/newyears.mjs` works them out from the Sun and Moon, with the engine in [ASTRON](https://github.com/retroverse-studios/astron), which it looks for in the folder beside this one. The cartridge builds without it.
- `tools/check_years.py` compares 24 years, those where a mistake is likeliest, with the Hong Kong Observatory's calendar. It needs the internet.
- `MANUAL.md` is the manual. `tools/manual.py` makes its tables, with every New Year from 1900 to 2099, from the cartridge's sums. `make pages` turns it and the other documents into pages of the site.
- `tools/model.py` has the sums and the words in Python. `make -j2 test` plays the cartridge and compares it with them, in two minutes or so.

## The book

`make book` writes `site/bestion-book.pdf`. *Coming round again* is about finding your animal with a pencil, what each one is like, and where the twelve came from. The words are in `book/pages.py`. `book/draw.py` draws the pictures, with the cartridge's own twelve heads. The dates, the animals and the cartridge's readings come from `tools/` and `words/`, so the book and the cartridge cannot disagree. It stops if a page is too long, or if a sentence about the sums is no longer true. [`book/TO-CHECK.md`](book/TO-CHECK.md) lists what rests on one source.

## The box, the labels and the poster

`make print` writes them to `site/print/`. The box is front and back, 5 by 6⅔ inches each. The labels are for the front and the end of a cartridge, on A4 or US Letter, with crop marks. The A3 poster has all twelve animals with their years from 1924 to 2043, and the day that each year begins. `tools/compose_print.py` lays out the box and the labels, and `tools/poster.py` the poster. The painting is in `art/`, with [how it was made](art/README.md).

## The family

BESTION is the ninth of the [Fortune Machines](https://fortune.retroverse.studio/), beside [NUMERON](https://github.com/retroverse-studios/numeron-2600), [ASTRON](https://github.com/retroverse-studios/astron-2600), [BIORON](https://github.com/retroverse-studios/bioron-2600) and the others. The [big web version](https://bestion.retroverse.studio/) seats up to eight people at one table.

## The page

`site/` is the page, with nothing to build. `index.html` plays the cartridge with the emulator in `player/`, which comes from BIORON's page. `print.html` has the things to print. `make site` puts a copy of the cartridge in the folder, and Switchbox plays that one too. `report.html` and `report/` are the horoscope on the phone, and are made here: `tools/web_data.py` takes its words and dates from the cartridge's. `trailer/` has the trailer and its player, which come from [Trailerwright](https://github.com/retroverse-studios/trailerwright).

## Who made this, and how

BESTION is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

## Licence

The code is under the MIT licence, in [`LICENSE`](LICENSE). The words and pictures, the page included, are under the licence in [`LICENSE-DOCS`](LICENSE-DOCS).
