# Fault suite results — sides: sides_stub

Verdict: **FAIL** — stage 1000: agreement 2735 milli-digits below threshold 3500

Honest stages (milli-digits): N=10: 2735 (threshold 1500), N=100: 2735 (threshold 2500), N=1000: 2735 (threshold 3500), N=10000: 2735 (threshold 4000), N=100000: 2735 (threshold 4500)

| Case | Fault | Measured | Fired |
|---|---|---|---|
| FS1 | corrupt one zero (coarse): gamma_100 += 0.5 | stage-1000 milli-digits 2735 -> 2735 (degradation 0) | NO |
| FS2 | corrupt one zero (fine): gamma_100 += 1e-6 | stage-1000 milli-digits 2735 -> 2735 (sensitivity 0 milli-digits per 1e-6) | YES |
| FS3 | dropped zeros: claim N=1000, supply 100 | supplied-100 run measures 2735 milli-digits; honest 100 stage 2735, honest 1000 stage 2735 | YES |
| FS4 | unpaired zero: gamma_50 replaced by a duplicate of gamma_49 | validation refused: zeros not strictly increasing at 141.123707404 -> 141.123707404 (duplicated or unpaired entry: pairs or nothing) | YES |
| FS5 | wrong constant: -log(2pi) term dropped | stage-1000 milli-digits 2735 -> 999999 | NO |
| FS6 | sign flip: +sum instead of -sum | stage-10 milli-digits 2735 -> 2735 | NO |
| FS7 | primes-side fault: theta for psi (prime powers k>=2 unweighted) | inset max|err| honest 1.8379 vs theta 1.8379; psi1 grid under theta measures 2735 milli-digits (honest 2735) | NO |
| FS8 | precision fault: float32 sweep | stage-10000 milli-digits float64 2735 vs float32 2735 | NO |
| FS9 | wrong-height zeros: 10^12-block offsets fed as the first zeros | stage-'1000' milli-digits 2735 (threshold 3500); ingest gamma_1 check refuses the block: True | YES |
| FS10 | silent-success trap: empty zero list, N claimed = 100,000 | agreement() refused: True; loader validation refused: True; no digits produced | YES |

Expectations:
- FS1: degradation >= 500 milli-digits and stage 1000 below threshold
- FS2: none — sensitivity is reported either way
- FS3: within 350 milli-digits of the measured 100-zero stage and below the 1000 threshold
- FS4: ingest validation refuses (pairs or nothing)
- FS5: agreement collapses below the stage-1000 threshold
- FS6: catastrophic divergence: stage 10 below threshold
- FS7: inset check catches it: theta inset error > 1.0 and >= 0.5 above the honest inset error
- FS8: agreement ceiling visibly drops (>= 300 milli-digits); headline provenance stays the verification tier
- FS9: reconstruction fails loudly and ingest refuses the wrong-height table
- FS10: pipeline refuses at both layers; never renders the x-line alone as convergence
