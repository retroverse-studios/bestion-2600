// report.html: the digits after the # become a placemat, and placemats are kept on a shelf in the browser.
import { parse, tell, link, real, span, years, BEASTS, FIRST, LAST } from "./reading.js";
import * as shelf from "./shelf.js";

const KEY = "bestion-2600-placemats", $ = (id) => document.getElementById(id), SVG = "http://www.w3.org/2000/svg";
const valid = (t) => !!parse(t);
let box = null, shown = null;                       // shown: { id, code, asked }
try { box = window.localStorage; } catch { /* a browser may refuse */ }

function el(tag, words, props, ...inside) {         // words are always text: a name may hold anything
  const e = document.createElement(tag);
  if (words) e.textContent = words;
  Object.assign(e, props);
  e.append(...inside);
  return e;
}
function shape(tag, attrs, ...inside) {
  const e = document.createElementNS(SVG, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  e.append(...inside);
  return e;
}
function say(words, label, act) {
  const n = $("notice");
  n.replaceChildren(document.createTextNode(words));
  if (label) n.append(Object.assign(el("button", label, { type: "button" }), { onclick: () => { n.hidden = true; act(); } }));
  n.hidden = false;
}
const MONTHS = "January February March April May June July August September October November December".split(" ");
const plain = (t) => `${+t.slice(8)} ${MONTHS[+t.slice(5, 7) - 1]} ${t.slice(0, 4)}`, short = (t) => `${+t.slice(8)} ${MONTHS[+t.slice(5, 7) - 1].slice(0, 3)}`;
const a = (name) => (/^[AEIOU]/.test(name) ? "an " : "a ") + name;
const about = (code) => { const t = tell(code); return `${t.you.beast}, born ${plain(t.you.born)}` + (t.them ? `, and ${a(t.them.beast)}, born ${plain(t.them.born)}` : ""); };

// ---------------------------------------------------------------- the placemat
const part = (name, ...words) => el("div", "", {}, el("h3", name), ...words.map((w) => el("p", w)));
const head = (b) => shape("svg", { viewBox: "0 0 48 36", class: "head", "aria-hidden": "true" }, shape("path", { d: BEASTS[b].shape }));
function facts(rows) {
  const dl = el("dl", "", { className: "facts" });
  for (const [k, v] of rows) dl.append(el("div", "", {}, el("dt", k), el("dd", v)));
  return dl;
}
const ran = (p) => (p.from ? `${plain(p.from)} to ${plain(p.to)}` : `Until ${plain(p.to)}`);
function dates(p, they) {
  const rows = [["Born", plain(p.born)], [they ? "Their year" : "Your year", ran(p)]];
  if (p.placemat) rows.push([`Somebody may say ${p.placemat}`, `Many lists go by ${p.born.slice(0, 4)} alone. The Chinese New Year was not until ${plain(p.newyear)}.`]);
  if (p.springBeast) rows.push(["Some begin the year in spring", `It began on ${plain(p.spring)}. By that count ${they ? "they are" : "you are"} ${a(p.springBeast)}.`]);
  return facts(rows);
}
function who(p, friend) {
  const d = el("section", "", { className: "who" + (friend ? " friend" : "") }, head(p.b), el("div", "", {}, el("p", friend ? "Your friend is" : "You are"), el("h2", `${a(p.beast)}`)),
    el("p", "", { className: "chinese" }, el("b", p.chinese, { lang: "zh-Hant" }), `${p.sound}, ${p.element.toLowerCase()}, ${p.yin ? "yin" : "yang"}. Number ${p.sixty} of the sixty.`));
  return d;
}
const reads = (p) => [part("Good at", p.good), part("Look out for", p.trouble), part(p.element, p.about)];

// The twelve go round like a clock, with the Rat at the top. Lines join you to your friends, your pair and your opposite, or to the
// friend beside you. Each kind has a line of its own, so that it does not hang on the colour.
const KINDS = ["", "friends", "pair", "opposite", "other"], NAMES = ["", "Your friends", "Your pair", "Your opposite", "The two of you"];
function wheel({ you, them, pair }) {
  const at = (b, r) => [300 + r * Math.sin((b * Math.PI) / 6), 300 - r * Math.cos((b * Math.PI) / 6)], joins = them ? (them.b === you.b ? [] : [[them.b, pair.r]]) : [...you.friends.map((b) => [b, 1]), [you.pair, 2], [you.opposite, 3]];
  const s = shape("svg", { viewBox: "0 0 600 600", role: "img", "aria-label": `The twelve animals in a ring. You are the ${you.beast}` + (them ? `, and your friend is the ${them.beast}.` : `. Your friends are the ${you.friends.map((b) => BEASTS[b].name).join(" and the ")}, your pair is the ${BEASTS[you.pair].name}, and the ${BEASTS[you.opposite].name} is opposite.`) });
  s.append(shape("circle", { cx: 300, cy: 300, r: 180, class: "rim" }));
  for (const [b, kind] of joins) {
    const [x1, y1] = at(you.b, 176), [x2, y2] = at(b, 176);
    s.append(shape("line", { x1, y1, x2, y2, class: KINDS[kind] }));
  }
  BEASTS.forEach((one, b) => {
    const [x, y] = at(b, 236), mine = b === you.b, theirs = them && b === them.b;
    if (mine || theirs) s.append(shape("circle", { cx: x, cy: y, r: 57, class: "spot" + (mine ? "" : " them") }));
    s.append(shape("path", { d: one.shape, class: mine || theirs ? "lit" : "beast", transform: `translate(${x - 36} ${y - 42}) scale(1.5)` }));
    const t = shape("text", { x, y: y + 34, class: mine || theirs ? "lit" : "" });
    t.textContent = one.name;
    s.append(t);
  });
  const key = el("p", "", { className: "key" });
  for (const k of [...new Set(joins.map((j) => j[1]))]) key.append(el("span", "", {}, shape("svg", { viewBox: "0 0 60 12", "aria-hidden": "true" }, shape("line", { x1: 4, x2: 56, y1: 6, y2: 6, class: KINDS[k] })), them ? pair.name : NAMES[k]));
  return el("section", "", { className: "wheel" }, s, key);
}
function yearsOf(p) {
  const list = el("ol", "", { className: "years" });
  for (const y of years(p.year)) { const s = span(y); list.append(el("li", "", { className: y === p.year ? "yours" : "" }, el("b", `${y}`), `${short(s.from)} to ${short(s.to)} ${s.to.slice(0, 4)}`)); }
  return el("section", "", { className: "band" }, el("h3", `Years of the ${p.beast}, and the days they begin and end`), list);
}
function placemat(t) {
  const { you, them, pair } = t, n = (b) => BEASTS[b].name;
  const top = el("header", "", {}, el("b", "BESTION"), el("p", "A Chinese horoscope, with the right dates."));
  if (!them) {
    const right = el("section", "", { className: "who" }, part("Who you get on with, by tradition", `Good friends: the ${you.friends.map(n).join(" and the ")}.`, `A fine pair: the ${n(you.pair)}.`, `Opposites, who clash: the ${n(you.opposite)}.`), dates(you));
    const left = who(you);
    left.append(...reads(you));
    return [top, el("div", "", { className: "cols" }, left, wheel(t), right), yearsOf(you)];
  }
  const left = who(you), right = who(them, true);
  left.append(part("For you", you.good, you.trouble), dates(you));
  right.append(part("Read this to your friend", them.good, them.trouble), dates(them, true));
  return [top, el("div", "", { className: "cols" }, left, wheel(t), right), el("section", "", { className: "band both" }, part(pair.name, pair.says, pair.do),
    part(`${you.element} and ${them.element.toLowerCase()}`, `${pair.between} ${pair.so}`, you.about + (them.e === you.e ? "" : " " + them.about.replace("Your element", "Theirs"))))];
}

function draw(fresh) {
  const r = shown;
  $("report").hidden = !r;
  $("howto").hidden = !!r;
  $("sharing").hidden = $("copying").hidden = !r;
  if (!r) { document.title = "Your Chinese horoscope: BESTION for the Atari 2600"; return; }
  const m = $("mat");
  $("title").textContent = r.asked || "Your Chinese horoscope";
  document.title = `${r.asked || "Your Chinese horoscope"}: BESTION for the Atari 2600`;
  $("asked").value = r.asked || "";
  m.replaceChildren(el("div", "", { className: "inner" }, ...placemat(tell(r.code))));
  m.classList.toggle("laid", !!fresh);
  $("copied").textContent = "";
}

// ---------------------------------------------------------------- the shelf
function stock() {
  const all = box ? shelf.read(box, KEY).filter((r) => r && valid(r.code)) : [];
  $("none").hidden = all.length > 0;
  $("export").disabled = !all.length;
  $("list").replaceChildren(...all.map((r) => {
    const li = el("li"), d = el("div"), to = el("a", r.asked || about(r.code), { href: "#" + r.code });
    to.onclick = (e) => { e.preventDefault(); open(r); };
    d.append(to, el("small", (r.asked ? about(r.code) + ". " : "") + "Saved " + new Date(r.saved).toLocaleDateString()));
    const b = el("button", "Delete", { type: "button" });
    b.setAttribute("aria-label", "Delete " + (r.asked || about(r.code)));
    b.onclick = () => {
      const gone = shelf.take(box, KEY, r.id);
      if (shown && shown.id === r.id) shown.id = null;
      stock();
      if (gone) say(`Deleted: ${r.asked || about(r.code)}`, "Undo", () => { shelf.back(box, KEY, gone); if (shown && !shown.id && shown.code === r.code) shown.id = r.id; stock(); });
    };
    li.append(d, b);
    return li;
  }));
  return all;
}
function open(r) {
  shown = { ...r };
  history.pushState(null, "", "#" + r.code);
  $("notice").hidden = true;
  draw(true);
  scrollTo(0, 0);
  $("title").focus({ preventScroll: true });
}
function fromLink() {
  const t = location.hash.slice(1);
  shown = null;
  $("notice").hidden = true;
  if (/^\d+$/.test(t)) {
    if (valid(t)) shown = (box && shelf.read(box, KEY).find((r) => r.code === t)) || { id: null, code: t, asked: "" };
    else say("That link does not hold a reading this page knows. Try pointing the camera at the code again.");
  }
  draw(true);
}
$("keep").onsubmit = (e) => {
  e.preventDefault();
  try {
    shown = shelf.put(box, KEY, { ...shown, asked: $("asked").value });
    draw();
    stock();
    say("Saved on this device.");
  } catch { say("This browser will not store anything for this page, so the horoscope cannot be saved. You can still print it, or keep the link."); }
};
$("print").onclick = () => print();

// ---------------------------------------------------------------- a placemat made here
const fits = (i) => i.setCustomValidity(i.value && !real(i.value) ? `Choose a day from ${FIRST} to ${LAST}.` : "");
for (const i of ["born", "friend"].map($)) i.oninput = () => fits(i);
$("lay").onsubmit = (e) => {
  e.preventDefault();
  open({ id: null, code: link({ born: $("born").value, friend: $("friend").value || null }), asked: "" });
};

// ---------------------------------------------------------------- the archive
$("export").onclick = () => {
  const d = new Date(), day = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const to = el("a", "", { download: `bestion-horoscopes-${day}.json` });
  to.href = URL.createObjectURL(new Blob([shelf.pack(KEY, stock(), (r) => tell(r.code))], { type: "application/json" }));
  to.click();
  setTimeout(() => URL.revokeObjectURL(to.href), 10000);
};
$("import").onclick = () => $("file").click();
$("file").onchange = async () => {
  const f = $("file").files[0];
  $("file").value = "";
  if (!f) return;
  try {
    const n = shelf.merge(box, KEY, await f.text(), valid);
    stock();
    say(`${n.added} added` + (n.had ? `, ${n.had} already here` : "") + (n.bad ? `, ${n.bad} could not be read` : "") + ".");
  } catch { say("That file is not an archive from this page, or the browser will not store it. Nothing was changed."); }
};
$("copy").onclick = () => {
  const address = location.origin + location.pathname + "#" + shown.code, done = (t) => { $("copied").textContent = t; };
  if (!navigator.clipboard) return done("Copy the address at the top of the browser.");
  navigator.clipboard.writeText(address).then(() => done("Copied."), () => done("Copy the address at the top of the browser."));
};
addEventListener("hashchange", fromLink);
addEventListener("popstate", fromLink);
fromLink();
stock();
