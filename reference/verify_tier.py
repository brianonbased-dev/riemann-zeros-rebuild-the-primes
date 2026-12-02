#!/usr/bin/env python3
"""Side B, verification tier (spec §3 step 5): mpmath at 50-digit
working precision, both sides evaluated at a published set of
individual points. The headline digits figure comes ONLY from this
tier (spec §2). If the tiers disagree, this tier is the record and
the discrepancy is reported, not averaged away.

    python3 reference/verify_tier.py

Points: the grid midpoints nearest to x = 25, 60, 150, 400, 900,
1500, 1950 (published in results/verification_points.csv).
Runs per point: HP100 (first-100-zeros high-precision table, N=100),
STD100 and STD1000 (first-100,000 table's 9-decimal values).
Headline rule, fixed here: the minimum digits across the published
points at STD1000 — the conservative figure at the largest N.
"""
import json, sys
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid as grid_mod
import pipeline
import zeros_io

ROOT = Path(__file__).resolve().parent.parent
mp.mp.dps = 50
TARGETS = [25, 60, 150, 400, 900, 1500, 1950]


def psi1_A_mp(x, pp):
    total = mp.mpf(0)
    for v, p, _ in pp:
        if v <= x:
            total += mp.log(p) * (x - v)
    return total


def F_mp(t, gamma_strings, n):
    s = mp.mpc(0)
    for gs in gamma_strings[:n]:
        rho = mp.mpc(mp.mpf(1) / 2, mp.mpf(gs))
        s += t ** (rho + 1) / (rho * (rho + 1))
    g = mp.mpf(0)
    for k in range(1, 81):
        g -= t ** (1 - 2 * k) / (2 * k * (2 * k - 1))
    return t * t / 2 - 2 * mp.re(s) - t * mp.log(2 * mp.pi) + g


def psi1_B_mp(x, gamma_strings, n):
    return F_mp(x, gamma_strings, n) - F_mp(mp.mpf(2), gamma_strings, n)


def digits_of(B, A):
    return float(-mp.log10(abs(B - A) / A))


def main():
    pp = grid_mod.prime_powers()
    mids = grid_mod.grid_midpoints()
    points = sorted({float(mids[np.argmin(np.abs(mids - t))]) for t in TARGETS})

    z_std = zeros_io.load_canonical(ROOT / "reference" / "data" / "zeros_canonical.csv")
    z_hp = zeros_io.parse_zeros100hp(
        (ROOT / "reference" / "data" / "zeros_first_100_high_precision.txt").read_text())
    gf = [float(g) for g in z_std]

    rows = []
    for xf in points:
        x = mp.mpf(int(round(2 * xf))) / 2  # midpoints are exact halves
        A = psi1_A_mp(x, pp)
        runs = {}
        for name, strings, n in (("HP100", z_hp, 100), ("STD100", z_std, 100),
                                 ("STD1000", z_std, 1000)):
            B = psi1_B_mp(x, strings, n)
            runs[name] = (B, digits_of(B, A))
        # Cross-tier discrepancy: float64 sweep vs this tier, same
        # inputs (STD), same points — reported, not averaged away.
        disc = {}
        for name, n in (("STD100", 100), ("STD1000", 1000)):
            sw = float(pipeline.psi1_B(np.array([xf]), gf, n)[0])
            disc[name] = abs(sw - float(runs[name][0]))
        rows.append({"x": xf, "A": A, "runs": runs, "disc": disc})
        print(f"x={xf}: A={mp.nstr(A, 12)} "
              f"HP100={runs['HP100'][1]:.3f} STD100={runs['STD100'][1]:.3f} "
              f"STD1000={runs['STD1000'][1]:.3f} digits; "
              f"|sweep-mp| STD1000={disc['STD1000']:.3e}")

    headline = min(r["runs"]["STD1000"][1] for r in rows)
    hp_headline = min(r["runs"]["HP100"][1] for r in rows)
    max_disc = max(r["disc"]["STD1000"] for r in rows)

    res = ROOT / "results"
    with (res / "verification_points.csv").open("w") as f:
        f.write("x,psi1_A,digits_HP100,digits_STD100,digits_STD1000,"
                "abs_sweep_minus_mp_STD100,abs_sweep_minus_mp_STD1000\n")
        for r in rows:
            f.write(f"{r['x']:.1f},{mp.nstr(r['A'], 20)},{r['runs']['HP100'][1]:.3f},"
                    f"{r['runs']['STD100'][1]:.3f},{r['runs']['STD1000'][1]:.3f},"
                    f"{r['disc']['STD100']:.3e},{r['disc']['STD1000']:.3e}\n")

    headline_doc = {
        "tier": "verification — mpmath, 50-digit working precision",
        "rule": "headline = minimum digits across the published points at N=1000 "
                "(first-100,000 table inputs, 9-decimal values)",
        "headline_digits": round(headline, 3),
        "headline_milli_digits": int(round(headline * 1000)),
        "N": 1000,
        "points_x": [r["x"] for r in rows],
        "x_range": [min(r["x"] for r in rows), max(r["x"] for r in rows)],
        "also_measured": {
            "HP100_min_digits": round(hp_headline, 3),
            "HP100_note": "N=100 with the high-precision table (1,023-decimal inputs): "
                          "the input-precision ceiling is not what limits agreement; "
                          "truncation is.",
            "max_abs_sweep_minus_verification_at_STD1000": max_disc,
            "cross_tier_note": "float64 sweep and 50-digit verification evaluated the "
                               "same truncated sums at the same points; the maximum "
                               "absolute discrepancy is recorded here, not averaged away.",
        },
    }
    (res / "headline.json").write_text(json.dumps(headline_doc, indent=2) + "\n")
    print(json.dumps(headline_doc, indent=2))


if __name__ == "__main__":
    main()
