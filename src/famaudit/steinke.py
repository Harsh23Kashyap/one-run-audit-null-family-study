"""Steinke, Nasr and Jagielski's one-run bound (NeurIPS 2023, arXiv 2305.08846v1, Appendix code).

Written from their published listing. Their alpha term sums the binomial pmf at
v-1, v-2, ..., v-i (counts strictly below v). The authors' repository port of this
baseline sums v, v-1, ..., v-i+1 instead; see BASELINE_FIDELITY.md.
"""
import math

import numpy as np
from scipy.stats import binom


def p_value(m, r, v, eps, delta, window="published"):
    """P[at least v of r guesses correct] under (eps, delta)-DP, with m canaries.

    window="shifted" reproduces the authors' repository port (pmf at v, ..., v-i+1).
    """
    if not (0 <= v <= r <= m) or eps < 0 or not 0 <= delta <= 1:
        raise ValueError("bad arguments")
    q = 1.0 / (1.0 + math.exp(-eps))
    beta = float(binom.sf(v - 1, r, q))
    alpha = 0.0
    if v >= 1:
        start = v - 1 if window == "published" else v
        below = binom.pmf(np.arange(start, start - v, -1), r, q)
        alpha = float(np.max(np.cumsum(below) / np.arange(1, v + 1)))
    return min(beta + alpha * delta * 2 * m, 1.0)


def eps_lower_bound(m, r, v, delta, significance=0.05, iters=30, window="published"):
    lo, hi = 0.0, 1.0
    while p_value(m, r, v, hi, delta, window) < significance:
        hi += 1.0
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if p_value(m, r, v, mid, delta, window) < significance:
            lo = mid
        else:
            hi = mid
    return lo
