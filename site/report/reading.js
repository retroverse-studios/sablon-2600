// A reading from its 11 digits. The cartridge's QR code carries the same (src/qr.inc, tools/qr.py): three by
// chance, and the first four figures, 00 to 15. A figure's number has a bit for each row, the top one the highest,
// and 1 for one dot. Each digit after the third has the scrambled one before it and the one three before added, less
// the tens. That keeps a link from being read at a glance. It is not a lock: whoever has the link can open it.
import D from "./data.js";

const ten = (v) => ((v % 10) + 10) % 10;
export function link(four, key = [0, 0, 0].map(() => Math.floor(Math.random() * 10))) {
  const out = [...key];
  for (const v of four.flatMap((n) => [Math.floor(n / 10), n % 10])) out.push(ten(v + out.at(-1) + out.at(-3)));
  return out.join("");
}

// the four figures, or null if no cartridge could have made them
export function parse(t) {
  if (typeof t !== "string" || !/^\d{11}$/.test(t)) return null;
  const c = [...t].map(Number), p = c.slice(3).map((v, i) => ten(v - c[i + 2] - c[i]));
  const four = [0, 2, 4, 6].map((i) => p[i] * 10 + p[i + 1]);
  return four.every((n) => n < 16) ? four : null;
}

// All fifteen: the four, the four made by stacking their rows, and then each pair added. Adding two rows of dots
// leaves one dot if the number is odd, which is what ^ does.
export function chart(four) {
  const f = [...four];
  for (let r = 0; r < 4; r++) f.push(four.reduce((v, m) => v * 2 + ((m >> (3 - r)) & 1), 0));
  for (let i = 0; i < 14; i += 2) f.push(f[i] ^ f[i + 1]);
  return f;
}

export const figure = (n) => ({ number: n, name: D.names[n], latin: D.latin[n], means: D.means[n] });
const PLACES = ["Past", "Next", "The Judge", "You"], KIND = ["bad", "neither good nor bad", "good"];

// What it says: { figures, parts: [{ place, figure, says }], answer, why }
export function tell(t) {
  const figures = chart(parse(t)), [right, left, judge] = figures.slice(12), four = [right, left, judge, judge ^ figures[0]];
  const both = D.good[right] + D.good[left], w = both < 2 ? 0 : both > 2 ? 2 : 1;
  return { figures, parts: four.map((n, i) => ({ place: PLACES[i], figure: figure(n), says: D.says[i][n] })), answer: D.answers[D.good[judge]][w],
    why: [KIND[D.good[judge]], KIND[D.good[right]], KIND[D.good[left]]] };
}
export const where = (i) => ({ middle: D.middle[i], level: D.level[i] });
