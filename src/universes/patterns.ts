/** Printed patterns for a world's panels and buttons, drawn as small repeating pictures.
 *  A theme takes three: "--pattern" on paper, "--pattern-soft" on pale buttons, "--pattern-hot" on bright ones. */
const tile = (w: number, h: number, body: string) => `url("data:image/svg+xml,${`<svg xmlns='http://www.w3.org/2000/svg' width='${w}' height='${h}' viewBox='0 0 ${w} ${h}'>${body}</svg>`.replace(/[#<>]/g, encodeURIComponent)}")`;
const at = (x: number, y: number, s: number, body: string) => `<g transform='translate(${x} ${y}) scale(${s})'>${body}</g>`;

const ROSE = [[0, -2.6], [2.5, -0.8], [1.5, 2.1], [-1.5, 2.1], [-2.5, -0.8]].map(([x, y]) => `<circle cx='${x}' cy='${y}' r='2.3'/>`).join("");
const CROWN = "<path d='M-8 5h16v2.5H-8zM-8 3.5-9.5-4-4.5-.5 0-7 4.5-.5 9.5-4 8 3.5z'/>";
const STAR = "<path d='M0-1 .27-.33.95-.31.43.14.59.81 0 .42-.59.81-.43.14-.95-.31-.27-.33z'/>";

/** Quilted satin: a rose on every seam and a crown in every cushion. */
export function quilt(w: number, h: number, ink: { line: string; rose: string; heart: string; crown: string }, strength: number, size = 1) {
  const all = (spots: number[][], s: number, body: string) => spots.map(([x, y]) => at(x, y, s, body)).join(""), roses = [[0, 0], [w, 0], [0, h], [w, h], [w / 2, h / 2]], crowns = [[w / 2, 0], [w / 2, h], [0, h / 2], [w, h / 2]];
  return tile(w, h, `<g opacity='${strength}'><path d='M0 0 ${w / 2} ${h / 2} 0 ${h}M${w} 0 ${w / 2} ${h / 2} ${w} ${h}' fill='none' stroke='${ink.line}' stroke-width='1.3'/><g fill='${ink.rose}'>${all(roses, 0.95 * size, ROSE)}</g><g fill='${ink.heart}'>${all(roses, 0.95 * size, "<circle r='1.5'/>")}</g><g fill='${ink.crown}'>${all(crowns, 0.62 * size, CROWN)}</g></g>`);
}

/** Tartan: broad bands both ways, bright threads, and a star where there is room for one. */
export function tartan(w: number, ink: { band: string; thread: string; line: string; star?: string }, strength: number) {
  const q = w / 48, bands = ([[0, 16, ink.band, 1], [7, 2, ink.line, 1.7], [31, 1.4, ink.thread, 1.8]] as const).map(([p, d, c, k]) => { const o = Math.min(1, strength * k); return `<g fill='${c}' fill-opacity='${o}'><rect x='${p * q}' width='${d * q}' height='${w}'/><rect y='${p * q}' height='${d * q}' width='${w}'/></g>`; }).join("");
  return tile(w, w, bands + (ink.star ? `<g fill='${ink.star}' fill-opacity='${Math.min(1, strength * 3.6)}'>${at(31.7 * q, 31.7 * q, 5.2 * q, STAR)}</g>` : ""));
}

/** Polka dots, every second row shifted by half a step. */
export function dots(w: number, color: string, strength: number, r = w * 0.17) {
  const h = w / 2; return tile(w, w, `<g fill='${color}' fill-opacity='${strength}'>${[[h / 2, h / 2], [h * 1.5, h * 1.5]].map(([x, y]) => `<circle cx='${x}' cy='${y}' r='${r}'/>`).join("")}</g>`);
}

const BAT = "<path d='M0-2 .5-2.1 1.1-3.6 1.6-1.7 2.6-1.1 4-2 5.2-3.8 7.6-4 10-2.6 9.3-.8 8.7 1 7.4 0 6.2 1.8 4.7.5 3.2 2.4 1.7 1 .7 2.4 0 1.7-.7 2.4-1.7 1-3.2 2.4-4.7.5-6.2 1.8-7.4 0-8.7 1-9.3-.8-10-2.6-7.6-4-5.2-3.8-4-2-2.6-1.1-1.6-1.7-1.1-3.6-.5-2.1z'/>";
const MOON = "<path d='M2.6-5.4A6 6 0 1 0 2.6 5.4 6.6 6.6 0 0 1 2.6-5.4z'/>";

/** Cobwebs spun in the corners of every tile, with a bat and a crescent moon caught between them. */
export function cobweb(w: number, ink: { thread: string; bat: string; moon: string }, strength: number, size = 1) {
  const r = w * 0.34, rings = [0.4, 0.7, 1].map((k) => k * r), n = 8, p = (i: number, q: number) => `${(Math.cos((i * 2 * Math.PI) / n) * q).toFixed(1)} ${(Math.sin((i * 2 * Math.PI) / n) * q).toFixed(1)}`;
  const spun = Array.from({ length: n }, (_, i) => `M0 0L${p(i, r * 1.12)}${rings.map((q) => `M${p(i, q)}Q${p(i + 0.5, q * 0.74)} ${p(i + 1, q)}`).join("")}`).join("");
  const webs = [[0, 0], [w, 0], [0, w], [w, w]].map(([x, y]) => at(x, y, 1, `<path d='${spun}'/>`)).join("");
  return tile(w, w, `<g opacity='${strength}'><g fill='none' stroke='${ink.thread}' stroke-width='1.1'>${webs}</g><g fill='${ink.bat}'>${at(w / 2, w / 2, 0.92 * size, BAT)}</g><g fill='${ink.moon}'>${at(w / 2, 1.5, 0.62 * size, MOON)}${at(0.5, w / 2, 0.45 * size, MOON)}${at(w + 0.5, w / 2, 0.45 * size, MOON)}${at(w / 2, w + 1.5, 0.62 * size, MOON)}</g></g>`);
}

/** Fish scales in overlapping rows, with a scallop shell on some of them and a pearl on others. */
export function scales(w: number, ink: { line: string; fill: string; shell: string; pearl: string }, strength: number) {
  const r = w / 2, scale = (x: number, y: number) => `<path d='M${x - r} ${y}A${r} ${r} 0 0 0 ${x + r} ${y}' fill='${ink.fill}' fill-opacity='.35' stroke='${ink.line}' stroke-width='1.3'/><path d='M${x - r * 0.62} ${y}A${r * 0.62} ${r * 0.62} 0 0 0 ${x + r * 0.62} ${y}' fill='none' stroke='${ink.line}' stroke-width='.8' stroke-opacity='.6'/>`;
  const shell = `<path fill='${ink.shell}' d='M-1.6 5.6-2.2 3.6C-6.6 2.6-8-1.4-6.6-3.4-5.8-5-4.4-4.8-4-4.6-3.6-6.4-1.6-6.8 0-5.8 1.6-6.8 3.6-6.4 4-4.6 4.4-4.8 5.8-5 6.6-3.4 8-1.4 6.6 2.6 2.2 3.6L1.6 5.6z'/><path d='M0 3.4V-4M-1 3.2-3.6-3M1 3.2 3.6-3' stroke='${ink.pearl}' stroke-width='.8' fill='none'/>`;
  const pearl = `<circle r='3' fill='${ink.pearl}' stroke='${ink.line}' stroke-width='.9'/>`, k = w / 46;
  return tile(w * 2, w, `<g opacity='${strength}'>${[[-1, 0], [0, 0], [1, 0], [2, 0], [0.5, -1], [1.5, -1], [-0.5, -1], [2.5, -1]].map(([i, j]) => scale(w * i + r, (j ? 0 : r))).join("")}${[[0, 0], [1, 0], [2, 0]].map(([i]) => scale(w * i, w)).join("")}${at(r, w * 0.72, k, shell)}${at(w * 1.5, w * 0.72, k, pearl)}${at(w, w * 0.22, k, pearl)}</g>`);
}

const RINGED = "<circle r='5.4'/><path d='M-5.3-1.2C-9.6 1.2-11.3 3.4-10 4.6-7.4 7 8-.2 10.6-3.6 11.7-5.2 9-5.7 5.1-4.7 8.8-4.9 8.6-3.8 6.6-2.4 2.2.7-6.4 4-8.4 3.3-9.4 2.9-7.6.8-5.3-1.2z'/>";

/** A star chart: orbits crossing from tile to tile, ringed planets, little moons and stars. */
export function orbits(w: number, ink: { line: string; planet: string; moon: string; star: string }, strength: number, size = 1) {
  const h = w / 2, corners = [[0, 0], [w, 0], [0, w], [w, w]], rings = (x: number, y: number) => [0.27, 0.40].map((k) => `<circle cx='${x}' cy='${y}' r='${(k * w).toFixed(1)}'/>`).join("");
  const moons = [[h + 0.27 * w * 0.8, h - 0.27 * w * 0.6, 2.2], [h - 0.40 * w * 0.6, h + 0.40 * w * 0.8, 2.8]], stars = [[h, 0, 4.4], [h, w, 4.4], [0, h, 3.4], [w, h, 3.4], [h * 0.42, h * 0.62, 2.4], [h * 1.6, h * 1.4, 2.4]];
  return tile(w, w, `<g opacity='${strength}'><g fill='none' stroke='${ink.line}' stroke-width='1.1' stroke-dasharray='5 3'>${rings(h, h)}</g><g fill='${ink.planet}'>${at(h, h, size, RINGED)}${corners.map(([x, y]) => at(x, y, 0.78 * size, RINGED)).join("")}</g><g fill='${ink.moon}'>${moons.map(([x, y, r]) => `<circle cx='${x.toFixed(1)}' cy='${y.toFixed(1)}' r='${r * size}'/>`).join("")}</g><g fill='${ink.star}'>${stars.map(([x, y, s]) => at(x, y, s * size, STAR)).join("")}</g></g>`);
}
