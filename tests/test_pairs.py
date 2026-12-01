import numpy as np
import pytest

from famaudit.pairs import GDP, FourAtom, GridPair, Laplace, gaussian_grid

W = np.array([0.0, 0.2, 0.5, 0.8, 0.95, 0.999])


@pytest.mark.parametrize("mu,delta,expected", [(0.4, 1e-5, 1.555), (1.0, 1e-5, 4.377), (0.8, 1e-6, 3.797), (2.0, 1e-5, 9.997)])
def test_gdp_eps_matches_closed_form_values(mu, delta, expected):
    assert GDP(mu).eps_of_delta(delta) == pytest.approx(expected, abs=1e-3)


@pytest.mark.parametrize("mu", [0.5, 1.0, 2.0])
def test_gdp_closed_form_matches_grid(mu):
    np.testing.assert_allclose(GDP(mu).gammabar(W), gaussian_grid(mu).gammabar(W), rtol=1e-6, atol=1e-9)
    assert GDP(mu).eps_of_delta(1e-5) == pytest.approx(gaussian_grid(mu).eps_of_delta(1e-5), abs=1e-6)


def _laplace_grid(m):
    e = np.linspace(-40.0, 40.0 + m, 800_001)
    x = 0.5 * (e[1:] + e[:-1])
    lp, lq = -np.abs(x) - np.log(2.0), -np.abs(x - m) - np.log(2.0)
    return GridPair(lq - lp, 0.5 * (np.exp(lp) + np.exp(lq)) * (e[1] - e[0]), "laplace-grid")


@pytest.mark.parametrize("m", [0.4, 0.8, 1.6])
def test_laplace_closed_form_matches_grid(m):
    grid = _laplace_grid(m)
    np.testing.assert_allclose(Laplace(m).gammabar(W), grid.gammabar(W), atol=1e-6)
    for eps in (0.0, m / 3, m / 2):
        assert Laplace(m).delta_of_eps(eps) == pytest.approx(grid.delta_of_eps(eps), abs=1e-6)


def test_four_atom_conversion_is_exact():
    p = FourAtom(3.2, 1e-2)
    assert p.eps_of_delta(1e-2) == pytest.approx(3.2, abs=1e-12)
    assert p.delta_of_eps(3.2) == pytest.approx(1e-2, abs=1e-15)
    assert p.eps_of_delta(1e-3) == float("inf")


@pytest.mark.parametrize("pair", [GDP(1.0), FourAtom(2.0, 1e-3), Laplace(0.8)])
def test_gammabar_at_zero_is_e_opt(pair):
    assert float(pair.gammabar(np.array([0.0]))[0]) == pytest.approx(pair.e_opt, rel=1e-9)


def test_gammabar_falls_as_privacy_weakens():
    for w in W[:-1]:
        g = [float(GDP(mu).gammabar(np.array([w]))[0]) for mu in (0.5, 1.0, 1.5, 2.0)]
        f = [float(FourAtom(e, 1e-4).gammabar(np.array([w]))[0]) for e in (0.5, 1.0, 2.0, 4.0)]
        lap = [float(Laplace(m).gammabar(np.array([w]))[0]) for m in (0.5, 1.0, 2.0)]
        assert g == sorted(g, reverse=True) and f == sorted(f, reverse=True) and lap == sorted(lap, reverse=True)
