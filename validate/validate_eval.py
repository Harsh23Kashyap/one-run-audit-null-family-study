"""Separate validator for an evaluation run of PROTOCOL.md (section "Validation scope").

Written from the raw run outputs, PROTOCOL.md and the paper's Theorem 2 and Appendix A only.
It imports nothing from src/ or scripts/. The numerics differ from the producer's on purpose:
every pair is built from densities on a grid and ordered by sorting, every integral uses the
trapezoid rule, and every true eps and every family conversion comes from a numerical
hockey-stick integral instead of a closed form.

Usage:
  python validate/validate_eval.py --run results/runs/eval-1 --out results/eval-1-validation.json
  python validate/validate_eval.py --run results/runs/eval-1 --no-corruption   (checks only, print)
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import sys
import time

import numpy as np
from scipy import special, stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = "scripts/extension_config.json"
ALPHA = 0.05
DEV_BASES = (7, 99)
FAMILIES = ("gdp", "four_atom", "laplace")
ALL_FAMILIES = FAMILIES + ("steinke", "steinke_shifted")
Z95 = 1.959963984540054
# Tolerances were fixed before the first comparison with stored values.
TOL = {"true_eps": 1e-5, "predicted": 1e-6, "conversion_delta_rel": 1e-5, "p_at_stored_theta": 1e-5,
       "ambiguous_p": 1e-7, "stat": 1e-9, "interval": 1e-9}
K_SD = 14
W_NODES = 4001
GRID_H = 2e-4
LOG2PI = math.log(2.0 * math.pi)


# Pairs on a grid. A pair is (log p, log q, y range, kink points).

def gauss_logpdf(shift=0.0):
    return lambda y: -0.5 * (y - shift) ** 2 - 0.5 * LOG2PI


def laplace_logpdf(shift=0.0):
    return lambda y: -np.abs(y - shift) - math.log(2.0)


def sgm_logq(mu, q):
    a, b = math.log1p(-q), math.log(q)
    return lambda y: np.logaddexp(a + gauss_logpdf()(y), b + gauss_logpdf(mu)(y))


def pair(kind, theta, extra=None):
    """Return (logp, logq, lo, hi, kinks) for a family or mechanism pair."""
    if kind == "gauss":
        return gauss_logpdf(), gauss_logpdf(theta), theta / 2 - 40.0, theta / 2 + 40.0, ()
    if kind == "laplace":
        return laplace_logpdf(), laplace_logpdf(theta), theta / 2 - 62.0, theta / 2 + 62.0, (0.0, theta)
    if kind == "sgm":
        return gauss_logpdf(), sgm_logq(theta, extra), -40.0, theta + 40.0, ()
    raise ValueError(kind)


def grid_profile(kind, theta, extra=None, h=GRID_H):
    """Quantile w of the score |log q/p| under the mixture (p+q)/2, and gammabar(w), the mean error
    of the likelihood-ratio guess above w (paper, Lemma 4). Trapezoid weights on a uniform grid."""
    logp, logq, lo, hi, kinks = pair(kind, theta, extra)
    y = np.arange(lo, hi + h / 2, h)
    if kinks:
        y = np.unique(np.concatenate([y, np.array(kinks, dtype=float)]))
    lp, lq = logp(y), logq(y)
    d = np.diff(y)
    wts = np.empty_like(y)
    wts[0], wts[-1] = d[0] / 2, d[-1] / 2
    wts[1:-1] = (d[:-1] + d[1:]) / 2
    mix = 0.5 * (np.exp(lp) + np.exp(lq)) * wts
    keep = mix > 0
    score = np.abs(lq - lp)[keep]
    mix = mix[keep]
    with np.errstate(over="ignore"):
        err = 1.0 / (1.0 + np.exp(score))
    order = np.argsort(score, kind="stable")
    m_s, e_s = mix[order], err[order] * mix[order]
    total = m_s.sum()
    tail = np.cumsum(m_s[::-1])[::-1] / total
    gtail = np.cumsum(e_s[::-1])[::-1] / total
    w = 1.0 - tail
    gbar = gtail / tail
    return lambda wq: np.interp(wq, w, gbar)


def atoms_profile(atoms):
    """gammabar(w) for a discrete pair given as [(p_atom, q_atom), ...], ties spread uniformly."""
    rows = []
    for pa, qa in atoms:
        mass = 0.5 * (pa + qa)
        if mass <= 0:
            continue
        score = math.inf if min(pa, qa) == 0 else abs(math.log(qa / pa))
        rows.append((score, mass, min(pa, qa) / (pa + qa)))
    rows.sort(key=lambda t: t[0])
    masses = np.array([r[1] for r in rows])
    errs = np.array([r[2] for r in rows])
    masses = masses / masses.sum()
    upper = np.cumsum(masses)
    err_above_atom = np.concatenate([np.cumsum((errs * masses)[::-1])[::-1][1:], [0.0]])

    def f(wq):
        wq = np.asarray(wq, dtype=float)
        j = np.clip(np.searchsorted(upper, wq, side="right"), 0, len(rows) - 1)
        inside = errs[j] * np.clip(upper[j] - wq, 0.0, None)
        num = inside + err_above_atom[j]
        den = 1.0 - wq
        with np.errstate(invalid="ignore", divide="ignore"):
            out = np.where(den > 0, num / den, 0.0)
        return np.where(wq >= upper[-1], 0.0, out)
    return f


def four_atom_atoms(eps, delta):
    """The canonical (eps, delta) pair: four outcomes, from the definition of (eps, delta)-DP."""
    a = (1 - delta) * math.exp(eps) / (1 + math.exp(eps))
    b = (1 - delta) / (1 + math.exp(eps))
    return [(delta, 0.0), (a, b), (b, a), (0.0, delta)]


# Theorem 2 by the trapezoid rule over w.

def beta_nodes(n, r):
    a, b = n - r, r + 1
    mean = a / (a + b)
    sd = math.sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))
    w = np.linspace(max(0.0, mean - K_SD * sd), min(1.0, mean + K_SD * sd), W_NODES)
    with np.errstate(divide="ignore", invalid="ignore"):
        logpi = (a - 1) * np.log(w) + (b - 1) * np.log1p(-w) - special.betaln(a, b)
    pi = np.nan_to_num(np.exp(logpi), nan=0.0)
    return w, pi, float(np.trapezoid(pi, w))


def tail_probs(us, r, nodes, gbar_fn):
    """P[T <= u] for each u: integral of Beta(n-r, r+1)(w) BinCDF(u; r, gammabar(w)) dw."""
    w, pi, mass = nodes
    g = np.clip(gbar_fn(w), 0.0, 1.0)
    us = np.atleast_1d(np.asarray(us, dtype=float))
    cdf = special.bdtr(us[:, None], r, g[None, :])
    return np.trapezoid(cdf * pi[None, :], w, axis=1) / mass


def critical_u(r, nodes, gbar_fn):
    """Largest u with P[T <= u] < ALPHA (-1 if none). P[T <= u] increases with u."""
    lo, hi = -1, r + 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if tail_probs([mid], r, nodes, gbar_fn)[0] < ALPHA:
            lo = mid
        else:
            hi = mid
    near = [u for u in (lo, lo + 1) if 0 <= u <= r]
    ps = {u: float(tail_probs([u], r, nodes, gbar_fn)[0]) for u in near}
    return lo, ps


# Hockey-stick divergence delta(eps) = integral of (q - e^eps p)_+ by the trapezoid rule.

def _hockey_one_way(logp, logq, eps, lo, hi, kinks, n):
    def L(y):
        a = np.array([y], dtype=float)
        return float(logq(a)[0] - logp(a)[0])
    if L(hi) <= eps:
        return 0.0
    a, b = lo, hi
    if L(a) > eps:
        ystar = a
    else:
        for _ in range(80):
            mid = 0.5 * (a + b)
            if L(mid) > eps:
                b = mid
            else:
                a = mid
        ystar = b
    cuts = sorted({ystar, hi} | {k for k in kinks if ystar < k < hi})
    total, scale = 0.0, math.exp(eps)
    for s, t in zip(cuts[:-1], cuts[1:]):
        y = np.linspace(s, t, n)
        f = np.exp(logq(y)) - scale * np.exp(logp(y))
        total += float(np.trapezoid(np.maximum(f, 0.0), y))
    return total


def hockey(kind, theta, eps, extra=None, n=200001):
    """Largest of the two directions. log(q/p) increases in y on [mid, hi] for every pair used here."""
    logp, logq, lo, hi, kinks = pair(kind, theta, extra)
    mid = theta / 2 if kind in ("gauss", "laplace") else lo
    forward = _hockey_one_way(logp, logq, eps, mid, hi, kinks, n)
    if kind in ("gauss", "laplace"):
        return forward
    backward = _hockey_one_way(lambda y: logq(-y), lambda y: logp(-y), eps, -hi, -lo,
                               tuple(-k for k in kinks), n)
    return max(forward, backward)


def atoms_hockey(atoms, eps):
    f = sum(max(qa - math.exp(eps) * pa, 0.0) for pa, qa in atoms)
    b = sum(max(pa - math.exp(eps) * qa, 0.0) for pa, qa in atoms)
    return max(f, b)


def smallest_eps(delta_of_eps, delta, hi=60.0, steps=90):
    """Smallest eps >= 0 with delta(eps) <= delta; delta(eps) is non-increasing."""
    if delta_of_eps(0.0) <= delta:
        return 0.0
    lo = 0.0
    for _ in range(steps):
        mid = 0.5 * (lo + hi)
        if delta_of_eps(mid) <= delta:
            hi = mid
        else:
            lo = mid
    return hi


def theta_for_eps(kind, eps, delta, lo, hi, steps=70):
    """Family parameter whose (eps, delta) conversion equals eps: delta_theta(eps) = delta, increasing in theta."""
    for _ in range(steps):
        mid = 0.5 * (lo + hi)
        if hockey(kind, mid, eps) < delta:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# Statistics written from their definitions.

def wilson(k, n, z=Z95):
    c = (k + z * z / 2) / (n + z * z)
    h = z * math.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return [c - h, c + h]


def clopper_pearson(k, n, level=0.95):
    a = (1 - level) / 2
    lo = 0.0 if k == 0 else float(stats.beta.ppf(a, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1 - a, k + 1, n - k))
    return [lo, hi]


def mcnemar_exact(b, c):
    if b + c == 0:
        return 1.0
    return min(1.0, 2.0 * float(stats.binom.cdf(min(b, c), b + c, 0.5)))


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj, running = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvals[i]))
        adj[i] = running
    return adj


def binom_interval_99(n, p):
    return [int(stats.binom.ppf(0.005, n, p)), int(stats.binom.ppf(0.995, n, p))]


# Loading and hashing.

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def load_bundle(run_rel):
    run = os.path.join(PKG, run_rel)
    with open(os.path.join(PKG, CONFIG)) as f:
        cfg = json.load(f)
    files = {name: open(os.path.join(run, name), "rb").read() for name in sorted(os.listdir(run))
             if name != ".DS_Store"}
    cells = {c["id"]: json.loads(files[c["id"] + ".json"]) for c in cfg["cells"] if c["id"] + ".json" in files}
    receipts = {c["id"]: json.loads(gzip.decompress(files[c["id"] + ".receipt.json.gz"]))
                for c in cfg["cells"] if c["id"] + ".receipt.json.gz" in files}
    run_receipt_path = run + ".receipt.json.gz"
    run_receipt = json.loads(gzip.open(run_receipt_path).read()) if os.path.exists(run_receipt_path) else None
    return {"run_rel": run_rel, "cfg": cfg, "files": files, "cells": cells, "receipts": receipts,
            "summary": json.loads(files["summary.json"]), "primary": json.loads(files["primary.json"]),
            "progress": [json.loads(x) for x in files["progress.jsonl"].decode().splitlines() if x.strip()],
            "run_receipt": run_receipt, "modified": set()}


# Independent numbers per cell (computed once, from the config and the paper only).

def truth_for_cell(cell):
    mech, prm, delta = cell["mechanism"], cell["params"], cell["delta"]
    if mech == "laplace":
        true_eps = smallest_eps(lambda e: hockey("laplace", prm["m"], e), delta)
        prof = grid_profile("laplace", prm["m"])
    elif mech == "gaussian":
        true_eps = smallest_eps(lambda e: hockey("gauss", prm["mu"], e), delta)
        prof = grid_profile("gauss", prm["mu"])
    elif mech == "rr":
        atoms = four_atom_atoms(prm["eps"], prm["delta"])
        true_eps = smallest_eps(lambda e: atoms_hockey(atoms, e), delta)
        prof = atoms_profile(atoms)
    elif mech == "sgm":
        true_eps = smallest_eps(lambda e: hockey("sgm", prm["mu"], e, prm["q"]), delta)
        prof = grid_profile("sgm", prm["mu"], prm["q"])
    else:
        raise ValueError(mech)
    return true_eps, prof


def family_profile(fam, theta, delta):
    if fam == "gdp":
        return grid_profile("gauss", theta)
    if fam == "laplace":
        return grid_profile("laplace", theta)
    if fam == "four_atom":
        return atoms_profile(four_atom_atoms(theta, delta))
    raise ValueError(fam)


def independent_cell(cell):
    n, r, delta = cell["n"], cell["r"], cell["delta"]
    nodes = beta_nodes(n, r)
    true_eps, true_prof = truth_for_cell(cell)
    theta_star = {"four_atom": true_eps,
                  "gdp": theta_for_eps("gauss", true_eps, delta, 1e-6, 40.0),
                  "laplace": theta_for_eps("laplace", true_eps, delta, true_eps, true_eps + 30.0)}
    out = {"true_eps": true_eps, "beta_mass": nodes[2], "theta_star": theta_star, "families": {}}
    for fam in FAMILIES:
        uc, ps = critical_u(r, nodes, family_profile(fam, theta_star[fam], delta))
        ambiguous = any(abs(p - ALPHA) < TOL["ambiguous_p"] for p in ps.values())
        pred = None
        if cell["rule"] == "score":
            pred = 0.0 if uc < 0 else float(tail_probs([uc], r, nodes, true_prof)[0])
        out["families"][fam] = {"critical_u": uc, "p_near_critical": ps, "ambiguous": ambiguous, "predicted": pred}
    out["nodes"], out["true_prof"] = nodes, true_prof
    return out


# Checks. Each returns a list of {"name", "ok", "detail"}.

def chk(name, ok, detail=""):
    return {"name": name, "ok": bool(ok), "detail": detail}


def close(a, b, tol):
    return a is not None and b is not None and abs(a - b) <= tol


def per_audit(rec, fam, key):
    return [rec["per_u"][str(a["u"])][fam][key] for a in rec["audits"]]


def check_cell(k, cell, rec, ind, cfg):
    out, cid, s = [], cell["id"], rec["summary"]
    n_aud = cfg["audits_per_cell"]
    out.append(chk(f"{cid}: cell spec equals config entry {k}", s.get("cell") == cell))
    out.append(chk(f"{cid}: cell_index is its config position", s.get("cell_index") == k, f"stored {s.get('cell_index')}, expected {k}"))
    out.append(chk(f"{cid}: evaluation seed base", s.get("base_seed") == cfg["base_seed"] and s.get("base_seed") not in DEV_BASES,
                   f"stored {s.get('base_seed')}, expected {cfg['base_seed']}"))
    idx = [a.get("audit") for a in rec["audits"]]
    out.append(chk(f"{cid}: audit membership and order 0..{n_aud - 1}", idx == list(range(n_aud)) and s.get("n_audits") == n_aud,
                   f"{len(idx)} records, n_audits {s.get('n_audits')}"))
    us = [a.get("u") for a in rec["audits"]]
    valid_u = all(isinstance(u, int) and 0 <= u <= cell["r"] for u in us)
    out.append(chk(f"{cid}: every u is an integer in [0, r]", valid_u))
    if not valid_u:
        return out
    keys = {int(x) for x in rec["per_u"]}
    out.append(chk(f"{cid}: per_u keys equal the observed u values", keys == set(us), f"{len(keys)} keys, {len(set(us))} observed"))
    if keys != set(us):
        return out
    mean_ok = close(float(np.mean(us)), s["u_mean"], TOL["stat"])
    sd_ok = close(float(np.std(us, ddof=1)), s["u_sd"], TOL["stat"]) or close(float(np.std(us, ddof=0)), s["u_sd"], TOL["stat"])
    out.append(chk(f"{cid}: u mean and sd", mean_ok and sd_ok, f"mean {np.mean(us):.6f} vs {s['u_mean']:.6f}"))
    out.append(chk(f"{cid}: true eps by a second route", close(ind["true_eps"], s["true_eps"], TOL["true_eps"]),
                   f"validator {ind['true_eps']:.9f}, stored {s['true_eps']:.9f}, diff {abs(ind['true_eps'] - s['true_eps']):.2e}"))
    out.append(chk(f"{cid}: Beta weight integrates to 1 on the nodes", abs(ind["beta_mass"] - 1) < 1e-8, f"{ind['beta_mass']:.12f}"))
    for fam in ALL_FAMILIES:
        st = s["families"].get(fam)
        if st is None:
            out.append(chk(f"{cid}/{fam}: family summary present", False))
            continue
        eps = np.array(per_audit(rec, fam, "eps"), dtype=float)
        sd_ok = close(float(np.std(eps, ddof=1)), st["eps_sd"], TOL["stat"]) or close(float(np.std(eps, ddof=0)), st["eps_sd"], TOL["stat"])
        ok = close(float(eps.mean()), st["eps_mean"], TOL["stat"]) and sd_ok and eps.min() == st["eps_min"] and eps.max() == st["eps_max"]
        out.append(chk(f"{cid}/{fam}: eps mean, sd, min, max from per-audit values", ok,
                       f"mean {eps.mean():.9f} vs {st['eps_mean']:.9f}"))
        if fam not in FAMILIES:
            continue
        mine = ind["families"][fam]
        uc = mine["critical_u"]
        flags = per_audit(rec, fam, "exceeds")
        statuses = per_audit(rec, fam, "status")
        recount = sum(1 for u in us if u <= uc)
        out.append(chk(f"{cid}/{fam}: exceedance count recomputed from u", recount == st["exceed_count"] and recount == sum(bool(f) for f in flags),
                       f"validator {recount}, stored {st['exceed_count']}, stored flags {sum(bool(f) for f in flags)}, critical u {uc}"))
        wrong = [u for u in sorted(keys) if bool(rec["per_u"][str(u)][fam]["exceeds"]) != (u <= uc)]
        out.append(chk(f"{cid}/{fam}: every per-u exceedance flag equals u <= critical u", not wrong,
                       f"{len(wrong)} of {len(keys)} flags differ" + (f", first u {wrong[0]}" if wrong else "")))
        sc = {x: statuses.count(x) for x in sorted(set(statuses))}
        out.append(chk(f"{cid}/{fam}: status counts", all(st["status_counts"].get(x, 0) == c for x, c in sc.items()) and
                       sum(st["status_counts"].values()) == n_aud, f"{sc}"))
        if "critical_u" in st:
            out.append(chk(f"{cid}/{fam}: critical u", st["critical_u"] == uc, f"validator {uc}, stored {st['critical_u']}, p {mine['p_near_critical']}"))
        out.append(chk(f"{cid}/{fam}: critical u not numerically ambiguous", not mine["ambiguous"], f"p {mine['p_near_critical']}"))
        if cell["rule"] == "score":
            out.append(chk(f"{cid}/{fam}: exact prediction P[T <= critical u]", close(mine["predicted"], st.get("predicted_exceedance"), TOL["predicted"]),
                           f"validator {mine['predicted']:.9f}, stored {st.get('predicted_exceedance')}"))
        else:
            out.append(chk(f"{cid}/{fam}: no prediction stored for the balanced rule", st.get("predicted_exceedance") is None))
    return out


def check_conversions(cid, cell, rec, ind, full):
    """Stored (theta, eps) pairs: eps must be the family's (eps, delta) conversion of theta, and theta the
    boundary where the p-value crosses 0.05 (Appendix A). Boundary checked for every u when full, else at
    the extremes and the critical neighbours."""
    out, delta, r = [], cell["delta"], cell["r"]
    nodes = ind["nodes"]
    keys = sorted(int(x) for x in rec["per_u"])
    for fam in FAMILIES:
        worst_conv, worst_p, n_conv, n_p = 0.0, 0.0, 0, 0
        uc = ind["families"][fam]["critical_u"]
        sample = set(keys) if full or fam == "four_atom" else {keys[0], keys[-1], uc, uc + 1, keys[len(keys) // 2]} & set(keys)
        for u in keys:
            e = rec["per_u"][str(u)][fam]
            if e["status"] != "ok":
                continue
            if fam == "four_atom":
                rel = abs(e["eps"] - e["theta"])
            else:
                kind = "gauss" if fam == "gdp" else "laplace"
                rel = abs(hockey(kind, e["theta"], e["eps"], n=50001) - delta) / delta
            worst_conv, n_conv = max(worst_conv, rel), n_conv + 1
            if u in sample:
                p = float(tail_probs([u], r, nodes, family_profile(fam, e["theta"], delta))[0])
                worst_p, n_p = max(worst_p, abs(p - ALPHA)), n_p + 1
        out.append(chk(f"{cid}/{fam}: stored eps is the (eps, delta) conversion of stored theta", worst_conv <= TOL["conversion_delta_rel"],
                       f"{n_conv} entries, largest relative delta error {worst_conv:.2e}"))
        out.append(chk(f"{cid}/{fam}: p-value at stored theta is 0.05", worst_p <= TOL["p_at_stored_theta"],
                       f"{n_p} entries, largest |p - 0.05| {worst_p:.2e}"))
    return out


def check_run_level(b, inds):
    out, cfg = [], b["cfg"]
    ids = [c["id"] for c in cfg["cells"]]
    out.append(chk("all config cells have a record and a receipt", set(ids) <= set(b["cells"]) and set(ids) <= set(b["receipts"]),
                   f"{len(b['cells'])} records, {len(b['receipts'])} receipts, {len(ids)} cells"))
    out.append(chk("summary.json has exactly the config cells", sorted(b["summary"]) == sorted(ids)))
    out.append(chk("summary.json equals every cell record's summary", all(b["summary"].get(i) == b["cells"][i]["summary"] for i in ids if i in b["cells"])))
    rec_ok = []
    for k, c in enumerate(cfg["cells"]):
        rc = b["receipts"].get(c["id"])
        rec = b["cells"].get(c["id"])
        rec_ok.append(rc is not None and rec is not None and rc.get("cell") == c and rc.get("cell_index") == k and
                      rc.get("base_seed") == cfg["base_seed"] and rc.get("result") == rec)
    out.append(chk("every cell receipt holds the same record, cell spec, index and seed base", all(rec_ok), f"{sum(rec_ok)} of {len(rec_ok)}"))
    ev = b["progress"]
    done = [e.get("cell") for e in ev if e.get("event") == "cell_done"]
    out.append(chk("progress: start, one cell_done per cell in config order, end, no failures",
                   ev and ev[0].get("event") == "start" and ev[-1].get("event") == "end" and done == ids and
                   not any(e.get("event") == "cell_failed" for e in ev), f"{len(done)} cell_done events"))
    # Primary endpoint from recomputed flags.
    pc = cfg["primary"]
    cell = next(c for c in cfg["cells"] if c["id"] == pc["cell"])
    rec, ind, pr = b["cells"][pc["cell"]], inds[pc["cell"]], b["primary"]
    us = [a["u"] for a in rec["audits"]]
    n = len(us)
    ucf, ucc = ind["families"][pc["family"]]["critical_u"], ind["families"][pc["control"]]["critical_u"]
    ff = [u <= ucf for u in us]
    fc = [u <= ucc for u in us]
    kf, kc = sum(ff), sum(fc)
    bo = sum(1 for x, y in zip(ff, fc) if x and not y)
    co = sum(1 for x, y in zip(ff, fc) if y and not x)
    wf, wc, cp = wilson(kf, n), wilson(kc, n), clopper_pearson(kc, n)
    mp = mcnemar_exact(bo, co)
    pred = ind["families"][pc["family"]]["predicted"]
    piv = binom_interval_99(n, pred)
    agrees = piv[0] <= kf <= piv[1]
    tie = abs(kf - kc) / n <= 0.025
    inconclusive = ((bo + co) < 20 and not tie) or cp[1] > 0.075 or not agrees
    refuted = tie or wf[1] <= 0.05
    supported = wf[0] > 0.05 and mp < 0.01 and bo > co and cp[1] <= 0.075
    decision = "inconclusive" if inconclusive else ("refuted" if refuted else ("supported" if supported else "inconclusive"))
    recomputed = {"n_audits": n, "exceed_family": kf, "exceed_control": kc, "rate_family": kf / n, "rate_control": kc / n,
                  "wilson95_family": wf, "wilson95_control": wc, "clopper_pearson95_control": cp,
                  "discordant_family_only": bo, "discordant_control_only": co, "mcnemar_exact_p": mp,
                  "binomial_p_family_above_nominal": float(stats.binom.sf(kf - 1, n, 0.05)),
                  "predicted_rate_family": pred, "predicted_99_interval_counts": piv,
                  "simulation_agrees_with_prediction": agrees, "decision": decision}
    for key, val in recomputed.items():
        st = pr.get(key)
        if isinstance(val, float) and key.endswith("_p") or key.startswith("binomial_p"):
            ok = st is not None and (val == st or abs(val - st) <= 1e-6 * max(abs(val), abs(st)))
        elif isinstance(val, float) and key == "predicted_rate_family":
            ok = st is not None and abs(val - st) <= TOL["predicted"]
        elif isinstance(val, float):
            ok = st is not None and abs(val - st) <= TOL["interval"]
        elif isinstance(val, list) and val and isinstance(val[0], float):
            ok = st is not None and all(abs(x - y) <= TOL["interval"] for x, y in zip(val, st))
        else:
            ok = val == st
        out.append(chk(f"primary: {key}", ok, f"validator {val}, stored {st}"))
    out.append(chk("primary: family and control labels match the config", pr.get("family") == pc["family"] and pr.get("control") == pc["control"]))
    ctrl_pred = ind["families"][pc["control"]]["predicted"]
    civ = binom_interval_99(n, ctrl_pred)
    out.append(chk("primary: control count inside the 99 percent interval of its exact prediction", civ[0] <= kc <= civ[1], f"{kc} in {civ}, prediction {ctrl_pred:.6f}"))
    return out, recomputed


def check_secondary(b, inds):
    """Counts stated in the run report and the stage log, recomputed from the raw records."""
    out, cfg = [], b["cfg"]
    cells = cfg["cells"]
    rows = {}
    for c in cells:
        rec, ind = b["cells"][c["id"]], inds[c["id"]]
        us = [a["u"] for a in rec["audits"]]
        k = {f: sum(1 for u in us if u <= ind["families"][f]["critical_u"]) for f in FAMILIES}
        rows[c["id"]] = (c, rec, ind, us, k)
    inside = 0
    score_pairs = 0
    for cid, (c, rec, ind, us, k) in rows.items():
        if c["rule"] != "score":
            continue
        for f in FAMILIES:
            iv = binom_interval_99(len(us), ind["families"][f]["predicted"])
            inside += iv[0] <= k[f] <= iv[1]
            score_pairs += 1
    out.append(chk("secondary: simulated counts inside the 99 percent interval (stated 60 of 60)", inside == 60 and score_pairs == 60, f"{inside} of {score_pairs}"))
    high = sorted(k["four_atom"] for (c, rec, ind, us, k) in rows.values() if k["four_atom"] > 50)
    out.append(chk("secondary: four-atom count above 50 per 1,000 (stated 4 of 24, 51 to 56)", len(high) == 4 and high[0] == 51 and high[-1] == 56, f"{len(high)} of {len(rows)}: {high}"))
    pv, disc = [], []
    for cid, (c, rec, ind, us, k) in rows.items():
        ug, u4 = ind["families"]["gdp"]["critical_u"], ind["families"]["four_atom"]["critical_u"]
        bo = sum(1 for u in us if u <= ug and not u <= u4)
        co = sum(1 for u in us if u <= u4 and not u <= ug)
        pv.append(mcnemar_exact(bo, co))
        disc.append(bo + co)
    adj = holm(pv)
    below = sum(a < 0.01 for a in adj)
    others = sorted(d for a, d in zip(adj, disc) if a >= 0.01)
    out.append(chk("secondary: Holm-adjusted McNemar below 0.01 (stated 16 of 24; others 7 with 0 discordant, 1 with 2)",
                   below == 16 and others == [0] * 7 + [2], f"{below} of 24; discordant in the others {others}"))
    within, both_pos, ratios = 0, 0, []
    for cid, (c, rec, ind, us, k) in rows.items():
        if c["mechanism"] != "gaussian":
            continue
        for a in rec["audits"]:
            e = rec["per_u"][str(a["u"])]
            s4, sg, st = e["four_atom"]["eps"], e["gdp"]["eps"], e["steinke"]["eps"]
            if s4 > 0 and st > 0:
                both_pos += 1
                within += abs(s4 / st - 1) <= 0.01
                ratios.append(sg / st)
    out.append(chk("secondary: four-atom over Steinke within 1 percent of 1 (stated 5,959 of 5,959; GDP ratio 1.97 to 2.32)",
                   within == both_pos == 5959 and round(min(ratios), 2) == 1.97 and round(max(ratios), 2) == 2.32,
                   f"{within} of {both_pos}; GDP over Steinke {min(ratios):.3f} to {max(ratios):.3f}"))
    predicted_dir = {}
    for c in cells:
        if c["mechanism"] == "laplace" and c["n"] >= 1000:
            predicted_dir[c["id"]] = 1
        elif c["mechanism"] == "rr" and c["n"] >= 1000:
            predicted_dir[c["id"]] = 1
        elif c["mechanism"] == "sgm":
            predicted_dir[c["id"]] = -1
    match = sum(1 for cid, d in predicted_dir.items()
                if np.sign(np.mean(per_audit(rows[cid][1], "gdp", "eps")) - inds[cid]["true_eps"]) == d)
    out.append(chk("secondary: direction of the GDP mean (stated 15 of 15)", match == len(predicted_dir) == 15, f"{match} of {len(predicted_dir)}"))
    pairs = {(c["mechanism"], c["n"]): c["id"] for c in cells if c["rule"] == "balanced"}
    got = []
    for (mech, n), bid in sorted(pairs.items()):
        sid = next(c["id"] for c in cells if c["mechanism"] == mech and c["n"] == n and c["rule"] == "score")
        got.append((mech, n, rows[bid][4]["gdp"], rows[sid][4]["gdp"]))
    gauss = {n: (kb, ks) for mech, n, kb, ks in got if mech == "gaussian"}
    out.append(chk("secondary: GDP balanced vs score on the Gaussian mechanism (stated 51 vs 49 and 54 vs 41)",
                   gauss.get(1000) == (51, 49) and gauss.get(10000) == (54, 41), f"{got}"))
    zero = sum(1 for cid, (c, rec, ind, us, k) in rows.items() if c["mechanism"] == "rr" and c["params"]["delta"] == 0.01
               for e in per_audit(rec, "steinke", "eps") if e == 0)
    out.append(chk("secondary: Steinke et al. at 0 on the delta = 1e-2 randomized-response audits (stated 4,000 of 4,000)", zero == 4000, f"{zero}"))
    wd = {cid: max(abs(rec["per_u"][str(u)]["steinke"]["eps"] - rec["per_u"][str(u)]["steinke_shifted"]["eps"]) for u in set(us))
          for cid, (c, rec, ind, us, k) in rows.items()}
    top = max(wd, key=wd.get)
    out.append(chk("secondary: largest Steinke window difference (stated 0.047, rr delta 1e-4, n 1e3)",
                   round(wd[top], 3) == 0.047 and top == "S-rr3.2-d1e-4-n1000", f"{wd[top]:.4f} in {top}"))
    return out


def serialize(b, name):
    """Bytes the runner would have written for an in-memory object (json.dump defaults; indent=1 for the two summaries)."""
    if name == "summary.json":
        return json.dumps(b["summary"], indent=1).encode()
    if name == "primary.json":
        return json.dumps(b["primary"], indent=1).encode()
    return json.dumps(b["cells"][name[:-5]]).encode()


def check_serialization(b):
    names = [c["id"] + ".json" for c in b["cfg"]["cells"]] + ["summary.json", "primary.json"]
    same = [serialize(b, n) == b["files"][n] for n in names]
    return [chk("re-serializing the stored objects reproduces the stored bytes (needed for the hash corruption layer)",
                all(same), f"{sum(same)} of {len(same)} files")]


def check_hashes(b):
    out = []
    rr = b["run_receipt"]
    if rr is None:
        return [chk("run-level receipt present", False)]
    listed = rr.get("output_sha256", {})
    names = [n for n in b["files"]]
    mism = []
    for name in names:
        data = b["files"][name]
        if name in b["modified"]:
            data = serialize(b, name)
        if sha256_bytes(data) != listed.get(name):
            mism.append(name)
    out.append(chk("run receipt lists exactly the files in the run directory", sorted(listed) == sorted(names), f"{len(listed)} listed, {len(names)} present"))
    out.append(chk("sha256 of every run file matches the run receipt", not mism, f"{len(mism)} mismatches" + (f": {mism[:3]}" if mism else "")))
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)
    bad = [rel for rel, d in seal["files"].items()
           if not os.path.exists(os.path.join(PKG, rel)) or sha256_bytes(open(os.path.join(PKG, rel), "rb").read()) != d]
    out.append(chk("sealed files unchanged (sha256 against results/freeze.json)", not bad, f"{len(seal['files'])} files, {len(bad)} changed"))
    start = next((e.get("at") for e in b["progress"] if e.get("event") == "start"), "")
    out.append(chk("run started after the seal", rr.get("seal_sealed_at") == seal["sealed_at"] and start > seal["sealed_at"],
                   f"sealed {seal['sealed_at']}, started {start}"))
    return out


def validate(b, inds, conversions="all", hashes=True):
    checks = []
    for k, cell in enumerate(b["cfg"]["cells"]):
        rec = b["cells"].get(cell["id"])
        if rec is None:
            checks.append(chk(f"{cell['id']}: record present", False))
            continue
        checks += check_cell(k, cell, rec, inds[cell["id"]], b["cfg"])
        is_primary = cell["id"] == b["cfg"]["primary"]["cell"]
        if conversions == "all" or (conversions == "primary-sample" and is_primary):
            checks += check_conversions(cell["id"], cell, rec, inds[cell["id"]], full=(conversions == "all" and is_primary))
    run_checks, recomputed = check_run_level(b, inds)
    checks += run_checks
    try:
        checks += check_secondary(b, inds)
    except (KeyError, ValueError, TypeError) as exc:
        checks.append(chk("secondary counts computable", False, repr(exc)))
    if hashes:
        checks += check_hashes(b)
    return checks, recomputed


# Planted corruptions.

def corruptions(b, inds):
    pc = b["cfg"]["primary"]["cell"]
    ucg = inds[pc]["families"]["gdp"]["critical_u"]

    def at_boundary(rec):
        return next(i for i, a in enumerate(rec["audits"]) if a["u"] == ucg)

    def swap_records(x):
        a = x["cells"][pc]["audits"]
        a[0], a[1] = a[1], a[0]

    def swap_u_values(x):
        a = x["cells"][pc]["audits"]
        j = next(i for i in range(1, len(a)) if a[i]["u"] != a[0]["u"])
        a[0]["u"], a[j]["u"] = a[j]["u"], a[0]["u"]

    def shift_u(x):
        rec = x["cells"][pc]
        rec["audits"][at_boundary(rec)]["u"] = ucg + 1

    def scale_eps(x):
        rec = x["cells"][pc]
        e = rec["per_u"][str(rec["audits"][0]["u"])]["gdp"]
        e["eps"] *= 1.01

    def drop_audit(x):
        x["cells"][pc]["audits"].pop()

    def foreign_audit(x):
        other = x["cells"]["S-laplace0.8-n10000"]["audits"][0]
        x["cells"][pc]["audits"][-1] = dict(other, audit=999)

    def swap_family_labels(x):
        for e in x["cells"][pc]["per_u"].values():
            e["gdp"], e["four_atom"] = e["four_atom"], e["gdp"]
        fam = x["cells"][pc]["summary"]["families"]
        fam["gdp"], fam["four_atom"] = fam["four_atom"], fam["gdp"]
        x["summary"][pc] = x["cells"][pc]["summary"]

    def flip_one_flag(x):
        x["cells"][pc]["per_u"][str(ucg)]["gdp"]["exceeds"] = False

    def changed_seed_base(x):
        x["cells"][pc]["summary"]["base_seed"] = 7
        x["summary"][pc] = x["cells"][pc]["summary"]

    def changed_cell_index(x):
        x["cells"][pc]["summary"]["cell_index"] = 1
        x["summary"][pc] = x["cells"][pc]["summary"]

    def edited_primary(x):
        x["primary"]["exceed_family"] -= 5

    return [("reorder: swap the first two audit records of the primary cell", swap_records),
            ("reorder: swap the u values of two audits (indices kept)", swap_u_values),
            ("score change: one error count moved from the GDP critical u to critical u + 1", shift_u),
            ("score change: one stored GDP eps raised by 1 percent", scale_eps),
            ("membership change: last audit of the primary cell dropped", drop_audit),
            ("membership change: an audit from another cell substituted for audit 999", foreign_audit),
            ("label flip: GDP and four-atom swapped in the per-u table and summary", swap_family_labels),
            ("label flip: one GDP exceedance flag set to false at the critical u", flip_one_flag),
            ("changed seed: seed base 20261201 replaced by the development base 7", changed_seed_base),
            ("changed seed: cell index 0 replaced by 1", changed_cell_index),
            ("edited endpoint: primary.json GDP count lowered by 5", edited_primary)]


def run_corruptions(b, inds):
    results = []
    pc = b["cfg"]["primary"]["cell"]
    for name, fn in corruptions(b, inds):
        x = dict(b)
        x["cells"] = copy.deepcopy(b["cells"])
        x["summary"] = copy.deepcopy(b["summary"])
        x["primary"] = copy.deepcopy(b["primary"])
        fn(x)
        x["modified"] = ({pc + ".json"} if x["cells"][pc] != b["cells"][pc] else set()) | \
                        ({"summary.json"} if x["summary"] != b["summary"] else set()) | \
                        ({"primary.json"} if x["primary"] != b["primary"] else set())
        content, _ = validate(x, inds, conversions="primary-sample", hashes=False)
        failed_content = [c["name"] for c in content if not c["ok"]]
        hashed = check_hashes(x)
        failed_hash = [c["name"] for c in hashed if not c["ok"]]
        results.append({"name": name, "rejected": bool(failed_content or failed_hash),
                        "rejected_by_content_checks": bool(failed_content),
                        "rejected_by_hash_checks": bool(failed_hash),
                        "failed_checks": (failed_content + failed_hash)[:6]})
    return results


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="results/runs/eval-1")
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-corruption", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.time()
    b = load_bundle(a.run)
    inds = {c["id"]: independent_cell(c) for c in b["cfg"]["cells"]}
    t_ind = time.time() - t0
    checks, recomputed = validate(b, inds)
    checks += check_serialization(b)
    corr = [] if a.no_corruption else run_corruptions(b, inds)
    passed = all(c["ok"] for c in checks) and (a.no_corruption or all(t["rejected"] for t in corr))
    failed = [c for c in checks if not c["ok"]]
    for c in failed:
        print("FAIL", c["name"], "|", c["detail"])
    print(f"{len(checks) - len(failed)} of {len(checks)} checks ok; corruption tests rejected "
          f"{sum(t['rejected'] for t in corr)} of {len(corr)}; {time.time() - t0:.1f} s")
    if a.out:
        inputs = {os.path.join(a.run, n): sha256_bytes(d) for n, d in b["files"].items()}
        inputs[CONFIG] = sha256_bytes(open(os.path.join(PKG, CONFIG), "rb").read())
        inputs["PROTOCOL.md"] = sha256_bytes(open(os.path.join(PKG, "PROTOCOL.md"), "rb").read())
        rr = a.run + ".receipt.json.gz"
        if os.path.exists(os.path.join(PKG, rr)):
            inputs[rr] = sha256_bytes(open(os.path.join(PKG, rr), "rb").read())
        per_cell = {cid: {"true_eps": v["true_eps"], "theta_star": v["theta_star"],
                          "families": {f: {"critical_u": d["critical_u"], "predicted": d["predicted"],
                                           "p_near_critical": {str(k): p for k, p in d["p_near_critical"].items()}}
                                       for f, d in v["families"].items()},
                          "exceed_counts": {f: sum(1 for x in b["cells"][cid]["audits"] if x["u"] <= v["families"][f]["critical_u"])
                                            for f in FAMILIES}}
                    for cid, v in inds.items()}
        record = {"validator": "validate/validate_eval.py", "label": "separately implemented local validation",
                  "run": a.run, "inputs": inputs, "passed": passed,
                  "numerics": {"pairs": f"densities on a uniform grid, step {GRID_H}, ordered by sorting |log q/p|",
                               "theorem_2": f"trapezoid rule on {W_NODES} nodes over the Beta mean plus or minus {K_SD} sd",
                               "true_eps_and_conversions": "hockey-stick integral by the trapezoid rule from the bisected crossing point",
                               "tolerances": TOL},
                  "not_checked": ["Steinke et al. eps values are not recomputed (only their summary statistics, window differences and ratios from stored values)",
                                  "u values are not re-simulated from their seeds here; the clean rerun (results/rerun.json) covers that",
                                  "the p-value boundary at stored theta is checked for every u in the primary cell and the four-atom family, and at 5 u values per family elsewhere"],
                  "checks": checks, "corruption_tests": corr,
                  "recomputed": {"primary_endpoint": recomputed["rate_family"], "primary": recomputed, "cells": per_cell},
                  "seconds": {"independent_numbers": round(t_ind, 1), "total": round(time.time() - t0, 1)}}
        out = os.path.join(PKG, a.out)
        with open(out, "x") as f:
            json.dump(record, f, indent=1, default=float)
            f.write("\n")
        print("wrote", a.out)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
