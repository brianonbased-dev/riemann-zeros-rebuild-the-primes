// agreement-check.hs — the anti-reel verdict policy.
//
// Decides PASS/FAIL over integer summaries produced by the reference
// computation (results/convergence.csv, results/headline.json,
// fault-suite/fault_results.json): stage agreements in milli-digits
// (digits x 1000, integer) and fault outcomes as 0/1 flags.
// The .hs decides; it does not compute the spectrum.
//
// Return codes — the failing condition, named by code:
//   0        PASS
//   1..5     stage 10 / 100 / 1000 / 10000 / 100000 agreement below
//            its threshold (1500 / 2500 / 3500 / 4000 / 4500 milli-digits)
//   100 + k  fault FSk did not fire as specified
//            (k in 1, 3, 4, 5, 6, 7, 8, 9, 10)
// FS2 carries no forced expectation (spec section 6: it calibrates
// sensitivity) and is therefore not an input to the verdict.

export function stage_code(s10: i32, s100: i32, s1000: i32, s10000: i32, s100000: i32): i32 {
  if (s10 < 1500) {
    return 1
  }
  if (s100 < 2500) {
    return 2
  }
  if (s1000 < 3500) {
    return 3
  }
  if (s10000 < 4000) {
    return 4
  }
  if (s100000 < 4500) {
    return 5
  }
  return 0
}

export function fault_code(f1: i32, f3: i32, f4: i32, f5: i32, f6: i32, f7: i32, f8: i32, f9: i32, f10: i32): i32 {
  if (f1 == 0) {
    return 101
  }
  if (f3 == 0) {
    return 103
  }
  if (f4 == 0) {
    return 104
  }
  if (f5 == 0) {
    return 105
  }
  if (f6 == 0) {
    return 106
  }
  if (f7 == 0) {
    return 107
  }
  if (f8 == 0) {
    return 108
  }
  if (f9 == 0) {
    return 109
  }
  if (f10 == 0) {
    return 110
  }
  return 0
}

export function verdict(s10: i32, s100: i32, s1000: i32, s10000: i32, s100000: i32, f1: i32, f3: i32, f4: i32, f5: i32, f6: i32, f7: i32, f8: i32, f9: i32, f10: i32): i32 {
  let sc: i32 = stage_code(s10, s100, s1000, s10000, s100000)
  if (sc > 0) {
    return sc
  }
  return fault_code(f1, f3, f4, f5, f6, f7, f8, f9, f10)
}

function main(): i32 {
  // The rung-1 run's measured summaries (2026-12-01):
  // stages 3856 / 4590 / 5692 / 6997 / 8855 milli-digits;
  // faults FS1 = 0, FS3 = 1, FS4 = 1, FS5 = 1, FS6 = 0, FS7 = 1,
  // FS8 = 0, FS9 = 1, FS10 = 1 (fault-suite/fault_results.json).
  // This run's verdict is 101: FAIL, fault FS1 did not fire as
  // specified (fault-suite/FS_FINDINGS.md).
  return verdict(3856, 4590, 5692, 6997, 8855, 0, 1, 1, 1, 0, 1, 0, 1, 1)
}
