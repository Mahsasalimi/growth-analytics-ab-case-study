"""Business case with three scenarios and a sensitivity analysis.

ILLUSTRATIVE: the baseline numbers come from the real GA4 sample (3 months, 269,792 users).
Margin, cost, seasonality and decay are ASSUMPTIONS written below, not data.
Model: extra revenue = users * conversion * lift * revenue_per_buyer (revenue per buyer stays unchanged).
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAYS = 92                       # 2020-11-01 .. 2021-01-31
USERS_Q = 269_792               # real
CONV = 4_419 / 269_792          # real
REV_PER_BUYER = 362_165 / 4_419 # real

BASE = dict(lift=0.10, rev_per_buyer=REV_PER_BUYER, traffic=1.0, margin=0.30,
            season=0.80, decay=0.20, cost=40_000)   # assumptions except rev_per_buyer
SCEN = {"Conservative": dict(lift=0.05, season=0.70, decay=0.40, margin=0.25, cost=50_000),
        "Base": dict(),
        "Optimistic": dict(lift=0.15, season=0.90, decay=0.10, margin=0.35, cost=40_000)}


def annual(p):
    """Year-one effect of the change. season: the sample has the holiday peak, so a typical quarter is lower.
    decay: share of the effect lost over the year (novelty wears off), applied as an average haircut."""
    users_year = USERS_Q * (365 / DAYS) * p["season"] * p["traffic"]
    extra_buyers = users_year * CONV * p["lift"] * (1 - p["decay"] / 2)
    extra_rev = extra_buyers * p["rev_per_buyer"]
    extra_profit = extra_rev * p["margin"]
    net = extra_profit - p["cost"]
    payback_m = 12 * p["cost"] / extra_profit if extra_profit > 0 else float("inf")
    return dict(extra_buyers=extra_buyers, extra_revenue=extra_rev, extra_profit=extra_profit,
                net_year1=net, payback_months=payback_m)


rows = []
for name, over in SCEN.items():
    p = {**BASE, **over}
    rows.append({"scenario": name, **{k: p[k] for k in ["lift", "season", "decay", "margin", "cost"]}, **annual(p)})
sc = pd.DataFrame(rows)
base_rev_year = USERS_Q * (365 / DAYS) * BASE["season"] * CONV * REV_PER_BUYER
print(f"Baseline yearly revenue under the base assumptions: {base_rev_year:,.0f} USD")
print(sc.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))
sc.to_csv(os.path.join(ROOT, "data", "business_case_scenarios.csv"), index=False)

# One-at-a-time sensitivity around the base case (net year-one profit)
base_net = annual(BASE)["net_year1"]
ranges = {"lift": (0.05, 0.15), "season": (0.60, 1.00), "margin": (0.20, 0.40),
          "decay": (0.0, 0.50), "cost": (80_000, 20_000), "traffic": (0.8, 1.2),
          "rev_per_buyer": (REV_PER_BUYER * 0.8, REV_PER_BUYER * 1.2)}
sens = []
for k, (lo, hi) in ranges.items():
    a = annual({**BASE, k: lo})["net_year1"]; b = annual({**BASE, k: hi})["net_year1"]
    sens.append((k, lo, hi, a, b, abs(b - a)))
sens = pd.DataFrame(sens, columns=["assumption", "low_value", "high_value", "net_at_low", "net_at_high", "swing"]
                    ).sort_values("swing", ascending=False)
print("\nBase net year-one profit:", f"{base_net:,.0f}")
print(sens.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))
sens.to_csv(os.path.join(ROOT, "data", "business_case_sensitivity.csv"), index=False)

# Break-even lift: smallest lift where net year-one profit is zero (base assumptions)
lo, hi = 0.0, 0.5
for _ in range(60):
    mid = (lo + hi) / 2
    if annual({**BASE, "lift": mid})["net_year1"] > 0: hi = mid
    else: lo = mid
print(f"\nBreak-even relative lift (base assumptions): {hi:.2%}")

# 2D table: lift x margin
grid = pd.DataFrame({f"margin {m:.0%}": [annual({**BASE, "lift": l, "margin": m})["net_year1"] for l in (0.02, 0.05, 0.10, 0.15)]
                     for m in (0.20, 0.30, 0.40)}, index=[f"lift {l:.0%}" for l in (0.02, 0.05, 0.10, 0.15)])
print("\nNet year-one profit, lift x margin:\n", grid.round(0).to_string())
grid.to_csv(os.path.join(ROOT, "data", "business_case_grid.csv"))

fig, ax = plt.subplots(figsize=(7, 3.6))
s = sens.iloc[::-1]
for i, r in enumerate(s.itertuples()):
    lo_, hi_ = sorted([r.net_at_low, r.net_at_high])
    ax.barh(i, hi_ - lo_, left=lo_, color="#4C78A8")
ax.axvline(base_net, color="#E45756", linestyle="--", label="base case")
ax.set_yticks(range(len(s))); ax.set_yticklabels(s.assumption)
ax.set_xlabel("net year-one profit, USD"); ax.set_title("Sensitivity (one assumption at a time)")
ax.legend(frameon=False); fig.tight_layout()
fig.savefig(os.path.join(ROOT, "docs", "figures", "business_case_tornado.png"), dpi=150)
