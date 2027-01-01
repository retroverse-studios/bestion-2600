"""The words of the book, page by page.

Each page is (id, class, html). `@id@` in the text becomes the number of that page. The dates, the animals and what the
cartridge says come from draw.py, and the asserts stop the book if a sentence no longer fits them. Where the facts come from
is on the last page but one, and in TO-CHECK.md.
"""
import datetime as dt

import draw as D
from draw import A, DAD, DAY, E, GEORGE, M, NELL, PELL, ROY, SAYS, icon, new, pair

d = dt.date
# what the words below say
assert [pair(M.year_of(x)) for x in (NELL, GEORGE, DAD, ROY, PELL)] == ["earth Dragon", "wood Ox", "water Dragon", "fire Horse", "water Goat"]
assert (new[1967], new[1944], new[1979], new[2027]) == (d(1967, 2, 9), d(1944, 1, 25), d(1979, 1, 28), d(2027, 2, 6)) and pair(1979) == "earth Goat" and pair(2027) == "fire Goat"
assert pair(1967) == "fire Goat" and pair(1944) == "wood Monkey" and (new[1967] - ROY).days == 10 and (new[1944] - PELL).days == 15
assert f"{d(2027, 1, 30):%A %d}" == "Saturday 30" and f"{new[2027]:%A}" == "Saturday" and M.year_of(d(2027, 1, 30)) == 2026 and pair(2026) == "fire Horse"
assert [divmod(y, 12) for y in (1988, 1985, 1952, 1966, 1943)] == [(165, 8), (165, 5), (162, 8), (163, 10), (161, 11)]
assert M.relation(D.of(ROY), D.of(PELL)) == 2 and M.relation(D.of(NELL), D.of(GEORGE)) == 4 and M.relation(D.of(NELL), D.of(DAD)) == 0
assert M.elements(M.element(1988), M.element(1985))[1] == "WOOD BREAKS UP EARTH." and M.elements(M.element(1966), M.element(1943))[1] == "WATER PUTS OUT FIRE."
assert SAYS["Goat"][1] == "You say you don't mind. You do mind. Try saying that."
assert SAYS["Horse"][1] == "You left your keys, your lunch and two friends behind. Go back."
assert new[1980] == d(1980, 2, 16) and new[1985] == d(1985, 2, 20) and pair(1984) == "wood Rat" and pair(1977) == "fire Snake"
assert min((v.month, v.day) for v in new.values()) == (1, 21) and max((v.month, v.day) for v in new.values()) == (2, 20)
FALL = lambda y: (new[y].replace(year=2001) - d(2001, 1, 1)).days        # how far into the year it is. 1985 is a month out from the one before and the one after
assert [y for y in range(1919, 2100) if abs(FALL(y) - FALL(y - 19)) > 1] == [1985, 2004]
EARLY = sum((new[y] - d(y, 1, 1)).days for y in new) / sum(366 if y % 4 == 0 and y != 1900 else 365 for y in new)
assert .09 < EARLY < .1
DAYS = [(x - d(2000, 1, 7)).days % 60 for x in (NELL,)]
assert [(A[n % 12], E[n % 10 // 2], D.STEMS[n % 10] + D.BRANCHES[n % 12]) for n in DAYS] == [("Pig", "Metal", "辛亥")]

NTH = "First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth".split()
empty = lambda rows, cols: "".join("<tr>" + "<td></td>" * cols + "</tr>" for _ in range(rows))
hours = lambda k: ["eleven at night to one in the morning", "one to three in the morning", "three to five in the morning", "five to seven in the morning", "seven to nine in the morning", "nine to eleven in the morning", "eleven in the morning to one", "one to three in the afternoon", "three to five in the afternoon", "five to seven in the evening", "seven to nine in the evening", "nine to eleven at night"][k]

# for each: in the race; good at; gets into trouble; try; the hour; and another thing
BEAST = {
    "Rat": ("The Rat could not swim that far, so it asked the Ox for a lift. It sat between the horns and was very encouraging. At the other side it jumped off over the Ox’s nose, and came first.",
            "Noticing. You know where the spare key is, and which queue is moving, and who is not speaking to whom. You can make supper out of four things that do not go together.",
            "You had a plan. It was a good one, and it had other people in it, and you forgot to tell them.",
            "Tell the Ox about the plan before you get on.",
            "when the rats come out to look for their supper",
            "On the old bamboo strips, if something was stolen on a Rat day, you looked for a man with a pointed mouth, thin whiskers and black hands. Page @thieves@."),
    "Ox": ("The Ox got up early, set off first, and swam straight across. It was in front all the way, apart from its nose. It came second, and it did not say anything about it.",
           "Finishing. You said Tuesday, and it is Tuesday, and there it is. People lean on you, as they would on a gate.",
           "You carry things for so long that people stop seeing that you are carrying them. Then one day you put it all down at once, in the kitchen, and everybody is amazed.",
           "Say that it is heavy while it is only a bit heavy.",
           "when the ox lies in its stall, and chews its supper again",
           "In Vietnam it is a Water Buffalo. That is the same job, and wetter."),
    "Tiger": ("The Tiger was sure that it would win. The river took it half a mile downstream, and it swam all the way back up. It was third, and it told everybody about the current.",
              "Going first. If there is a noise in the shed, you are already in the shed. You stand up for people, including some who were quite happy sitting down.",
              "You get to the end of the argument before anybody else has started it.",
              "Count to ten. Then ask what they said.",
              "when the tiger is out hunting, and you should not be",
              "It has three lines and a line down on its forehead. That is <span class='han'>王</span>, and it means a king. It is often there when people cut a tiger out of paper."),
    "Rabbit": ("The Rabbit does not swim. It hopped from stone to stone, and when there were no more stones it sat on a log. Somebody blew the log to the bank. It was fourth, and its feet were dry.",
               "Making it nice. You remember who does not eat mushrooms, and you put the two of them at different ends of the table. People feel better for having been to see you.",
               "You see the trouble coming, and you are so polite about it that nobody else knows it is there. Then you are not in the room any more.",
               "Stay for the difficult bit. It is usually about four minutes.",
               "when the hare in the Moon is still up, pounding medicine",
               "The hare in the Moon is in a great many Chinese stories. Look for it when the Moon is full. The ears are at the top. Once you have seen it, you cannot go back to a face."),
    "Dragon": ("The Dragon can fly, so everybody asked why it was only fifth. It had stopped at a village where there had been no rain, and made some. Then it saw a rabbit on a log, and gave it a puff.",
               "Big things. You think that it can be done, and you say so, and then other people think so too. You are kinder than you look.",
               "You come into a room like weather. Somebody small was in the middle of saying something.",
               "Ask them to go on.",
               "when the dragons are up in the clouds, making the rain",
               "It is the only one of the twelve that you will never meet. In some Kazakh lists its place is taken by a Snail, which is much easier to find."),
    "Snake": ("The Snake wound itself round the Horse’s leg, and kept still. At the last moment it put its head out. The Horse jumped backwards, and the Snake was sixth.",
              "Waiting. You look at it for a long time, and you move once. You never buy the first one.",
              "You worked it out on Thursday. It is Sunday now, and they are all still looking, and you have not liked to say.",
              "Say what you know. Say it nicely, and say it on Thursday.",
              "when the snakes come out of their holes to get warm",
              "The Atari 2600 came out in September 1977, so it is a Snake, and a fire one. It does sit there quietly. It does get warm."),
    "Horse": ("The Horse galloped the whole way, and swam as if it were galloping. It would have been sixth, but there was something on its leg. It was seventh, and it had enjoyed itself.",
              "Starting. You are out of the door while the others are looking for a pen. You make a wet Wednesday feel like a day out.",
              "You have started six things. They are all in the hall. You have gone to fetch a seventh.",
              "Go back for one of them. You may choose which.",
              "when the sun is at the top, and even then the horse is on its feet",
              "In Japan there is an old story about girls who are born in a fire Horse year. In 1966 a great many people took no chances. Page @firehorse@."),
    "Goat": ("The Goat, the Monkey and the Rooster came over together, on a raft. The Goat helped to clear the weeds, and told the others that they were doing very well. They all said that it should go first, so it was eighth.",
             "Making a home of it. Put you in a bus shelter, and by the evening there will be a cushion. People tell you things.",
             "Somebody asks where you would like to go, and you say that you do not mind. You do mind. Then you are in the other place, minding.",
             "Say one place. They were hoping that somebody would.",
             "when the goats are in the grass, and will not be hurried",
             "It may be a Sheep. The Chinese word does for both. Page @sheep@."),
    "Monkey": ("The Monkey pulled at the weeds until the raft came loose, and then it wanted to know how the raft was made. They got over before it found out. It was ninth.",
               "Getting it open. Lids, locks, arguments. You can do the voices, and you have cheered up a whole railway carriage.",
               "It was working before you mended it.",
               "Count the screws before you begin, and again when you have finished.",
               "when the monkeys are at their noisiest",
               "The first stamp that China made for one of the twelve had a Monkey on it, in 1980. It cost next to nothing. Page @sheep@."),
    "Rooster": ("It was the Rooster who saw the raft. It said so several times. It stood at the front and called out the distance, and it was tenth.",
                "Getting it right. You have read the instructions. You have the tickets, and a copy of the tickets. If you say seven, you mean seven.",
                "You were right, and they know that you were right. You are telling them again.",
                "Be right once, and then put the kettle on.",
                "when the hens go home to roost",
                "There was once a clock with a bronze Rooster’s head on it, and water came out of its beak. Nobody knows where the head is now. Page @clock@."),
    "Dog": ("The Dog is the best swimmer of them all. It ought to have been near the front. But the water was so nice, and somebody had thrown a stick. It was eleventh.",
            "Being on their side. You are the one they telephone. You would come at three in the morning, and bring a flask.",
            "You lie awake over people who are fast asleep. You can hear a worry from two streets away.",
            "Ask them if they are worried. If they are not, you can stop.",
            "when the dog is on the step, keeping an eye on things",
            "In one of the two oldest lists, the place where the Dog should be has an old sheep in it. Nobody has told the Dog."),
    "Pig": ("The Pig set out in good time. Then it was hungry, so it had something to eat. Then it was full, so it lay down. The Jade Emperor was putting his list away when it came up the bank. It was twelfth, and it was very pleased for everybody.",
            "Enjoying it. You are generous, and you mean it, and you order for the table. It is hard to be cross in the same room as you.",
            "You say yes to all of them. By Friday you have said that you will be in three places.",
            "Say that you will let them know. Then have a look at a calendar.",
            "when the pig is fast asleep",
            "In Japan it is a Wild Boar. It is the same animal, before anybody was kind to it."),
}
assert list(BEAST) == A


def until(k):
    """The month of an animal: from one of these days to the next, less one"""
    n = [m[0] for m in D.MONTHS].index(A[k])
    (_, a, b), (_, e, f) = D.MONTHS[n], D.MONTHS[(n + 1) % 12]
    return f"{a} {d(2001, b, 1):%B} to {e - 1} {d(2001, f, 1):%B}"


def animals():
    out = []
    for k, n in enumerate(A):
        race, good, bad, do, hour, more = BEAST[n]
        fr, pr, op = D.with_(k)
        out.append((f"p{k}", "plate", D.plate(k)))
        out.append((n.lower(), "animal", f"""<h2>The {n}</h2><p class="part">{NTH[k]} of the twelve &nbsp;·&nbsp; {"yin" if k % 2 else "yang"} &nbsp;·&nbsp; <span class="han">{D.HAN[n]}</span> <span class='py'>{D.SAY[n]}</span></p>
<h3>In the race</h3><p>{race}</p><h3>What you are good at</h3><p>{good}</p><h3>What gets you into trouble</h3><p>{bad}</p><p><b>Try this.</b> {do}</p>
<div class="box"><b>The cartridge says</b><p>{SAYS[n][0]}</p><p>{SAYS[n][1]}</p></div>
<h3>And another thing</h3><p>{more}</p>
<table class="plain small"><tr><th>Good friends</th><td>{" and ".join(fr)}</td><th>A fine pair</th><td>{pr}</td><th>Opposite</th><td>{op}</td></tr></table>
<p class="fine"><b>Its hour</b> is {hours(k)}, {hour}. <b>Its month</b> is from about {until(k)}.</p>"""))
    return out


CONTENTS = [("start", "Two minutes"), ("find", "Part one: your year"), ("ny", "Every New Year from 1900 to 2099"), ("sixty", "The round of sixty"), ("twelve", "Part two: the twelve animals"), ("friends", "Part three: you and somebody else"),
            ("tale1", "Part four: forty-one goats"), ("race", "Part five: where it came from"), ("clock", "A clock with twelve heads"), ("firehorse", "The year of the fire Horse"), ("hours", "Part six: the month, the day and the hour"), ("ownyear", "When your own year comes"), ("works", "Does it work?"), ("games", "Games"), ("words", "Long words"), ("own", "Pages to fill in"), ("sources", "Where it came from")]


def sums(rows):
    return '<table class="plain sums">' + "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in rows) + "</table>"


def remainders():
    c = [(n, M.animal(n + 1200).title()) for n in range(12)]
    return '<table class="left"><tr>' + "".join(f"<td>{icon(a, 12)}<b>{n}</b> {a}</td>" + ("</tr><tr>" if n % 4 == 3 and n < 11 else "") for n, a in c) + "</tr></table>"


def coming():
    return "".join(f"<tr><th>{A[(y - 4) % 12]}</th><td>{DAY(new[y])} {y}</td><td>{E[M.element(y)].lower()}</td></tr>" for y in range(2027, 2039))


def book():
    return [
        ("cover", "cover", ""),
        ("mine", "mine", """<div><h2>This book belongs to</h2><p class="line"></p><h2>who has always been told they are a</h2><p class="line"></p><h2>and is really a</h2><p class="line"></p><p>Flick the pages, and they all swim across.<br>Flick them backwards, and they change their minds.</p></div>"""),
        ("contents", "", "<h2>What is in it</h2>@CONTENTS@"),
        ("start", "", f"""<h2>Two minutes</h2><p>This book is about the <b>Chinese horoscope</b>. Every year has an animal. There are twelve of them, they always come in the same order, and then it is the first one’s turn again. Yours is the animal of the year that you were born in.</p>
<table class="left row"><tr>{"".join(f"<td>{icon(a, 12)}{a}</td>" + ("</tr><tr>" if k == 5 else "") for k, a in enumerate(A))}</tr></table>
<p>Each animal has a character. So you look yours up, you say "that is nothing like me", and you read it out to somebody who knows you, and they laugh for rather a long time.</p>
<p>That is most of it. If you were born between March and December, you can turn to page @find@, do one sum, and be reading about yourself in two minutes.</p>
<p>If you were born in <b>January or February</b>, sit down. You may not be what you think you are.</p>
<h3>The rest of the book</h3><p>Part one finds your year. Part two is the animals. Part three is about you and other people. Part four is a story with forty-one goats in it. Part five is where it all came from, which is partly a book about catching burglars. Part six goes on to the month, the day and the hour.</p>"""),
        ("wont", "", """<h2>What it will not do</h2><p>It is for fun. There is no scientific evidence that the year you were born in tells anybody anything about you. Everybody in your class at school had the same animal as you, or the one next door, and look at them.</p>
<h3>It will not tell you what will happen</h3><p>No page of this book knows about next week.</p>
<h3>It will not choose for you</h3><p>Not a husband, not a house, not a horse. In some families people do look at the animals before a wedding. That is for them, and they have had a lot of practice. A book for beginners is not a reason to give anybody up.</p>
<h3>Not for health, money or the law</h3><p>There are people whose job that is. Some of them are Snakes, and will be very good.</p>
<h3>It is not ours</h3><p>The twelve animals are Chinese, and more than two thousand years old. Hundreds of millions of people grew up with them, and have a grandmother who tells it better. If you know one, ask her. The jokes in here are about you, and about us. They are not about her.</p>"""),
        ("find", "", f"""<h2>Find your animal</h2><p class="part">Part one: your year</p><p>You need a pencil, and the table of New Years on page @ny@.</p>
<ol><li>Write down the <b>year</b> you were born.</li><li>Look up the <b>New Year</b> for it. If your birthday comes before that day, take one off the year. If it is that day, or after it, leave it alone.</li><li><b>Divide by 12.</b> You do not want the answer. You want what is left over.</li></ol>
{remainders()}
<p>If you must use a telephone, divide by 12 and look at what comes after the dot. Take away the big number, and multiply what you have by 12 again.</p>
<h3>And your element</h3><p>That is the <b>last digit</b> of the same year. 0 or 1 is metal, 2 or 3 is water, 4 or 5 is wood, 6 or 7 is fire, and 8 or 9 is earth. Page @elements@ has more about them.</p>"""),
        ("three", "", f"""<h2>Three people do it</h2><h3>Nell Archer</h3><p>Nell was born on 26 April 1988. The New Year was on {DAY(new[1988])}, so that was over long before, and she leaves the year alone.</p>
{sums([("1988 ÷ 12", "is 165, with <b>8</b> left over. That is the Dragon."), ("1988", "ends in <b>8</b>. That is earth.")])}
<p>She is an earth Dragon. She is pleased about the Dragon.</p>
<h3>George Ash</h3><p>George was born on 19 October 1985, so he leaves it alone as well.</p>
{sums([("1985 ÷ 12", "is 165, with <b>5</b> left over. That is the Ox."), ("1985", "ends in <b>5</b>. That is wood.")])}
<p>He is a wood Ox. He is an engineer, and he did it twice.</p>
<h3>Somebody born on 5 February 1985</h3><p>The New Year was not until <b>20 February</b> that year. It had not come yet. So they take one off.</p>
{sums([("1985 − 1", "is 1984"), ("1984 ÷ 12", "is 165, with <b>4</b> left over. That is the Rat."), ("1984", "ends in <b>4</b>. That is wood.")])}
<p>They are a Rat. They have had Ox things for their birthday all their life.</p>"""),
        ("ny", "wide", f"""<h2>Every New Year</h2><p>The first three figures of the year are down the side, and the last is along the top. 1988 is in the row for 1980, under 8.</p>{D.years_table()}<p class="fine">These are days in China. Born that day, or after it? You have that year’s animal. Born before it? Take one off.</p>"""),
        ("lists", "", """<h2>Why the list was wrong</h2><p>You have seen the list. It was on a calendar, or the wall of a restaurant, or a website with a great many advertisements. It said <i>1985: Ox</i>, and it did not say anything else.</p>
<p>It means well. But a Chinese year does not begin on 1 January. It begins at the <b>New Year</b>, and that is on a different day each time, from 21 January to 20 February. Up to then it is still the year before.</p>
<h3>How many people is that?</h3><p>About one in ten. If there are thirty people on your bus, three of them have been reading about somebody else.</p>
<p>If you are one of them, you do not have to change. You have had that mug for years. But you could read both, and see which one your family laughs at more.</p>
<h3>Some start in spring</h3><p>There is another way to count. Some astrologers change the animal at the <b>start of spring</b>, which goes by the Sun, and comes between 3 and 5 February. They use it for the big readings in part six.</p>
<p>Most people go by the New Year, and so does this book. The two ways disagree for about one birthday in fifty. If yours is the one, you have two animals, and may bring either of them to the party.</p>
<h3>If you were born a long way from China</h3><p>The New Year comes by the time in China. If you were born on that very day, in Canada, it may have been the next day there already. We go by the date on your birthday cards.</p>"""),
        ("elements", "", f"""<h2>Five elements</h2><p>Your year has an animal, and it has an element too. There are five. Each one stays for two years, and then hands over.</p>{D.elements()}
<p><b>Round the outside,</b> each one feeds the next. Wood feeds a fire. Fire leaves ash, which is earth. There is metal in the earth. Water gathers on cold metal. And water feeds the trees.</p>
<p><b>Across the middle,</b> each one keeps another in order. Wood breaks up earth, earth holds water back, water puts out fire, fire melts metal, and metal cuts wood.</p>
<table class="plain"><tr><th>Wood</th><td>It grows, and it bends.</td></tr><tr><th>Fire</th><td>It is warm, and quick.</td></tr><tr><th>Earth</th><td>It holds everything up.</td></tr><tr><th>Metal</th><td>It keeps an edge.</td></tr><tr><th>Water</th><td>It finds a way round.</td></tr></table>
"""),
        ("yin", "", """<h2>Yin and yang</h2><p>Each element has two years. The first is <b>yang</b>, and the second is <b>yin</b>.</p>
<p>They are two halves of a thing. Yang is the sunny side of a hill, and yin is the shady side. It is the same hill. If you wait until the afternoon, they will have changed over.</p>
<p>They are not good and bad. They are not really boys and girls either, though people have often said so. It is more like breathing out, and breathing in. You would not want to choose.</p>
<h3>Odd and even</h3><p>Look at the last digit of your year. Even is yang, and odd is yin.</p>
<p>The animals take turns at it as well. The Rat is yang, the Ox is yin, the Tiger is yang, and so on. Twelve is an even number, so it never changes. There has never been a yin Rat.</p>
<h3>What to do with it</h3><p>If you are yang, you probably said so already. If you are yin, you were waiting to see if anybody would ask.</p>
<p>That last bit is ours. Turn over, and it will be good for something.</p>"""),
        ("sixty", "", f"""<h2>The round of sixty</h2><p>Twelve animals, and five elements for each, makes sixty kinds of year. Here they all are. Your animal is down the side, and your element is at the top.</p>{D.sixty_table()}
<p>The animal comes back every twelve years. The animal <i>and</i> the element come back only after <b>sixty</b>. So when you are sixty, the year that you were born in comes round again, exactly as it was. You have been all the way round.</p>
<p>It is a very good birthday, and a great many people in China, Korea and Japan have made a fuss of it. In Japan it is called <i>kanreki</i>, and the name says that the calendar has come back.</p>
<p class="fine">These years begin at their New Year, and not on 1 January. If you cannot find yours, you were born before 1924, and we should like to shake your hand.</p>"""),
        ("moon", "", f"""<h2>Why it moves about</h2><p>Blame the Moon. In this calendar a month begins when the Moon is new, so that the full Moon is always in the middle. It is a lovely idea, and it does not fit.</p>
<h3>Twelve is too few</h3><p>Twelve of those months are about 354 days. The year is eleven days longer than that. So each New Year comes about <b>eleven days earlier</b> than the last one.</p>
<h3>Thirteen is too many</h3><p>If it went on like that, you would have New Year in the autumn. So every two or three years there is an <b>extra month</b>. Then the next New Year is about nineteen days later, and it can start creeping back.</p>
<h3>Look down the table</h3><p>Nineteen years is almost exactly 235 new Moons. So every <b>nineteen years</b> the New Year comes back to the same date, or to one day either side of it. Find yours on page @ny@, and go down nineteen years.</p>
<p>It works for every year in the table but one. That one is <b>1985</b>, which is a month late, and we have already met somebody who was born that February.</p>
<h3>Do it from the window</h3><p>The year begins with a new Moon, which means that there is nothing to see. On New Year’s Eve, go out and look for the Moon. If you can find it, you have the wrong night.</p>"""),
        ("age", "", """<h2>How old are you?</h2><p>It depends on who is asking.</p>
<p>There is an old way of counting, which was used in China, Korea, Japan and Vietnam. You are <b>one</b> on the day that you are born, as you are in your first year. Then everybody gets a year older together, at the New Year. Your birthday has nothing to do with it.</p>
<p>So a baby that is born on 5 February 2027 is one. The New Year is the next day. On 6 February the baby is two, and has not yet had a proper night’s sleep.</p>
<h3>Is it still used?</h3><p>Mostly in talk. In Taiwan many people still count that way, and so do some older people in Vietnam. South Korea stopped using it on official papers in June 2023, and a whole country became a year or two younger.</p>
<h3>Do yours</h3><p>Take the Chinese year that you were born in away from the one that it is now, and add one. Nell was born in 1988. At the end of January 2027 it is still 2026, and 2026 − 1988 is 38, and one more is <b>39</b>.</p>
<p>"I am thirty-eight," says Nell.</p>"""),
        ("newyear", "", f"""<h2>The New Year itself</h2><p>It is the biggest holiday of the year for a great many people, and it lasts for fifteen days. Each family does it in its own way, so this is only a look through the window.</p>
<ul><li><b>Before.</b> Clean the whole house. You are sweeping out the old year’s bad luck.</li><li><b>The night before.</b> Everybody comes home, and eats together. This is the one that people will cross a country for. There is often a fish, and some of it is left, so that there is some over for next year.</li><li><b>The day.</b> Put the broom away. If you sweep today, you may sweep out the good luck. Older people give younger ones money in a <b>red envelope</b>.</li><li><b>The fifteenth day.</b> The Moon is full, and there are lanterns.</li></ul>
<p>It is called Spring Festival in China, <i><span class='py'>Tết</span></i> in Vietnam and <i>Seollal</i> in Korea.</p>
<h3>The next twelve</h3><table class="plain twocol"><tbody>{coming()}</tbody></table>"""),
        ("how", "", f"""<h2>The wheel</h2><p>Here they are in a ring, in order, going the way of the clock. When people talk about what is between two animals, this is what they have in their heads.</p>{D.wheel(size=100)}
<h3>What is coming</h3><p>Each animal has two pages. On the left is its picture, and all its years from 1924 to 2044, with the day that each begins and ends. So if you do not care for sums, you can look for yourself there.</p>
<p>On the right is what it is like. The race that they all go on about is on page @race@. The words are ours, apart from what happened in the river.</p>"""),
        ("twelve", "divide", """<h2>The twelve animals</h2><p class="part">Part two</p><p>Find yours first. Everybody does. Then read the others, and see who you know.</p>"""),
        *animals(),
        ("friends", "", f"""<h2>Four threes</h2><p class="part">Part three: you and somebody else</p><p>Find both of you on the wheel, and count the steps. If you are <b>four</b> apart, either way, you are good friends. So everybody has two, and they are friends with each other as well.</p>{D.wheel("friends", 84)}
<table class="plain"><tr><th>Rat, Dragon, Monkey</th><td>They have all had an idea. Somebody should write it down.</td></tr><tr><th>Ox, Snake, Rooster</th><td>It will be done properly. It will not be done today.</td></tr><tr><th>Tiger, Horse, Dog</th><td>They have already gone. They left the door open.</td></tr><tr><th>Rabbit, Goat, Pig</th><td>Nobody has gone anywhere, and there is cake.</td></tr></table>
<p>The threes are tradition. What we say about them is ours.</p>"""),
        ("pairs", "", f"""<h2>Pairs, and opposites</h2><div class="duo">{D.wheel("pairs", 55, False)}{D.wheel("opposites", 55, False)}</div>
<h3>Six pairs</h3><p>On the left. The Rat goes with the Ox, as you might expect. The others are the Tiger and the Pig, the Rabbit and the Dog, the Dragon and the Rooster, the Snake and the Monkey, and the Horse and the Goat.</p>
<h3>Six clashes</h3><p>On the right, straight across. The Rat has the Horse, the Ox has the Goat, the Tiger has the Monkey, the Rabbit has the Rooster, the Dragon has the Dog, and the Snake has the Pig. By tradition, they do not get on.</p>
<p>They are six years apart, so you hardly ever meet one at school. You meet them later.</p>
<h3>If you have married one</h3><p>Then somebody in the house will always tell you when you are wrong. People pay for that. If it has been thirty years, it is the wheel that has made a mistake.</p>
<p>There are more rules than these, such as six pairs that are said to do each other harm. We left those out.</p>"""),
        ("feed", "", f"""<h2>Your elements, and theirs</h2><p>Now do the same for the elements. Look at the drawing on page @elements@, and find both of you.</p>
<table class="plain"><tr><th>The same</th><td>Nobody is in charge. Somebody had better be.</td></tr><tr><th>You feed them</th><td>They owe you a biscuit.</td></tr><tr><th>They feed you</th><td>Say thank you. You may not have noticed.</td></tr><tr><th>You check them</th><td>Go gently. You could put them out.</td></tr><tr><th>They check you</th><td>Hold your ground.</td></tr></table>
<h3>Nell and George</h3><p>She is a Dragon, and he is an Ox. They are three steps apart, and the wheel has no opinion.</p>
<p>She is earth, and he is wood, and wood breaks up earth. Roots do it. They do it very slowly, and they do not mean any harm by it.</p>
<p>"Hold your ground," reads Nell.</p>
<p>"I only asked if you had kept the receipt," says George.</p>
<h3>Is it good or bad?</h3><p>Neither. A garden needs its roots, and a river needs a bank. If everybody you knew fed you, you would be enormous.</p>"""),
        ("grid", "", f"""<h2>Everybody with everybody</h2><p>Find yourself down the side, and go along.</p>{D.grid()}<p>The gaps are not bad news. They only mean that the wheel has nothing to say, and that it is up to you two.</p>"""),
        ("others", "", """<h2>Reading for other people</h2><p>You only need their birthday. Most people will tell you that. Fewer will tell you the year, so ask nicely, and do not whistle.</p>
<ul class="steps"><li><b>Say that it is for fun.</b> Say it first, and not at the end.</li><li><b>Ask if they know already.</b> Many people do, and some of them grew up with it. If so, stop talking, and let them read for you.</li><li><b>Look up January and February.</b> Do it every time. It is the best moment you will get.</li><li><b>Break it gently.</b> If somebody has been a Tiger for fifty years, they will have got used to it.</li><li><b>Read them the good part first.</b> Then the trouble. Then ask if it is true, and look at whoever came with them.</li><li><b>Never say that two people should not be together.</b> You do not know, and they might remember it.</li></ul>
<h3>An animal is not an insult</h3><p>Nobody is being rude if you are a Pig. It is a good one to be. It was last because it stopped for dinner. But do say "you were born in the year of the Pig", and not the other thing, at least until you have been introduced.</p>
<h3>Keep the birthdays to yourself</h3><p>A full birthday is what the bank asks for.</p>"""),
        ("tale1", "tale", """<h2>Forty-one goats</h2><p class="part">Part four: a story</p><p>Uncle Roy is going to be sixty. He is Mum’s little brother, and he is a Goat.</p>
<p>It began when he was twelve. They took him to a Chinese restaurant for his birthday, and it was the New Year, and there were goats up everywhere. There was a list on the wall. It said <i>1967: Goat</i>. He laughed so much that he had to go outside. So Mum bought him a china goat.</p>
<p>The next year, so did everybody else.</p>
<p>He has forty-one of them now. There is a goat that is a teapot. There is a goat to keep the door open. He has the slippers and the mug and the tea towel, and a clock that makes the noise. You never have to wonder what to get for Uncle Roy.</p>
<p>The party is at Mum and Dad’s flat, and Nell is doing the cake. It is going to have horns.</p>
<p>"When is it?" says George. He is holding the icing sugar.</p>
<p>"Saturday week. The thirtieth."</p>
<p>"The thirtieth of January," says George.</p>
<p>"Yes."</p>
<p>He puts down the icing sugar. He goes and gets the book, and then a pencil, and he is quiet for about a minute.</p>
<p>"Nell," he says. "How much have you done on the horns?\""""),
        ("tale2", "tale", f"""<h2>Ten days</h2>{sums([("30 January 1967", "is before 9 February, when the New Year was"), ("1967 − 1", "is 1966"), ("1966 ÷ 12", "is 163, with <b>10</b> left over"), ("1966", "ends in <b>6</b>")])}
<p>"Ten is a Horse," says George. "Six is fire. He is a fire Horse. He has never been a goat at all. He missed it by ten days."</p>
<p>"He has got the <i>slippers</i>," says Nell.</p>
<p>She reads out the Goat. <i>You say you don’t mind. You do mind. Try saying that.</i> "But that is him exactly! That is Uncle Roy all over."</p>
<p>George reads out the Horse. <i>You left your keys, your lunch and two friends behind. Go back.</i></p>
<p>Nell thinks about it. He did once leave Auntie Pat at a garden centre.</p>
<p>"That is him exactly as well," she says.</p>
<p>"They would be," says George. "It is not very hard to lose your keys." Then he looks at the table again, and he puts his finger on it. "When is the New Year this time?"</p>
<p>It is on 6 February. So on the thirtieth it will still be the year of the Horse, and it is a fire one. It only comes once in sixty years. It is the same one that he was born in, and he has got the last week of it.</p>
<p>"We cannot <i>not</i> tell him," says Nell. She looks at the cake. "Can you make a horse out of a goat?\""""),
        ("tale3", "tale", """<h2>Saturday</h2><p>You can, if you take off the horns, and do not look at it from the side.</p>
<p>Uncle Roy is late, as he had to go back for his keys. Mrs Pell has come down from the top floor in her good shoes. There are goats on the paper plates. Mum did the plates.</p>
<p>Nell has worked out a nice way to say it. She has written it on a card. Then she sees him standing there in the slippers, and it all goes out of her head.</p>
<p>"You are not a goat," she says.</p>
<p>Nobody moves. George turns the book round, and shows him the sum. Uncle Roy reads it all the way through. He goes back to the top, and reads it again.</p>
<p>"Since when?" he says.</p>
<p>"Since the beginning," says George. "I am sorry. It was the list."</p>
<p>Uncle Roy sits down. He takes off one slipper, and looks it in the face.</p>
<p>"I have never liked goats," he says.</p>
<p>"You <i>what</i>?" says Mum.</p>
<p>"One of them ate my coat, at the zoo. I was four. I was still in it."</p>
<p>"Forty-eight years!" says Mum. "I got you the <i>clock</i>! Why did you not say?"</p>
<p>"Well," says Uncle Roy. "You had all gone to such a lot of trouble.\""""),
        ("tale4", "tale", """<h2>Fifty-one stairs</h2><p>It is Mrs Pell who starts it. She makes a noise like a kettle, and then she has to hold on to the table. Then they are all doing it, and Uncle Roy is the worst.</p>
<p>"And when is yours, Mrs Pell?" says George. He has still got the pencil.</p>
<p>"The tenth of January," says Mrs Pell. "You missed it."</p>
<p>"That was three weeks ago!" says Dad. "You never said!"</p>
<p>"Nobody asked," says Mrs Pell. "1944. I am a Monkey. I looked it up."</p>
<p>George looks at the table. Then he looks at Nell. He does the sum on a paper plate, and he does it twice. The New Year was on 25 January. It is 1943, and there are <b>eleven</b> left over.</p>
<p>He turns the book round.</p>
<p>Mrs Pell looks at the picture for a long time. She looks at the teapot.</p>
<p>"I had one, once," she says. "When I was seven. It ate the washing. I cried for a week when it went."</p>
<p>So on Sunday they all go upstairs. It takes three trips. Dad carries the one for the door. The clock goes on the kitchen sill, by the window that sticks, and every hour it makes the noise.</p>
<p>And on the Saturday after that, it is the year of the Goat.</p>"""),
        ("did", "", """<h2>What they did</h2><h3>They looked up the New Year</h3><p>That is all it was. Two people at one party were born in January, and the list was wrong about both of them. In 1979 there was nobody to ask. Now there is a table on page @ny@.</p>
<h3>Both of them fitted</h3><p>Nell read him the Goat, and it was Uncle Roy exactly. George read him the Horse, and so was that. They would both fit you as well. Try it, before you believe anything that you read in part two. There is more about this on page @works@.</p>
<h3>He had his own year back</h3><p>The fire Horse of 1966 went round for sixty years, and came back in 2026. He was born in the last days of it, and he was sixty in the last days of it. They found him a pair of red socks, and page @ownyear@ says why.</p>
<h3>A fine pair</h3><p>The Horse and the Goat are one of the six pairs. Mrs Pell is water, and Roy is fire, so she could put him out. So far she has only told him to sit up straight.</p>
<h3>Say something</h3><p>He did not like to say. It was kind, and it cost forty-eight years and forty-one goats. If somebody has been giving you the wrong thing since 1979, they would rather know. It is easier with a book to blame.</p>"""),
        ("race", "", f"""<h2>The race</h2><p class="part">Part five: where it came from</p><p>There are a good many ways to tell it. This is one.</p>
<p>The <b>Jade Emperor</b>, who rules in heaven, wanted names for the years. He said that the first twelve animals to reach him could have one each, in the order that they came. There was a wide river in the way.</p>
<p>You have met most of them already, on their own pages. The Rat rode on the Ox, and jumped off at the end. The Tiger fought the current. The Rabbit had the stones, and the log. The Dragon stopped to make it rain. The Snake gave the Horse a fright. The Goat, the Monkey and the Rooster shared a raft. The Dog had a bathe, and the Pig had its dinner.</p>
<h3>Where is the cat?</h3><p>It was on the Ox too. Cats and rats were friends, people say, until the middle of that river, and then the Rat gave it a push.</p>
<p>In another telling, the Cat asked the Rat to wake it up on the morning of the race. The Rat said that it would. In another there is no race, and it is a party, and the animals come to say goodbye to the Buddha.</p>
<p>They all agree about the Cat. It is not on the list, and it knows whose fault that is.</p>
<h3>Which is the real one?</h3><p>The one that you were told when you were small. But it is a good deal newer than the animals. They did not begin with a race. They began with a robbery.</p>"""),
        ("thieves", "", """<h2>A book for catching burglars</h2><p>In 1975 some tombs were opened at <b>Shuihudi</b>, in the middle of China. In one of them was a man who had been an official, and he had been buried with his books. They were written on strips of bamboo. He died about 217 BC.</p>
<p>Two of them were what is called a <b>daybook</b>. It told you which days were good for what: for a wedding, for a journey, for cutting out clothes. And it had a chapter about thieves.</p>
<h3>What did he look like?</h3><p>If something of yours had gone, you looked up the day. Each of the twelve kinds of day had an animal. The animal told you who you were looking for.</p>
<table class="plain"><tr><th>A Rat day</th><td>A pointed mouth and a thin beard. Good at tricks. Black hands, and dark spots on his face.</td></tr><tr><th>An Ox day</th><td>A big nose, and a long neck.</td></tr><tr><th>A Tiger day</th><td>A thin beard, and dark marks on his face.</td></tr><tr><th>A Snake day</th><td>Long and thin and dark, with the eyes of a snake.</td></tr></table>
<p>It even says where he has hidden. On a Rat day, try inside the wall, under the muck.</p>
<h3>Nearly the same</h3><p>That list, and one from <b>Fangmatan</b> of about the same age, are the oldest two that we know of. They are not quite ours. One has a deer where the Horse should be. One has a worm, or an insect, where the Dragon is. Scholars think that some of it is bad copying.</p>
<p>So the twelve were not for telling you about yourself. They were for telling you about <i>him</i>.</p>"""),
        ("wang", "", """<h2>A man who did not believe it</h2><p>About three hundred years later there was a writer called <b>Wang Chong</b>. He was poor, and he was clever, and he could not leave anything alone. He wrote a big book of arguments against things that everybody knew.</p>
<p>One of them was the animals. By his time they each had an element, and the elements were supposed to rule each other. Very well, says Wang Chong. The Rat is water, and the Horse is fire, and water puts out fire. So why do we never see a rat chasing a horse?</p>
<p>He goes on like that for some time. He does all twelve, one after another, and they are the <b>same twelve</b> that we have today. He was trying to get rid of them. Instead he is the one who proved that the list was finished.</p>
<h3>The sixty is older</h3><p>The round of sixty did not start with animals. It started with ten signs and twelve signs, which took turns, and it was for counting <b>days</b>. It is on the bones that the kings of the Shang used for asking questions, more than three thousand years ago.</p>
<p>It was about a thousand years before anybody thought of using it for years. The days have never stopped. They go round in sixties, and they take no notice of months or New Years or anybody’s birthday.</p>"""),
        ("tombs", "", f"""<h2>Twelve officials</h2><p>In the time of the <b>Tang</b>, about thirteen hundred years ago, people who could afford it were buried with a set of the twelve. They were made of clay, and stood about a foot high.</p>
<p>From the neck down they are officials. They have long robes with wide sleeves, and they stand very straight with their hands together. From the neck up they are a rat, an ox, a tiger and so on. They look as if they are about to tell you that your form is not filled in properly.</p>
<p>There is a whole set at the Metropolitan Museum in New York, and there is a Snake at the Victoria and Albert in London.</p>
<h3>What were they for?</h3><p>Nobody left a note. The museum thinks that they were there because the twelve go round and come back, and that is a good thing to have by you when you are dead. They may have been there to keep off anything bad as well.</p>
<h3>Cut out of paper</h3><p>The heads in this book are made to look as if somebody had cut them out of red paper, with scissors. People in China do that for the New Year, and stick them up in the window, so that the light comes through the holes. Ours were cut by a computer. It has never had to sweep up the bits.</p>"""),
        ("clock", "", f"""<h2>A clock with twelve heads</h2><p>In the eighteenth century the <b>Qianlong Emperor</b> had some gardens outside Beijing, and he wanted fountains. There were two priests at his court who had come from Europe. One was an Italian called Giuseppe Castiglione, who could paint. The other was a Frenchman called Michel Benoist, and he was told that he could do the plumbing.</p>
<p>They made him a clock. Twelve figures sat round a pool, in stone robes, with heads of bronze. Each of them spat water for two hours, when it was its turn. At noon, they all did it at once.</p>
<p>In 1860 British and French soldiers burned the gardens down. The heads were carried off. Since the 1980s they have been turning up at auctions, one or two at a time.</p>
<table class="plain"><tr><th>Back in China</th><td>The Rat, the Ox, the Tiger, the Rabbit, the Horse, the Monkey and the Pig</td></tr><tr><th>Possibly</th><td>A Dragon was sold in Paris in 2018. Nobody has shown that it is the right one.</td></tr><tr><th>Missing</th><td>The Snake, the Goat, the Rooster and the Dog</td></tr></table>
<p>The Horse went home last. It was given back in 2019, and it lives in the old gardens again.</p>
<p>So if somebody in your family has a big bronze rooster, and nobody knows where it came from, have a look at the back of its neck.</p>"""),
        ("elsewhere", "", """<h2>Other people’s twelve</h2><p>The animals have travelled, and some of them changed on the way.</p>
<table class="plain"><tr><th>Vietnam</th><td>A <b>Cat</b> for the Rabbit, and a Water Buffalo for the Ox.</td></tr><tr><th>Japan</th><td>A Wild Boar for the Pig, and a Sheep for the Goat. They gave up the old calendar in the 1870s, so the animal changes on 1 January.</td></tr><tr><th>Korea</th><td>A Sheep for the Goat.</td></tr><tr><th>Thailand</th><td>A <i>naga</i> for the Dragon. It is a great serpent, and lives in the river.</td></tr><tr><th>Kazakhstan</th><td>A Leopard for the Tiger, and in some lists a Snail for the Dragon.</td></tr></table>
<h3>So the cat got in</h3><p>Nobody is sure how. Many people say that it is because of the name. The sign for the Rabbit’s place is <i><span class='py'>mǎo</span></i> in Chinese, and that sounds like the Vietnamese for a cat. Others say that there were not many rabbits about, and a great many cats.</p>
<p>So if you were born in the spring of 1987, you are a Rabbit in Beijing, and a Cat in Hanoi. It is about four hours on the aeroplane.</p>
<h3>Why a snail?</h3><p>It may be the name again. The word for a dragon got as far as the grasslands, and it sounded like their word for a snail. They had never seen a dragon. They had seen snails.</p>"""),
        ("sheep", "", """<h2>Goat or sheep?</h2><p>The Chinese word is <span class="han">羊</span>, <i><span class='py'>yáng</span></i>. It does for both. If you need to know, you say "mountain <i><span class='py'>yáng</span></i>" for a goat, and "cotton <i><span class='py'>yáng</span></i>" for a sheep. The calendar does not say.</p>
<p>Every twelve years, newspapers in English telephone a professor and ask which it is. Some of them say goat. Some say sheep. Some say that in China nobody has lost any sleep over it.</p>
<p>We have drawn a goat, as we could do the beard. If you have always been a Sheep, you are still a Sheep.</p>
<h3>Eight fen</h3><p>On 15 February 1980, the day before the year of the Monkey began, China put out a stamp with a Monkey on it. It was the first time that the country’s post office had made one for the animals. The artist was <b>Huang Yongyu</b>. The monkey is black, and it sits on bright red, and it looks as if it has just thought of something.</p>
<p>It cost eight <i>fen</i>, which is less than a penny. They printed up to five million of them. In 2011 somebody paid 1.2 million yuan for one sheet of eighty.</p>
<p>So look in the album. If you were born that spring, and an uncle sent you a letter from Beijing, go and find out what your mother did with the envelope.</p>"""),
        ("firehorse", "", """<h2>The year of the fire Horse</h2><p>This one is not for fun. It is the best reason in the book for not taking it too seriously.</p>
<p>There is a story in <b>Japan</b> that a girl who is born in a fire Horse year will be so fierce that she is the end of her husband. It does not come from China. It was spread by puppet plays and cheap books. One of the favourites was about Oshichi, a greengrocer’s daughter who was said to have been born in one.</p>
<p>It was not funny if you were one of them. Women who were born in 1906 had trouble finding anybody to marry.</p>
<h3>1966</h3><p>Then it came round again. By now there were magazines and television, and people could choose when to have a baby. They chose not to. About <b>1,361,000</b> children were born in Japan that year. It was half a million fewer than in the year before, or the year after. The number had dropped by a quarter.</p>
<p>They had smaller classes at school. Nobody has found that they were any fiercer.</p>
<h3>2026</h3><p>Sixty years later, everybody watched to see if it would happen again. By the end of September the number of births was down by 0.3 per cent. It had been going down for years by more than that.</p>
<p>So a story can go round and round for three hundred years, and then one day people put it down, and get on with the washing.</p>"""),
        ("babies", "", """<h2>Dragon babies</h2><p>The other way about, everybody would like a Dragon. In Chinese families there are often more weddings just before a Dragon year, and more babies in it. So do Dragons do better? People have counted.</p>
<h3>In China, yes</h3><p>Naci Mocan and Han Yu looked at how children did at school. Dragons got better marks. They were 14 per cent more likely to have a degree.</p>
<p>Then they looked at the parents. The parents of Dragons <b>expected</b> more. They spent more time on them, and more money. When that was allowed for, the Dragon had nothing left to do. It was the mums and dads all along.</p>
<h3>In Singapore, no</h3><p>Sumit Agarwal and three others looked there. Chinese families had about 9 per cent more babies in Dragon years. Those babies grew up, and earned about 6 per cent <b>less</b> than other people. They were less likely to get into the university.</p>
<p>There was nothing wrong with them. There were just so many of them, all in the same queue.</p>
<h3>So it does work</h3><p>In a way. If you tell a child every day that they are a Dragon, and then help them with their homework, it makes a difference. It would work for a Pig. It is the homework.</p>"""),
        ("hours", "", f"""<h2>What time is it?</h2><p class="part">Part six: the month, the day and the hour</p><p>The day was in twelve parts too, of two hours each, and each of them has an animal. The Rat has the one with midnight in the middle.</p>{D.clock()}
<p>People say that each has the hour that suits it. The Ox is chewing. The Tiger is hunting. The Horse has the middle of the day, when the rest have gone to lie down. The Rooster is going home to bed. The Dog is on the step, and the Pig has been asleep for some time.</p>
<p>The animals were probably there first, and the reasons came after.</p>
<h3>Yours</h3><p>If you know what time you were born, you have an animal for that as well. George was born at a quarter to five in the afternoon, so his is the Monkey. If you do not know, ask your mother. She may tell you all about it.</p>"""),
        ("months", "", f"""<h2>What month is it?</h2><p>There is an animal for the month. These months do not go by the Moon. They go by the <b>Sun</b>, and each of them begins on nearly the same day every year.</p>
<table class="plain months">{"".join("<tr>" + "".join(f"<td>{icon(n, 9)}</td><th>{n}</th><td>from {a} {d(2001, m, 1):%B}</td>" for n, a, m in D.MONTHS[i::6]) + "</tr>" for i in range(6))}</table>
<p>It can be a day earlier or later. If your birthday is right beside one of these, the big BESTION on page @pillars@ will work it out to the minute.</p>
<p>The first month is the <b>Tiger’s</b>, and not the Rat’s. It is where spring begins. The Rat has the darkest month, with the shortest day in it, as it has the middle of the night.</p>
<h3>And the day</h3><p>The days have animals too, in the round of sixty that was on the old bones. You cannot do that one in your head. It has been going since before there were any calendars to put it in.</p>
<p>So you have four animals: your year, your month, your day and your hour. Each one brings an element with it. That makes eight things, and they are the next page.</p>"""),
        ("pillars", "", """<h2>Four Pillars</h2><p>When a Chinese astrologer does it properly, this is what they use. It is called the <b>Four Pillars</b>, or <i><span class='py'>bāzì</span></i>, which means eight characters. Each pillar is two of them, one on top of the other.</p>
<p>Here are three of Nell’s. She needs the hour for the fourth.</p>
<table class="pillars"><tr><th>Year</th><th>Month</th><th>Day</th><th>Hour</th></tr><tr class="han"><td>戊<br>辰</td><td>丙<br>辰</td><td>辛<br>亥</td><td>&nbsp;</td></tr><tr><td>earth<br>Dragon</td><td>fire<br>Dragon</td><td>metal<br>Pig</td><td>?</td></tr></table>
<h3>What they stand for</h3><table class="plain"><tr><th>The year</th><td>Your grandparents, and what you were born into</td></tr><tr><th>The month</th><td>Your parents, growing up, and work</td></tr><tr><th>The day</th><td>You. The top one is you yourself, and the one under it is whoever you share the house with.</td></tr><tr><th>The hour</th><td>Your children, and later on</td></tr></table>
<p>So the animal of your year, which is the one that everybody knows, is not even the bit that is about you. Nell is metal, and a Pig. She is taking it quite well.</p>
<h3>If you want yours</h3><p>There is a big BESTION for the web, for up to eight people at one table, and it will do your Four Pillars: <a href="https://bestion.retroverse.studio/">bestion.retroverse.studio</a>. Learning to <i>read</i> them takes years. This is the front step.</p>"""),
        ("ownyear", "", """<h2>When your own year comes</h2><p>Every twelve years your animal comes round again. You might think that it would be your lucky year. By tradition it is the other way about, and you should <b>mind how you go</b>.</p>
<p>There is a god for each year, called <i><span class='py'>Tài Suì</span></i>. In your own year, it is said, you are sitting right under his nose.</p>
<h3>Wear something red</h3><p>That is the cure. It can be a belt, or socks, or a bit of string on your wrist. A great many people wear red underwear, and you would never know. Some say that it has to be a present, and is no good if you bought it yourself.</p>
<h3>When is yours?</h3><p>It goes from that New Year to the next one. Page @turns@ has the next twelve, with room to write in whose they are.</p>
<h3>Uncle Roy</h3><p>His own year was 2026. He lost his glasses twice, and shut his hand in the car. Nobody had told him to wear anything red, because they all thought that his year was the next one. He had the socks on for the last seven days of it, and nothing happened to him at all.</p>
<p>He says that proves it. George says that it does not. Mrs Pell is wearing hers, just in case.</p>"""),
        ("works", "", """<h2>Does it work?</h2><p>There is no good evidence that it does. It will <i>feel</i> as if it does, and it is worth knowing why.</p>
<h3>The words fit everybody</h3><p>You say that you do not mind, and you do. You start things, and do not finish them. You were right, and you said so twice. Who is that? It is you. It is me as well, and it is everybody on the bus.</p>
<h3>You hear it with your name on</h3><p>If somebody says "this is the Ox", and you are an Ox, you go looking for all the times that it was true. You find them. You would have found them for the Rooster.</p>
<h3>People tell you, and you believe it</h3><p>That is the Dragon babies. It is the only way that we know of for it to come true.</p>
<h3>How to find out</h3><p>Get a friend to read you three animals out of part two, and leave out the names. One of them is yours. Say which. By luck you would be right one time in three. Try it on ten people who do not know their animal. If more than seven of them get it right, please write to us.</p>
<h3>And the couples?</h3><p>We looked for anybody who had counted whether the clashing ones get divorced more, and did not find it. Somebody did it in Sweden for the western star signs, with years of records, and found nothing.</p>
<h3>So why do it?</h3><p>Because you asked somebody when they were born, and then you listened. And because it is nice to have a turn.</p>"""),
        ("machine", "", """<h2>Or let the machine do it</h2><p>There is a BESTION for the Atari 2600, a games console from 1977. You put in your birthday, and a wheel of years goes round, slower and slower, and stops at yours. Then it tells you what you are good at, and what gets you into trouble. It is what you have read in the boxes in part two.</p>
<p>It knows every New Year on page @ny@. If you were born in January it will tell you what the lists say, and then it will tell you that they are wrong. It is rather pleased about it.</p>
<p>It does two people as well. It puts the two animals side by side, and tells you if you are friends.</p>
<p>It is at <a href="https://bestion-2600.retroverse.studio/">bestion-2600.retroverse.studio</a>, with a manual.</p>
<h3>Without the machine</h3><p>If you only want to look somebody up, there is a page for it, at <a href="https://bestion-2600.retroverse.studio/report.html#make">bestion-2600.retroverse.studio/report.html</a>. It makes one sheet to print. The birthday stays in your browser, and is not sent to us.</p>
<h3>Or a whole table</h3><p>The big one seats eight, at <a href="https://bestion.retroverse.studio/">bestion.retroverse.studio</a>. It works out who should sit by whom. It does not know about your uncle.</p>
<h3>Which is best?</h3><p>The pencil. When it comes out as something else, you will have done it yourself, and nobody can say that it was the computer.</p>"""),
        ("games", "", """<h2>Games</h2><h3>Line up</h3><p>For six or more. Everybody stands in the order of the race, from the Rat to the Pig. Nobody may speak. You can do the noise. Two of the same kind have to agree who is first.</p>
<h3>Burglar</h3><p>For three or more. Somebody takes a spoon while nobody is looking. Whoever is asking picks an animal, and says what the thief looks like, in the old way: <i>a long nose, a loud voice, and he has hidden it in something warm</i>. Everybody has to say who it sounds like. The real thief must own up at the end.</p>
<h3>Wrong animal</h3><p>For two. Read somebody the page for an animal that is not theirs, and say that it is. See how long they nod.</p>
<h3>Table plan</h3><p>For a party. Write everybody’s animal on a bit of paper, and sit them in a ring. You get two points for each pair of good friends side by side, and three for a fine pair. Take one off for opposites. Then sit where you like.</p>
<h3>How it happened</h3><p>For a wet afternoon. Each of you takes an animal, and tells the race as it saw it. The Ox should go last. It has been waiting to say this for two thousand years.</p>
<h3>Scissors</h3><p>Fold a square of red paper in half, and draw half a face against the fold. Cut it out, and open it. It will be looking at you. Work out who it is.</p>"""),
        ("words", "", """<h2>Long words</h2><dl class="words"><dt><span class='py'>Bāzì</span></dt><dd>Eight characters. Another name for the Four Pillars.</dd>
<dt><span class='py'>Běnmìngnián</span></dt><dd>Your own year, when your animal comes round. Bring socks.</dd>
<dt>Branches</dt><dd>The twelve signs that the animals were given to. <span class="han">子</span> is the Rat’s. They are older than the animals.</dd>
<dt>Daybook</dt><dd>A book that said which days were good for what. They have been found in tombs, on strips of bamboo.</dd>
<dt>Element</dt><dd>Wood, fire, earth, metal or water. The Chinese word is more like <i>goings</i>, because they are always on the way to the next one.</dd>
<dt>Leap month</dt><dd>An extra one, to let the Sun catch up with the Moon.</dd>
<dt>Start of spring</dt><dd>About 4 February. It goes by the Sun, and it is usually raining.</dd>
<dt>Stems</dt><dd>The ten signs that the elements go with, two to each. Ten stems and twelve branches make the sixty.</dd>
<dt>Yin and yang</dt><dd>The shady side and the sunny side.</dd>
<dt>Zodiac</dt><dd>It means a circle of little animals, in Greek. The western one has a pair of scales in it. The Chinese one is all animals.</dd>
<dt>Bestion</dt><dd>What we called the machine. It is an old French word for a little animal.</dd></dl>"""),
        ("own", "own", f"""<h2>Everybody you know</h2><p>The third column is where it goes wrong. Look at page @ny@.</p><table class="people know"><tr><th>Name</th><th>Born</th><th>That New Year</th><th>Animal</th><th>Element</th></tr>{empty(14, 5)}</table>"""),
        ("own2", "own", f"""<h2>Your own wheel</h2><p>Write their names under their animals. Then see who is four steps from whom, and who is straight across.</p>{D.wheel(blank=True, size=114)}<p>If there is an empty one, you need to get out more, or have another cousin.</p>"""),
        ("turns", "own", f"""<h2>Whose year is it?</h2><p>Write in everybody who has that animal. They will need socks.</p><table class="people turns"><tr><th>It begins</th><th>Animal</th><th>Who</th></tr>{"".join(f'<tr><th>{DAY(new[y])} {y}</th><th>{icon(A[(y - 4) % 12], 9)} {A[(y - 4) % 12]}</th><td></td></tr>' for y in range(2027, 2039))}</table>"""),
        ("copy", "own", f"""<h2>Twelve to copy</h2><p>These are the animals in Chinese. Go over the grey ones, and then do your own beside them. Start at the top, and go from left to right. If it looks nothing like a horse, it may still be one.</p><div class="copy">{"".join(f'<div><span class="han">{D.HAN[a]}</span><i></i><b>{a} <small class="py">{D.SAY[a]}</small></b></div>' for a in A)}</div><p class="fine">These are the full forms. In China and Singapore some of them are written in a shorter way now.</p>"""),
        ("ours", "", """<h2>Which parts are ours</h2><p>It is easy to mix up what is old and what somebody thought of last week, so here it is, sorted out.</p>
<table class="plain"><tr><th>Old</th><td>The twelve animals, and their order. The five elements, and who feeds whom. Yin and yang. The sixty.</td></tr><tr><th></th><td>The good friends, the six pairs, and the six that clash.</td></tr><tr><th></th><td>The animals of the month, the day and the hour, and the Four Pillars.</td></tr><tr><th></th><td>Red, in your own year.</td></tr><tr><th>A story</th><td>The race. There are many, and this is one. We added the stick that somebody threw for the Dog, and a few other splashes.</td></tr><tr><th>Ours</th><td>What you are good at, and what gets you into trouble. Other books say other things.</td></tr><tr><th></th><td>All the advice, and all the short sayings.</td></tr><tr><th></th><td>What the twelve look like here.</td></tr><tr><th></th><td>Nell, George, Mrs Pell, Uncle Roy, and the goats.</td></tr><tr><th>Left out</th><td>The six harms, the punishments, lucky numbers and colours, and nearly all of the Four Pillars.</td></tr></table>
<p>If you grew up with the twelve, and your family tells it another way, then that is how it goes in your family. We would love to hear it. The next page says where to write.</p>"""),
        ("about", "", """<h2>About this book</h2>
<p>BESTION is made by RetroVerse Studios with the help of generative AI models, under the direction of Michael Borck. The models looked up the history, wrote the words of this book, and wrote the program that lays out its pages and draws its pictures. No image model was used for it. Michael asked whether there should be a Chinese horoscope, chose its name, and asked for a beginner’s book like the ones that the other machines have. The full account is at <a href="https://bestion-2600.retroverse.studio/ai-use.html">bestion-2600.retroverse.studio/ai-use.html</a>.</p>
<p>Mistakes may remain. If you find one, please <a href="https://github.com/retroverse-studios/bestion-2600/issues">open an issue or send a pull request</a>.</p>
<h3>Who is in it</h3><p>Nell, George, Mrs Pell, Uncle Roy, and Nell’s mum and dad are made up. The people in part five are real, apart from the Jade Emperor, and the cat.</p>
<h3>The others</h3><p>BESTION is the ninth of the <a href="https://fortune.retroverse.studio/">Fortune Machines</a>. George and Nell are in the books about <a href="https://numeron.retroverse.studio/numeron-book.pdf">numbers</a>, <a href="https://astron.retroverse.studio/astron-book.pdf">stars</a>, <a href="https://sablon-2600.retroverse.studio/sablon-book.pdf">sand</a>, <a href="https://bioron-2600.retroverse.studio/bioron-book.pdf">biorhythms</a> and <a href="https://runon-2600.retroverse.studio/runon-book.pdf">runes</a> as well. Mrs Pell’s window is in that last one.</p>
<h3>You may copy it</h3><p>This book is under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>. You may print it, share it and change it, if you say where it came from, share it the same way and do not sell it. The pages are A5, so two fit on a sheet of A4.</p>
<p>It is all for fun.</p>"""),
        ("sources", "", """<h2>Where it came from</h2>
<p class="fine"><b>The dates.</b> Worked out from the Sun and the Moon, and compared with the calendar of the <a href="https://www.hko.gov.hk/en/gts/time/conversion.htm">Hong Kong Observatory</a> where a mistake was likeliest.</p>
<p class="fine"><b>The animals, the race, the hours, the friends and the other countries.</b> Wikipedia on the <a href="https://en.wikipedia.org/wiki/Chinese_zodiac">Chinese zodiac</a> and on the <a href="https://en.wikipedia.org/wiki/Cat_(zodiac)">Cat</a>.</p>
<p class="fine"><b>The sixty, and ages.</b> Wikipedia on the <a href="https://en.wikipedia.org/wiki/Sexagenary_cycle">sexagenary cycle</a> and on <a href="https://en.wikipedia.org/wiki/East_Asian_age_reckoning">East Asian age reckoning</a>.</p>
<p class="fine"><b>The New Year.</b> Wikipedia on <a href="https://en.wikipedia.org/wiki/Chinese_New_Year">Chinese New Year</a>.</p>
<p class="fine"><b>The thieves.</b> Wu Yucheng’s <a href="https://xihuan.qq.com/read/1034355114/6">book on the twelve animals</a>, and Yan Changgui in <a href="https://www.rmlt.com.cn/2025/1016/741110.shtml"><i>People’s Tribune</i></a>, both in Chinese. The English is ours.</p>
<p class="fine"><b>Wang Chong.</b> <i>Lunheng</i>, chapters <a href="https://zh.wikisource.org/wiki/論衡/14">14</a> and <a href="https://zh.wikisource.org/wiki/論衡/66">66</a>, in Chinese.</p>
<p class="fine"><b>The officials.</b> The <a href="https://www.metmuseum.org/art/collection/search/49381">Metropolitan Museum</a> and the <a href="https://collections.vam.ac.uk/item/O181128/figure-figure-unknown">V&amp;A</a>.</p>
<p class="fine"><b>The clock, and the stamp.</b> Wikipedia on the <a href="https://en.wikipedia.org/wiki/Old_Summer_Palace_bronze_heads">bronze heads</a> and the <a href="https://en.wikipedia.org/wiki/Golden_Monkey_stamp">Golden Monkey</a>. The <a href="https://www.cityu.edu.hk/en/bg/exhibitions/zodiac-heads/science-and-arts-exchange-between-china-and-the-west">City University of Hong Kong</a> on how it told the time.</p>
<p class="fine"><b>The fire Horse.</b> <a href="https://www.nippon.com/en/japan-topics/g02550/">Nippon.com</a>, and <a href="https://datahub.io/blog/japan-fire-horse">DataHub</a> on 2026.</p>
<p class="fine"><b>Dragon babies.</b> Mocan and Yu, <a href="https://www.nber.org/papers/w23709">NBER paper 23709</a>, 2017. Agarwal, Qian, Sing and Tan, <a href="https://ideas.repec.org/a/taf/rpstxx/v75y2021i2p191-207.html"><i>Population Studies</i></a>, 2021.</p>
<p class="fine"><b>Your own year.</b> Angie Cui, at <a href="https://www.sbs.com.au/voices/article/in-zodiac-years-we-wear-red/whebdd3qc">SBS Voices</a>. <b>Sweden.</b> The journal <a href="https://link.springer.com/article/10.1186/s41118-020-00103-5"><i>Genus</i></a>, 2020.</p>
<p class="fine"><b>What rests on one source, or none</b> is on a list at <a href="https://bestion-2600.retroverse.studio/to-check.html">bestion-2600.retroverse.studio/to-check.html</a>.</p>"""),
        ("back", "back", ""),
    ]
