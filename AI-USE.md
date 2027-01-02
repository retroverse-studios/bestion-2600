# How AI was used

BESTION is made with the help of generative AI models. This page says what they did, what I did, and how the work is checked. It covers the work up to 2027-01-02: a brief, a cartridge with its title, its readings for one person and for two and its QR code, a web page that a phone opens from that code, a manual, a book for beginners, a box, labels, a poster, a page that plays it, and a trailer.

## What generative AI models did

- **The brief.** Suggested that the Chinese years should be a machine of their own and not a page of ASTRON, suggested names, and wrote [`BRIEF.md`](BRIEF.md).
- **The dates.** Wrote the program that works out each New Year and each start of spring.
- **The cartridge.** Designed the wheel and the pages, and wrote the 6502 assembly code, the Python programs that make its tables and pictures, and the sounds. The date page and the way the screen is drawn come from BIORON and NUMERON, two cartridges of this studio made in the same way.
- **The pictures.** Drew the twelve heads, in code.
- **The title.** Drew the machine with an animal's ears and a wheel for a face, in code, and wrote the page about how it works.
- **The readings.** Wrote them all, and looked up which animals are friends, pairs and opposites.
- **The QR code and the phone page.** Wrote the code that draws the QR code, which comes from BIORON, and designed and wrote the web page it opens.
- **The manual.** Wrote it, looked up the history in it, took its pictures from the cartridge, and wrote the program that makes its tables.
- **The book for beginners.** Looked up more of the history, wrote the words and the story, and wrote the program that lays out its pages and draws its pictures. The twelve heads are the cartridge's. No image model was used for it.
- **The box, the labels and the poster.** An image model painted the Rat on the Ox, and [`art/README.md`](art/README.md) has the words it was given. Programs set the type, added the cartridge's heads and drew the poster. A language model wrote the programs and the words.
- **The trailer.** Wrote its words and the program that plays the cartridge for it. Generative AI models painted its three pictures, whose words are in [`art/README.md`](art/README.md), and made its voice and its music. The play in it is the cartridge in an emulator.
- **The tests.** Wrote the model of the sums and the program that plays the cartridge and checks it.
- **The page.** Wrote the words, the HTML, the styles and the script. An image model painted the cabinet, and the dust sheet that hid it until the cartridge was finished, from descriptions that a language model wrote. A program put the cartridge's twelve animals on the wheel.
- **The documents.** Wrote the README, the journal and this page.

## What I did

I asked whether ASTRON should have a Chinese horoscope, or whether that should be an app of its own. I chose the name from three. I asked for the Atari 2600 version first and the big one after it, as we did with others in the family. I asked for a page for each that says it is coming. I played the first cartridge, and the wheel felt right. I did not get its joke about restaurant placemats, and saw that nothing on it said "Chinese horoscope", so the words were changed. I also asked whether the name could offend. I asked for a book for beginners, like the ones the others have, and for a box, a label, a poster and a trailer. I read the trailer's script and agreed to it before anything was made, then watched the film and had one shot changed.

I have followed the Atari 2600 scene for years and I am not an expert on this machine. The people who worked out how to program it are.

## The song

*Which Animal Are You?*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the cartridge's README, manual and readings, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

The twelve animals, the five elements and the calendar are Chinese, and many centuries old. So is the story of the race across the river, which the readings borrow from. The dates come from the [Swiss Ephemeris](https://www.astro.com/swisseph/), by Dieter Koch and Alois Treindl, through ASTRON, and were compared with the calendar of the [Hong Kong Observatory](https://www.hko.gov.hk/en/gts/time/conversion.htm). The lab kit under the cartridge is this studio's own, made in the same way. On the page the cartridge runs in [6502.ts](https://github.com/6502ts/6502.ts), an emulator by Christian Speckner. dasm assembles the code, and Pillow draws the pictures. The fonts on the page are Limelight, by Eben Sorkin, and Alegreya Sans, by Juan Pablo del Peral.

## How the work is checked

- I played the first cartridge before the title was added. I will play it in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600 as it is built, and again when it is finished. I plan to try it on an UnoCart and a Wi-Fi cartridge too.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- A program plays the cartridge with the joystick, in an emulator of the console's processor that counts every cycle. It watches the whole wheel for four birthdays. It checks the sums for the days on each side of the New Year and of the start of spring in all 200 years, and reads every page for enough birthdays to meet every line the cartridge can say. It reads every animal with every animal and every element with every element. It compares every dot and colour of the title and of the page on how it works, and reads the QR code. It compares the QR code of a reading square by square, for one person and for two, and checks that the same menu comes back after it. It also presses buttons at random, and checks that every frame has the right number of lines.
- Another program compares the web page's readings with the cartridge's: 4,000 of them, half for two people and about half of the birthdays beside a New Year or the start of spring. A QR reader that is part of macOS read a code off an emulator's screen.
- Another program compares 24 years with the Hong Kong Observatory's calendar. Three are years where another calendar program disagreed with ours. The rest have the New Year and the start of spring on one day, or a leap month near the New Year, or are there to have some from each part of the two centuries. All 24 agree.
- The manual's tables, and the numbers in its sentences, are compared with the cartridge's sums. Its links within the site are checked too.
- The book is made from the same dates, sums and readings as the cartridge. It is not made if a page is too long, if a sentence is missing from it, or if a birthday in the story does not come out as the words say. [`book/TO-CHECK.md`](book/TO-CHECK.md) lists the history that rests on one source.
- The poster's dates and readings are the cartridge's too. It is not made if one of its 120 New Years or twelve readings is missing from the page.
- The page was opened by a program at the sizes of a phone and a computer. It played the cartridge there with the page's own buttons, from the title to the reading and back, followed the links, and looked for errors. The phone page was opened in the same way, saved, deleted, brought back and printed.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/bestion-2600/issues) or send a pull request.

## The project history

Commits that a model helped with carry a `Co-Authored-By` line. So far that is all of them.

## More

Our other cartridges are at [2600.retroverse.studio](https://2600.retroverse.studio/). *[Design the Game, Direct the AI](https://michael-borck.github.io/design-the-game-direct-ai/)* is a book about working this way.
