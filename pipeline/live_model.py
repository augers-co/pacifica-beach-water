#!/usr/bin/env python3
"""The model behind the live forecast, by version.

The forecast is one equation with two inputs, the same in every version so far:
    z = b0 + b1 ln(1 + R3) + b2 log10(max(G, 1));   chance of a failed test = 1 / (1 + e^-z)
R3 is rain (mm) on the day and the two days before; G is the ground index through the
day before. A version fixes the three weights, the level cut-offs and the level names.

  0.1  models/forecast_v0_1.json  fitted to 243 county tests. Issued the forecasts from
       19 November to 15 December 2026. Frozen: pipeline/forecast_rule.py reproduces it.
  0.2  models/forecast_v0_2.json  the model in the paper (site-src/paper/): 448 tests at the
       creek mouth, 243 by the county and 205 by Surfrider. Issues the forecast from
       16 December 2026. pipeline/pooled_model.py and docs/review/refit/ rebuild it.

Both versions cut the levels at the same chances (50%, 70%, 85%), so a level has one key
(lower, usual, high, very_high) across versions and only its name differs. A forecast keeps
the chance and the name it was issued with: the log is never rewritten.

    python pipeline/live_model.py      print both versions and a short comparison
"""
import json
import math
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "0.2"                                            # the version that issues forecasts now
FILES = {"0.1": "forecast_v0_1.json", "0.2": "forecast_v0_2.json"}
KEYS = ("lower", "usual", "high", "very_high")


@lru_cache(maxsize=None)
def model(version=VERSION):
    return json.loads((ROOT / "models" / FILES[version]).read_text())


def coef(version=VERSION):
    c = model(version)["coefficients"]
    return c["b0"], c["b1"], c["b2"]


def levels(version=VERSION):
    """[(name, lowest chance in the level)], lowest level first."""
    return [(lv["name"], lv["min_p"]) for lv in model(version)["levels"]]


def chance(rain3_mm, ground_idx, version=VERSION):
    b0, b1, b2 = coef(version)
    z = b0 + b1 * math.log1p(float(rain3_mm)) + b2 * math.log10(max(float(ground_idx), 1.0))
    return 1.0 / (1.0 + math.exp(-z))


def _index(p, version):
    return max(i for i, (_, lo) in enumerate(levels(version)) if p >= lo)


def level(p, version=VERSION):
    return levels(version)[_index(p, version)][0]


def level_key(p, version=VERSION):
    return KEYS[_index(p, version)]


def key_of(name):
    """The key of a level name from any version."""
    for v in FILES:
        for k, (n, _) in zip(KEYS, levels(v)):
            if n == name:
                return k
    raise KeyError(name)


def odds(version=VERSION):
    """{key: what happened at that level on years hidden from the fit}."""
    return {key_of(r["level"]): r for r in model(version)["held_out"]["level_table"]}


if __name__ == "__main__":
    for v in FILES:
        m = model(v)
        print(f"version {v}: weights {coef(v)}, fitted to {m['data']['n']} tests, levels {levels(v)}")
    print("\nrain3 mm  ground   0.1    0.2")
    for r, g in ((0, 4), (0, 30), (0, 118), (5, 30), (25, 5), (25, 150), (60, 100)):
        print(f"{r:8} {g:7} {chance(r, g, '0.1'):6.3f} {chance(r, g, '0.2'):6.3f}   {level(chance(r, g, '0.2'))}")
