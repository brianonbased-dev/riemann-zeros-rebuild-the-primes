# The primes, rebuilt from their spectrum

> **This demonstrates a proven theorem (von Mangoldt, 1895). It
> proves nothing about the Riemann Hypothesis and claims nothing
> toward solving it.**
>
> **The zeros are data (Odlyzko's tables), the primes are counted
> (sieve), the formula has zero free parameters. Every number on
> this page was measured by the code in this repo, and the fault
> suite that tries to break it ships beside it.**
>
> **Agreement is reported at the stated N, x-range, and precision
> tier. More zeros would tighten it further; that is the theorem
> working, not a mystery deepening.**

## What this is

One object, computed two independent ways:

- **Side A — from the primes.** ψ₁(x), the integrated Chebyshev
  function, counted directly: a sieve of Eratosthenes, then
  Σ log p · (x − p^k) over prime powers. Elementary and exact.
- **Side B — from the zeros.** The same ψ₁ rebuilt by von
  Mangoldt's explicit formula from the nontrivial zeros of the
  Riemann zeta function — a spectrum computed without ever
  consulting the primes it rebuilds.

The artifact is the two computations **converging**, measured on a
published grid (midpoints between prime powers, x ∈ [10, 2000],
`results/grid.csv`):

| zeros used | agreement (sweep tier, float64) |
|---|---|
| 10 | 3.856 digits |
| 100 | 4.590 digits |
| 1,000 | 5.692 digits |
| 10,000 | 6.997 digits |
| 100,000 | **8.855 digits** |

**Headline figure (verification tier, mpmath at 50-digit
precision): 5.633 digits** — the minimum across seven published
points at N = 1,000 (`results/headline.json`,
`results/verification_points.csv`). The headline comes only from
the verification tier; the sweep tier's larger figure is reported
as the sweep's, and the cross-tier discrepancy (max 2.8×10⁻¹⁴) is
recorded, not averaged away.

![Receipt plate — example at reduced range (x in [10, 200], sweep tier, measured 6.82 digits at 10,000 zeros)](render/plate.png)

The plate above is the **receipt layer**: the shareable, checkable
image (this example was computed at a reduced range; the full
build's numbers are the tables above). The artifact's headline
form is a place, not a picture — see *The Prime Staircase*, below.

## The rung-1 verdict: FAIL — on the fault suite, by design of record

The fault suite (ten sabotage cases: corrupt a zero, drop 90% of
them, feed an empty list while claiming 100,000, feed zeros from
the wrong height…) was written **before** either side was
implemented, and run against the finished pipeline. Six cases
fired as specified, one calibrated the instrument's sensitivity,
and **three did not fire as specified**:

- **FS1** (one zero corrupted by 0.5): agreement degraded 304
  milli-digits — seen, but not enough to fail the run's stage
  check.
- **FS6** (sign flip): degraded 943 milli-digits — the zero-sum is
  a correction on top of x and never dominates it, so the flip is
  not the "catastrophic divergence" the spec expected.
- **FS8** (float32 sweep): cost 48 milli-digits, under the suite's
  "visible drop" bar.

The diagnosis — the floor-based check cannot see corruption-class
faults because the formula is genuinely robust to them at these
stages — and a proposed envelope-check amendment (deliberately
**not** adopted inside this build) are in
[`fault-suite/FS_FINDINGS.md`](fault-suite/FS_FINDINGS.md). The
suite caught the check. That is what it is for, and the FAIL ships
on the package's face rather than being tuned quiet.

## Re-run it

```sh
pip install -r requirements.txt
./run_all.sh        # ingest -> selfcheck -> sweep -> verification -> fault suite
```

`run_all.sh` reproduces every number in `results/` and the fault
suite's verdict (exit code is the fault suite's: nonzero while the
verdict is FAIL). Data is included (`reference/data/`), so the
package re-runs cold, offline, from this repo alone.

## Package map

- `PROVENANCE.md` — every input pinned: file names, byte sizes,
  SHA-256s, ingest validation results, and why ρ = ½ + iγ is a
  citation (Platt–Trudgian), not an assumption.
- `reference/` — the Python reference computation, which is the
  measured record: `ingest.py`, `pipeline.py` (both sides),
  `sweep.py`, `verify_tier.py`, `selfcheck.py`.
- `fault-suite/` — the ten cases (`fault_suite.py`), the stub run
  that proved the suite bites before the code existed
  (`stub_run.md`), the real results (`fault_results.md`), and the
  findings (`FS_FINDINGS.md`).
- `holoscript/` — `anti-reel.holo` (the composition) and
  `agreement-check.hs` (the verdict over integer summaries), with
  `VALIDATION.md`: the .hs validation receipt does **not** exist —
  no route to the WASM reader worked (MCP host answering 404,
  credential unavailable to the sandbox, no local Rust toolchain);
  the gap is recorded there with the attempts, alongside the
  numerics gap list A1–A5. The HoloScript layer is authored and
  **unvalidated**, and says so.
- `results/` — convergence tables, the published grid, the
  verification points, the headline figure.
- `render/` — the receipt-layer example plate and the script that
  drew it (it draws only from a measured run).

## The Prime Staircase

The headline form of this artifact is an **immersive world** — a
place a person enters on a phone or a headset: add zeros and watch
the prime staircase build around you, walk up to a prime power and
hear the ringing, drop in a corrupted zero and watch the world
catch it. The win is seeing the proof happen around you, not
points. It is the first room of a larger idea: a home where a
non-professional with an imagination — and their AI — can
experiment, hypothesize, and get a fair, immediate, certified test
back; the system certifies what holds and never claims the insight
or the proof.

**The world is not built yet.** It is the next rung. This package
is rung 1 — the verified core the experimenting stands on: the two
computations, the measured agreement, and the fault suite that
grades them. The spec this rung was built against is filed in the
HoloScript repo at `docs/anti-reel-explicit-formula-spec.md`,
including the 2026-12-01 amendment recording the immersive
direction.
