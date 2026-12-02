#!/usr/bin/env python3
"""Anti-reel example plate — rung-0 example, computed 2026-12-01.
Side A: psi_1(x) counted from the primes (sieve).
Side B: psi_1 rebuilt from Odlyzko's zeros via von Mangoldt's explicit
formula (truncated sum integrated numerically). Agreement measured on
midpoints between prime powers, per the spec's metric.
"""
import hashlib, math, os, sys
import numpy as np

# Package note (2026-12-01): this is the rung-0 example script that
# produced plate.png, preserved as run. The only change for the
# package is path resolution: the zeros table is this repo's
# reference/data/zeros_first_100000.txt (byte-identical to the file
# the example ran against; the sha256 printed below proves it), and
# the plate is written beside this script. The computation is
# unchanged.
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "reference", "data", "zeros_first_100000.txt")

raw = open(RAW, "rb").read()
print("zeros file sha256:", hashlib.sha256(raw).hexdigest())
gam = np.array([float(tok) for tok in raw.split()])
print("zeros parsed:", gam.size)
assert gam.size == 100000, gam.size
assert abs(gam[0] - 14.134725142) < 1e-6, gam[0]
assert np.all(np.diff(gam) > 0), "not strictly increasing"
print("gamma_1 check OK:", gam[0])

# ---- primes and prime powers (sieve, exact) ----
XMAX = 2000
sieve = np.ones(XMAX + 1, dtype=bool); sieve[:2] = False
for i in range(2, int(XMAX**0.5) + 1):
    if sieve[i]: sieve[i*i::i] = False
primes = np.nonzero(sieve)[0]
pp = []  # (prime power value, log p)
for p in primes:
    v, lp = int(p), math.log(int(p))
    while v <= XMAX:
        pp.append((v, lp)); v *= int(p)
pp.sort()
pp_val = np.array([v for v, _ in pp], float)
pp_w = np.array([w for _, w in pp], float)
print("prime powers <= 2000:", pp_val.size, "| pi(2000) =", primes[primes <= 2000].size)

def psi1_A(x):
    x = np.asarray(x, float)
    # sum log p * (x - p^k) over p^k <= x
    d = x[..., None] - pp_val[None, :]
    return (np.where(d > 0, d, 0.0) * pp_w[None, :]).sum(axis=-1)

def psi_A(x):
    x = np.asarray(x, float)
    return ((x[..., None] >= pp_val[None, :]) * pp_w[None, :]).sum(axis=-1)

# ---- Side B: truncated explicit formula for psi, integrated to psi_1 ----
t = np.arange(1.05, 200.0001, 0.01)
h = t[1] - t[0]
logt = np.log(t)
base = t - math.log(2 * math.pi) - 0.5 * np.log(1.0 - t**-2)

STAGES = [10, 100, 1000, 10000]
S = np.zeros_like(t)
stage_psiB = {}
done = 0
for stage in STAGES:
    while done < stage:
        blk = gam[done:min(done + 200, stage)]
        rho = 0.5 + 1j * blk
        E = np.exp(np.outer(logt, 1j * blk) + 0.5 * logt[:, None]) / rho[None, :]
        S += 2.0 * np.real(E.sum(axis=1))
        done += blk.size
    stage_psiB[stage] = base - S

def cumtrapz(y):
    return np.concatenate([[0.0], np.cumsum(0.5 * (y[1:] + y[:-1]) * h)])

# digits per stage on midpoints between prime powers in [10, 200]
pp200 = pp_val[pp_val <= 200]
mids = 0.5 * (pp200[:-1] + pp200[1:])
mids = mids[(mids >= 10) & (mids <= 200)]
A_mid = psi1_A(mids)
print(f"\ngrid: {mids.size} midpoints in [10,200]")
results = {}
psi1B = {}
for stage in STAGES:
    psi1B[stage] = cumtrapz(stage_psiB[stage])
    B_mid = np.interp(mids, t, psi1B[stage])
    d = np.abs(B_mid - A_mid)
    i = int(np.argmax(d))
    digits = -math.log10(d[i] / A_mid[i])
    results[stage] = (digits, d[i], mids[i])
    print(f"N={stage:>6}: max|delta|={d[i]:.4f} at x={mids[i]:.1f}  digits={digits:.2f}")

# inset: raw psi near the jumps at 125 (5^3) and 128 (2^7)
xi = np.arange(116.0, 136.0001, 0.01)
N_in = 2000
rho = 0.5 + 1j * gam[:N_in]
Ei = np.exp(np.outer(np.log(xi), 1j * gam[:N_in]) + 0.5 * np.log(xi)[:, None]) / rho[None, :]
psiB_in = xi - math.log(2 * math.pi) - 0.5 * np.log(1.0 - xi**-2) - 2.0 * np.real(Ei.sum(axis=1))
psiA_in = psi_A(xi)

# ---- render the plate ----
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG, FG, GOLD, CYAN, DIM = "#0d1117", "#e6e6e6", "#f0b429", "#38bdf8", "#8b949e"
fig = plt.figure(figsize=(11, 8.2), dpi=180)
fig.patch.set_facecolor(BG)
gs = fig.add_gridspec(3, 2, height_ratios=[3.1, 1.35, 1.5], hspace=0.42, wspace=0.24,
                      left=0.075, right=0.975, top=0.865, bottom=0.115)

fig.text(0.075, 0.955, "The primes, rebuilt from their spectrum", color=FG, fontsize=21, weight="bold")
fig.text(0.075, 0.918, "ψ₁(x) — counted from the primes vs rebuilt from the zeros of ζ  ·  von Mangoldt's explicit formula, 1895",
         color=DIM, fontsize=11.5)

ax = fig.add_subplot(gs[0, :]); ax.set_facecolor(BG)
ax.plot(t, psi1_A(t), color=GOLD, lw=2.2, label="counted from the primes (sieve)")
ax.plot(t, psi1B[100], color=DIM, lw=1.0, ls="--", label="from the first 100 zeros")
ax.plot(t, psi1B[10000], color=CYAN, lw=1.6, label="from the first 10,000 zeros")
ax.set_xlim(0, 200); ax.set_ylabel("ψ₁(x)", color=FG, fontsize=11)
ax.tick_params(colors=DIM); [s.set_color("#30363d") for s in ax.spines.values()]
ax.legend(loc="upper left", facecolor=BG, edgecolor="#30363d", labelcolor=FG, fontsize=10)
dg = results[10000][0]
ax.text(0.985, 0.30, f"agreement: {dg:.2f} digits", transform=ax.transAxes, color=CYAN,
        fontsize=16, weight="bold", ha="right")
ax.text(0.985, 0.185, f"measured on {mids.size} midpoints between prime powers,\nx ∈ [10, 200], first 10,000 zeros (Odlyzko's tables)",
        transform=ax.transAxes, color=DIM, fontsize=9.5, ha="right")

axr = fig.add_subplot(gs[1, :]); axr.set_facecolor(BG)
for stage, c, lw in ((100, DIM, 1.2), (10000, CYAN, 1.6)):
    B_mid_s = np.interp(mids, t, psi1B[stage])
    res = np.abs(B_mid_s - A_mid)
    axr.plot(mids, np.maximum(res, 1e-12), color=c, lw=lw, marker="o", ms=2.5,
             label=f"|error| at the grid midpoints, {stage:,} zeros")
axr.set_yscale("log"); axr.set_xlim(0, 200); axr.set_ylabel("abs. error", color=FG, fontsize=10)
axr.tick_params(colors=DIM); [s.set_color("#30363d") for s in axr.spines.values()]
axr.legend(loc="lower left", facecolor=BG, edgecolor="#30363d", labelcolor=FG, fontsize=9)

axi = fig.add_subplot(gs[2, 0]); axi.set_facecolor(BG)
axi.plot(xi, psiA_in, color=GOLD, lw=1.8, label="ψ counted")
axi.plot(xi, psiB_in, color=CYAN, lw=1.1, label="ψ from 2,000 zeros — ringing at the jumps")
axi.set_xlim(116, 136); axi.set_title("the honest part: truncation rings at prime powers (125, 128)",
                                       color=FG, fontsize=10.5, loc="left")
axi.tick_params(colors=DIM); [s.set_color("#30363d") for s in axi.spines.values()]
axi.legend(loc="upper left", facecolor=BG, edgecolor="#30363d", labelcolor=FG, fontsize=8.5)

axt = fig.add_subplot(gs[2, 1]); axt.set_facecolor(BG); axt.axis("off")
rows = "\n".join(f"first {s:>6,} zeros  →  {results[s][0]:.2f} digits" for s in STAGES)
axt.text(0.02, 0.98, "agreement by stage (measured, this run)", color=FG, fontsize=11, weight="bold", va="top")
axt.text(0.02, 0.80, rows, color=CYAN, fontsize=11.5, va="top", family="monospace")
axt.text(0.02, 0.16, "Every number on this plate was measured\nby the run that drew it. Nothing is promised\nin advance — the digits are the result.",
         color=DIM, fontsize=9.5, va="top")

fig.text(0.075, 0.045, "Zero free parameters  ·  zeros: Odlyzko's tables (Univ. of Minnesota)  ·  primes: sieve to 2,000  ·  grid published with the results",
         color=DIM, fontsize=9.5)
fig.text(0.075, 0.018, "Demonstrates a proven theorem (von Mangoldt, 1895). It proves nothing about the Riemann Hypothesis — and needs to.",
         color=FG, fontsize=10, style="italic")

out = os.path.join(HERE, "plate.png")
fig.savefig(out, facecolor=BG)
print("\nwrote", out)
