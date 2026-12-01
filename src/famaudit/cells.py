"""Run one cell: N independent audits of one mechanism, scored under several null families."""
import time

import numpy as np

from . import steinke
from .search import exceeds, predicted_exceedance, reported_eps
from .simulate import audit_seed, one_audit, true_pair


def run_cell(cell, base_seed, cell_index, n_audits, families, with_steinke=True, progress=None):
    mech, params = cell["mechanism"], cell["params"]
    n, r, delta, rule = int(cell["n"]), int(cell["r"]), float(cell["delta"]), cell.get("rule", "score")
    pair = true_pair(mech, params)
    true_eps = pair.eps_of_delta(delta)
    started = time.time()
    us = [one_audit(mech, params, n, r, audit_seed(base_seed, cell_index, i), rule) for i in range(n_audits)]
    sim_seconds = time.time() - started

    per_u = {}
    for u in sorted(set(us)):
        row = {}
        for fam in families:
            eps, theta, status = reported_eps(fam, u, r, n, delta)
            row[fam] = {"eps": eps, "theta": theta, "status": status, "exceeds": bool(exceeds(fam, true_eps, u, r, n, delta))}
        if with_steinke:
            v = r - u
            row["steinke"] = {"eps": steinke.eps_lower_bound(n, r, v, delta)}
            row["steinke_shifted"] = {"eps": steinke.eps_lower_bound(n, r, v, delta, window="shifted")}
        per_u[u] = row
        if progress:
            progress({"cell": cell["id"], "u": u, "done_u": len(per_u)})

    audits = [{"audit": i, "u": u} for i, u in enumerate(us)]
    summary = {"cell": cell, "true_eps": true_eps, "n_audits": n_audits, "base_seed": base_seed,
               "cell_index": cell_index, "sim_seconds": round(sim_seconds, 3),
               "bound_seconds": round(time.time() - started - sim_seconds, 3), "families": {}}
    u_arr = np.array(us)
    summary["u_mean"] = float(u_arr.mean())
    summary["u_sd"] = float(u_arr.std(ddof=1)) if n_audits > 1 else 0.0
    for fam in list(families) + (["steinke", "steinke_shifted"] if with_steinke else []):
        eps = np.array([per_u[u][fam]["eps"] for u in us])
        entry = {"eps_mean": float(eps.mean()), "eps_sd": float(eps.std(ddof=1)) if n_audits > 1 else 0.0,
                 "eps_min": float(eps.min()), "eps_max": float(eps.max())}
        if fam in families:
            ex = np.array([per_u[u][fam]["exceeds"] for u in us])
            entry["exceed_count"] = int(ex.sum())
            entry["status_counts"] = {s: int(sum(per_u[u][fam]["status"] == s for u in us)) for s in ("ok", "nothing_rejected", "ceiling")}
            if rule == "score":
                pe, uc = predicted_exceedance(pair, fam, true_eps, r, n, delta)
                entry["predicted_exceedance"] = pe
                entry["critical_u"] = uc
        summary["families"][fam] = entry
    return summary, audits, {str(k): v for k, v in per_u.items()}
