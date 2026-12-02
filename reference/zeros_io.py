#!/usr/bin/env python3
"""Zero-table parsing and validation — one home for the rules.

Validation is part of the result (spec §6, FS4/FS9/FS10): a table
that fails these checks is refused, never silently scored.
"""
from decimal import Decimal


def parse_zeros100k(text: str) -> list[str]:
    return text.split()


def parse_zeros100hp(text: str) -> list[str]:
    out, cur = [], None
    for tok in text.split():
        if "." in tok:
            if cur is not None:
                out.append(cur)
            cur = tok
        else:
            cur += tok
    if cur is not None:
        out.append(cur)
    return out


def parse_block1e12_offsets(text: str) -> list[str]:
    import re

    return re.findall(r"(?<![\d,])\d+\.\d{10}(?!\d)", text)


def validate_gamma_strings(gammas: list[str], expected_count: int | None = None,
                           expected_first: str | None = None) -> None:
    """Raise ValueError on any violation. Returns None when clean."""
    if len(gammas) == 0:
        raise ValueError("empty zero list: refusing to score a run with no zeros")
    if expected_count is not None and len(gammas) != expected_count:
        raise ValueError(
            f"count mismatch: claimed {expected_count}, supplied {len(gammas)}")
    if expected_first is not None and gammas[0] != expected_first:
        raise ValueError(
            f"first zero mismatch: expected {expected_first}, got {gammas[0]} "
            "(wrong table or wrong height block)")
    ds = [Decimal(g) for g in gammas]
    for a, b in zip(ds, ds[1:]):
        if not b > a:
            raise ValueError(
                f"zeros not strictly increasing at {a} -> {b} "
                "(duplicated or unpaired entry: pairs or nothing)")


def load_canonical(path) -> list[str]:
    """Load reference/data/zeros_canonical.csv with full validation."""
    lines = path.read_text().splitlines()
    assert lines[0] == "index,gamma", lines[0]
    gammas = []
    for i, line in enumerate(lines[1:], 1):
        idx, g = line.split(",")
        assert int(idx) == i, (idx, i)
        gammas.append(g)
    validate_gamma_strings(gammas, expected_count=100000, expected_first="14.134725142")
    return gammas
