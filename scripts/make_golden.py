"""Regenerate dashboard/src/golden.json from the Python model.

Run from the repo root:  python scripts/make_golden.py
The JavaScript tests (npm test in dashboard/) compare model.js to these values.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ofnlab import model as m  # noqa: E402


def rate_at(s):
    """Same day/night test rate as dashboard/test/model.test.mjs."""
    return 0.001 + 0.0005 * math.sin(s / 1000) ** 2


CASES = [
    ("encounterRate", m.encounter_rate, (10, 0.001, 1.4)),
    ("encounterRate", m.encounter_rate, (30, 0.0005, 1.0)),
    ("detectionProbability", m.detection_probability, (0.5, 0.8, 5, 2)),
    ("detectionProbability", m.detection_probability, (0.2, 0.9, 10, 2)),
    ("reportRate", m.report_rate, (0.03, 0.6, 0.5)),
    ("meanTime", m.mean_time, (0.004,)),
    ("medianTime", m.median_time, (0.004,)),
    ("pFound", m.p_found, (0.004, 600)),
    ("pFound", m.p_found, (0.0001, 3600)),
    ("linkablePairs", m.linkable_pairs, (50, 0.3)),
    ("pFoundVarying", lambda t: m.p_found_varying(rate_at, t), (600,)),
    ("pFoundVarying", lambda t: m.p_found_varying(rate_at, t), (3600,)),
    ("pFoundVarying", lambda t: m.p_found_varying(rate_at, t), (86400,)),
]

out = [{"fn": fn, "args": list(a), "expected": f(*a)} for fn, f, a in CASES]
path = ROOT / "dashboard" / "src" / "golden.json"
with open(path, "w") as fh:
    json.dump(out, fh, indent=1)
print("wrote", path, "with", len(out), "cases")
