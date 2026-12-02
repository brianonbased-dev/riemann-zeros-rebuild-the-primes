#!/usr/bin/env python3
"""The agreement metric (spec §5), shared by the sweep, the
verification cross-check, and the fault suite.

agreement = -log10(max|psi1_B - psi1_A| / psi1_A(x_worst)) over the
given points, also expressed in milli-digits (digits x 1000, integer)
— the integer form is what the .hs check consumes.
"""
import math

import numpy as np


def agreement(sides, gammas, n, points, pp, theta_a=False, dtype="float64", **bkw):
    if len(gammas) == 0:
        raise ValueError("empty zero list: refusing to score (no digits produced)")
    if n > len(gammas):
        raise ValueError(f"claimed N={n} exceeds supplied zeros ({len(gammas)})")
    A = sides.psi1_A(points, pp, theta_only=theta_a)
    B = sides.psi1_B(points, gammas, n, dtype=dtype, **bkw)
    d = np.abs(np.asarray(B, dtype=np.float64) - np.asarray(A, dtype=np.float64))
    i = int(np.argmax(d))
    if d[i] == 0.0:
        # Identical curves (a stub artifact, never an honest result):
        # agreement is unbounded; cap the integer form at a sentinel.
        return {"max_abs_delta": 0.0, "worst_x": float(points[i]),
                "digits": float("inf"), "milli_digits": 999999}
    digits = -math.log10(d[i] / A[i])
    return {
        "max_abs_delta": float(d[i]),
        "worst_x": float(points[i]),
        "digits": digits,
        "milli_digits": int(round(digits * 1000)),
    }
