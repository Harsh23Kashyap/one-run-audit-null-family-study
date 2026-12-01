"""From an observed error count to a reported eps, for a chosen null family."""
import math

import numpy as np

from .pairs import family_eps, family_member
from .tail import log_tail

RANGES = {"gdp": (1e-3, 30.0), "four_atom": (0.0, 30.0), "laplace": (1e-3, 30.0)}


def p_value(family, theta, delta, u, r, n):
    return math.exp(log_tail(family_member(family, theta, delta), u, r, n))


def reported_eps(family, u, r, n, delta, alpha=0.05, iters=50):
    """Largest null rejected at level alpha, converted to (eps, delta).

    Returns (eps, theta, status). p-values rise with theta (less private nulls allow
    fewer errors), so the rejected set is an interval [lo, theta*).
    """
    lo, hi = RANGES[family]
    if p_value(family, lo, delta, u, r, n) >= alpha:
        return 0.0, lo, "nothing_rejected"
    if p_value(family, hi, delta, u, r, n) < alpha:
        return family_eps(family, hi, delta), hi, "ceiling"
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if p_value(family, mid, delta, u, r, n) < alpha:
            lo = mid
        else:
            hi = mid
    return family_eps(family, lo, delta), lo, "ok"


def theta_for_eps(family, eps, delta):
    """Family parameter whose (eps, delta) conversion equals eps (the exceedance threshold)."""
    if family == "four_atom":
        return float(eps)
    lo, hi = RANGES[family]
    if family_eps(family, lo, delta) >= eps:
        return lo
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if family_eps(family, mid, delta) < eps:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def exceeds(family, true_eps, u, r, n, delta, alpha=0.05):
    """True when the audit's reported eps is above true_eps.

    The reported eps exceeds true_eps exactly when the null at the threshold parameter
    is rejected, so this is one p-value, with no bisection error.
    """
    theta = theta_for_eps(family, true_eps, delta)
    return p_value(family, theta, delta, u, r, n) < alpha


def critical_u(family, true_eps, r, n, delta, alpha=0.05):
    """Largest u at which the audit exceeds true_eps (-1 if none). p-values rise with u."""
    theta = theta_for_eps(family, true_eps, delta)
    pair = family_member(family, theta, delta)
    if math.exp(log_tail(pair, 0, r, n)) >= alpha:
        return -1
    lo, hi = 0, r
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if math.exp(log_tail(pair, mid, r, n)) < alpha:
            lo = mid
        else:
            hi = mid
    return lo


def predicted_exceedance(mech_pair, family, true_eps, r, n, delta, alpha=0.05):
    """P[reported eps > true eps] for n independent channels with the likelihood-ratio guess.

    Exact in that setting because Theorem 2 is an equality there.
    """
    uc = critical_u(family, true_eps, r, n, delta, alpha)
    if uc < 0:
        return 0.0, uc
    return float(np.exp(log_tail(mech_pair, uc, r, n))), uc
