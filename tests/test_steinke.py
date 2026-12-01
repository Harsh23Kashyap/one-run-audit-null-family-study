import pytest
from scipy.stats import binom

from famaudit import steinke


def test_pure_dp_is_the_binomial_tail():
    q = 1 / (1 + 2.718281828459045 ** -1.0)
    assert steinke.p_value(1000, 100, 70, 1.0, 0.0) == pytest.approx(binom.sf(69, 100, q), rel=1e-12)


def test_windows_differ_when_delta_matters():
    a = steinke.p_value(1000, 200, 195, 3.0, 1e-4, "published")
    b = steinke.p_value(1000, 200, 195, 3.0, 1e-4, "shifted")
    assert a != pytest.approx(b, rel=1e-6)


def test_repository_printed_input():
    assert steinke.eps_lower_bound(100000, 25000, 25000 - 3641, 1e-5, window="shifted") == pytest.approx(1.7377, abs=1e-3)


def test_more_correct_guesses_give_larger_bounds():
    vals = [steinke.eps_lower_bound(1000, 200, v, 1e-5) for v in (150, 170, 190)]
    assert vals == sorted(vals)
