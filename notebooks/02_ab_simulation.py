"""Simulated A/B test: real GA4 users, PLANTED treatment effect (simulation, not a real experiment).

Steps
1. Assign users to control/treatment with the same hash method as the A/A test (one chosen seed).
2. Plant an effect: each non-buyer in treatment becomes a buyer with probability q, so that the
   expected conversion lift is LIFT (relative). New buyers get a revenue value drawn from real buyers.
3. Analyse: SRM, two proportion z test, confidence interval, guardrail (revenue per user) with
   Welch test and bootstrap interval, decision rule.
4. Repeat the whole thing with many seeds to measure power and compare with the theory.
"""
import os
import hashlib
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(ROOT, "data", "cache", "user_level.parquet")
OUT_ONE = os.path.join(ROOT, "data", "ab_single_run.csv")
OUT_POWER = os.path.join(ROOT, "data", "ab_power_runs.csv")

LIFT = 0.10          # planted relative lift in purchase conversion
ALPHA = 0.05
MAIN_SEED = 2024
N_POWER_RUNS = 300
N_BOOT = 1000

df = pd.read_parquet(CACHE)
N = len(df)
purchased0 = df.purchased.to_numpy(dtype=np.float64)
revenue0 = df.revenue.to_numpy(dtype=np.float64)
buyer_revenue = revenue0[purchased0 == 1]
p_base = purchased0.mean()
q = LIFT * p_base / (1 - p_base)   # extra conversion chance among treated non-buyers
print(f"users {N}, baseline conversion {p_base:.4%}, planted lift {LIFT:.0%}, q = {q:.5f}")

base = np.fromiter(
    (int.from_bytes(hashlib.md5(u.encode()).digest()[:8], "little") for u in df.user_pseudo_id),
    dtype=np.uint64, count=N,
)
GOLDEN = np.uint64(0x9E3779B97F4A7C15)
M1 = np.uint64(0xBF58476D1CE4E5B9)
M2 = np.uint64(0x94D049BB133111EB)


def assign(seed):
    z = base + np.uint64(seed + 1) * GOLDEN
    z = (z ^ (z >> np.uint64(30))) * M1
    z = (z ^ (z >> np.uint64(27))) * M2
    z = z ^ (z >> np.uint64(31))
    return (z & np.uint64(1)).astype(bool)   # True = treatment


def plant(treat, rng):
    """Return purchased and revenue after the planted effect."""
    purchased = purchased0.copy()
    revenue = revenue0.copy()
    new = treat & (purchased0 == 0) & (rng.random(N) < q)
    purchased[new] = 1.0
    revenue[new] = rng.choice(buyer_revenue, size=int(new.sum()), replace=True)
    return purchased, revenue, int(new.sum())


def analyse(treat, purchased, revenue):
    t = treat; c = ~treat
    n1, n0 = t.sum(), c.sum()
    b1, b0 = purchased[t].sum(), purchased[c].sum()
    p1, p0 = b1 / n1, b0 / n0
    pp = (b1 + b0) / N
    z = (p1 - p0) / np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n0))
    p_primary = 2 * stats.norm.sf(abs(z))
    se = np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    diff = p1 - p0
    r1, r0 = revenue[t], revenue[c]
    m1, m0 = r1.mean(), r0.mean()
    tt = (m1 - m0) / np.sqrt(r1.var(ddof=1) / n1 + r0.var(ddof=1) / n0)
    p_rev = 2 * stats.norm.sf(abs(tt))
    z_srm = (n1 - N / 2) / np.sqrt(N / 4)
    return dict(n_control=int(n0), n_treat=int(n1), buyers_control=int(b0), buyers_treat=int(b1),
                conv_control=p0, conv_treat=p1, diff=diff, diff_lo=diff - 1.96 * se, diff_hi=diff + 1.96 * se,
                rel_lift=diff / p0, p_primary=p_primary,
                rpu_control=m0, rpu_treat=m1, rpu_diff=m1 - m0, p_revenue=p_rev,
                p_srm=2 * stats.norm.sf(abs(z_srm)))


# 1-3. One experiment, in full
rng = np.random.default_rng(MAIN_SEED)
treat = assign(MAIN_SEED)
purchased, revenue, n_new = plant(treat, rng)
res = analyse(treat, purchased, revenue)

# bootstrap interval for the revenue per user difference (guardrail)
r1, r0 = revenue[treat], revenue[~treat]
boot = np.empty(N_BOOT)
for i in range(N_BOOT):
    boot[i] = rng.choice(r1, r1.size).mean() - rng.choice(r0, r0.size).mean()
res["rpu_diff_boot_lo"], res["rpu_diff_boot_hi"] = np.percentile(boot, [2.5, 97.5])
res["planted_new_buyers"] = n_new
pd.DataFrame([res]).to_csv(OUT_ONE, index=False)

print("\n=== Single experiment ===")
print(f"SRM p = {res['p_srm']:.3f}  (control {res['n_control']}, treatment {res['n_treat']})")
print(f"Conversion: control {res['conv_control']:.3%}, treatment {res['conv_treat']:.3%}, "
      f"diff {res['diff']*100:.3f} pp [{res['diff_lo']*100:.3f}, {res['diff_hi']*100:.3f}], "
      f"relative lift {res['rel_lift']:.1%}, p = {res['p_primary']:.4f}")
print(f"Revenue per user: control {res['rpu_control']:.3f}, treatment {res['rpu_treat']:.3f}, "
      f"diff {res['rpu_diff']:.3f} [{res['rpu_diff_boot_lo']:.3f}, {res['rpu_diff_boot_hi']:.3f}] bootstrap, "
      f"Welch p = {res['p_revenue']:.3f}")
primary_ok = res["p_primary"] < ALPHA and res["diff"] > 0
guard_ok = not (res["rpu_diff_boot_hi"] < 0)
print("Decision:", "SHIP" if primary_ok and guard_ok else "DO NOT SHIP",
      f"(primary significant and positive: {primary_ok}; guardrail not significantly worse: {guard_ok})")

# 4. Power: repeat with different seeds
rows = []
for s in range(N_POWER_RUNS):
    rng_s = np.random.default_rng(10_000 + s)
    tr = assign(10_000 + s)
    pu, rv, _ = plant(tr, rng_s)
    r = analyse(tr, pu, rv)
    rows.append((s, r["p_primary"], r["diff"], r["p_revenue"]))
pw = pd.DataFrame(rows, columns=["run", "p_primary", "diff", "p_revenue"])
pw.to_csv(OUT_POWER, index=False)
power = ((pw.p_primary < ALPHA) & (pw["diff"] > 0)).mean()
rev_sig = (pw.p_revenue < ALPHA).mean()
n_arm = N / 2
p1 = p_base * (1 + LIFT)
se0 = np.sqrt(2 * p_base * (1 - p_base) / n_arm)
se1 = np.sqrt(p_base * (1 - p_base) / n_arm + p1 * (1 - p1) / n_arm)
theory = stats.norm.sf((1.96 * se0 - (p1 - p_base)) / se1)
print(f"\n=== Power over {N_POWER_RUNS} runs (lift {LIFT:.0%}) ===")
print(f"Share significant on primary: {power:.1%}   theory: {theory:.1%}")
print(f"Guardrail flagged as different in {rev_sig:.1%} of runs")
print("Mean estimated relative lift:", f"{(pw['diff'].mean() / p_base):.1%}")
