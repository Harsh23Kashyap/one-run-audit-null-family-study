"""Discriminating-power check on the development slice (dev seed base 7, cell indices 100 and up).

Usage: python scripts/dev_power_check.py --out results/dev/power-1
"""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

from scipy.stats import binom  # noqa: E402

from famaudit import runio  # noqa: E402
from famaudit.analysis import primary_decision  # noqa: E402
from famaudit.cells import run_cell  # noqa: E402
from famaudit.stats import wilson  # noqa: E402

DEV_SEED = 7
FAMS = ["gdp", "four_atom", "laplace"]


def mde_above(n, p0=0.05, alpha=0.05, power=0.8):
    """Smallest true rate a one-sided exact binomial test against p0 detects with the given power."""
    k_crit = int(binom.isf(alpha, n, p0)) + 1
    p = p0
    while binom.sf(k_crit - 1, n, p) < power:
        p += 0.0005
    return round(p, 4), k_crit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = runio.make_run_dir(os.path.join(PKG, a.out))
    report = {}
    jobs = [
        ("primary-dev", {"id": "dev-laplace0.8-n1000", "mechanism": "laplace", "params": {"m": 0.8}, "n": 1000, "r": 200, "delta": 1e-5}, 100, 200),
        ("rr-dev", {"id": "dev-rr3.2-d1e-2-n1000", "mechanism": "rr", "params": {"eps": 3.2, "delta": 1e-2}, "n": 1000, "r": 200, "delta": 1e-2}, 101, 200),
        ("ordering-dev", {"id": "dev-gauss1-n10000", "mechanism": "gaussian", "params": {"mu": 1.0}, "n": 10000, "r": 2000, "delta": 1e-5}, 102, 20),
        ("timing-dev", {"id": "dev-laplace0.8-n100000", "mechanism": "laplace", "params": {"m": 0.8}, "n": 100000, "r": 20000, "delta": 1e-5}, 103, 10),
    ]
    for name, cell, index, audits in jobs:
        t = time.time()
        summary, aud, per_u = run_cell(cell, DEV_SEED, index, audits, FAMS)
        entry = {"summary": summary, "seconds": round(time.time() - t, 2), "unique_u": len(per_u)}
        if name in ("primary-dev", "rr-dev"):
            entry["decision"] = primary_decision(aud, per_u, "gdp", "four_atom", summary["families"]["gdp"]["predicted_exceedance"])
        if name == "ordering-dev":
            g = [per_u[str(x["u"])]["gdp"]["eps"] for x in aud]
            s = [per_u[str(x["u"])]["steinke"]["eps"] for x in aud]
            f4 = [per_u[str(x["u"])]["four_atom"]["eps"] for x in aud]
            entry["gdp_above_steinke"] = sum(x > y for x, y in zip(g, s))
            entry["four_atom_over_steinke"] = [round(x / y, 4) for x, y in zip(f4, s)]
        report[name] = entry
        runio.write_receipt(os.path.join(out, f"{name}.receipt.json.gz"), {"cell": cell, "seed_base": DEV_SEED, "cell_index": index,
                                                                         "audits": audits, "result": {"summary": summary, "audits": aud, "per_u": per_u}})
        print(name, json.dumps({k: v for k, v in entry.items() if k != "summary"})[:900], flush=True)
        print("  families", json.dumps(summary["families"])[:1200], flush=True)
    res = {}
    for n_audits in (200, 1000):
        res[n_audits] = {"mde_above_5pct": mde_above(n_audits),
                         "wilson_halfwidth_at_0.87": round((wilson(870, 1000)[1] - wilson(870, 1000)[0]) / 2, 4) if n_audits == 1000 else None}
    report["resolution"] = res
    with runio.open_new(os.path.join(out, "report.json")) as f:
        json.dump(report, f, indent=1)
    print("resolution", json.dumps(res))


if __name__ == "__main__":
    main()
