import itertools
import math

from hypothesis import given, strategies as st

from ofnlab import model

rates = st.floats(1e-6, 1.0)
times = st.floats(0.0, 1e5)
probs = st.floats(0.0, 1.0)
secs = st.floats(0.1, 100.0)


@given(st.floats(1, 100), st.floats(1e-6, 0.1), st.floats(0.1, 3))
def test_encounter_rate_doubles_with_density(r, rho, v):
    assert math.isclose(model.encounter_rate(r, 2 * rho, v),
                        2 * model.encounter_rate(r, rho, v))


@given(rates, times, times)
def test_p_found_is_a_probability_that_grows(rate, a, b):
    early, late = sorted([a, b])
    assert 0 <= model.p_found(rate, early) <= model.p_found(rate, late) <= 1


@given(rates)
def test_median_means_half(rate):
    assert math.isclose(model.p_found(rate, model.median_time(rate)), 0.5)


@given(probs, probs, secs, secs)
def test_detection_is_a_probability(d, p_rx, dwell, t_adv):
    assert 0 <= model.detection_probability(d, p_rx, dwell, t_adv) <= 1


@given(probs, probs, secs, secs, secs)
def test_advertising_less_often_never_helps(d, p_rx, dwell, a, b):
    fast, slow = sorted([a, b])
    assert (model.detection_probability(d, p_rx, dwell, fast)
            >= model.detection_probability(d, p_rx, dwell, slow) - 1e-12)


@given(rates, probs, probs)
def test_reports_never_exceed_encounters(rate, pd, online):
    assert 0 <= model.report_rate(rate, pd, online) <= rate


@given(rates, st.floats(1, 1e5))
def test_constant_day_matches_simple_formula(rate, t):
    got = model.p_found_varying(lambda s: rate, t)
    assert math.isclose(got, model.p_found(rate, t), abs_tol=1e-9)


@given(st.integers(0, 8), probs)
def test_linkable_pairs_matches_brute_force(n, q):
    total = 0.0
    for heard in itertools.product([0, 1], repeat=n):
        k = sum(heard)
        total += q ** k * (1 - q) ** (n - k) * k * (k - 1) / 2
    assert math.isclose(model.linkable_pairs(n, q), total, abs_tol=1e-9)
