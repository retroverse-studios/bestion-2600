// The web page's readings against the cartridge's Python, and the shelf that keeps them.
//   node tests/test_report.mjs [HOW MANY READINGS]
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parse, tell, link, span, years, relation, newYear, FIRST, LAST } from "../site/report/reading.js";
import { put, take, back, read, merge, pack, MOST } from "../site/report/shelf.js";

const root = join(dirname(fileURLToPath(import.meta.url)), ".."), same = (a, b) => JSON.stringify(a) === JSON.stringify(b), py = (...a) => execFileSync("python3", ["tools/web_data.py", ...a], { cwd: root, maxBuffer: 1 << 28, encoding: "utf8" });
let ok = true;
const say = (good, what) => { ok &&= !!good; console.log((good ? "  ok    " : "  FAIL  ") + what); };

const now = join(root, "build", "data.js"); py(now);
say(fs.readFileSync(now, "utf8") === fs.readFileSync(join(root, "site/report/data.js"), "utf8"), "the page's words and dates are the cartridge's");
const cases = JSON.parse(py("--cases", process.argv[2] || "4000"));
const has = (p, c) => (c === null ? p === null : Object.keys(c).every((k) => same(p[k], c[k])));
const wrong = cases.filter((c) => { const p = parse(c.code); if (!p || p.born !== c.born || p.friend !== c.friend || link(p, c.key) !== c.code) return true; const t = tell(c.code); return !(has(t.you, c.you) && has(t.them, c.them) && has(t.pair, c.pair)); });
say(!wrong.length, `${cases.length} readings, half of them for two and half the dates beside a New Year: the dates, the beasts and every word ${wrong.slice(0, 2).map((c) => c.code)}`);

const key = [1, 2, 3], raw = (d) => { const o = [...key]; for (const v of d) o.push((+v + o.at(-1) + o.at(-3)) % 10); return o.join(""); }, none = "0000000";
const bad = ["", cases[0].code.slice(1), cases[0].code + "0", "abc", null, 5, "0".repeat(17), ...["3002100", "2902101", "0113080", "0101200", "0001080", "0100080"].flatMap((d) => [raw(d + none), raw("0101080" + d)]), raw(none + "0101080")];
say(bad.every((t) => !parse(t)) && parse(raw("2902100" + none)) && parse(raw("3112199" + "0101000")), "links no cartridge could make are refused: a 30th of February, a 13th month, 2100, a friend and nobody else");
const some = Array.from({ length: 50 }, () => link({ born: "1985-02-05", friend: "1991-07-03" }));
say(new Set(some).size > 20 && some.every((t) => same(parse(t), { born: "1985-02-05", friend: "1991-07-03" })), "the same dates make a different link each time, and it reads back the same");

const rat = tell(link({ born: "1985-02-05" })).you;
say(rat.beast === "Rat" && rat.chinese === "甲子" && rat.sixty === 1 && rat.from === "1984-02-02" && rat.to === "1985-02-19", "5 February 1985: the Rat of 2 February 1984 to 19 February 1985, the first of the sixty, 甲子");
const pig = tell(link({ born: "1900-01-01" })).you, goat = tell(link({ born: "2099-12-31" })).you;
say(pig.year === 1899 && pig.from === null && pig.to === "1900-01-30" && goat.to === "2100-02-08", "at each end of the dates: when 1899's began is left out, and 2099's ends on 8 February 2100");
say(Array.from({ length: 200 }, (_, i) => FIRST + i).every((y) => { const s = span(y), n = (Date.parse(newYear(y + 1)) - Date.parse(s.from)) / 864e5; return n >= 353 && n <= 385; }), "every Chinese year is 353 to 385 days long");
say(Array.from({ length: 201 }, (_, i) => 1899 + i).every((y) => { const l = years(y); return l.length === 8 && l[0] >= FIRST && l[7] <= LAST && l.every((v) => (v - y) % 12 === 0); }), "eight years of each beast, all with dates");
const r = Array.from({ length: 144 }, (_, i) => relation(i % 12, Math.floor(i / 12)));
say(same([0, 1, 2, 3, 4].map((k) => r.filter((v) => v === k).length), [12, 24, 12, 12, 84]) && Array.from({ length: 144 }, (_, i) => i).every((i) => { const t = tell(link({ born: `${1984 + (i % 12)}-06-15`, friend: `${1984 + Math.floor(i / 12)}-06-15` })), k = t.pair.r, b = t.them.b; return (k === 1) === t.you.friends.includes(b) && (k === 2) === (t.you.pair === b) && (k === 3) === (t.you.opposite === b); }), "all 144 pairs, and the wheel's lines are the same as the words");

const box = { m: {}, getItem(k) { return this.m[k] ?? null; }, setItem(k, v) { this.m[k] = String(v); } }, valid = (t) => !!parse(t);
const a = put(box, "t", { code: cases[0].code, asked: " Gran " }), b = put(box, "t", { code: cases[1].code });
say(same(read(box, "t").map((x) => x.id), [b.id, a.id]) && a.asked === "Gran", "saved readings are listed, the newest first");
put(box, "t", { ...a, asked: "Grandad" });
say(read(box, "t").length === 2 && read(box, "t").find((x) => x.id === a.id).asked === "Grandad", "saving again changes the one there");
const file = pack("t", read(box, "t"), (x) => tell(x.code)), gone = take(box, "t", a.id);
say(gone && read(box, "t").length === 1, "one is deleted");
back(box, "t", gone);
say(read(box, "t").length === 2 && read(box, "t")[1].id === a.id, "and put back where it was");
take(box, "t", a.id);
say(same(merge(box, "t", file, valid), { added: 1, had: 1, bad: 0 }) && read(box, "t").length === 2, "the archive brings it back, and nothing twice");
const evil = JSON.stringify({ reports: [{ id: 5, code: a.code }, { id: "x", code: "1111111" }, { id: "y", code: a.code, asked: "n".repeat(500), extra: "<b>" }, { id: "z" }, null] });
const got = merge(box, "t", evil, valid), y = read(box, "t").find((x) => x.id === "y");
say(got.added === 1 && got.bad === 4 && y.asked.length <= MOST && !("extra" in y), "an archive's bad lines are left out");
let threw = 0;
for (const t of ["not a file", "{}", "[]"]) try { merge(box, "t", t, valid); } catch { threw++; }
say(threw === 3, "a file that is not an archive is refused");
box.m.t = "broken{";
say(read(box, "t").length === 0, "storage that cannot be read is an empty shelf");
process.exit(ok ? 0 : 1);
