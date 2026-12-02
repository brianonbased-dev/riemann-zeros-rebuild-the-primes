#!/usr/bin/env python3
"""Ingest Odlyzko's zero tables into a canonical local table, with validation.

Spec: anti-reel §3 step 1, §4. Run from the repo root:
    python3 reference/ingest.py
Reads the raw tables in reference/data/, validates them, writes
reference/data/zeros_canonical.csv (index, gamma as decimal strings,
from the first-100,000 table) and prints a JSON validation report
(the numbers PROVENANCE.md quotes).
"""
import hashlib, json, sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zeros_io import parse_zeros100k, parse_zeros100hp, parse_block1e12_offsets

DATA = Path(__file__).resolve().parent / "data"
FILES = {
    "zeros100k": DATA / "zeros_first_100000.txt",
    "zeros100hp": DATA / "zeros_first_100_high_precision.txt",
    "block1e12": DATA / "zeros_block_1e12.txt",
}
GAMMA1_PREFIX = "14.134725141734693790457251983562470270784257115699243175685567460149"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def parse_block1e12(p: Path) -> list[str]:
    # Values are gamma - 267653395647; the parser in zeros_io extracts
    # the offset decimals (the header's own decimal is comma-preceded
    # and excluded there).
    base = Decimal(267653395647)
    return [str(base + Decimal(v)) for v in parse_block1e12_offsets(p.read_text())]


def strictly_increasing(vals: list[str]) -> bool:
    ds = [Decimal(v) for v in vals]
    return all(b > a for a, b in zip(ds, ds[1:]))


def main() -> int:
    report = {"files": {}, "validation": {}}
    for key, p in FILES.items():
        report["files"][key] = {
            "name": p.name, "bytes": p.stat().st_size, "sha256": sha256(p),
        }

    z100k = parse_zeros100k(FILES["zeros100k"].read_text())
    z100hp = parse_zeros100hp(FILES["zeros100hp"].read_text())
    zblk = parse_block1e12(FILES["block1e12"])

    v = report["validation"]
    v["zeros100k_count"] = len(z100k)
    v["zeros100k_strictly_increasing"] = strictly_increasing(z100k)
    v["zeros100k_gamma1"] = z100k[0]
    v["zeros100k_gamma1_matches_printed"] = z100k[0] == "14.134725142"
    v["zeros100hp_count"] = len(z100hp)
    v["zeros100hp_strictly_increasing"] = strictly_increasing(z100hp)
    v["zeros100hp_gamma1_matches_known_prefix"] = z100hp[0].startswith(GAMMA1_PREFIX)
    # Cross-check: the 100k table claims accuracy within 3e-9; its
    # printed values are rounded to 9 decimals (<=0.5e-9 more).
    diffs = [abs(Decimal(a) - Decimal(b)) for a, b in zip(z100k[:100], z100hp)]
    v["crosscheck_first100_max_abs_diff"] = str(max(diffs))
    v["crosscheck_within_table_accuracy"] = bool(max(diffs) <= Decimal("3.5e-9"))
    v["block1e12_count"] = len(zblk)
    v["block1e12_strictly_increasing"] = strictly_increasing(zblk)
    v["block1e12_first_gamma"] = zblk[0]
    v["block1e12_first_matches_header"] = zblk[0] == "267653395648.8475231278"

    ok = (
        v["zeros100k_count"] == 100000 and v["zeros100k_strictly_increasing"]
        and v["zeros100k_gamma1_matches_printed"]
        and v["zeros100hp_count"] == 100 and v["zeros100hp_strictly_increasing"]
        and v["zeros100hp_gamma1_matches_known_prefix"]
        and v["crosscheck_within_table_accuracy"]
        and v["block1e12_count"] == 10000 and v["block1e12_strictly_increasing"]
        and v["block1e12_first_matches_header"]
    )
    v["all_passed"] = ok

    canon = DATA / "zeros_canonical.csv"
    with canon.open("w") as f:
        f.write("index,gamma\n")
        for i, g in enumerate(z100k, 1):
            f.write(f"{i},{g}\n")
    report["canonical_table"] = {"name": canon.name, "rows": len(z100k), "sha256": sha256(canon)}

    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
