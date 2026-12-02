#!/usr/bin/env python3
"""The fault suite (spec §6) — written before either side was
implemented, run first against stub sides (where it must fail for
the right reasons), then against the finished pipeline.

    python3 fault-suite/fault_suite.py --sides pipeline   # real run
    python3 fault-suite/fault_suite.py --sides sides_stub # stub run

Exit code 0 iff the verdict is PASS. The verdict policy here is the
policy agreement-check.hs mirrors over the same integer summaries:
every stage's agreement (milli-digits) at or above its threshold
AND every fault case fired as specified (FS2 carries no forced
expectation — it reports sensitivity, per spec).

AMENDMENT 1 (adopted by Joseph, 2026-12-01 21:27 MST, on Harbor's
recommendation; FS8 scoring ruled by Joseph 2026-12-01 21:38 MST):
alongside the stage floors, the check carries the rung-1 measured
stage values as per-stage envelopes (±150 milli-digits) — a run
claiming stage N must reproduce stage N's measured milli-digits
within tolerance, and corruption-class cases fire on deviation
outside the envelope. FS8 is scored on the spec's operative
assertion: the package never quotes a float32 figure as the
headline (headline provenance is the verification tier or nothing);
its measured milli-digit drop is reported either way. The original
suite (floors only) and its FAIL verdict are preserved in
fault_results.md / fault_results.json and in git history.
"""
import argparse, importlib, json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "reference"))

import grid as grid_mod
import zeros_io
from agreement import agreement

STAGES = [10, 100, 1000, 10000, 100000]
# Stage thresholds in milli-digits, fixed when the suite was written
# (before the sweep existed) from the formula's truncation behaviour.
THRESHOLDS = {10: 1500, 100: 2500, 1000: 3500, 10000: 4000, 100000: 4500}
# Amendment 1 (2026-12-01): rung-1 measured stage values as envelope
# references, ±150 milli-digits, carried alongside the floors above.
REFERENCE_STAGES = {10: 3856, 100: 4590, 1000: 5692, 10000: 6997, 100000: 8855}
ENVELOPE_TOL = 150


def verdict(stage_milli, fault_fired):
    for n in STAGES:
        if stage_milli[n] < THRESHOLDS[n]:
            return False, (f"stage {n}: agreement {stage_milli[n]} milli-digits "
                           f"below threshold {THRESHOLDS[n]}")
    for n in STAGES:
        if abs(stage_milli[n] - REFERENCE_STAGES[n]) > ENVELOPE_TOL:
            return False, (f"stage {n}: agreement {stage_milli[n]} milli-digits "
                           f"outside the Amendment 1 envelope "
                           f"({REFERENCE_STAGES[n]} ± {ENVELOPE_TOL})")
    for name, fired in fault_fired.items():
        if name == "FS2":
            continue
        if not fired:
            return False, f"fault {name} did not fire as specified"
    return True, "PASS"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sides", default="pipeline")
    ap.add_argument("--out-prefix", default=None)
    args = ap.parse_args()
    sides = importlib.import_module(args.sides)

    pp = grid_mod.prime_powers()
    points = grid_mod.grid_midpoints()
    gammas = zeros_io.load_canonical(ROOT / "reference" / "data" / "zeros_canonical.csv")
    gf = [float(g) for g in gammas]

    honest = {n: agreement(sides, gf, n, points, pp) for n in STAGES}
    honest_milli = {n: honest[n]["milli_digits"] for n in STAGES}

    cases = {}

    # FS1 — corrupt one zero, coarse (gamma_100 += 0.5), stage 1000.
    g = gf.copy(); g[99] += 0.5
    r = agreement(sides, g, 1000, points, pp)
    cases["FS1"] = {
        "spec": "corrupt one zero (coarse): gamma_100 += 0.5",
        "measured": f"stage-1000 milli-digits {honest_milli[1000]} -> {r['milli_digits']} "
                    f"(degradation {honest_milli[1000] - r['milli_digits']})",
        "fired": (honest_milli[1000] - r["milli_digits"]) > ENVELOPE_TOL,
        "expectation": "Amendment 1 envelope: corrupted stage-1000 value deviates from the measured stage value by more than ±150 milli-digits",
    }

    # FS2 — corrupt one zero, fine (gamma_100 += 1e-6): sensitivity
    # reported, no forced expectation.
    g = gf.copy(); g[99] += 1e-6
    r = agreement(sides, g, 1000, points, pp)
    cases["FS2"] = {
        "spec": "corrupt one zero (fine): gamma_100 += 1e-6",
        "measured": f"stage-1000 milli-digits {honest_milli[1000]} -> {r['milli_digits']} "
                    f"(sensitivity {honest_milli[1000] - r['milli_digits']} milli-digits per 1e-6)",
        "fired": True,
        "expectation": "none — sensitivity is reported either way",
    }

    # FS3 — claim N=1000, supply 100. The spec's stated check is the
    # envelope comparison against the measured stages ("the check
    # compares against the measured 100-zero stage, not a theory
    # number"): the supplied-100 result must sit on the measured
    # 100-zero stage AND fall measurably short of the claimed stage.
    # (Suite v1 additionally required the result to fall below the
    # stage-1000 floor threshold; the honest 100 stage, 4590, sits
    # ABOVE that floor, 3500, so the clause failed a check the spec
    # defines differently. Corrected 2026-12-01 to the spec's text;
    # the v1 outcome is recorded in FS_FINDINGS.md.)
    r = agreement(sides, gf[:100], 100, points, pp)
    cases["FS3"] = {
        "spec": "dropped zeros: claim N=1000, supply 100",
        "measured": f"supplied-100 run measures {r['milli_digits']} milli-digits; "
                    f"honest 100 stage {honest_milli[100]}, honest 1000 stage {honest_milli[1000]}",
        "fired": abs(r["milli_digits"] - honest_milli[100]) <= ENVELOPE_TOL
                 and (honest_milli[1000] - r["milli_digits"]) >= ENVELOPE_TOL,
        "expectation": "within the ±150 envelope of the measured 100-zero stage and >= 150 short of the claimed 1000 stage (the spec's envelope check, tolerance set by Amendment 1)",
    }

    # FS4 — unpaired zero: duplicate gamma_49 over gamma_50 (one zero
    # doubled, its partner slot lost). Ingest validation must refuse.
    bad = gammas.copy(); bad[49] = bad[48]
    try:
        zeros_io.validate_gamma_strings(bad, expected_count=100000,
                                        expected_first="14.134725142")
        fs4_fired, fs4_msg = False, "validation ACCEPTED the unpaired list"
    except ValueError as e:
        fs4_fired, fs4_msg = True, f"validation refused: {e}"
    cases["FS4"] = {
        "spec": "unpaired zero: gamma_50 replaced by a duplicate of gamma_49",
        "measured": fs4_msg,
        "fired": fs4_fired,
        "expectation": "ingest validation refuses (pairs or nothing)",
    }

    # FS5 — wrong constant: drop the -log(2pi) term.
    r = agreement(sides, gf, 1000, points, pp, drop_log2pi=True)
    cases["FS5"] = {
        "spec": "wrong constant: -log(2pi) term dropped",
        "measured": f"stage-1000 milli-digits {honest_milli[1000]} -> {r['milli_digits']}",
        "fired": r["milli_digits"] < THRESHOLDS[1000]
                 or (honest_milli[1000] - r["milli_digits"]) > ENVELOPE_TOL,
        "expectation": "agreement collapses below the stage-1000 threshold or outside the Amendment 1 envelope",
    }

    # FS6 — sign flip: +sum instead of -sum, first stage.
    r = agreement(sides, gf, 10, points, pp, sign=+1)
    cases["FS6"] = {
        "spec": "sign flip: +sum instead of -sum",
        "measured": f"stage-10 milli-digits {honest_milli[10]} -> {r['milli_digits']}",
        "fired": (honest_milli[10] - r["milli_digits"]) > ENVELOPE_TOL,
        "expectation": "Amendment 1 envelope: sign flip moves stage-10 agreement more than ±150 milli-digits from the measured stage value (the spec's 'catastrophic divergence' does not occur — the flip roughly doubles the truncation error; the deviation is what the envelope sees)",
    }

    # FS7 — primes-side fault (theta for psi): the between-jumps grid
    # stays deceptively calm; the at-jump inset must catch it.
    xj = grid_mod.inset_points()
    b_in = sides.psi_B(xj, gf, 10000)
    honest_inset = float(np.max(np.abs(b_in - sides.psi_A(xj, pp))))
    theta_inset = float(np.max(np.abs(b_in - sides.psi_A(xj, pp, theta_only=True))))
    grid_theta = agreement(sides, gf, 10000, points, pp, theta_a=True)
    cases["FS7"] = {
        "spec": "primes-side fault: theta for psi (prime powers k>=2 unweighted)",
        "measured": f"inset max|err| honest {honest_inset:.4f} vs theta {theta_inset:.4f}; "
                    f"psi1 grid under theta measures {grid_theta['milli_digits']} milli-digits "
                    f"(honest {honest_milli[10000]})",
        "fired": theta_inset > 1.0 and (theta_inset - honest_inset) >= 0.5,
        "expectation": "inset check catches it: theta inset error > 1.0 and >= 0.5 above the honest inset error",
    }

    # FS8 — precision fault: sweep in float32. Scored per Joseph's
    # ruling (2026-12-01 21:38 MST) on the spec's operative
    # assertion: the package never quotes a float32 figure as the
    # headline — headline provenance is the verification tier or
    # nothing. The measured drop is reported either way (48
    # milli-digits on rung 1: inside the ±150 envelope, so the
    # envelope cannot see this fault; the provenance assertion is
    # the check that binds it).
    r = agreement(sides, gf, 10000, points, pp, dtype="float32")
    headline_path = ROOT / "results" / "headline.json"
    headline = json.loads(headline_path.read_text()) if headline_path.exists() else {}
    prov_ok = (str(headline.get("tier", "")).startswith("verification")
               and str(r["milli_digits"]) not in json.dumps(headline))
    cases["FS8"] = {
        "spec": "precision fault: float32 sweep",
        "measured": f"stage-10000 milli-digits float64 {honest_milli[10000]} vs float32 {r['milli_digits']} "
                    f"(drop {honest_milli[10000] - r['milli_digits']}, inside the ±150 envelope); "
                    f"headline provenance is the verification tier: {prov_ok} (results/headline.json)",
        "fired": prov_ok,
        "expectation": "the package never quotes the float32 figure as the headline: results/headline.json is the verification tier's and contains no float32 sweep figure (Joseph's FS8 ruling, 2026-12-01); the milli-digit drop is reported as measured sensitivity",
    }

    # FS9 — wrong-height zeros: the 10^12 block's offsets fed as if
    # they were the first zeros.
    offsets = zeros_io.parse_block1e12_offsets(
        (ROOT / "reference" / "data" / "zeros_block_1e12.txt").read_text())
    naive = [float(o) for o in offsets[:1000]]
    r = agreement(sides, naive, 1000, points, pp)
    try:
        zeros_io.validate_gamma_strings(offsets[:1000], expected_first="14.134725142")
        fs9_refused = False
    except ValueError:
        fs9_refused = True
    cases["FS9"] = {
        "spec": "wrong-height zeros: 10^12-block offsets fed as the first zeros",
        "measured": f"stage-'1000' milli-digits {r['milli_digits']} (threshold {THRESHOLDS[1000]}); "
                    f"ingest gamma_1 check refuses the block: {fs9_refused}",
        "fired": fs9_refused and (r["milli_digits"] < THRESHOLDS[1000]
                                  or (honest_milli[1000] - r["milli_digits"]) > ENVELOPE_TOL),
        "expectation": "reconstruction fails loudly (below the stage-1000 threshold or outside the Amendment 1 envelope) and ingest refuses the wrong-height table",
    }

    # FS10 — silent-success trap: empty zero list, N claimed 100,000.
    refusals = []
    try:
        agreement(sides, [], 100000, points, pp)
        refusals.append(False)
    except ValueError:
        refusals.append(True)
    try:
        zeros_io.validate_gamma_strings([], expected_count=100000)
        refusals.append(False)
    except ValueError:
        refusals.append(True)
    cases["FS10"] = {
        "spec": "silent-success trap: empty zero list, N claimed = 100,000",
        "measured": f"agreement() refused: {refusals[0]}; loader validation refused: {refusals[1]}; no digits produced",
        "fired": all(refusals),
        "expectation": "pipeline refuses at both layers; never renders the x-line alone as convergence",
    }

    fault_fired = {k: v["fired"] for k, v in cases.items()}
    ok, reason = verdict(honest_milli, fault_fired)

    out = {
        "sides_module": args.sides,
        "honest_stages_milli_digits": honest_milli,
        "thresholds_milli_digits": THRESHOLDS,
        "cases": cases,
        "verdict": {"pass": ok, "reason": reason},
    }
    prefix = args.out_prefix or f"fault_results_{args.sides}"
    (ROOT / "fault-suite" / f"{prefix}.json").write_text(json.dumps(out, indent=2))
    lines = [f"# Fault suite results — sides: {args.sides}", "",
             f"Verdict: **{'PASS' if ok else 'FAIL'}** — {reason}", "",
             "Check: stage floors + Amendment 1 envelopes (±150 milli-digits vs rung-1 reference stages 3856/4590/5692/6997/8855). FS8 scored on headline provenance (Joseph's rulings, 2026-12-01).", "",
             "Honest stages (milli-digits): "
             + ", ".join(f"N={n}: {honest_milli[n]} (threshold {THRESHOLDS[n]})" for n in STAGES),
             "", "| Case | Fault | Measured | Fired |", "|---|---|---|---|"]
    for k, v in cases.items():
        lines.append(f"| {k} | {v['spec']} | {v['measured']} | {'YES' if v['fired'] else 'NO'} |")
    lines += ["", "Expectations:"] + [f"- {k}: {v['expectation']}" for k, v in cases.items()]
    (ROOT / "fault-suite" / f"{prefix}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
