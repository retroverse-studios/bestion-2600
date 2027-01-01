// When each Chinese year begins, 1900 to 2100, worked out from the Sun and the Moon by ASTRON's engine in the folder beside this one.
//   node tools/newyears.mjs            writes tools/newyears.txt
//   node tools/newyears.mjs --check    stops if the file no longer agrees
//
// The rule: the month with the winter solstice in it is the eleventh. The year begins two new moons after the one that
// started that month, or three if a leap month comes between. A month is a leap month if there are 13 between one
// solstice's and the next, and it is the first of them with no "major term" in it: no day when the Sun reaches a multiple of 30 degrees.
// Days are China's: UTC+8, and before 1929 the mean time of Beijing, 7 hours 45 minutes 40 seconds.
// The start of spring is the day the Sun reaches 315 degrees. Some count the year from there.
import { readFileSync, writeFileSync } from 'node:fs';
import * as core from '../../astron/packages/core/dist/index.js';
import { SwephProvider } from '../../astron/packages/core/dist/ephemeris/sweph-provider.js';
const sky = new SwephProvider(), T = { type: 'tropical' }, out = new URL('newyears.txt', import.meta.url);
const lon = (jd, body) => sky.bodyPosition(jd, body, T).longitude, jdOf = (y, m, d) => sky.julianDayUt(new Date(Date.UTC(y, m - 1, d)));
const cross = (f, a, b, step) => core.findCrossings((t) => core.norm180(f(t)), a, b, step);
const beijing = (jd) => Math.floor(jd + 0.5 + (jd < jdOf(1929, 1, 1) ? 7 / 24 + 45 / 1440 + 40 / 86400 : 8 / 24));     // a day number, the same for all of one day in China
const date = (n) => core.utcFromJulianDay(n).toISOString().slice(0, 10);      // n - 0.5 is that day's midnight, so n is its noon
const sunAt = (deg, y, m, d) => cross((t) => lon(t, 'sun') - deg, jdOf(y, m, d) - 8, jdOf(y, m, d) + 8, 1)[0];
const moons = cross((t) => lon(t, 'moon') - lon(t, 'sun'), jdOf(1898, 11, 1), jdOf(2101, 3, 1), 0.25).map(beijing);
const terms = new Set(); for (let y = 1898; y <= 2101; y++) for (let k = 0; k < 12; k++) for (const t of cross((x) => lon(x, 'sun') - k * 30, jdOf(y, 1, 1) + ((k * 30.44 + 79) % 365.25) - 6, jdOf(y, 1, 1) + ((k * 30.44 + 79) % 365.25) + 6, 1)) terms.add(beijing(t));
const eleventh = (y) => { const s = beijing(sunAt(270, y, 12, 22)); return moons.findLastIndex((m) => m <= s); };       // the new moon that starts it
const major = (i) => { for (let d = moons[i]; d < moons[i + 1]; d++) if (terms.has(d)) return true; return false; };
const rows = [];
for (let y = 1900; y <= 2100; y++) {
  const a = eleventh(y - 1), b = eleventh(y); let i = a + 2;
  if (b - a === 13) { let leap = a + 1; while (major(leap)) leap++; if (leap <= a + 2) i++; }
  rows.push(`${y} ${date(moons[i])} ${date(beijing(sunAt(315, y, 2, 4)))}`);
}
const text = `# year, Chinese New Year, start of spring. Made by tools/newyears.mjs. Do not edit.\n${rows.join('\n')}\n`;
if (process.argv[2] === '--check') { if (readFileSync(out, 'utf8') !== text) { console.log('newyears.txt does not agree with the engine'); process.exit(1); } console.log('newyears.txt agrees with the engine'); } else writeFileSync(out, text);
