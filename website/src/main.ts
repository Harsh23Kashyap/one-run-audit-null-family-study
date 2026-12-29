import "./base.css";
import "./styles.css";
import { loadData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { drawMirror } from "./mirror";
import { FAMILIES, FAMILY_LABEL, FAMILY_NAME, asStudy, claimIds, count, deltaText, eps3, eps5, keepExponents, readings, settingLabel, type Cell, type Family, type Study } from "./study";

const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#app");
const evidence = $("#evidence");
const settingSel = $<HTMLSelectElement>("#setting");
const auditInput = $<HTMLInputElement>("#audit");
const prevBtn = $<HTMLButtonElement>("#prev");
const nextBtn = $<HTMLButtonElement>("#next");
const playBtn = $<HTMLButtonElement>("#play");
const pauseBtn = $<HTMLButtonElement>("#pause");
const resetBtn = $<HTMLButtonElement>("#reset");
const playState = $("#playstate");
const svg = $<SVGSVGElement>("#mirror");

const PREFS_KEY = "one-run-audit-study:prefs";
const BATCHES = 40;

interface State { cell: Cell; audit: number; below: Family; upto: number }
let study: Study | null = null;
let state: State | null = null;
let playback: Playback | null = null;
let wired = false;

// Side by side (above 1024 px) these two disclosures start open, so the halves end near each other.
// Stacked, they start closed, which keeps the page short at large text sizes.
if (window.matchMedia("(max-width: 1024px)").matches) {
  document.querySelectorAll<HTMLDetailsElement>("details[data-open-wide]").forEach((d) => (d.open = false));
}

function setControlsEnabled(on: boolean): void {
  for (const c of [settingSel, auditInput, prevBtn, nextBtn, playBtn, resetBtn]) c.disabled = !on;
  document.querySelectorAll<HTMLInputElement>('input[name="below"]').forEach((r) => (r.disabled = !on));
}

function overText(n: number, of: number): string {
  return `${count(n)} of ${count(of)}`;
}

function renderLegend(s: State): void {
  const tallyOver = (fam: Family) => s.cell.u.slice(0, s.upto).filter((u) => readings(s.cell, u)[fam][1]).length;
  const of = s.upto;
  const part = (fam: Family) => {
    const n = tallyOver(fam);
    return `<span>${FAMILY_LABEL[fam]}: <span class="figure">${count(n)}</span> of ${count(of)} above the true eps</span>`;
  };
  $("#legend").innerHTML = part("gdp") + part(s.below);
}

function renderSummary(s: State): void {
  const c = s.cell;
  const u = c.u[s.audit];
  const fam = c.families;
  const scope = s.upto < c.n_audits ? `Replay at ${count(s.upto)} of ${count(c.n_audits)} audits. ` : "";
  $("#mirror-summary").textContent =
    `${scope}Out of ${count(c.n_audits)} audits in this setting, the ${FAMILY_NAME.gdp} read above the true eps ${eps5(c.true_eps)} in ${count(fam.gdp.exceed_count)} and the ${FAMILY_NAME[s.below]} in ${count(fam[s.below].exceed_count)}. ` +
    (s.audit < s.upto
      ? `The outlined stems are audit ${count(s.audit + 1)}, which got ${count(u)} of ${count(c.r)} released guesses wrong.`
      : `The replay has not reached selected audit ${count(s.audit + 1)} yet. Its table still shows its saved readings: ${count(u)} of ${count(c.r)} released guesses were wrong.`);
}

function renderEvidence(s: State): void {
  const c = s.cell;
  const u = c.u[s.audit];
  const r = readings(c, u);
  $("#case-line").innerHTML =
    `Audit <span class="figure">${count(s.audit + 1)}</span> of ${count(c.n_audits)} (record index ${s.audit}) in ${keepExponents(settingLabel(c, study!.primary_cell))}. ` +
    `Released guesses r = <span class="figure">${count(c.r)}</span>; wrong guesses u = <span class="figure">${count(u)}</span>.`;
  const rows = FAMILIES.map((fam) => {
    const [eps, over, st] = r[fam];
    const verdict = over ? `<span class="over">above the true eps</span>` : "at or below the true eps";
    const statusText = st === "ok" ? "null rejected" : "none rejected, eps 0";
    return `<tr role="row"><th scope="row" role="rowheader">${FAMILY_LABEL[fam]}</th><td role="cell" class="num${over ? " over" : ""}">${eps3(eps)}</td><td role="cell">${verdict}</td><td role="cell">${statusText}</td></tr>`;
  });
  rows.push(`<tr role="row" class="ref"><th scope="row" role="rowheader">${FAMILY_LABEL.steinke}</th><td role="cell" class="num">${eps3(r.steinke)}</td><td role="cell">reference bound, not part of the exceedance test</td><td role="cell">no family searched</td></tr>`);
  rows.push(`<tr role="row" class="truth"><th scope="row" role="rowheader">True eps</th><td role="cell" class="num">${eps5(c.true_eps)}</td><td role="cell">at delta = ${keepExponents(deltaText(c.delta))}</td><td role="cell"></td></tr>`);
  $("#readings-body").innerHTML = rows.join("");
  $("#setting-counts").innerHTML = FAMILIES.map((fam) => {
    const f = c.families[fam];
    const pred = f.predicted_exceedance === null ? "no exact prediction for this rule" : `Theorem 2 predicted ${eps3(f.predicted_exceedance)}` + (f.predicted_99_counts ? `, 99 percent interval ${count(f.predicted_99_counts[0])} to ${count(f.predicted_99_counts[1])}` : "");
    return `<li><span>${FAMILY_LABEL[fam]} above the true eps<br><span class="help">${pred}</span></span><span class="figure">${overText(f.exceed_count, c.n_audits)}</span></li>`;
  }).join("");
  const crit = FAMILIES.filter((fam) => c.families[fam].critical_u !== null).map((fam) => {
    const k = c.families[fam].critical_u!;
    return k < 0 ? `never for the ${FAMILY_NAME[fam]}` : `u at most ${count(k)} for the ${FAMILY_NAME[fam]}`;
  });
  $("#critical-line").textContent = crit.length ? `A reading is above the true eps exactly when the error count is small enough: ${crit.join("; ")}.` : "The balanced rule has no exact prediction, so no critical error count is stored for it.";
}

function render(): void {
  if (!state || !study) return;
  const s = state;
  drawMirror(svg, s, pickU);
  renderLegend(s);
  renderSummary(s);
  renderEvidence(s);
  auditInput.value = String(s.audit + 1);
  auditInput.removeAttribute("aria-invalid");
  $("#audit-help").textContent = `1 to ${count(s.cell.n_audits)}`;
  prevBtn.disabled = s.audit === 0;
  nextBtn.disabled = s.audit === s.cell.n_audits - 1;
}

function save(): void {
  if (state) writePrefs(PREFS_KEY, { cell: state.cell.id, audit: state.audit, below: state.below });
}

function select(cellId: string, audit: number, below?: Family): void {
  if (!study) return;
  const cell = study.cells.find((c) => c.id === cellId) ?? study.cells.find((c) => c.id === study!.primary_cell)!;
  const a = Number.isInteger(audit) && audit >= 0 && audit < cell.n_audits ? audit : 0;
  state = { cell, audit: a, below: below ?? state?.below ?? "four_atom", upto: cell.n_audits };
  playback?.pause();
  settingSel.value = cell.id;
  document.querySelectorAll<HTMLInputElement>('input[name="below"]').forEach((r) => (r.checked = r.value === state!.below));
  render();
  save();
}

function pickU(u: number): void {
  if (!state) return;
  const idx = state.cell.u.indexOf(u);
  if (idx >= 0) select(state.cell.id, idx);
}

function exportRecord(): void {
  if (!state || !study) return;
  const c = state.cell;
  const u = c.u[state.audit];
  const r = readings(c, u);
  const fams = Object.fromEntries(FAMILIES.map((f) => [f, { eps: r[f][0], exceeds: r[f][1], status: r[f][2] }]));
  downloadJson(`audit-record-${c.id}-audit-${state.audit + 1}.json`, {
    kind: "one-run audit record",
    case: { cell: c.id, audit: state.audit, u, n: c.n, r: c.r, delta: c.delta, rule: c.rule, mechanism: c.mechanism, params: c.params, true_eps: c.true_eps },
    readings: { ...fams, steinke: { eps: r.steinke } },
    setting_counts: { n_audits: c.n_audits, ...Object.fromEntries(FAMILIES.map((f) => [f, c.families[f].exceed_count])) },
    compare: { above: "gdp", below: state.below },
    source: { run: study.run, record: c.source, record_sha256: c.source_sha256, validation: study.validation.file, validation_sha256: study.validation.sha256 },
  }, study, claimIds(c, state.audit, study));
}

function setPlayState(s: "ready" | "playing" | "paused" | "done"): void {
  $("#legend").setAttribute("aria-live", s === "playing" ? "off" : "polite");
  playState.textContent = s;
  playBtn.disabled = s === "playing";
  pauseBtn.disabled = s !== "playing";
}

function wire(): void {
  if (wired) return;
  wired = true;
  settingSel.addEventListener("change", () => select(settingSel.value, state?.audit ?? 0));
  const commitAudit = () => {
    if (!state) return;
    const v = Number(auditInput.value);
    if (!Number.isInteger(v) || v < 1 || v > state.cell.n_audits) {
      auditInput.setAttribute("aria-invalid", "true");
      $("#audit-help").textContent = `Enter a whole number from 1 to ${count(state.cell.n_audits)}; audit ${count(state.audit + 1)} is still selected`;
      return;
    }
    select(state.cell.id, v - 1);
  };
  auditInput.addEventListener("change", commitAudit);
  auditInput.addEventListener("keydown", (e) => { if (e.key === "Enter") commitAudit(); });
  prevBtn.addEventListener("click", () => state && select(state.cell.id, state.audit - 1));
  nextBtn.addEventListener("click", () => state && select(state.cell.id, state.audit + 1));
  document.querySelectorAll<HTMLInputElement>('input[name="below"]').forEach((r) =>
    r.addEventListener("change", () => state && r.checked && select(state.cell.id, state.audit, r.value as Family)));
  $("#export").addEventListener("click", exportRecord);
  $("#inspect-saved").addEventListener("click", (e) => {
    e.preventDefault();
    if (!study) return;
    select(study.saved_example.cell, study.saved_example.audit, "four_atom");
    evidence.scrollIntoView({ block: "start", behavior: reducedMotion.matches ? "auto" : "smooth" });
    $("#evidence-title").focus({ preventScroll: true });
  });
  playback = new Playback(BATCHES, 150, (i) => {
    if (!state) return;
    state.upto = Math.min(state.cell.n_audits, Math.round(((i + 1) * state.cell.n_audits) / BATCHES));
    drawMirror(svg, state, pickU);
    renderLegend(state);
    renderSummary(state);
  }, (s) => setPlayState(s));
  playBtn.addEventListener("click", () => {
    if (!playback || !state) return;
    if (state.upto >= state.cell.n_audits) playback.jump(0);
    playback.play();
  });
  pauseBtn.addEventListener("click", () => playback?.pause());
  resetBtn.addEventListener("click", () => {
    playback?.pause();
    playback?.jump(BATCHES - 1);
    setPlayState("ready");
  });
  const syncMotion = () => {
    $("#replay").hidden = reducedMotion.matches;
    if (reducedMotion.matches) {
      playback?.pause();
      playback?.jump(BATCHES - 1);
      setPlayState("ready");
    }
  };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  document.addEventListener("focusin", (event) => {
    if (event.target instanceof Element && !event.target.closest("#replay")) playback?.pause();
  });
  new IntersectionObserver((entries) => {
    if (!entries[0].isIntersecting) playback?.pause();
  }, { threshold: 0.05 }).observe(svg);
}

async function start(): Promise<void> {
  app.hidden = false;
  status.classList.remove("done");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  $(".comparison-counts").hidden = true;
  $("#comparison-context").textContent = "Loading the primary simulated setting";
  setControlsEnabled(false);
  try {
    study = asStudy(await loadData());
    // Keep the headline on the frozen primary cohort when the inspector changes setting.
    const primary = study.cells.find((c) => c.id === study!.primary_cell)!;
    $("#primary-gdp").textContent = overText(primary.families.gdp.exceed_count, primary.n_audits);
    $("#primary-control").textContent = overText(primary.families.four_atom.exceed_count, primary.n_audits);
    $("#comparison-context").textContent = `Primary setting: ${count(primary.n_audits)} simulated Laplace audits; true eps ${eps5(primary.true_eps)}, delta ${deltaText(primary.delta)}, 95 percent confidence.`;
    for (const c of study.cells) settingSel.add(new Option(settingLabel(c, study.primary_cell), c.id));
    $(".comparison-counts").hidden = false;
    wire();
    const prefs = readPrefs<{ cell?: unknown; audit?: unknown; below?: unknown }>(PREFS_KEY, {});
    const below = prefs.below === "laplace" || prefs.below === "four_atom" ? prefs.below : "four_atom";
    const cellId = typeof prefs.cell === "string" ? prefs.cell : study.saved_example.cell;
    const audit = typeof prefs.audit === "number" ? prefs.audit : study.saved_example.audit;
    setControlsEnabled(true);
    select(cellId, audit, below);
    setPlayState("ready");
    evidence.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("done");
  } catch {
    study = null;
    $("#comparison-context").textContent = "Primary summary unavailable. The fixed study claims below remain available; Retry reloads the saved data.";
    settingSel.replaceChildren();
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    app.hidden = true;
    evidence.hidden = true;
    errorBox.hidden = false;
  }
}

let resizeTimer: number | undefined;
window.addEventListener("resize", () => {
  window.clearTimeout(resizeTimer);
  resizeTimer = window.setTimeout(() => { if (state) drawMirror(svg, state, pickU); }, 150);
});
new ResizeObserver(() => {
  if (state) drawMirror(svg, state, pickU);
}).observe($(".mirror-wrap"));
$("#retry").addEventListener("click", () => void start());
void start();
