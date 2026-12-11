#!/usr/bin/env python3
"""CVSS 3.1 base-score calculator. Stdlib only.

Usage:
    python scripts/cvss.py "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
    python scripts/cvss.py AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H

Prints the base score and severity rating. Importable: score(vector) -> (float, str).
Implements the official CVSS v3.1 base formula (FIRST.org specification).
"""
from __future__ import annotations

import math
import sys

AV = {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2}
AC = {"L": 0.77, "H": 0.44}
UI = {"N": 0.85, "R": 0.62}
PR_U = {"N": 0.85, "L": 0.62, "H": 0.27}
PR_C = {"N": 0.85, "L": 0.68, "H": 0.5}
IMPACT = {"N": 0.0, "L": 0.22, "H": 0.56}
REQUIRED = ("AV", "AC", "PR", "UI", "S", "C", "I", "A")


def _roundup(x: float) -> float:
    """CVSS 3.1 Roundup: smallest number, to 1 decimal, that is >= x."""
    i = int(round(x * 100000))
    if i % 10000 == 0:
        return i / 100000.0
    return (math.floor(i / 10000) + 1) / 10.0


def rating(sc: float) -> str:
    if sc == 0:
        return "None"
    if sc < 4.0:
        return "Low"
    if sc < 7.0:
        return "Medium"
    if sc < 9.0:
        return "High"
    return "Critical"


def parse(vector: str) -> dict:
    v = vector.strip()
    if v.upper().startswith("CVSS:"):
        v = v.split("/", 1)[1]
    metrics = {}
    for part in v.split("/"):
        if not part:
            continue
        k, _, val = part.partition(":")
        metrics[k.upper()] = val.upper()
    missing = [m for m in REQUIRED if m not in metrics]
    if missing:
        raise ValueError(f"missing metrics: {','.join(missing)}")
    return metrics


def score(vector: str) -> tuple[float, str]:
    m = parse(vector)
    scope_changed = m["S"] == "C"
    pr = (PR_C if scope_changed else PR_U)[m["PR"]]
    iss = 1 - (1 - IMPACT[m["C"]]) * (1 - IMPACT[m["I"]]) * (1 - IMPACT[m["A"]])
    if scope_changed:
        impact = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15
    else:
        impact = 6.42 * iss
    expl = 8.22 * AV[m["AV"]] * AC[m["AC"]] * pr * UI[m["UI"]]
    if impact <= 0:
        base = 0.0
    elif scope_changed:
        base = _roundup(min(1.08 * (impact + expl), 10))
    else:
        base = _roundup(min(impact + expl, 10))
    return base, rating(base)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        sc, rat = score(argv[1])
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"{sc}  {rat}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
