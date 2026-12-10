from hypothesis import given, strategies as st

from ofnlab.protocol import ROTATION_S, advertised_id

secrets = st.binary(min_size=16, max_size=32)
periods = st.integers(0, 10**6)


@given(secrets, periods, st.integers(0, ROTATION_S - 1))
def test_id_is_stable_inside_a_period(secret, n, offset):
    start = n * ROTATION_S
    assert advertised_id(secret, start) == advertised_id(secret, start + offset)


@given(secrets, periods)
def test_id_changes_at_rotation(secret, n):
    assert (advertised_id(secret, n * ROTATION_S)
            != advertised_id(secret, (n + 1) * ROTATION_S))


@given(secrets)
def test_no_repeated_ids_in_a_week(secret):
    count = 7 * 24 * 3600 // ROTATION_S
    ids = {advertised_id(secret, i * ROTATION_S) for i in range(count)}
    assert len(ids) == count


@given(st.lists(secrets, min_size=2, max_size=2, unique=True), periods)
def test_two_tags_do_not_share_an_id(pair, n):
    a, b = (s.ljust(32, b"\1") for s in pair)
    if a != b:
        assert advertised_id(a, n * ROTATION_S) != advertised_id(b, n * ROTATION_S)
