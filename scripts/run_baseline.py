"""Baseline on the development slice (dev seed base 7): B1, B2 and B3 of BASELINE_FIDELITY.md.

Usage: python scripts/run_baseline.py --out results/baseline/run-1
Refuses to write into an existing directory.
"""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

from famaudit import runio, steinke  # noqa: E402
from famaudit.cells import run_cell  # noqa: E402
from famaudit.search import reported_eps  # noqa: E402

DEV_SEED = 7
AUDITS = 5
CELLS = []
for k, n in enumerate((100, 1000, 10000)):
    for d in (1e-5, 1e-6):
        CELLS.append(({"id": f"B2-n{n}-d{d:g}", "mechanism": "gaussian", "params": {"mu": 0.8}, "n": n, "r": n // 5,
                       "delta": d, "rule": "score"}, k, ["gdp"]))
for k, n in enumerate((100, 1000, 10000)):
    CELLS.append(({"id": f"B3-n{n}", "mechanism": "rr", "params": {"eps": 3.2, "delta": 1e-2}, "n": n, "r": n // 5,
                   "delta": 1e-2, "rule": "score"}, 10 + k, ["four_atom"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = runio.make_run_dir(os.path.join(PKG, a.out))
    progress = os.path.join(out, "progress.jsonl")
    started = time.time()

    b1 = {"input": {"u": 3641, "r": 25000, "n": 100000, "delta": 1e-5}}
    b1["gdp"] = reported_eps("gdp", 3641, 25000, 100000, 1e-5)[0]
    b1["four_atom"] = reported_eps("four_atom", 3641, 25000, 100000, 1e-5)[0]
    b1["steinke"] = steinke.eps_lower_bound(100000, 25000, 25000 - 3641, 1e-5)
    b1["steinke_shifted"] = steinke.eps_lower_bound(100000, 25000, 25000 - 3641, 1e-5, window="shifted")
    with runio.open_new(os.path.join(out, "B1.json")) as f:
        json.dump(b1, f, indent=1)
    runio.append_progress(progress, {"done": "B1", "seconds": round(time.time() - started, 2)})

    for cell, index, fams in CELLS:
        t = time.time()
        summary, audits, per_u = run_cell(cell, DEV_SEED, index, AUDITS, fams)
        record = {"summary": summary, "audits": audits, "per_u": per_u}
        with runio.open_new(os.path.join(out, f"{cell['id']}.json")) as f:
            json.dump(record, f, indent=1)
        runio.write_receipt(os.path.join(out, f"{cell['id']}.receipt.json.gz"),
                            {"cell": cell, "seed_base": DEV_SEED, "cell_index": index, "audits": AUDITS,
                             "seconds": round(time.time() - t, 3), "result": record})
        runio.append_progress(progress, {"done": cell["id"], "seconds": round(time.time() - t, 2)})
        fam = fams[0]
        print(cell["id"], "true", round(summary["true_eps"], 4), "u", [x["u"] for x in audits],
              fam, round(summary["families"][fam]["eps_mean"], 3), "sd", round(summary["families"][fam]["eps_sd"], 3),
              "steinke", round(summary["families"]["steinke"]["eps_mean"], 3),
              "shifted", round(summary["families"]["steinke_shifted"]["eps_mean"], 3), flush=True)
    print("B1", json.dumps(b1))
    print("total seconds", round(time.time() - started, 1))


if __name__ == "__main__":
    main()
