"""Theorem 2 of Xiang et al. (arXiv 2509.08704v2), reimplemented from the paper.

    P[T <= u] = integral over w of Beta(n - r, r + 1)(w) * BinCDF(u; r, gammabar(w)) dw

T counts wrong guesses among the r released ones; W is the score quantile of the
highest discarded guess. For n independent channels with the likelihood-ratio guess
this is an equality; Theorem 1 makes it an upper bound for any audit (under Assumption 1).
"""
import numpy as np
from scipy.special import betaln, logsumexp
from scipy.stats import binom

_GL_NODES, _GL_WEIGHTS = np.polynomial.legendre.leggauss(400)


def _cut_nodes(n, r, n_sd=12.0):
    a, b = float(n - r), float(r + 1)
    mean = a / (a + b)
    sd = np.sqrt(a * b / ((a + b) ** 2 * (a + b + 1.0)))
    lo, hi = max(1e-14, mean - n_sd * sd), min(1.0 - 1e-14, mean + n_sd * sd)
    w = lo + (hi - lo) * (_GL_NODES + 1.0) / 2.0
    log_weight = np.log(_GL_WEIGHTS * (hi - lo) / 2.0)
    log_dens = (a - 1.0) * np.log(w) + (b - 1.0) * np.log1p(-w) - betaln(a, b)
    return w, log_weight + log_dens


def log_tail(pair, u, r, n):
    """log P[T <= u] for the released error count under the null `pair`."""
    if not 0 <= r <= n or r < 1:
        raise ValueError(f"need 1 <= r <= n, got r={r}, n={n}")
    if u >= r:
        return 0.0
    if u < 0:
        return -np.inf
    if r == n:
        return float(binom.logcdf(u, r, pair.e_opt)) if pair.e_opt > 0 else 0.0
    w, log_w = _cut_nodes(n, r)
    gb = pair.gammabar(w)
    lc = np.where(gb > 0, binom.logcdf(u, r, np.where(gb > 0, gb, 0.5)), 0.0)
    return float(min(0.0, logsumexp(log_w + lc)))


def tail(pair, u, r, n):
    return float(np.exp(log_tail(pair, u, r, n)))
