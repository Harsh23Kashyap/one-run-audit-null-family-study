import type { StudyData } from "./data";

export type Family = "gdp" | "four_atom" | "laplace";
export const FAMILIES: Family[] = ["gdp", "laplace", "four_atom"];
export const FAMILY_LABEL: Record<Family | "steinke", string> = {
  gdp: "GDP family",
  laplace: "Laplace family",
  four_atom: "Family-free null",
  steinke: "Steinke et al.",
};

type Reading = [number, boolean, string];
export interface Cell {
  id: string;
  mechanism: string;
  params: Record<string, number>;
  n: number;
  r: number;
  delta: number;
  rule: string;
  true_eps: number;
  n_audits: number;
  base_seed: number;
  cell_index: number;
  source: string;
  source_sha256: string;
  u: number[];
  per_u: Record<string, Record<Family, Reading> & { steinke: number }>;
  families: Record<Family, { exceed_count: number; critical_u: number | null; predicted_exceedance: number | null; predicted_99_counts: [number, number] | null; mean_over_true: number }>;
}

export interface Study extends StudyData {
  run: string;
  primary_cell: string;
  saved_example: { cell: string; audit: number; claim: string };
  validation: { file: string; passed: boolean; sha256: string };
  rerun: { file: string; matched: boolean };
  cells: Cell[];
}

export function asStudy(data: StudyData): Study {
  const s = data as Study;
  if (!Array.isArray(s.cells) || s.cells.length === 0 || !s.saved_example) throw new Error("unexpected data shape");
  return s;
}

const MECHANISM: Record<string, string> = { laplace: "Laplace", gauss: "Gaussian", gaussian: "Gaussian", rr: "Randomized response", sgm: "Sub-sampled Gaussian" };
const PARAM: Record<string, string> = { m: "shift", mu: "mu", q: "q", eps: "eps", delta: "delta" };

export const FAMILY_NAME: Record<Family, string> = { gdp: "GDP family", laplace: "Laplace family", four_atom: "family-free null" };

export const count = (v: number): string => v.toLocaleString("en-US");
export const eps3 = (v: number): string => v.toFixed(3);
export const eps5 = (v: number): string => v.toFixed(5);

export function deltaText(v: number): string {
  const [m, e] = v.toExponential().split("e");
  return `${m === "1" ? "1" : m}e${Number(e)}`;
}

// The setting and delta text goes into innerHTML; exponents such as 1e-5 are kept on one line.
export const keepExponents = (text: string): string => text.replace(/\d+(?:\.\d+)?e-\d+/g, (m) => `<span class="nb">${m}</span>`);

export function settingLabel(cell: Cell, primary: string): string {
  const params = Object.entries(cell.params).map(([k, v]) => `${PARAM[k] ?? k} ${k === "delta" ? deltaText(v) : v}`).join(", ");
  const rule = cell.rule === "balanced" ? ", balanced rule" : "";
  const tag = cell.id === primary ? " (primary)" : "";
  return `${MECHANISM[cell.mechanism] ?? cell.mechanism} ${params}, n = ${count(cell.n)}, delta = ${deltaText(cell.delta)}${rule}${tag}`;
}

export function readings(cell: Cell, u: number) {
  return cell.per_u[String(u)];
}

export function claimIds(cell: Cell, audit: number, study: Study): string[] {
  const ids = ["C14", "C15", "C16", "C19"];
  if (cell.id === study.primary_cell) ids.push("C1", "C2", "C3", "C4");
  if (cell.id === study.saved_example.cell && audit === study.saved_example.audit) ids.push(study.saved_example.claim);
  if (cell.rule === "balanced") ids.push("C12");
  else if (cell.mechanism.startsWith("gauss")) ids.push("C6", "C9");
  else if (cell.mechanism === "rr") ids.push("C7", "C10");
  else if (cell.mechanism === "sgm") ids.push("C8");
  return ids.sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
}
