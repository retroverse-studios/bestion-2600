// A reading from its 17 digits: three by chance, your birthday and a friend's or noughts, scrambled. tools/qr.py and
// tools/model.py have the same in Python, and tests/test_report.mjs compares them. Days are written 1985-02-05, so
// that the earlier of two comes first in the alphabet.
import { FIRST, LAST, NEWYEAR, SPRING, BEASTS, ELEMENTS, TWO, FEEDS, CHECKS, SAME, SO } from "./data.js";
export { FIRST, LAST, BEASTS, ELEMENTS };

const two = (n) => String(n).padStart(2, "0"), mod = (a, n) => ((a % n) + n) % n;
const day = (y, md) => (md === undefined ? null : `${y}-${two(Math.floor(md / 100))}-${two(md % 100)}`);
export const newYear = (y) => day(y, NEWYEAR[y - FIRST]), spring = (y) => day(y, SPRING[y - FIRST]);
export const real = (t) => {             // a day there is, that the cartridge knows
  const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(t ?? "");
  if (!m || +m[1] < FIRST || +m[1] > LAST) return false;
  const d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
  return d.toISOString().slice(0, 10) === t;
};
export const before = (t) => new Date(Date.parse(t) - 864e5).toISOString().slice(0, 10);

export function parse(code) {
  if (typeof code !== "string" || !/^\d{17}$/.test(code)) return null;
  const c = [...code].map(Number), p = c.slice(3).map((v, i) => mod(v - c[i + 2] - c[i], 10)).join("");
  const one = (t) => `${1900 + +t.slice(4)}-${t.slice(2, 4)}-${t.slice(0, 2)}`, born = one(p.slice(0, 7)), friend = /^0+$/.test(p.slice(7)) ? null : one(p.slice(7));
  return real(born) && (friend === null || real(friend)) ? { born, friend } : null;
}
export function link({ born, friend = null }, key = [8, 8, 4].map((n) => Math.floor(Math.random() * n))) {
  const out = [...key], put = (t) => (t ? t.slice(8) + t.slice(5, 7) + String(+t.slice(0, 4) - 1900).padStart(3, "0") : "0000000");
  for (const v of put(born) + put(friend)) out.push((+v + out.at(-1) + out.at(-3)) % 10);
  return out.join("");
}

// Each year has one of ten stems and one of twelve branches. Together they name its place in the round of sixty.
const STEMS = ["甲 jiǎ", "乙 yǐ", "丙 bǐng", "丁 dīng", "戊 wù", "己 jǐ", "庚 gēng", "辛 xīn", "壬 rén", "癸 guǐ"].map((t) => t.split(" "));
const BRANCHES = ["子 zǐ", "丑 chǒu", "寅 yín", "卯 mǎo", "辰 chén", "巳 sì", "午 wǔ", "未 wèi", "申 shēn", "酉 yǒu", "戌 xū", "亥 hài"].map((t) => t.split(" "));

// When a Chinese year began and ended. Null for when 1899 began, which is not known here.
export const span = (y) => ({ from: newYear(y), to: newYear(y + 1) && before(newYear(y + 1)) });
function person(born) {
  const y = +born.slice(0, 4), early = born < newYear(y), year = y - early, b = mod(year - 4, 12), s = mod(year - 4, 10), by = y - (born < spring(y)), e = s >> 1;
  return {
    born, year, b, e, beast: BEASTS[b].name, element: ELEMENTS[e].name, yin: s % 2 === 1, good: BEASTS[b].good, trouble: BEASTS[b].trouble, about: ELEMENTS[e].text,
    newyear: newYear(y), spring: spring(y), ...span(year), placemat: early ? BEASTS[mod(y - 4, 12)].name : null, springBeast: by === year ? null : BEASTS[mod(by - 4, 12)].name,
    sixty: mod(year - 4, 60) + 1, chinese: STEMS[s][0] + BRANCHES[b][0], sound: `${STEMS[s][1]} ${BRANCHES[b][1]}`,
    friends: [mod(b + 4, 12), mod(b + 8, 12)], pair: mod(1 - b, 12), opposite: mod(b + 6, 12),
  };
}
export function relation(a, b) {         // 0 the same, 1 four steps apart, 2 one of the six pairs, 3 opposite, 4 none of these
  const d = mod(b - a, 12);
  return d === 0 ? 0 : d % 4 === 0 ? 1 : (a + b) % 12 === 1 ? 2 : d === 6 ? 3 : 4;
}
export function tell(code) {
  const { born, friend } = parse(code), you = person(born), them = friend && person(friend);
  let pair = null;
  if (them) {
    const r = relation(you.b, them.b), d = mod(them.e - you.e, 5);
    pair = { r, ...TWO[r], between: [SAME, FEEDS[you.e], CHECKS[you.e], CHECKS[them.e], FEEDS[them.e]][d], so: SO[d] };
  }
  return { you, them, pair };
}
// Eight years of a beast, from two rounds before one of them, or as near as the dates go.
export function years(year) {
  let y = year - 24;
  while (y < FIRST) y += 12;
  while (y + 84 > LAST) y -= 12;
  return Array.from({ length: 8 }, (_, i) => y + i * 12);
}
