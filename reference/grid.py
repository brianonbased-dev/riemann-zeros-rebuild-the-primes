#!/usr/bin/env python3
"""Grid machinery: sieve, prime powers, the published evaluation grid.

The grid is fixed before any run (spec §5): midpoints between
consecutive prime powers, restricted to [10, 2000]. ψ is flat at
those points, so the ψ₁ comparison there is meaningful. This module
is infrastructure shared by both sides and the fault suite — it is
neither side.
"""
import numpy as np

X_MAX = 2000


def primes_upto(xmax: int) -> list[int]:
    sieve = bytearray([1]) * (xmax + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(xmax ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i, s in enumerate(sieve) if s]


def prime_powers(xmax: int = X_MAX) -> list[tuple[int, int, int]]:
    """All (value, prime, exponent) with prime**exponent <= xmax."""
    out = []
    for p in primes_upto(xmax):
        v, k = p, 1
        while v <= xmax:
            out.append((v, p, k))
            v *= p
            k += 1
    out.sort()
    return out


def grid_midpoints(xmax: int = X_MAX) -> np.ndarray:
    """Midpoints between consecutive prime powers, within [10, xmax]."""
    vals = [v for v, _, _ in prime_powers(xmax)]
    mids = [(a + b) / 2.0 for a, b in zip(vals, vals[1:])]
    return np.array([m for m in mids if 10.0 <= m <= xmax], dtype=np.float64)


def inset_points(xmax: int = X_MAX) -> np.ndarray:
    """Points just above prime powers p^k (k >= 2) in [100, xmax]:
    where the unsmoothed ψ jumps by log p for a reason θ cannot see."""
    return np.array(
        [v + 0.25 for v, _, k in prime_powers(xmax) if k >= 2 and 100 <= v <= xmax],
        dtype=np.float64,
    )
