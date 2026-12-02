# Validation — the HoloScript layer's receipts, and the gap where one should be

## What is here

- `anti-reel.holo` — the whole system as one composition: data
  sources with provenance objects, the two computation stages, the
  comparison, the fault suite as a named component, the receipt
  plate. (The immersive world, The Prime Staircase, is the next
  rung; the composition names it as a component-to-come via the
  ReceiptPlate object's note, and does not pretend it exists.)
- `agreement-check.hs` — the verdict policy as deterministic typed
  logic over integer summaries (milli-digits, 0/1 fault flags). It
  mirrors `fault-suite/fault_suite.py`'s verdict exactly: same
  thresholds (1500/2500/3500/4000/4500 milli-digits), same fault
  set (FS2 exempt, per spec §6), failing condition named by code.

## The verdict on this run's summaries

Fed the rung-1 run's measured integers (stages 3856/4590/5692/
6997/8855; FS1=0, FS3=1, FS4=1, FS5=1, FS6=0, FS7=1, FS8=0, FS9=1,
FS10=1), the policy returns **101 — FAIL, fault FS1 did not fire as
specified** (see `fault-suite/FS_FINDINGS.md`). That evaluation was
done by reading the policy, not by executing it — because of the
gap below. It is recorded as a hand evaluation, not a reader
receipt.

## The gap (spec §2, item A5) — no validation receipt exists

The spec requires the `.hs` to pass the WASM reader's
`validate_detailed`, with the receipt shipped here. **No route to
that reader worked on 2026-12-01.** Attempts, verbatim outcomes:

1. **HoloScript MCP** (the connector's `hs-mcp` CLI, the route to
   the hosted compile/validate tooling): blocked before any
   request was sent — the sandbox cannot draw the
   `custom.holoscript` credential (the credential surrogate
   returned HTTP 403: "this connector's credentials are not
   available to the sandbox"). No MCP tool was called.
2. **The MCP host directly**: `GET https://mcp.holoscript.net/`
   and `/health` both answer **HTTP 404** (checked 2026-12-01) —
   the service behind the connector is down, the same state Scale's
   first outsider pass found on 2026-11-30.
3. **The WASM reader from source** (`packages/compiler-wasm` in
   the HoloScript repo): this machine has no Rust toolchain
   (`cargo`/`rustc` absent), so the reader Spec v0.1 names could
   not be built or invoked directly.
4. **The published npm CLI**: not a route to this receipt — it does
   not route `.hs` through the WASM reader (gap item 3 of
   HoloScript issue #706, the dogfood wall), so its output would be
   a different reader's dialect, not the spec's validation.

So: **the `.holo` and `.hs` in this folder are authored against
Spec v0.1's measured vocabulary and the repo's own three-surface
tracer shapes, and are UNVALIDATED.** The first working route to
the WASM reader owes this package two receipts (`.hs`
validate_detailed, `.holo` canonical parse) — including if they
fail, in which case the failure is a finding about the language,
reported, not edited around silently (spec §3 step 7).

## The numerics gap list (spec §2, restated where a stranger hits it)

- **A1.** No arbitrary-precision numerics in any reader — the
  verification tier (50-digit) has no HoloScript home today; it
  runs in the Python reference computation.
- **A2.** No complex number type in the `.hs` WASM vocabulary —
  x^ρ is irreducibly complex work.
- **A3.** No rigorous interval arithmetic anywhere in the stack —
  a native port could not certify its error, only measure it
  against the other side (which is this artifact's method).
- **A4.** No data-table primitive at the scale of a 100,000-row
  zero table with provenance attached; the `.holo` composition
  references the table as an external sourced object.
- **A5.** The published CLI does not route `.hs` through the WASM
  reader — see the attempts above. This package inherits the gap;
  it does not hide it.
