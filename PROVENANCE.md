# Provenance — every input to the computation, pinned

_Ingested 2026-12-01 by `reference/ingest.py`. Re-running that script
reproduces every number on this page from the files in
`reference/data/`._

## Zeros — Andrew M. Odlyzko's tables

Source: Andrew M. Odlyzko, *Tables of zeros of the Riemann zeta
function*, University of Minnesota,
https://www-users.cse.umn.edu/~odlyzko/zeta_tables/

| Table | Source file | In this repo | Bytes | SHA-256 |
|---|---|---|---|---|
| First 100,000 zeros, accurate to within 3×10⁻⁹ | `zeros1` | `reference/data/zeros_first_100000.txt` | 1,800,000 | `3436c916a7878261ac183fd7b9448c9a4736b8bbccf1356874a6ce1788541632` |
| First 100 zeros, accurate to over 1,000 decimal places | `zeros2` | `reference/data/zeros_first_100_high_precision.txt` | 105,979 | `0439d90a4c025d1ab3ed25f2241f27afeb6d01e651d95672267783b859ee170f` |
| Zeros #10¹²+1 … #10¹²+10⁴ (γ − 267653395647), accurate to within 10⁻⁸ | `zeros3` | `reference/data/zeros_block_1e12.txt` | 180,287 | `75a1f1a978d5e3eddd16518f661d41a95a40b33782389ba02ec4ed0ce0764807` |

Canonical local table (parsed from the first table, index-pinned,
γ as decimal strings): `reference/data/zeros_canonical.csv` —
100,000 rows, SHA-256
`ab2d8514d17b76e067a43d411f76700a8016f3235551705f0c11db985e0abbc9`.

### Ingest validation (all passed, 2026-12-01)

- First-100,000 table: count = 100,000; γ strictly increasing;
  γ₁ = 14.134725142, matching the table's printed first value.
- High-precision table: count = 100; γ strictly increasing; γ₁
  matches the known value
  14.134725141734693790457251983562470270784257115699243175685567460149…
  (1,023 decimal places parsed per zero).
- Cross-check of the two tables: the first 100 γ of the 100,000
  table agree with the high-precision table to a maximum absolute
  difference of 4.99×10⁻¹⁰ — inside the 100,000 table's stated
  3×10⁻⁹ accuracy (the residual is its 9-decimal rounding).
- 10¹² block: 10,000 values; strictly increasing; first γ =
  267653395648.8475231278, matching the file's own header statement.

### Why ρ = ½ + iγ is a citation, not an assumption

The tables list γ for zeros **on** the critical line. Platt &
Trudgian (2021) rigorously verified that every zero of ζ up to
height 3×10¹² lies on the line; the first-100,000 table reaches
only γ ≈ 74,921, far inside the verified range. (The 10¹² block
sits at the edge of that range and is used here only as a
wrong-height fault input, never as data for the reconstruction.)

## Primes — computed, not downloaded

Sieve of Eratosthenes to x_max = 2,000, computed by
`reference/pipeline.py` at run time. Public cross-check: π(2000) =
303, verifiable against any published table. Prime powers ≤ 2,000: 333 (each value's prime base is unique, so
pairs (p, k) and distinct values coincide); the evaluation grid
derived from them is published at `results/grid.csv`.

## Constants

log(2π) and the −½ log(1 − x⁻²) term are part of von Mangoldt's
formula, not fitted parameters. **The formula has zero free
parameters.**
