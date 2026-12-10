import statistics

from ofnlab.model import encounter_rate, mean_time
from ofnlab.sim import Config, run_many


def test_same_seed_same_results():
    cfg = Config()
    assert run_many(cfg, 20, seed=7) == run_many(cfg, 20, seed=7)


def test_different_seed_different_results():
    cfg = Config()
    assert run_many(cfg, 20, seed=7) != run_many(cfg, 20, seed=8)


def test_straight_walkers_match_formula():
    cfg = Config(turn_prob=0.0)
    res = run_many(cfg, 200, seed=42)
    assert None not in res
    rate = encounter_rate(cfg.range_m, cfg.finders / cfg.size ** 2, cfg.speed)
    assert 0.75 < statistics.mean(res) / mean_time(rate) < 1.25
