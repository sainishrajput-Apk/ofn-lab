"""Toy rotating identifiers. NOT Apple's scheme and not for real security.

ASSUMPTION: the ID changes every ROTATION_S seconds (configurable).
"""
import hashlib
import hmac

ROTATION_S = 900  # ASSUMPTION: 15 minutes


def advertised_id(secret: bytes, t: float, rotation_s: float = ROTATION_S) -> bytes:
    """ID the tag broadcasts at time t (seconds)."""
    period = int(t // rotation_s)
    return hmac.new(secret, period.to_bytes(8, "big"), hashlib.sha256).digest()[:16]
