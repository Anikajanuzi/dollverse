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
