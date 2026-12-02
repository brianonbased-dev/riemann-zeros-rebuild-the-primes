#!/usr/bin/env python3
"""Self-checks for the reference pipeline (spec §3 step 3's unit
checks, extended): hand-computable values for side A, the G-series
derivative identity, and psi1_B's antiderivative evaluation checked
against direct numerical integration of psi_B (in u = log t, where
the oscillation period 2*pi/gamma is uniform).

    python3 reference/selfcheck.py     # exit 0 iff all checks pass
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid as grid_mod
import pipeline
import zeros_io

ok = True


def check(name, cond, detail):
    global ok
    print(f"{'PASS' if cond else 'FAIL'}  {name}: {detail}")
    ok = ok and cond


pp = grid_mod.prime_powers()

# Side A by hand: psi(10) = log(2^3 * 3^2 * 5 * 7) = log(2520).
got = float(pipeline.psi_A(np.array([10.0]), pp)[0])
check("psi_A(10)", abs(got - np.log(2520.0)) < 1e-12, f"{got:.15f} vs log(2520)")

# psi1_A(10) by hand from the prime powers <= 10.
terms = [(2, 2), (3, 3), (4, 2), (5, 5), (7, 7), (8, 2), (9, 3)]
want = sum(np.log(p) * (10 - v) for v, p in terms)
got = float(pipeline.psi1_A(np.array([10.0]), pp)[0])
check("psi1_A(10)", abs(got - want) < 1e-12, f"{got:.15f} vs {want:.15f}")

# G'(t) = -1/2 log(1 - t^-2), finite differences.
for t0 in (3.0, 10.0):
    h = 1e-6
    num = float((pipeline._G(np.array([t0 + h]), np.float64)
                 - pipeline._G(np.array([t0 - h]), np.float64))[0] / (2 * h))
    exact = -0.5 * np.log(1.0 - t0 ** -2)
    check(f"G'({t0:g})", abs(num - exact) < 1e-6, f"{num:.9f} vs {exact:.9f}")

# psi1_B antiderivative vs direct integration of psi_B in u = log t.
gammas = zeros_io.load_canonical(
    Path(__file__).resolve().parent / "data" / "zeros_canonical.csv")
gf = [float(g) for g in gammas]
mids = grid_mod.grid_midpoints()
for target in (25.0, 60.0, 120.0):
    x = float(mids[np.argmin(np.abs(mids - target))])
    u = np.linspace(np.log(2.0), np.log(x), 20001)
    t = np.exp(u)
    integ = np.trapz(pipeline.psi_B(t, gf, 1000) * t, u)
    direct = float(pipeline.psi1_B(np.array([x]), gf, 1000)[0])
    check(f"psi1_B({x}) antiderivative vs integrated psi_B",
          abs(integ - direct) < 0.25,
          f"integrated {integ:.6f} vs antiderivative {direct:.6f} "
          f"(|diff| {abs(integ - direct):.2e}; psi1_A(x) = "
          f"{float(pipeline.psi1_A(np.array([x]), pp)[0]):.3f})")

sys.exit(0 if ok else 1)
