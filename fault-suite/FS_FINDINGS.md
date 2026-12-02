# Fault-suite findings — rung 1 (2026-12-01)

**The rung-1 verdict is FAIL.** Three of the spec's ten fault cases
(FS1, FS6, FS8) did not fire as specified against the finished
pipeline. This document is the record: what was measured, why, and
what it means. Nothing here was tuned after the fact — the stage
thresholds and case expectations were fixed in the suite before
either side was implemented (the stub run is preserved in
`stub_run.md`), and the numbers below are the runs' own outputs.

## The table (final run, suite as corrected for FS3 — see below)

Honest stages: N=10 → 3856, N=100 → 4590, N=1000 → 5692,
N=10000 → 6997, N=100000 → 8855 milli-digits — all above their
thresholds (1500/2500/3500/4000/4500).

| Case | Fired | Measured |
|---|---|---|
| FS1 corrupt zero +0.5 | **NO** | stage-1000 agreement 5692 → 5388 milli-digits (degradation 304; threshold 3500 not crossed) |
| FS2 corrupt zero +1e-6 | calibrated | sensitivity 0 milli-digits at the check's resolution |
| FS3 dropped zeros | YES | supplied-100 measures exactly the honest 100 stage (4590), 1102 short of the claimed stage |
| FS4 unpaired zero | YES | ingest validation refuses the duplicated γ |
| FS5 wrong constant | YES | stage-1000 agreement collapses 5692 → 2735 |
| FS6 sign flip | **NO** | stage-10 agreement 3856 → 2913 milli-digits (threshold 1500 not crossed) |
| FS7 θ for ψ | YES | inset error 0.53 (honest) vs 54.08 (θ) — the inset is a working instrument |
| FS8 float32 sweep | **NO** | stage-10000 agreement 6997 → 6949 milli-digits (a 48 milli-digit drop; the suite's "visible" bar was 300) |
| FS9 wrong-height zeros | YES | reconstruction measures 1901 milli-digits; ingest refuses the block on γ₁ |
| FS10 empty zero list | YES | refused at both layers; no digits produced |

## Diagnosis — why FS1, FS6, FS8 do not fire

The three misses share one cause: **the check's stage floors are
the wrong instrument for corruption-class faults, because the
truncated explicit formula is genuinely robust to them at these
stages.** Measured, not conjectured (build-time probes, unsmoothed
ψ on the same grid):

- **FS1.** One corrupted zero among 1,000 perturbs one term. In ψ
  the same corruption moves agreement 3.166 → 3.027 digits
  (max |Δ| 1.255 → 1.335); in ψ₁ the degradation grows with the
  stage as the honest error floor falls: −60 milli-digits at
  N=100 (noise), 304 at N=1000, 1483 at N=10000. The corruption is
  *seen* — it is simply smaller than the distance between the
  honest stage value and the floor. The spec's expectation (the
  check fails the run at stage 1000) does not hold at stage 1000.
- **FS6.** A sign flip changes the result by twice the zero-sum,
  and the zero-sum is a correction on top of x — never the dominant
  term. In ψ at stage 10: 1.919 → 1.593 digits (max |Δ| 15.3 →
  35.7). "Catastrophic divergence" does not occur in ψ or ψ₁ at
  any stage of this build; the flip roughly doubles the truncation
  error (943 milli-digits in ψ₁), which the floor does not catch.
- **FS8.** float32 costs 48 milli-digits at stage 10000. γ values
  at that stage are ≤ 9876, where float32 rounding is ~5×10⁻⁴ —
  the phases barely move. (At stage 100000, γ reaches 74,921 and
  the same fault would cost more; the suite's stage choice is part
  of the measurement.) The spec's operative FS8 assertion — the
  package never quotes a float32 figure as the headline — holds by
  construction: `results/headline.json` is written only by the
  verification tier.

FS2's calibration result belongs in the same picture: a 1e-6
corruption of one zero is below the milli-digit resolution of the
check at stage 1000. That is what the artifact can and cannot
detect, printed as the spec requires.

## The FS3 correction (disclosed)

The suite's first real run reported FS3 as NO. That run's FS3
assertion required the supplied-100 result to fall below the
stage-1000 *floor* (3500) — but the honest 100 stage measures
4590, above that floor, so the clause could never fire. The spec's
own FS3 text defines the check differently: "the check compares
against the measured 100-zero stage, not a theory number." The
suite was corrected to the spec's text (envelope: within 350
milli-digits of the measured 100 stage AND ≥ 350 short of the
claimed stage) and re-run; FS3 fires, exactly on the measured
stage (0 milli-digits of deviation). The first run's table is
preserved in the build log; this note is the correction's record.
No other assertion or threshold was changed.

## What would fix the check (proposed, NOT adopted in this build)

Carry the measured honest stage values in the check as per-stage
envelopes, alongside the floors: a run claiming stage N must
reproduce stage N's measured milli-digits within a stated
tolerance. On this build's numbers, a ±150 milli-digit envelope
catches FS1 (304 off), FS3 (1102 off), and FS6 (943 off) by name,
while the honest run reproduces itself exactly (the computation is
deterministic). That is a change to the spec's §6 and to the check
policy the `.hs` mirrors — it is proposed here as a spec amendment
for the desk and Joseph, and deliberately not adopted inside this
build: a fault suite that rewrites its own check mid-run proves
nothing.

## What the verdict means

The measured core is sound — the two sides agree to 8.855 digits
(sweep) / 5.633 digits (verification tier, conservative rule), the
ingest and refusal layers fire, the θ fault is caught by the inset,
the wrong-constant and wrong-height faults collapse the agreement
as designed. What failed is narrower and more useful: **three of
the spec's ten fault expectations were miscalibrated against the
formula's actual robustness, and the floor-based check they were
written against cannot see corruption-class faults.** The suite
did its job — it caught the check. The rung-1 package ships with
this FAIL on its face.
