"""Primary-endpoint decision, written to match PROTOCOL.md (Analysis plan)."""
from .stats import binom_test_greater, clopper_pearson, exact_mcnemar, wilson

NOMINAL = 0.05
TIE_MARGIN = 0.025
DISCORDANT_FLOOR = 20
CONTROL_CEILING = 0.075


def paired_indicators(audits, per_u, family):
    return [bool(per_u[str(a["u"])][family]["exceeds"]) for a in audits]


def primary_decision(audits, per_u, family, control, predicted=None):
    x = paired_indicators(audits, per_u, family)
    y = paired_indicators(audits, per_u, control)
    n = len(x)
    k_x, k_y = sum(x), sum(y)
    only_x = sum(a and not b for a, b in zip(x, y))
    only_y = sum(b and not a for a, b in zip(x, y))
    rate_x, rate_y = k_x / n, k_y / n
    wx, wy = wilson(k_x, n), wilson(k_y, n)
    cp_y = clopper_pearson(k_y, n)
    p_mcnemar = exact_mcnemar(only_x, only_y)
    p_over_nominal = binom_test_greater(k_x, n, NOMINAL)
    out = {"n_audits": n, "family": family, "control": control,
           "exceed_family": k_x, "exceed_control": k_y, "rate_family": rate_x, "rate_control": rate_y,
           "wilson95_family": wx, "wilson95_control": wy, "clopper_pearson95_control": cp_y,
           "discordant_family_only": only_x, "discordant_control_only": only_y,
           "mcnemar_exact_p": p_mcnemar, "binomial_p_family_above_nominal": p_over_nominal}
    if predicted is not None:
        lo, hi = _binom_interval(predicted, n, 0.99)
        out["predicted_rate_family"] = predicted
        out["predicted_99_interval_counts"] = [lo, hi]
        out["simulation_agrees_with_prediction"] = lo <= k_x <= hi
    if predicted is not None and not out["simulation_agrees_with_prediction"]:
        out["decision"] = "inconclusive: simulated count outside the 99 percent interval of the exact prediction"
    elif only_x + only_y < DISCORDANT_FLOOR and abs(rate_x - rate_y) > TIE_MARGIN:
        out["decision"] = "inconclusive: fewer discordant pairs than the floor"
    elif abs(rate_x - rate_y) <= TIE_MARGIN:
        out["decision"] = "tie: refutes the hypothesis"
    elif wx[0] > NOMINAL and p_mcnemar < 0.01 and only_x > only_y and cp_y[1] <= CONTROL_CEILING:
        out["decision"] = "supported"
    elif wx[1] <= NOMINAL:
        out["decision"] = "refuted: family exceedance not above nominal"
    elif cp_y[1] > CONTROL_CEILING:
        out["decision"] = "inconclusive: control exceedance above its ceiling"
    else:
        out["decision"] = "inconclusive"
    return out


def _binom_interval(p, n, conf):
    from scipy.stats import binom
    a = (1.0 - conf) / 2.0
    return int(binom.ppf(a, n, p)), int(binom.ppf(1.0 - a, n, p))
