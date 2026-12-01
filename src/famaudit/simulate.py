"""End-to-end one-run audits of mechanisms with a known true eps.

Each canary carries a secret bit b ~ Bernoulli(1/2). The auditor sees the mechanism's
output for every canary, guesses each bit and releases r guesses. The released error
count u is what every bound consumes. Nothing here uses Theorem 2.
"""
import numpy as np

from .pairs import GDP, FourAtom, Laplace, subsampled_gaussian

def true_pair(mech, params):
    if mech == "gaussian":
        return GDP(params["mu"])
    if mech == "rr":
        return FourAtom(params["eps"], params["delta"])
    if mech == "laplace":
        return Laplace(params["m"])
    if mech == "sgm":
        return subsampled_gaussian(params["mu"], params["q"])
    raise ValueError(mech)


def _outputs(mech, params, b, rng):
    """Return (log dQ/dP, raw output) per canary, Q being the law when b = 1."""
    n = b.size
    if mech == "gaussian":
        mu = params["mu"]
        y = b * mu + rng.standard_normal(n)
        return mu * y - mu * mu / 2.0, y
    if mech == "laplace":
        m = params["m"]
        y = b * m + rng.laplace(0.0, 1.0, n)
        # Equal to |y| - |y - m|, but exact at +-m. The direct form rounds differently for
        # b = 0 and b = 1, and the top-r release then sorts on those rounding errors.
        return np.clip(2.0 * y - m, -m, m), y
    if mech == "sgm":
        mu, q = params["mu"], params["q"]
        kept = rng.random(n) < q
        y = (b * kept) * mu + rng.standard_normal(n)
        return np.logaddexp(np.log1p(-q), np.log(q) + mu * y - mu * mu / 2.0), y
    if mech == "rr":
        eps, delta = params["eps"], params["delta"]
        leak = rng.random(n) < delta
        truthful = rng.random(n) < np.exp(eps) / (1.0 + np.exp(eps))
        shown = np.where(truthful, b, 1 - b)
        sign = np.where(shown == 1, 1.0, -1.0)
        return np.where(leak, np.inf * np.where(b == 1, 1.0, -1.0), sign * eps), shown
    raise ValueError(mech)


def one_audit(mech, params, n, r, rng, rule="score"):
    """Released error count u for one audit.

    rule "score": guess by the sign of the log-likelihood ratio, release the r largest
    |log dQ/dP| with ties broken at random (the paper's special case).
    rule "balanced": guess 0 for the r/2 smallest raw outputs and 1 for the r/2 largest
    (the paper's general case, after Steinke et al.); continuous mechanisms only.
    """
    b = (rng.random(n) < 0.5).astype(np.int64)
    log_lr, y = _outputs(mech, params, b, rng)
    if rule == "score":
        guess = np.where(log_lr > 0, 1, np.where(log_lr < 0, 0, (rng.random(n) < 0.5).astype(np.int64)))
        order = np.lexsort((rng.random(n), np.abs(log_lr)))
        released = order[n - r:]
        return int(np.sum(guess[released] != b[released]))
    if rule == "balanced":
        if mech not in ("gaussian", "sgm") or r % 2:
            raise ValueError("balanced rule needs a continuous mechanism and even r")
        order = np.argsort(y, kind="stable")
        low, high = order[: r // 2], order[n - r // 2:]
        return int(np.sum(b[low] == 1) + np.sum(b[high] == 0))
    raise ValueError(rule)


def audit_seed(base, cell_index, audit_index):
    return np.random.default_rng(np.random.SeedSequence([int(base), int(cell_index), int(audit_index)]))
