#!/usr/bin/env python3
"""STUB sides — placeholders used exactly once: the fault suite is
run against these BEFORE either real side is implemented (spec §3
step 2), and must fail for the right reasons. Neither stub computes
anything real:

- side A stub returns the bare trend x^2/2 (no primes at all);
- side B stub returns the formula's smooth terms only (no zero-sum:
  it ignores the zero list entirely, so corrupting a zero changes
  nothing — the suite's sensitivity checks must catch that).

Do not use for any measurement.
"""
import numpy as np


def psi1_A(x, pp, theta_only=False):
    x = np.asarray(x, dtype=np.float64)
    return 0.5 * x * x


def psi_A(x, pp, theta_only=False):
    x = np.asarray(x, dtype=np.float64)
    return x.copy()


def psi1_B(x, gammas, n, dtype="float64", drop_log2pi=False, sign=-1):
    x = np.asarray(x, dtype=np.float64)
    out = 0.5 * x * x
    if not drop_log2pi:
        out = out - x * np.log(2.0 * np.pi)
    return out


def psi_B(x, gammas, n, drop_log2pi=False, sign=-1):
    x = np.asarray(x, dtype=np.float64)
    out = x - 0.5 * np.log(1.0 - x ** -2)
    if not drop_log2pi:
        out = out - np.log(2.0 * np.pi)
    return out
