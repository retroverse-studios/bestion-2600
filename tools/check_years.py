"""Compare tools/newyears.txt with the Hong Kong Observatory's calendar for the years where a mistake is likeliest.

    python3 tools/check_years.py            (needs the internet; it reads 24 small pages, four at a time, and keeps none)
    python3 tools/check_years.py 1990 2015  (or the years you ask for, 1901 to 2100)

The 24: three where another program's Chinese calendar disagreed with ours, those where the New Year and the start of
spring are one day, years with a leap month near the New Year, and some from each part of the two centuries.
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

YEARS = "1901 1905 1906 1911 1916 1924 1928 1929 1943 1954 1968 1985 1987 1992 2000 2027 2030 2033 2034 2038 2053 2087 2097 2100".split()
PAGE = "https://www.hko.gov.hk/en/gts/time/calendar/text/files/T{}e.txt"
OURS = {l.split()[0]: l.split()[1:] for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "newyears.txt")) if l[0] != "#"}


def theirs(y):
    text = subprocess.run(["curl", "-s", "--max-time", "12", PAGE.format(y)], capture_output=True).stdout.decode("latin1")
    new = spring = None
    for line in text.splitlines():
        m = re.match(r"\s*(\d{4})/(\d+)/(\d+)\s+(.*)", line)
        if m:
            day = f"{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}"
            if new is None and m[4].startswith("1st Lunar"):
                new = day
            if "Spring Commences" in line:
                spring = day
    return y, [new, spring]


if __name__ == "__main__":
    bad = 0
    with ThreadPoolExecutor(4) as pool:
        for y, got in pool.map(theirs, sys.argv[1:] or YEARS):
            if got != OURS[y]:
                bad += 1
                print(f"{y}: the Observatory has {got}, and we have {OURS[y]}")
    print(f"{len(sys.argv[1:] or YEARS)} years compared, {bad} different")
    sys.exit(bool(bad))
