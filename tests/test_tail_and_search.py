import numpy as np
import pytest
from scipy.stats import binom

from famaudit.pairs import GDP, FourAtom, Laplace
from famaudit.search import critical_u, exceeds, p_value, reported_eps
from famaudit.simulate import audit_seed, one_audit
from famaudit.tail import tail


def test_no_cut_reduces_to_binomial():
    p = GDP(1.0)
    assert tail(p, 30, 100, 100) == pytest.approx(binom.cdf(30, 100, p.e_opt), rel=1e-10)


@pytest.mark.parametrize("mech,params,pair", [
    ("gaussian", {"mu": 1.0}, GDP(1.0)),
    ("rr", {"eps": 2.0, "delta": 0.05}, FourAtom(2.0, 0.05)),
    ("laplace", {"m": 0.8}, Laplace(0.8)),
])
def test_tail_matches_end_to_end_simulation(mech, params, pair):
    n, r, reps = 200, 40, 4000
    us = np.array([one_audit(mech, params, n, r, audit_seed(99, 0, i)) for i in range(reps)])
    for u in np.quantile(us, [0.1, 0.5]).astype(int):
        mc = float(np.mean(us <= u))
        se = np.sqrt(max(mc * (1 - mc), 1e-4) / reps)
        assert tail(pair, int(u), r, n) == pytest.approx(mc, abs=4.5 * se)


def test_p_value_rises_with_theta():
    for fam, thetas in (("gdp", [0.3, 0.6, 1.0, 1.5, 2.5]), ("four_atom", [0.5, 1.0, 2.0, 3.0]), ("laplace", [0.3, 0.8, 1.5])):
        ps = [p_value(fam, t, 1e-5, 30, 200, 1000) for t in thetas]
        assert ps == sorted(ps)


def test_repository_printed_input_reproduces():
    eps, _, status = reported_eps("gdp", 3641, 25000, 100000, 1e-5)
    assert status == "ok" and eps == pytest.approx(4.3013, abs=2e-3)


def test_exceeds_agrees_with_reported_eps():
    true_eps = Laplace(0.8).eps_of_delta(1e-5)
    for u in (40, 50, 55, 60, 65, 75):
        eps = reported_eps("gdp", u, 200, 1000, 1e-5)[0]
        if abs(eps - true_eps) > 1e-6:
            assert exceeds("gdp", true_eps, u, 200, 1000, 1e-5) == (eps > true_eps)


def test_critical_u_is_the_boundary():
    true_eps = 3.2
    uc = critical_u("gdp", true_eps, 200, 1000, 1e-2)
    assert exceeds("gdp", true_eps, uc, 200, 1000, 1e-2)
    assert not exceeds("gdp", true_eps, uc + 1, 200, 1000, 1e-2)


def test_laplace_scores_do_not_leak_the_bit_through_rounding():
    import numpy as np
    from famaudit.simulate import _outputs
    rng = np.random.default_rng(3)
    b = (rng.random(200_000) < 0.5).astype(np.int64)
    log_lr, _ = _outputs("laplace", {"m": 0.8}, b, rng)
    atom = np.abs(log_lr) >= 0.8
    assert set(np.unique(np.abs(log_lr[atom]))) == {0.8}
