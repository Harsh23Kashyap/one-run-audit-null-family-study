"""Base pairs (P, Q) for one-run audits.

Each pair exposes what the tail bound and the (eps, delta) conversion need:

    e_opt                 error rate of the likelihood-ratio guess on one bit
    gammabar(w)           mean error rate of the guesses whose score quantile is above w
    delta_of_eps(eps)     hockey-stick divergence of Q from P
    eps_of_delta(delta)   smallest eps with delta_of_eps(eps) <= delta

Scores are |log dQ/dP|; quantiles are taken under the mixture (P + Q) / 2.
Ties inside an atom are broken uniformly at random, so G(w) is linear inside an atom.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr
from scipy.stats import norm


def _sf(x):
    return ndtr(-x)


class GDP:
    """mu-GDP: P = N(0, 1), Q = N(mu, 1)."""

    family = "gdp"

    def __init__(self, mu):
        if mu <= 0:
            raise ValueError("mu must be positive")
        self.mu = float(mu)
        self.e_opt = float(_sf(self.mu / 2))

    def _a_of_tail(self, tail):
        # Mass with score above t is sf(a) + sf(a - mu) with a = mu/2 + t/mu; solve for a.
        tail = np.asarray(tail, dtype=float)
        lo = np.full(tail.shape, self.mu / 2)
        hi = np.full(tail.shape, self.mu / 2 + 40.0)
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            above = _sf(mid) + _sf(mid - self.mu) > tail
            lo = np.where(above, mid, lo)
            hi = np.where(above, hi, mid)
        return 0.5 * (lo + hi)

    def gammabar(self, w):
        tail = np.clip(1.0 - np.asarray(w, dtype=float), 1e-300, 1.0)
        a = self._a_of_tail(tail)
        return np.clip(_sf(a) / tail, 0.0, 0.5)

    def delta_of_eps(self, eps):
        m = self.mu
        return float(max(0.0, ndtr(-eps / m + m / 2) - np.exp(eps) * ndtr(-eps / m - m / 2)))

    def eps_of_delta(self, delta):
        if self.delta_of_eps(0.0) <= delta:
            return 0.0
        hi = 1.0
        while self.delta_of_eps(hi) > delta:
            hi *= 2.0
        return float(brentq(lambda e: self.delta_of_eps(e) - delta, 0.0, hi, xtol=1e-12, rtol=1e-12))


class FourAtom:
    """The tight (eps, delta)-DP pair; also randomized response with a delta leak.

    Atoms: L = +inf (P = 0, Q = delta), L = -inf (P = delta, Q = 0),
    L = +eps and L = -eps carrying the remaining 1 - delta of each distribution.
    """

    family = "four_atom"

    def __init__(self, eps, delta):
        if eps < 0 or not 0 <= delta < 1:
            raise ValueError("need eps >= 0 and 0 <= delta < 1")
        self.eps, self.delta = float(eps), float(delta)
        self.g = 1.0 / (1.0 + np.exp(self.eps))
        self.e_opt = (1.0 - self.delta) * self.g

    def gammabar(self, w):
        w = np.asarray(w, dtype=float)
        tail = np.clip(1.0 - w, 1e-300, 1.0)
        err_above = np.clip(1.0 - self.delta - w, 0.0, None) * self.g
        return np.clip(err_above / tail, 0.0, 0.5)

    def delta_of_eps(self, eps):
        c = (1.0 - self.delta) / (1.0 + np.exp(self.eps))
        return float(self.delta + c * max(0.0, np.exp(self.eps) - np.exp(eps)))

    def eps_of_delta(self, delta):
        if delta < self.delta:
            return float("inf")
        if self.delta_of_eps(0.0) <= delta:
            return 0.0
        c = (1.0 - self.delta) / (1.0 + np.exp(self.eps))
        return float(np.log(np.exp(self.eps) - (delta - self.delta) / c))


class Laplace:
    """P = Lap(0, 1), Q = Lap(m, 1); pure m-DP."""

    family = "laplace"

    def __init__(self, m):
        if m <= 0:
            raise ValueError("m must be positive")
        self.m = float(m)
        self.atom = (1.0 + np.exp(-self.m)) / 2.0
        self.g = 1.0 / (1.0 + np.exp(self.m))
        half = np.exp(-self.m / 2.0)
        self.e_opt = float(self.atom * self.g + 0.5 * half * (1.0 - half))

    def gammabar(self, w):
        m = self.m
        tail = np.clip(1.0 - np.asarray(w, dtype=float), 1e-300, 1.0)
        inside = np.minimum(tail, self.atom)
        rest = np.clip(tail - self.atom, 0.0, None)
        # Continuous part: scores t in [0, m) with mass above t equal to e^{-m/2}(sinh(m/2) - sinh(t/2)).
        s = np.clip(np.sinh(m / 2.0) - rest * np.exp(m / 2.0), 0.0, None)
        t = 2.0 * np.arcsinh(s)
        err_cont = 0.5 * np.exp(-m / 2.0) * (np.exp(-t / 2.0) - np.exp(-m / 2.0))
        err = inside * self.g + np.where(rest > 0, err_cont, 0.0)
        return np.clip(err / tail, 0.0, 0.5)

    def delta_of_eps(self, eps):
        return float(max(0.0, 1.0 - np.exp((eps - self.m) / 2.0)))

    def eps_of_delta(self, delta):
        if delta >= 1.0:
            return 0.0
        return float(max(0.0, self.m + 2.0 * np.log1p(-delta)))


class GridPair:
    """Any pair given as log dQ/dP and mixture mass on a fine grid (used for the sub-sampled Gaussian)."""

    family = "grid"

    def __init__(self, log_lr, mass, name):
        mass = np.asarray(mass, dtype=float)
        log_lr = np.asarray(log_lr, dtype=float)
        self.name = name
        self.log_lr = log_lr
        self.mass = mass / mass.sum()
        score = np.abs(log_lr)
        err = np.exp(-score - np.logaddexp(0.0, -score))
        order = np.argsort(-score, kind="stable")
        self._cum_mass = np.concatenate([[0.0], np.cumsum(self.mass[order])])
        self._cum_err = np.concatenate([[0.0], np.cumsum((self.mass * err)[order])])
        self.e_opt = float(self._cum_err[-1])
        self.reach = float(np.max(log_lr))

    def gammabar(self, w):
        tail = np.clip(1.0 - np.asarray(w, dtype=float), 1e-300, 1.0)
        return np.clip(np.interp(tail, self._cum_mass, self._cum_err) / tail, 0.0, 0.5)

    def delta_of_eps(self, eps):
        if eps > self.reach:
            raise ValueError(f"grid reaches log dQ/dP = {self.reach:.3f}; delta({eps}) is not resolved")
        L = self.log_lr
        with np.errstate(over="ignore"):
            term = 2.0 * np.clip(1.0 - np.exp(np.minimum(eps - L, 700.0)), 0.0, None) / (1.0 + np.exp(-np.clip(L, -700, 700)))
        return float(np.sum(self.mass * term))

    def eps_of_delta(self, delta):
        if self.delta_of_eps(0.0) <= delta:
            return 0.0
        hi = min(self.reach, 1.0)
        while self.delta_of_eps(hi) > delta:
            if hi >= self.reach:
                raise ValueError("grid too short for this delta")
            hi = min(self.reach, 2.0 * hi)
        return float(brentq(lambda e: self.delta_of_eps(e) - delta, 0.0, hi, xtol=1e-10))


def subsampled_gaussian(mu, q, n_grid=400_000, span=14.0):
    """P = N(0, 1), Q = (1 - q) N(0, 1) + q N(mu, 1)."""
    edges = np.linspace(-span, mu + span, n_grid + 1)
    x = 0.5 * (edges[1:] + edges[:-1])
    dx = edges[1] - edges[0]
    log_lr = np.logaddexp(np.log1p(-q), np.log(q) + mu * x - mu * mu / 2.0)
    p = norm.pdf(x)
    mass = 0.5 * p * (1.0 + np.exp(log_lr)) * dx
    return GridPair(log_lr, mass, f"sgm(mu={mu},q={q})")


def gaussian_grid(mu, n_grid=400_000, span=14.0):
    """mu-GDP on a grid; only used to test the closed form."""
    edges = np.linspace(-span, mu + span, n_grid + 1)
    x = 0.5 * (edges[1:] + edges[:-1])
    dx = edges[1] - edges[0]
    log_lr = mu * x - mu * mu / 2.0
    mass = 0.5 * (norm.pdf(x) + norm.pdf(x - mu)) * dx
    return GridPair(log_lr, mass, f"gdp-grid(mu={mu})")


def family_member(family, theta, delta):
    """The null at parameter theta; theta increasing means less private."""
    if family == "gdp":
        return GDP(theta)
    if family == "four_atom":
        return FourAtom(theta, delta)
    if family == "laplace":
        return Laplace(theta)
    raise ValueError(f"unknown family {family}")


def family_eps(family, theta, delta):
    """The (eps, delta) statement a rejected null at theta is converted to."""
    if family == "four_atom":
        return float(theta)
    return family_member(family, theta, delta).eps_of_delta(delta)
