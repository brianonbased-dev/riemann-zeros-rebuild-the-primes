#!/usr/bin/env python3
"""The two sides of the explicit formula (spec §1; §3 steps 3–5).

Side A — from the primes (exact): ψ and ψ₁ accumulated from the
prime-power table. ψ₁_A(x) = Σ_{p^k ≤ x} log p · (x − p^k).

Side B — from the zeros (sweep tier, float64): von Mangoldt's
explicit formula truncated at N zeros, in conjugate pairs. ψ₁_B is
evaluated through the termwise antiderivative

    F(t) = t²/2 − Σ_pairs 2·Re[t^{ρ+1} / (ρ(ρ+1))] − t·log(2π) + G(t),
    G(t) = −Σ_{k≥1} t^{1−2k} / (2k(2k−1)),   G'(t) = −½·log(1 − t⁻²),

anchored at ψ₁_B(2) = F(2) − F(2) = 0 — ψ vanishes on [1, 2), so
ψ₁(2) = 0 by definition, not by fitting to side A (the formula has
zero free parameters; the anchor is one of them not existing).
reference/selfcheck.py verifies this evaluation against direct
numerical integration of ψ_B.

The fault flags (drop_log2pi, sign) exist only so the fault suite
can inject FS5/FS6; honest runs never pass them.
"""
import numpy as np

_LOG2PI = np.log(2.0 * np.pi)
_K = np.arange(1, 61)
_G_DEN = (2.0 * _K * (2.0 * _K - 1.0))


def _weights(pp, theta_only):
    return np.array([np.log(p) if (k == 1 or not theta_only) else 0.0
                     for _, p, k in pp])


def psi1_A(x, pp, theta_only=False):
    x = np.asarray(x, dtype=np.float64)
    vals = np.array([v for v, _, _ in pp], dtype=np.float64)
    w = _weights(pp, theta_only)
    d = x[..., None] - vals[None, :]
    return (np.where(d > 0, d, 0.0) * w[None, :]).sum(axis=-1)


def psi_A(x, pp, theta_only=False):
    x = np.asarray(x, dtype=np.float64)
    vals = np.array([v for v, _, _ in pp], dtype=np.float64)
    w = _weights(pp, theta_only)
    return ((x[..., None] >= vals[None, :]) * w[None, :]).sum(axis=-1)


def _G(t, dtype):
    # G(t) = -sum_k t^{1-2k} / (2k(2k-1)); converges fast for t >= 2.
    k = _K.astype(dtype)
    den = (2.0 * k * (2.0 * k - 1.0)).astype(dtype)
    tt = t[:, None].astype(dtype)
    return -(tt ** (1.0 - 2.0 * k)[None, :] / den[None, :]).sum(axis=1)


def _F(t, gammas, n, dtype, drop_log2pi, sign):
    t = np.atleast_1d(np.asarray(t, dtype=np.float64)).astype(dtype)
    lx = np.log(t)
    s = np.zeros(t.shape, dtype=dtype)
    g = np.asarray(gammas[:n], dtype=dtype)
    for i in range(0, n, 4096):
        blk = g[i:i + 4096]
        rho = (0.5 + 1j * blk).astype(np.complex128 if dtype == np.float64 else np.complex64)
        expo = np.outer(lx, 1j * blk) + 1.5 * lx[:, None]
        if dtype == np.float32:
            expo = expo.astype(np.complex64)
        E = np.exp(expo) / (rho * (rho + 1.0))[None, :]
        s = s + 2.0 * np.real(E.sum(axis=1)).astype(dtype)
    out = (0.5 * t * t).astype(dtype) + sign * s
    if not drop_log2pi:
        out = out - t * dtype(_LOG2PI)
    return out + _G(t, dtype)


def psi1_B(x, gammas, n, dtype="float64", drop_log2pi=False, sign=-1):
    dt = np.float64 if dtype == "float64" else np.float32
    x = np.atleast_1d(np.asarray(x, dtype=np.float64))
    fx = _F(x, gammas, n, dt, drop_log2pi, sign)
    f2 = _F(np.array([2.0]), gammas, n, dt, drop_log2pi, sign)
    return (fx - f2[0]).astype(np.float64)


def psi_B(x, gammas, n, drop_log2pi=False, sign=-1):
    x = np.atleast_1d(np.asarray(x, dtype=np.float64))
    lx = np.log(x)
    s = np.zeros_like(x)
    g = np.asarray(gammas[:n], dtype=np.float64)
    for i in range(0, n, 4096):
        blk = g[i:i + 4096]
        rho = 0.5 + 1j * blk
        E = np.exp(np.outer(lx, 1j * blk) + 0.5 * lx[:, None]) / rho[None, :]
        s += 2.0 * np.real(E.sum(axis=1))
    out = x + sign * s - 0.5 * np.log(1.0 - x ** -2)
    if not drop_log2pi:
        out = out - _LOG2PI
    return out
