import { FAMILY_LABEL, eps5, readings, type Cell, type Family } from "./study";

const NS = "http://www.w3.org/2000/svg";
const LEFT = 16;
const RIGHT = 16;
const TOP_BASE = 164;
const BOTTOM_BASE = 184;
const BAND = 120;

function el(name: string, attrs: Record<string, string | number>, parent: Element): SVGElement {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  parent.appendChild(node);
  return node;
}

function niceStep(span: number): number {
  for (const step of [0.1, 0.2, 0.25, 0.5, 1, 2, 2.5, 5, 10, 20]) if (span / step <= 7) return step;
  return 50;
}

export interface MirrorView {
  cell: Cell;
  below: Family;
  audit: number;
  upto: number;
}

// One stem per distinct error count u, placed at the eps each family reads from that count. Both bands share the
// same audits, so a stem's height is the same above and below; only its position changes with the family.
export function drawMirror(svg: SVGSVGElement, view: MirrorView, onPick: (u: number) => void): void {
  const { cell, below, audit, upto } = view;
  svg.replaceChildren();
  // The viewBox follows the rendered width so labels draw at their CSS pixel size on every screen.
  const textScale = parseFloat(getComputedStyle(document.documentElement).fontSize) / 16;
  const W = Math.round(Math.max(300, Math.min(900, svg.getBoundingClientRect().width / textScale || 640)));
  svg.setAttribute("viewBox", `0 0 ${W} 344`);
  const tally = new Map<number, number>();
  for (let i = 0; i < upto; i++) tally.set(cell.u[i], (tally.get(cell.u[i]) ?? 0) + 1);
  const allU = Object.keys(cell.per_u).map(Number);
  let maxEps = cell.true_eps;
  for (const u of allU) {
    const r = readings(cell, u);
    maxEps = Math.max(maxEps, r.gdp[0], r[below][0]);
  }
  const step = niceStep(maxEps * 1.08);
  const xMax = Math.ceil((maxEps * 1.08) / step) * step;
  const X = (v: number) => LEFT + (v / xMax) * (W - LEFT - RIGHT);
  const maxCount = Math.max(1, ...[...tally.values()]);
  const stemW = Math.max(1.5, Math.min(6, (W - LEFT - RIGHT) / (allU.length * 1.8)));

  for (let t = 0; t <= xMax + 1e-9; t += step) {
    const x = X(t);
    el("line", { class: "grid", x1: x, x2: x, y1: TOP_BASE - BAND, y2: BOTTOM_BASE + BAND }, svg);
    const label = el("text", { class: "tick", x, y: BOTTOM_BASE + BAND + 18, "text-anchor": t === 0 ? "start" : Math.abs(t - xMax) < 1e-9 ? "end" : "middle" }, svg);
    label.textContent = Number(t.toFixed(2)).toString();
  }
  el("line", { class: "axis", x1: LEFT, x2: W - RIGHT, y1: TOP_BASE, y2: TOP_BASE }, svg);
  el("line", { class: "axis", x1: LEFT, x2: W - RIGHT, y1: BOTTOM_BASE, y2: BOTTOM_BASE }, svg);
  const topLabel = el("text", { class: "band", x: LEFT, y: 16 }, svg);
  topLabel.textContent = `${FAMILY_LABEL.gdp}, eps read by each audit`;
  const bottomLabel = el("text", { class: "band", x: LEFT, y: BOTTOM_BASE + BAND + 34 }, svg);
  bottomLabel.textContent = `${FAMILY_LABEL[below]}, same audits`;

  const stems = el("g", {}, svg);
  for (const [u, n] of tally) {
    const r = readings(cell, u);
    const h = Math.max(1, (n / maxCount) * BAND);
    const top = r.gdp;
    const bot = r[below];
    el("rect", { class: `stem${top[1] ? " over" : ""}`, x: X(top[0]) - stemW / 2, y: TOP_BASE - h, width: stemW, height: h }, stems);
    el("rect", { class: `stem${bot[1] ? " over" : ""}`, x: X(bot[0]) - stemW / 2, y: BOTTOM_BASE, width: stemW, height: h }, stems);
    for (const [x, y] of [[X(top[0]), TOP_BASE - BAND], [X(bot[0]), BOTTOM_BASE]] as const) {
      const hit = el("rect", { class: "stem hit", x: x - 5, y, width: 10, height: BAND, opacity: 0 }, stems);
      hit.addEventListener("click", () => onPick(u));
    }
  }

  const truthX = X(cell.true_eps);
  el("line", { class: "truth", x1: truthX, x2: truthX, y1: 24, y2: BOTTOM_BASE + BAND }, svg);
  const truthLabel = el("text", { class: "truth-label", x: truthX + 6, y: 36 }, svg);
  truthLabel.textContent = `true eps ${eps5(cell.true_eps)}`;
  if (truthX > W - 140) {
    truthLabel.setAttribute("x", String(truthX - 6));
    truthLabel.setAttribute("text-anchor", "end");
  }

  if (audit < upto) {
    const u = cell.u[audit];
    const r = readings(cell, u);
    const h = Math.max(1, ((tally.get(u) ?? 1) / maxCount) * BAND);
    const xa = X(r.gdp[0]);
    const xb = X(r[below][0]);
    el("rect", { class: "pick", x: xa - stemW / 2 - 3, y: TOP_BASE - h - 3, width: stemW + 6, height: h + 3 }, svg);
    el("rect", { class: "pick", x: xb - stemW / 2 - 3, y: BOTTOM_BASE, width: stemW + 6, height: h + 3 }, svg);
    el("line", { class: "link", x1: xa, x2: xb, y1: TOP_BASE, y2: BOTTOM_BASE }, svg);
  }
}
