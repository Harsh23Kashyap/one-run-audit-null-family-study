"""Interval and paired-test helpers for exceedance rates."""
import math

from scipy.stats import beta, binom, norm


def wilson(k, n, conf=0.95):
    if n == 0:
        return (0.0, 1.0)
    z = norm.ppf(0.5 + conf / 2.0)
    p = k / n
    den = 1.0 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, mid - half), min(1.0, mid + half))


def clopper_pearson(k, n, conf=0.95):
    a = 1.0 - conf
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return (lo, hi)


def exact_mcnemar(b, c):
    """Two-sided exact test on the discordant pairs (b: only A exceeds, c: only B exceeds)."""
    d = b + c
    if d == 0:
        return 1.0
    return min(1.0, 2.0 * float(binom.cdf(min(b, c), d, 0.5)))


def binom_test_greater(k, n, p0):
    """One-sided P[X >= k] for X ~ Binomial(n, p0)."""
    return float(binom.sf(k - 1, n, p0))
