"""Stage 2: the math (closed-form formulas)."""
import math


def encounter_rate(range_m: float, density: float, speed: float) -> float:
    """Finders meet a still tag at rate lambda = 2 * r * rho * v  (per second).

    range_m: Bluetooth range r (m); density: finders per square metre (rho);
    speed: walking speed v (m/s). Assumes finders walk in straight lines.
    """
    return 2.0 * range_m * density * speed


def mean_time(rate: float) -> float:
    """Average seconds until first find: 1 / lambda."""
    return 1.0 / rate


def median_time(rate: float) -> float:
    """Median seconds until first find: ln(2) / lambda."""
    return math.log(2) / rate


def p_found(rate: float, t: float) -> float:
    """Probability the tag is found within t seconds: 1 - e^(-lambda*t)."""
    return 1.0 - math.exp(-rate * t)
