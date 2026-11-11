"""A/A test on real GA4 user level data.

Idea: split the same users into two groups 1000 times, with a different seed each time.
Nothing differs between the groups, so a valid pipeline should give about 5 percent
significant results at alpha 0.05 (false positives), and p-values close to uniform.

Hash: md5 of user_pseudo_id gives a stable 64 bit number per user (computed once).
For each seed it is mixed with splitmix64 (vectorised), and the lowest bit is the group.
Same user and same seed always give the same group.
"""
import os
import numpy as np
import pandas as pd
import pandas_gbq
import hashlib
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(ROOT, "data", "cache", "user_level.parquet")
OUT_CSV = os.path.join(ROOT, "data", "aa_test_results.csv")
OUT_FIG = os.path.join(ROOT, "docs", "figures", "aa_pvalue_hist.png")
N_SEEDS = 1000
ALPHA = 0.05

os.makedirs(os.path.dirname(CACHE), exist_ok=True)
os.makedirs(os.path.dirname(OUT_FIG), exist_ok=True)

# 1. Load the user level table (cached locally, not committed)
if os.path.exists(CACHE):
    df = pd.read_parquet(CACHE)
else:
    df = pandas_gbq.read_gbq(
        "SELECT user_pseudo_id, purchased, revenue "
        "FROM `ga4-growth-515713.growth_lab.user_level`",
        project_id="ga4-growth-515713", location="US", progress_bar_type=None,
    )
    df.to_parquet(CACHE)
print("users:", len(df), "buyers:", int(df.purchased.sum()))

purchased = df.purchased.to_numpy(dtype=np.float64)
revenue = df.revenue.to_numpy(dtype=np.float64)
revenue_sq = revenue ** 2
N = len(df)

# 2. Stable base hash per user (once)
base = np.fromiter(
    (int.from_bytes(hashlib.md5(u.encode()).digest()[:8], "little") for u in df.user_pseudo_id),
    dtype=np.uint64, count=N,
)

GOLDEN = np.uint64(0x9E3779B97F4A7C15)
M1 = np.uint64(0xBF58476D1CE4E5B9)
M2 = np.uint64(0x94D049BB133111EB)


def group_for_seed(seed: int) -> np.ndarray:
    """Return boolean array: True = group 1, False = group 0."""
    x = base + np.uint64(seed + 1) * GOLDEN
    z = x
    z = (z ^ (z >> np.uint64(30))) * M1
    z = (z ^ (z >> np.uint64(27))) * M2
    z = z ^ (z >> np.uint64(31))
    return (z & np.uint64(1)).astype(bool)


# 3. Repeat the A/A split
rows = []
for seed in range(N_SEEDS):
    g = group_for_seed(seed)
    gf = g.astype(np.float64)
    n1 = gf.sum(); n0 = N - n1
    b1 = purchased @ gf; b0 = purchased.sum() - b1
    # primary: two proportion z test (pooled)
    p1, p0 = b1 / n1, b0 / n0
    pp = (b1 + b0) / N
    z = (p1 - p0) / np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n0))
    p_primary = 2 * stats.norm.sf(abs(z))
    # guardrail: revenue per user, Welch t (n is large, normal approximation)
    s1 = revenue @ gf; s0 = revenue.sum() - s1
    q1 = revenue_sq @ gf; q0 = revenue_sq.sum() - q1
    m1, m0 = s1 / n1, s0 / n0
    v1 = (q1 - n1 * m1 ** 2) / (n1 - 1); v0 = (q0 - n0 * m0 ** 2) / (n0 - 1)
    t = (m1 - m0) / np.sqrt(v1 / n1 + v0 / n0)
    p_rev = 2 * stats.norm.sf(abs(t))
    # SRM: observed split against planned 50/50
    z_srm = (n1 - N / 2) / np.sqrt(N / 4)
    p_srm = 2 * stats.norm.sf(abs(z_srm))
    rows.append((seed, int(n0), int(n1), int(b0), int(b1), p_primary, p_rev, p_srm))

res = pd.DataFrame(rows, columns=["seed", "n0", "n1", "buyers0", "buyers1", "p_primary", "p_revenue", "p_srm"])
res.to_csv(OUT_CSV, index=False)

# 4. Summary
print("\nFalse positive rate at alpha =", ALPHA, "over", N_SEEDS, "A/A splits")
for col, name in [("p_primary", "primary (purchase conversion)"),
                  ("p_revenue", "guardrail (revenue per user)"),
                  ("p_srm", "SRM check")]:
    rate = (res[col] < ALPHA).mean()
    ks = stats.kstest(res[col], "uniform")
    print(f"  {name:32s} {rate:6.1%}   KS vs uniform p = {ks.pvalue:.3f}")
lo, hi = stats.binom.interval(0.95, N_SEEDS, ALPHA)
print(f"Expected count of significant runs if valid: {N_SEEDS*ALPHA:.0f}, 95 percent range {lo/N_SEEDS:.1%} to {hi/N_SEEDS:.1%}")
print("Group size min/max:", res.n1.min(), res.n1.max(), "of", N)

# 5. Figure
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for a, col, title in [(ax[0], "p_primary", "Purchase conversion (primary)"),
                      (ax[1], "p_revenue", "Revenue per user (guardrail)")]:
    a.hist(res[col], bins=20, range=(0, 1), color="#4C78A8", edgecolor="white")
    a.axhline(N_SEEDS / 20, color="#E45756", linestyle="--", label="uniform expectation")
    a.set_title(title); a.set_xlabel("p-value")
ax[0].set_ylabel("A/A splits"); ax[0].legend(frameon=False)
fig.suptitle("A/A test: p-values from 1000 random splits of the same users")
fig.tight_layout()
fig.savefig(OUT_FIG, dpi=150)
print("saved:", OUT_CSV, OUT_FIG)
