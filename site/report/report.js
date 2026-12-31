// report.html: the digits after the # become the cartridge's reading, and readings are kept on a shelf in the browser.
import { parse, tell, link, where, figure } from "./reading.js";
import * as shelf from "./shelf.js";

const KEY = "sablon-2600-readings", $ = (id) => document.getElementById(id), SVG = "http://www.w3.org/2000/svg";
const valid = (t) => !!parse(t);
let box = null, shown = null;               // shown: { id, code, asked }
try { box = window.localStorage; } catch { /* a browser may refuse */ }

function el(tag, text, props) {             // text is always text: a question may hold anything
  const e = document.createElement(tag);
  if (text) e.textContent = text;
  return Object.assign(e, props);
}
function shape(tag, at) {
  const e = document.createElementNS(SVG, tag);
  for (const k in at) e.setAttribute(k, at[k]);
  return e;
}
function say(text, label, act) {
  const n = $("notice");
  n.replaceChildren(document.createTextNode(text));
  if (label) n.append(Object.assign(el("button", label, { type: "button" }), { onclick: () => { n.hidden = true; act(); } }));
  n.hidden = false;
}
const inside = (r) => tell(r.code).parts.map((p) => p.figure.name.replace("The ", "")).join(", ");

// ---------------------------------------------------------------- the pictures
const word = (n) => [3, 2, 1, 0].map((b) => (n >> b & 1 ? "one" : "two")).join(", ");
function dots(into, n, x, y) {              // a figure, three wide and four high
  [3, 2, 1, 0].forEach((b, r) => (n >> b & 1 ? [1] : [0, 2]).forEach((c) =>
    into.append(shape("rect", { x: x + c + 0.06, y: y + r + 0.08, width: 0.88, height: 0.8, rx: 0.12, class: `row-${r + 1}` }))));
}
function one(n) {
  const s = shape("svg", { viewBox: "0 0 3 4", role: "img", "aria-label": `Dots, from the top row down: ${word(n)}`, class: "figure" });
  dots(s, n, 0, 0);
  return s;
}
function whole(figures) {
  const s = shape("svg", { viewBox: "0.4 0 39.2 20.6", role: "img", "aria-label": "The whole chart. Along the top, from right to left: " + figures.slice(0, 8).map((n) => figure(n).name).join(", ")
    + `. Then ${figures.slice(8, 12).map((n) => figure(n).name).join(", ")}. Then ${figure(figures[12]).name} and ${figure(figures[13]).name}. At the bottom, ${figure(figures[14]).name}.` });
  figures.forEach((n, i) => {
    const { middle, level } = where(i);
    if (i > 7) {
      const a = where(2 * (i - 8)).middle, b = where(2 * (i - 8) + 1).middle;
      s.append(shape("rect", { x: b + 0.5, y: level * 5.4 - 0.85, width: a - b, height: 0.16, class: "join" }));
    }
    dots(s, n, middle - 1, level * 5.4);
  });
  return s;
}

// ---------------------------------------------------------------- the reading
const FROM = ["The figure on the right, above the Judge. Your own four figures add up to it.", "The figure on the left, above the Judge. The four that were made by stacking add up to it.",
  "The figure at the bottom. Past and Next, added.", "The Judge and your first figure, added. In the old books the first figure is whoever is asking."];
function part(p, i) {
  const s = el("section", "", { className: `pair part-${i + 1}` }), d = el("div");
  d.append(el("h2", p.place), el("h3", p.figure.name), el("p", p.says, { className: "says" }), el("p", p.figure.means), el("p", `${p.figure.latin}. ${FROM[i]}`, { className: "small" }));
  s.append(one(p.figure.number), d);
  return s;
}
function draw() {
  $("big").href = "https://sablon.retroverse.studio/" + (shown && shown.code ? "#" + shown.code : "");
  const r = shown;
  $("report").hidden = !r;
  $("howto").hidden = !!r;
  if (!r) return;
  const t = tell(r.code), [judge, right, left] = t.why;
  $("title").textContent = r.asked || "Your reading";
  document.title = `${r.asked || "Your reading"}: SABLON for the Atari 2600`;
  $("asked").value = r.asked || "";
  $("answer").textContent = t.answer;
  $("why").textContent = `By the old lists, the Judge here is ${judge}. ` + (right === left ? `Past and Next are both ${right}.`.replace("both neither", "neither") : `Past is ${right}, and Next is ${left}.`);
  $("chart").replaceChildren(whole(t.figures));
  $("parts").replaceChildren(...t.parts.map(part));
  $("sharing").hidden = $("copying").hidden = false;
  $("copied").textContent = "";
}

// ---------------------------------------------------------------- the shelf
function stock() {
  const all = box ? shelf.read(box, KEY).filter((r) => r && valid(r.code)) : [];
  $("none").hidden = all.length > 0;
  $("export").disabled = !all.length;
  $("list").replaceChildren(...all.map((r) => {
    const li = el("li"), d = el("div"), a = el("a", r.asked || inside(r), { href: "#" + r.code });
    a.onclick = (e) => { e.preventDefault(); open(r); };
    d.append(a, el("small", (r.asked ? inside(r) + ". " : "") + "Saved " + new Date(r.saved).toLocaleDateString()));
    const b = el("button", "Delete", { type: "button" });
    b.setAttribute("aria-label", "Delete " + (r.asked || inside(r)));
    b.onclick = () => {
      const gone = shelf.take(box, KEY, r.id);
      if (shown && shown.id === r.id) shown.id = null;
      stock();
      if (gone) say(`Deleted: ${r.asked || inside(r)}`, "Undo", () => { shelf.back(box, KEY, gone); if (shown && !shown.id && shown.code === r.code) shown.id = r.id; stock(); });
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
  draw();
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
  draw();
}

$("keep").onsubmit = (e) => {
  e.preventDefault();
  try {
    shown = shelf.put(box, KEY, { ...shown, asked: $("asked").value });
    draw();
    stock();
    say("Saved on this device.");
  } catch { say("This browser will not store anything for this page, so the reading cannot be saved. You can still print it, or keep the link."); }
};
$("print").onclick = () => print();

// ---------------------------------------------------------------- marks made on paper, or in real sand
["First", "Second", "Third", "Fourth"].forEach((name) => {
  const f = el("fieldset");
  f.append(el("legend", name));
  for (let r = 1; r <= 4; r++) {
    const l = el("label", `Row ${r}`), c = el("select");
    c.append(el("option", "odd", { value: 1 }), el("option", "even", { value: 0 }));
    l.append(c);
    f.append(l);
  }
  $("rows").append(f);
});
$("lay").onsubmit = (e) => {
  e.preventDefault();
  const rows = [...$("rows").querySelectorAll("select")].map((c) => +c.value);
  open({ id: null, code: link([0, 4, 8, 12].map((i) => rows.slice(i, i + 4).reduce((v, b) => v * 2 + b, 0))), asked: "" });
};

// ---------------------------------------------------------------- the archive
$("export").onclick = () => {
  const a = el("a", "", { download: `sablon-readings-${new Date().toISOString().slice(0, 10)}.json` });
  a.href = URL.createObjectURL(new Blob([shelf.pack(KEY, stock(), (r) => tell(r.code))], { type: "application/json" }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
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
  const address = location.origin + location.pathname + "#" + shown.code, tell = (t) => { $("copied").textContent = t; };
  if (!navigator.clipboard) return tell("Copy the address at the top of the browser.");
  navigator.clipboard.writeText(address).then(() => tell("Copied."), () => tell("Copy the address at the top of the browser."));
};
addEventListener("hashchange", fromLink);
addEventListener("popstate", fromLink);
fromLink();
stock();
