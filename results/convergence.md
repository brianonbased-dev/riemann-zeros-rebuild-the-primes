# Convergence — sweep tier (float64)

Grid: 326 midpoints between consecutive prime powers, x in [10, 2000] (results/grid.csv). Metric per spec §5: digits = -log10(max|psi1_B - psi1_A| / psi1_A(x_worst)).

| Stage N | max |Δ| | at x | digits | milli-digits |
|---|---|---|---|---|
| 10 | 243.553197 | 1872.0 | 3.856 | 3856 |
| 100 | 36.976389 | 1698.0 | 4.590 | 4590 |
| 1,000 | 2.627581 | 1611.0 | 5.692 | 5692 |
| 10,000 | 0.200715 | 1998.0 | 6.997 | 6997 |
| 100,000 | 0.002600 | 1932.0 | 8.855 | 8855 |

psi1_B is evaluated through the termwise antiderivative of the truncated explicit formula, anchored at psi1(2) = 0 (see reference/pipeline.py); reference/selfcheck.py verifies that evaluation against direct numerical integration of psi_B.

The headline digits figure does NOT come from this tier — it comes from the verification tier (results/headline.json).
