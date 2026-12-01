"""Post-run report for an evaluation run of PROTOCOL.md.

Reads the run directory the runner wrote, plus the sealed config, PROTOCOL.md and the seal: the
primary decision as `primary.json` holds it, and the secondary measures of PROTOCOL.md computed
from the runner's stored per-audit records (error counts, per-count eps and exceedance flags).
Also writes a run-level receipt (protocol command, exit line, console text, progress events,
seal hashes, output hashes). Written after the seal; it changes no sealed file.

Usage: python scripts/report_eval.py --run results/runs/eval-1
Writes <run>.report.json, <run>.report.md and <run>.receipt.json.gz; refuses to overwrite.
"""
import argparse
import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

from scipy.stats import binom  # noqa: E402

from famaudit import runio  # noqa: E402
from famaudit.stats import exact_mcnemar, wilson  # noqa: E402

CONFIG = "scripts/extension_config.json"
FAMILIES = ("gdp", "four_atom", "laplace")
BOUNDS = FAMILIES + ("steinke", "steinke_shifted")
# PROTOCOL.md, Secondary measures 4: predicted sign of mean GDP eps minus true eps, and the smallest n it applies to.
DIRECTION_PREDICTED = {"laplace": ("above", 1000), "rr": ("above", 1000), "sgm": ("below", 0)}


def holm(pvals):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adjusted, running = [1.0] * len(pvals), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvals) - rank) * pvals[i]))
        adjusted[i] = running
    return adjusted


def interval99(p, n):
    """Same definition as famaudit.analysis: central 99 percent binomial interval for the count."""
    return int(binom.ppf(0.005, n, p)), int(binom.ppf(0.995, n, p))


def ratio_stats(num, den):
    pairs = [(a, b) for a, b in zip(num, den) if a > 0 and b > 0]
    if not pairs:
        return {"both_positive": 0}
    ratios = [a / b for a, b in pairs]
    return {"both_positive": len(ratios), "mean": sum(ratios) / len(ratios), "min": min(ratios), "max": max(ratios),
            "within_1pct": sum(0.99 <= x <= 1.01 for x in ratios)}


def cell_measures(record):
    s, audits, per_u = record["summary"], record["audits"], record["per_u"]
    cell, n_aud, true_eps = s["cell"], s["n_audits"], s["true_eps"]
    rows = [per_u[str(a["u"])] for a in audits]
    out = {"id": cell["id"], "mechanism": cell["mechanism"], "n": cell["n"], "r": cell["r"], "delta": cell["delta"],
           "rule": cell.get("rule", "score"), "true_eps": true_eps, "n_audits": n_aud, "distinct_u": len(per_u),
           "u_mean": s["u_mean"], "u_sd": s["u_sd"], "sim_seconds": s["sim_seconds"], "bound_seconds": s["bound_seconds"],
           "families": {}}
    for fam in BOUNDS:
        f = s["families"][fam]
        entry = {k: f[k] for k in ("eps_mean", "eps_sd", "eps_min", "eps_max")}
        entry["mean_over_true"] = f["eps_mean"] / true_eps if true_eps > 0 else None
        if fam in FAMILIES:
            k = f["exceed_count"]
            entry.update(exceed_count=k, wilson95=list(wilson(k, n_aud)), status_counts=f["status_counts"])
            if "predicted_exceedance" in f:
                lo, hi = interval99(f["predicted_exceedance"], n_aud)
                entry.update(predicted_exceedance=f["predicted_exceedance"], critical_u=f["critical_u"],
                             predicted_99_counts=[lo, hi], simulation_agrees=lo <= k <= hi)
        out["families"][fam] = entry
    x = [bool(row["gdp"]["exceeds"]) for row in rows]
    y = [bool(row["four_atom"]["exceeds"]) for row in rows]
    only_x = sum(a and not b for a, b in zip(x, y))
    only_y = sum(b and not a for a, b in zip(x, y))
    out["mcnemar_gdp_vs_four_atom"] = {"gdp_only": only_x, "four_atom_only": only_y, "p": exact_mcnemar(only_x, only_y)}
    diff = s["families"]["gdp"]["eps_mean"] - true_eps
    observed = "above" if diff > 0 else ("below" if diff < 0 else "equal")
    pred = DIRECTION_PREDICTED.get(cell["mechanism"])
    predicted = pred[0] if pred and cell["n"] >= pred[1] else None
    out["direction_gdp"] = {"mean_minus_true": diff, "observed": observed, "predicted": predicted,
                            "matches": None if predicted is None else observed == predicted}
    out["steinke_window_max_abs_diff"] = max(abs(row["steinke"]["eps"] - row["steinke_shifted"]["eps"]) for row in rows)
    if cell["mechanism"] == "gaussian":
        st = [row["steinke"]["eps"] for row in rows]
        out["gain_decomposition"] = {
            "four_atom_over_steinke": ratio_stats([row["four_atom"]["eps"] for row in rows], st),
            "gdp_over_steinke": ratio_stats([row["gdp"]["eps"] for row in rows], st)}
    return out


def balanced_vs_score(cells):
    by_key = {(c["mechanism"], c["n"], c["rule"]): c for c in cells}
    out = []
    for mech in ("gaussian", "sgm"):
        for n in (1000, 10000):
            sc, ba = by_key.get((mech, n, "score")), by_key.get((mech, n, "balanced"))
            if not sc or not ba:
                continue
            row = {"mechanism": mech, "n": n, "score": sc["id"], "balanced": ba["id"], "families": {}}
            for fam in FAMILIES:
                row["families"][fam] = {
                    "exceed_score": sc["families"][fam]["exceed_count"], "exceed_balanced": ba["families"][fam]["exceed_count"],
                    "eps_mean_score": sc["families"][fam]["eps_mean"], "eps_mean_balanced": ba["families"][fam]["eps_mean"]}
            if mech == "gaussian":
                g = row["families"]["gdp"]
                row["prediction_balanced_gdp_exceed_not_above_score"] = g["exceed_balanced"] <= g["exceed_score"]
            out.append(row)
    return out


def protocol_command(pkg):
    text = open(os.path.join(pkg, "PROTOCOL.md")).read()
    methods = text.split("## Methods", 1)[1].split("\n## ", 1)[0]
    blocks = re.findall(r"```\n(.*?)\n```", methods, flags=re.S)
    return blocks[0].strip() if blocks else None


def run_receipt(pkg, run_dir, console_path):
    console = open(console_path).read() if os.path.exists(console_path) else None
    exit_line = re.findall(r"^exit=(\d+) at (\S+)$", console or "", flags=re.M)
    progress = [json.loads(line) for line in open(os.path.join(run_dir, "progress.jsonl"))]
    outputs = {}
    for name in sorted(os.listdir(run_dir)):
        outputs[name] = runio.sha256_file(os.path.join(run_dir, name))
    with open(os.path.join(pkg, "results", "freeze.json")) as f:
        seal = json.load(f)
    return {"protocol_command": protocol_command(pkg),
            "capture": "stdout and stderr redirected with noclobber to the console log; the calling shell echoed the 'queued' and 'exit=' lines",
            "returncode": int(exit_line[-1][0]) if exit_line else None, "ended_at": exit_line[-1][1] if exit_line else None,
            "console": console, "progress": progress, "seal_sealed_at": seal.get("sealed_at"),
            "seal_files": seal["files"], "seal_problems_now": runio.check_seal(pkg), "output_sha256": outputs}


def fmt_p(p):
    return "below 1e-300" if p == 0 else (f"{p:.2g}" if p < 0.001 else f"{p:.3f}")


def fmt_k(k, n):
    return f"{k}/{n:,}"


def render(rep):
    pr, cells = rep["primary"], rep["cells"]
    n = pr["n_audits"]
    wx, wy, cp = pr["wilson95_family"], pr["wilson95_control"], pr["clopper_pearson95_control"]
    target_met = wx[0] > 0.05
    lines = [
        f"# Evaluation run {rep['run']}: results",
        "",
        f"Run directory `{rep['run_dir']}`, written by `scripts/run_extension.py` under the seal of {rep['receipt']['seal_sealed_at']}. "
        f"Exit code {rep['receipt']['returncode']}; {len(cells)} of {rep['cells_in_config']} cells written, {rep['audits_per_cell']:,} audits each. "
        "Evidence label: actual local execution. Not yet validated: the separate validator, the clean rerun and the findings are later stages. "
        "This file is generated by `scripts/report_eval.py` from the runner's stored per-audit records (error counts, per-count eps and exceedance flags); "
        "the primary decision is copied from `primary.json`.",
        "",
        f"## Primary endpoint, cell {rep['primary_cell']}",
        "",
        f"- GDP-family exceedance: {fmt_k(pr['exceed_family'], n)} = {pr['rate_family']:.3f} (Wilson 95 percent {wx[0]:.3f} to {wx[1]:.3f}).",
        f"- Control, four-atom null: {fmt_k(pr['exceed_control'], n)} = {pr['rate_control']:.3f} (Wilson 95 percent {wy[0]:.3f} to {wy[1]:.3f}; "
        f"Clopper-Pearson 95 percent upper bound {cp[1]:.4f} against the ceiling 0.075).",
        f"- Discordant audits: GDP only {pr['discordant_family_only']}, control only {pr['discordant_control_only']}; "
        f"exact two-sided McNemar p = {fmt_p(pr['mcnemar_exact_p'])} (floor: 20 discordant audits).",
        f"- Exact binomial test of the GDP rate against 0.05, one-sided: p = {fmt_p(pr['binomial_p_family_above_nominal'])}.",
    ]
    if "predicted_rate_family" in pr:
        lo, hi = pr["predicted_99_interval_counts"]
        inside = "inside" if pr["simulation_agrees_with_prediction"] else "outside"
        lines.append(f"- Exact prediction {pr['predicted_rate_family']:.3f}; 99 percent binomial interval for the count {lo} to {hi}; "
                     f"the simulated count {pr['exceed_family']} is {inside} it.")
    ctrl = rep["primary_control_prediction"]
    if ctrl:
        lines.append(f"- Control's exact prediction {ctrl['predicted']:.3f}; 99 percent interval {ctrl['interval'][0]} to {ctrl['interval'][1]}; "
                     f"the simulated count {pr['exceed_control']} is {'inside' if ctrl['agrees'] else 'outside'} it.")
    lines += [
        f"- Numerical target, GDP Wilson lower bound above 0.05: {'met' if target_met else 'missed'} ({wx[0]:.3f}).",
        f"- Decision (`famaudit.analysis.primary_decision`): {pr['decision']}.",
        "",
        "## Exceedance per cell",
        "",
        f"Counts out of {rep['audits_per_cell']:,} audits per cell. Pred: exact prediction from Theorem 2 (score rule only). In: simulated count inside the "
        "99 percent binomial interval of the prediction. McNemar compares GDP with four-atom on the same audits; Holm adjusts across "
        f"the {len(cells)} cells. Secondary cells are descriptive.",
        "",
        "| Cell | True eps | GDP | Pred | In | Four-atom | Pred | In | Laplace | GDP only / four-atom only | McNemar p | Holm p |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for c in cells:
        f = c["families"]
        def pred(fam):
            e = f[fam]
            if "predicted_exceedance" not in e:
                return "n/a", "n/a"
            return f"{e['predicted_exceedance']:.3f}", "yes" if e["simulation_agrees"] else "no"
        pg, ig = pred("gdp")
        p4, i4 = pred("four_atom")
        mc = c["mcnemar_gdp_vs_four_atom"]
        lines.append(f"| {c['id']} | {c['true_eps']:.5f} | {f['gdp']['exceed_count']} | {pg} | {ig} | {f['four_atom']['exceed_count']} | {p4} | {i4} | "
                     f"{f['laplace']['exceed_count']} | {mc['gdp_only']} / {mc['four_atom_only']} | {fmt_p(mc['p'])} | {fmt_p(c['holm_p'])} |")
    lines += ["", "## Reported eps per cell", "",
              f"Mean (standard deviation) over {rep['audits_per_cell']:,} audits, then the mean divided by the true eps.", "",
              "| Cell | GDP | Four-atom | Laplace | Steinke et al. | Steinke et al., repository window |", "|---|---|---|---|---|---|"]
    for c in cells:
        f = c["families"]
        cellv = [f"{f[b]['eps_mean']:.4f} ({f[b]['eps_sd']:.4f}); {f[b]['mean_over_true']:.3f}" for b in BOUNDS]
        lines.append(f"| {c['id']} | " + " | ".join(cellv) + " |")
    lines += ["", "## Status counts", "",
              "Audits whose search rejected nothing (eps 0) or hit the top of the search range (ceiling), per family.", "",
              "| Cell | GDP nothing / ceiling | Four-atom nothing / ceiling | Laplace nothing / ceiling |", "|---|---|---|---|"]
    for c in cells:
        f = c["families"]
        sc = [f"{f[fam]['status_counts']['nothing_rejected']} / {f[fam]['status_counts']['ceiling']}" for fam in FAMILIES]
        lines.append(f"| {c['id']} | " + " | ".join(sc) + " |")
    lines += ["", "## Gain decomposition, Gaussian mechanism", "",
              "Per-audit ratios over Steinke et al. (published listing), on audits where both bounds are positive. "
              "Prediction: four-atom over Steinke et al. within 1 percent of 1 at every n.", "",
              "| Cell | Audits with both positive | Four-atom / Steinke: mean, min, max | Within 1 percent | GDP / Steinke: mean, min, max |",
              "|---|---|---|---|---|"]
    for c in cells:
        g = c.get("gain_decomposition")
        if not g:
            continue
        a, b = g["four_atom_over_steinke"], g["gdp_over_steinke"]
        if a["both_positive"] == 0:
            lines.append(f"| {c['id']} | 0 | n/a | n/a | n/a |")
            continue
        gd = f"{b['mean']:.4f}, {b['min']:.4f}, {b['max']:.4f}" if b["both_positive"] else "n/a"
        lines.append(f"| {c['id']} | {a['both_positive']} | {a['mean']:.4f}, {a['min']:.4f}, {a['max']:.4f} | "
                     f"{a['within_1pct']}/{a['both_positive']} | {gd} |")
    lines += ["", "## Direction of the GDP mean", "",
              "Sign of the mean GDP eps minus the true eps. Predictions: above for Laplace and both randomized-response mechanisms "
              "from n = 1,000; below for the sub-sampled Gaussian at every n; none for the Gaussian mechanism.", "",
              "| Cell | Mean minus true eps | Observed | Predicted | Matches |", "|---|---|---|---|---|"]
    for c in cells:
        d = c["direction_gdp"]
        lines.append(f"| {c['id']} | {d['mean_minus_true']:+.4f} | {d['observed']} | {d['predicted'] or 'none'} | "
                     f"{'n/a' if d['matches'] is None else ('yes' if d['matches'] else 'no')} |")
    lines += ["", "## Balanced rule against score rule", "",
              f"Exceedance counts out of {rep['audits_per_cell']:,} and mean eps. Prediction: for the GDP family on the Gaussian mechanism, the balanced rule "
              "exceeds no more often than the score rule.", "",
              "| Mechanism, n | Family | Exceed, score | Exceed, balanced | Mean eps, score | Mean eps, balanced |", "|---|---|---|---|---|---|"]
    for row in rep["balanced_vs_score"]:
        for fam in FAMILIES:
            e = row["families"][fam]
            lines.append(f"| {row['mechanism']}, {row['n']:,} | {fam} | {e['exceed_score']} | {e['exceed_balanced']} | "
                         f"{e['eps_mean_score']:.4f} | {e['eps_mean_balanced']:.4f} |")
        if "prediction_balanced_gdp_exceed_not_above_score" in row:
            ok = row["prediction_balanced_gdp_exceed_not_above_score"]
            lines.append(f"| {row['mechanism']}, {row['n']:,} | prediction | {'holds' if ok else 'fails'} | | | |")
    lines += ["", "## Steinke et al. window difference", "",
              "Largest absolute difference in eps between the published listing and the repository window, per cell.", "",
              "| Cell | Largest difference |", "|---|---|"]
    for c in cells:
        lines.append(f"| {c['id']} | {c['steinke_window_max_abs_diff']:.2e} |")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    a = ap.parse_args(argv)
    run_dir = os.path.join(PKG, a.run)
    base = run_dir.rstrip("/")
    with open(os.path.join(PKG, CONFIG)) as f:
        cfg = json.load(f)
    cells, records = [], {}
    for cell in cfg["cells"]:
        path = os.path.join(run_dir, f"{cell['id']}.json")
        if os.path.exists(path):
            with open(path) as f:
                records[cell["id"]] = json.load(f)
            cells.append(cell_measures(records[cell["id"]]))
    for c, p in zip(cells, holm([c["mcnemar_gdp_vs_four_atom"]["p"] for c in cells])):
        c["holm_p"] = p
    with open(os.path.join(run_dir, "primary.json")) as f:
        primary = json.load(f)
    pc = cfg["primary"]["cell"]
    ctrl_entry = next((c["families"][cfg["primary"]["control"]] for c in cells if c["id"] == pc), None)
    ctrl_pred = None
    if ctrl_entry and "predicted_exceedance" in ctrl_entry:
        ctrl_pred = {"predicted": ctrl_entry["predicted_exceedance"], "interval": ctrl_entry["predicted_99_counts"],
                     "agrees": ctrl_entry["simulation_agrees"]}
    receipt = run_receipt(PKG, run_dir, base + ".console.log")
    rep = {"run": os.path.basename(base), "run_dir": a.run, "cells_in_config": len(cfg["cells"]),
           "audits_per_cell": cfg["audits_per_cell"], "primary_cell": pc, "primary": primary,
           "primary_control_prediction": ctrl_pred, "primary_target_met": primary["wilson95_family"][0] > 0.05,
           "cells": cells, "balanced_vs_score": balanced_vs_score(cells),
           "receipt": {k: receipt[k] for k in ("returncode", "ended_at", "seal_sealed_at", "seal_problems_now")}}
    runio.write_receipt(base + ".receipt.json.gz", receipt)
    with runio.open_new(base + ".report.json") as f:
        json.dump(rep, f, indent=1)
    with runio.open_new(base + ".report.md") as f:
        f.write(render(rep))
    print(f"primary: {primary['decision']}; target {'met' if rep['primary_target_met'] else 'missed'}; cells {len(cells)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
