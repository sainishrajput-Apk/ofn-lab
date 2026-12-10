"""Stage 1: simple Monte Carlo simulator (standard library only).

World: a square city of side `size` metres that wraps around at the edges.
One lost tag sits in the middle. `finders` people walk around randomly.
A finder that gets within `range_m` metres of the tag finds it.
We measure how many seconds pass until the first finder finds it.
"""
import math
import random
from dataclasses import dataclass


@dataclass
class Config:
    size: float = 1000.0      # city side length (m)
    finders: int = 100        # number of walking finders
    range_m: float = 10.0     # Bluetooth range (m)
    speed: float = 1.4        # walking speed (m/s)
    turn_prob: float = 0.05   # chance per second to pick a new direction
    dt: float = 1.0           # time step (s)
    max_time: float = 6 * 3600.0  # give up after this many seconds


def run_once(cfg: Config, rng: random.Random):
    """Run one fake city. Returns seconds until found, or None if never."""
    tag = cfg.size / 2
    xs = [rng.uniform(0, cfg.size) for _ in range(cfg.finders)]
    ys = [rng.uniform(0, cfg.size) for _ in range(cfg.finders)]
    ang = [rng.uniform(0, 2 * math.pi) for _ in range(cfg.finders)]
    step = cfg.speed * cfg.dt
    r2 = cfg.range_m ** 2
    half = cfg.size / 2
    t = 0.0
    while t < cfg.max_time:
        t += cfg.dt
        for i in range(cfg.finders):
            if rng.random() < cfg.turn_prob:
                ang[i] = rng.uniform(0, 2 * math.pi)
            xs[i] = (xs[i] + step * math.cos(ang[i])) % cfg.size
            ys[i] = (ys[i] + step * math.sin(ang[i])) % cfg.size
            dx = abs(xs[i] - tag)
            dy = abs(ys[i] - tag)
            if dx > half:
                dx = cfg.size - dx
            if dy > half:
                dy = cfg.size - dy
            if dx * dx + dy * dy <= r2:
                return t
    return None


def run_many(cfg: Config, runs: int, seed: int):
    """Run many fake cities. Same seed gives the same results."""
    rng = random.Random(seed)
    return [run_once(cfg, rng) for _ in range(runs)]
