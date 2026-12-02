#!/usr/bin/env python3
"""Side B, sweep tier (spec §3 step 4): the convergence table.

    python3 reference/sweep.py

Writes results/grid.csv (the published grid), results/convergence.csv
and .md (max |delta| and milli-digits per stage, on the grid), and
results/curves.csv (psi1 from both sides at 200 log-spaced points,
for the render layer).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid as grid_mod
import pipeline
import zeros_io
from agreement import agreement

ROOT = Path(__file__).resolve().parent.parent
STAGES = [10, 100, 1000, 10000, 100000]


def main():
    pp = grid_mod.prime_powers()
    points = grid_mod.grid_midpoints()
    gammas = zeros_io.load_canonical(ROOT / "reference" / "data" / "zeros_canonical.csv")
    gf = [float(g) for g in gammas]

    res_dir = ROOT / "results"
    res_dir.mkdir(exist_ok=True)
    with (res_dir / "grid.csv").open("w") as f:
        f.write("index,x\n")
        for i, x in enumerate(points, 1):
            f.write(f"{i},{x:.1f}\n")

    rows = []
    for n in STAGES:
        r = agreement(pipeline, gf, n, points, pp)
        rows.append((n, r))
        print(f"N={n:>6}: max|delta|={r['max_abs_delta']:.6f} at x={r['worst_x']:.1f} "
              f"digits={r['digits']:.3f} milli={r['milli_digits']}")

    with (res_dir / "convergence.csv").open("w") as f:
        f.write("stage_N,max_abs_delta,worst_x,digits,milli_digits\n")
        for n, r in rows:
            f.write(f"{n},{r['max_abs_delta']:.6f},{r['worst_x']:.1f},"
                    f"{r['digits']:.3f},{r['milli_digits']}\n")

    xs = np.exp(np.linspace(np.log(10.0), np.log(2000.0), 200))
    A = pipeline.psi1_A(xs, pp)
    B100 = pipeline.psi1_B(xs, gf, 100)
    B100k = pipeline.psi1_B(xs, gf, 100000)
    with (res_dir / "curves.csv").open("w") as f:
        f.write("x,psi1_A,psi1_B_N100,psi1_B_N100000\n")
        for row in zip(xs, A, B100, B100k):
            f.write(",".join(f"{v:.6f}" for v in row) + "\n")

    lines = ["# Convergence — sweep tier (float64)", "",
             f"Grid: {len(points)} midpoints between consecutive prime powers, "
             f"x in [10, 2000] (results/grid.csv). Metric per spec §5: "
             "digits = -log10(max|psi1_B - psi1_A| / psi1_A(x_worst)).", "",
             "| Stage N | max |Δ| | at x | digits | milli-digits |",
             "|---|---|---|---|---|"]
    for n, r in rows:
        lines.append(f"| {n:,} | {r['max_abs_delta']:.6f} | {r['worst_x']:.1f} "
                     f"| {r['digits']:.3f} | {r['milli_digits']} |")
    lines += ["",
              "psi1_B is evaluated through the termwise antiderivative of the "
              "truncated explicit formula, anchored at psi1(2) = 0 (see "
              "reference/pipeline.py); reference/selfcheck.py verifies that "
              "evaluation against direct numerical integration of psi_B.",
              "",
              "The headline digits figure does NOT come from this tier — it "
              "comes from the verification tier (results/headline.json)."]
    (res_dir / "convergence.md").write_text("\n".join(lines) + "\n")
    print("wrote results/grid.csv, results/convergence.{csv,md}, results/curves.csv")


if __name__ == "__main__":
    main()
