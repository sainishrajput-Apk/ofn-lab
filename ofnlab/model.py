"""The math (closed-form formulas)."""
import math


def encounter_rate(range_m: float, density: float, speed: float) -> float:
    """Finders meet a still tag at rate lambda = 2 * r * rho * v  (per second).

    range_m: Bluetooth range r (m); density: finders per square metre (rho);
    speed: walking speed v (m/s). Assumes finders walk in straight lines.
    """
    return 2.0 * range_m * density * speed


def detection_probability(duty: float, p_rx: float, dwell: float, t_adv: float) -> float:
    """Chance one encounter is detected: 1 - (1 - d*p_rx)^(D / T_adv).

    duty: scan duty cycle d (0..1); p_rx: packet success (0..1);
    dwell: seconds in range D; t_adv: advertising interval (s).
    """
    return 1.0 - (1.0 - duty * p_rx) ** (dwell / t_adv)


def report_rate(encounters: float, p_detect: float, p_online: float) -> float:
    """Reports per second: lambda_r = lambda * p_d * p_online."""
    return encounters * p_detect * p_online


def mean_time(rate: float) -> float:
    """Average seconds until first find: 1 / lambda."""
    return 1.0 / rate


def median_time(rate: float) -> float:
    """Median seconds until first find: ln(2) / lambda."""
    return math.log(2) / rate


def p_found(rate: float, t: float) -> float:
    """Probability the tag is found within t seconds: 1 - e^(-lambda*t)."""
    return 1.0 - math.exp(-rate * t)


def p_found_varying(rate_at, t: float, steps: int = 1000) -> float:
    """Day/night version: 1 - exp(-integral of rate_at(s) from 0 to t)."""
    h = t / steps
    area = sum(rate_at((i + 0.5) * h) for i in range(steps)) * h
    return 1.0 - math.exp(-area)


def linkable_pairs(tags: int, q: float) -> float:
    """Expected tag pairs one finder can link: n(n-1)/2 * q^2.

    ASSUMPTION (our simple model, not Apple's): the finder hears each of n
    tags independently with probability q, and can link any two it heard.
    """
    return tags * (tags - 1) / 2 * q * q
