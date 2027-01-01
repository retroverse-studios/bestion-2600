"""What the web page knows, from the cartridge's own words and dates.

    python3 tools/web_data.py OUT.js          site/report/data.js
    python3 tools/web_data.py --cases N       N readings as the model has them, for tests/test_report.mjs

The cartridge writes in capitals, 24 to a line. The page has room for ordinary sentences, so the lines are joined and the
capitals taken off, but for a sentence's first letter and the names of the beasts.
"""
import datetime, json, os, random, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model, qr  # noqa: E402
from beasts import ANIMALS, beast  # noqa: E402


def say(lines):
    t = " ".join([lines] if isinstance(lines, str) else lines).lower()
    t = re.sub(r"(^|[.?!] )([a-z])", lambda m: m[1] + m[2].upper(), t)
    return re.sub(r"\b(" + "|".join(ANIMALS).lower() + r")\b", lambda m: m[1].capitalize(), t)


def shape(rows):
    """A head's lit dots as an SVG path, a run at a time."""
    out = ""
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            n = x
            while n < len(row) and row[n]:
                n += 1
            if n > x:
                out += f"M{x} {y}h{n - x}v1h{x - n}z"
            x = n + 1
    return out


def data():
    md = lambda d: d.month * 100 + d.day                                                    # noqa: E731
    years = range(model.FIRST, model.LAST + 2)          # one more, to say when the last ends
    return dict(FIRST=model.FIRST, LAST=model.LAST, NEWYEAR=[md(model.NEWYEAR[y]) for y in years], SPRING=[md(model.SPRING[y]) for y in years],
                BEASTS=[dict(name=a.capitalize(), good=say(model.WORDS[a][:3]), trouble=say(model.WORDS[a][3:]), shape=shape(beast(a))) for a in ANIMALS],
                ELEMENTS=[dict(name=e.capitalize(), text=say(model.WORDS[e])) for e in model.ELEMENTS],
                TWO=[dict(name=say(t), says=say(ls[:3]), do=say(ls[3:])) for t, ls in model.TWO],
                FEEDS=[say(x) for x in model.FEEDS], CHECKS=[say(x) for x in model.CHECKS], SAME=say(model.SAME), SO=[say(x) for x in model.SO])


def person(d):
    y, name = model.year_of(d), model.animal(model.year_of(d))
    spring = d.year - (d < model.SPRING[d.year])
    return dict(year=y, beast=name.capitalize(), element=model.ELEMENTS[model.element(y)].capitalize(), yin=y % 2 == 1, good=say(model.WORDS[name][:3]), trouble=say(model.WORDS[name][3:]),
                about=say(model.WORDS[model.ELEMENTS[model.element(y)]]), newyear=str(model.NEWYEAR[d.year]), spring=str(model.SPRING[d.year]),
                placemat=model.animal(d.year).capitalize() if d.year != y else None, springBeast=model.animal(spring).capitalize() if spring != y else None)


def cases(n):
    q, out = random.Random(12), []
    first = datetime.date(model.FIRST, 1, 1)
    span = (datetime.date(model.LAST, 12, 31) - first).days
    edges = [d + datetime.timedelta(k) for t in (model.NEWYEAR, model.SPRING) for y, d in t.items() if y <= model.LAST for k in (-1, 0)]
    for i in range(n):
        d, e = (q.choice(edges) if q.random() < .5 else first + datetime.timedelta(q.randint(0, span)) for _ in "de")
        e = e if i % 2 else None
        key = [q.randint(0, 7), q.randint(0, 7), q.randint(0, 3)]
        c = dict(code=qr.message(d, e, key), key=key, born=str(d), friend=e and str(e), you=person(d), them=e and person(e), pair=None)
        if e:
            a, b = ((model.year_of(x) - 4) % 12 for x in (d, e))
            title, ls = model.TWO[model.relation(a, b)]
            _, between, so = model.elements(*(model.element(model.year_of(x)) for x in (d, e)))
            c["pair"] = dict(name=say(title), says=say(ls[:3]), do=say(ls[3:]), between=say(between), so=say(so))
        out.append(c)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--cases":
        print(json.dumps(cases(int(sys.argv[2]))))
    else:
        with open(sys.argv[1], "w") as f:
            f.write("// Made by tools/web_data.py from the cartridge's words and dates. Do not edit.\n")
            for k, v in data().items():
                f.write(f"export const {k} = {json.dumps(v)};\n")
