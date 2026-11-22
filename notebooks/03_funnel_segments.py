"""Funnel and segmentation on real GA4 users (no simulation here).

Funnel: page_view -> add_to_cart -> begin_checkout -> purchase (user level).
Segments: device, country (top 5 + Other), traffic medium (first touch).
"""
import os
import numpy as np
import pandas as pd
import pandas_gbq
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE_U = os.path.join(ROOT, "data", "cache", "user_level_full.parquet")
CACHE_S = os.path.join(ROOT, "data", "cache", "segments.parquet")
os.makedirs(os.path.join(ROOT, "docs", "figures"), exist_ok=True)

if os.path.exists(CACHE_U):
    u = pd.read_parquet(CACHE_U)
else:
    u = pandas_gbq.read_gbq("SELECT * FROM `ga4-growth-515713.growth_lab.user_level`",
                            project_id="ga4-growth-515713", location="US", progress_bar_type=None)
    u.to_parquet(CACHE_U)
if os.path.exists(CACHE_S):
    s = pd.read_parquet(CACHE_S)
else:
    sql = open(os.path.join(ROOT, "sql", "05_user_segments.sql"), encoding="utf-8").read()
    s = pandas_gbq.read_gbq(sql, project_id="ga4-growth-515713", location="US", progress_bar_type=None)
    s.to_parquet(CACHE_S)

d = u.merge(s, on="user_pseudo_id", how="left")
for c in ["device_category", "country", "medium"]:
    d[c] = d[c].fillna("(unknown)").replace({"": "(unknown)"})
top = d.country.value_counts().head(5).index
d["country_grp"] = np.where(d.country.isin(top), d.country, "Other")
print("users", len(d), "| rows without segment info:", int((d.device_category == "(unknown)").sum()))

# Funnel (strict: a step counts only if the earlier step happened too is NOT enforced; GA4 sessions can skip)
steps = [("page_view", len(d)), ("add_to_cart", int(d.added_to_cart.sum())),
         ("begin_checkout", int(d.began_checkout.sum())), ("purchase", int(d.purchased.sum()))]
f = pd.DataFrame(steps, columns=["step", "users"])
f["pct_of_first"] = f.users / f.users.iloc[0]
f["pct_of_previous"] = f.users / f.users.shift(1)
print("\nFUNNEL\n", f.to_string(index=False, float_format=lambda x: f"{x:.2%}"))
f.to_csv(os.path.join(ROOT, "data", "funnel.csv"), index=False)

# Consistency check: how many buyers never had add_to_cart / checkout recorded
b = d[d.purchased == 1]
print(f"\nbuyers without add_to_cart: {(b.added_to_cart == 0).mean():.1%}, without begin_checkout: {(b.began_checkout == 0).mean():.1%}")


def seg_table(col):
    g = d.groupby(col).agg(users=("user_pseudo_id", "size"), cart=("added_to_cart", "mean"),
                           checkout=("began_checkout", "mean"), conv=("purchased", "mean"),
                           buyers=("purchased", "sum"), revenue=("revenue", "sum")).reset_index()
    g["rpu"] = g.revenue / g.users
    g["rev_per_buyer"] = g.revenue / g.buyers
    g["checkout_to_purchase"] = g.apply(
        lambda r: d[(d[col] == r[col]) & (d.began_checkout == 1)].purchased.mean(), axis=1)
    # 95% CI for conversion (Wilson)
    lo, hi = zip(*[stats.binomtest(int(k), int(n)).proportion_ci(0.95, method="wilson") for k, n in zip(g.buyers, g.users)])
    g["conv_lo"], g["conv_hi"] = lo, hi
    return g.sort_values("users", ascending=False)


out = []
for col in ["device_category", "country_grp", "medium"]:
    t = seg_table(col)
    print(f"\nSEGMENT: {col}\n", t.drop(columns=["revenue"]).to_string(
        index=False, float_format=lambda x: f"{x:.4f}"))
    t.insert(0, "dimension", col); t = t.rename(columns={col: "segment"}); out.append(t)
pd.concat(out).to_csv(os.path.join(ROOT, "data", "segments.csv"), index=False)

# Figures
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
ax[0].barh(f.step[::-1], f.users[::-1], color="#4C78A8")
for i, (n, p) in enumerate(zip(f.users[::-1], f.pct_of_first[::-1])):
    ax[0].text(n, i, f" {n:,} ({p:.1%})", va="center", fontsize=8)
ax[0].set_title("Funnel (users)"); ax[0].set_xlim(0, f.users.max() * 1.35)
t = seg_table("medium"); t = t[t.users >= 2000].sort_values("conv")
ax[1].errorbar(t.conv * 100, range(len(t)), xerr=[(t.conv - t.conv_lo) * 100, (t.conv_hi - t.conv) * 100],
               fmt="o", color="#4C78A8", capsize=3)
ax[1].set_yticks(range(len(t))); ax[1].set_yticklabels(t.medium)
ax[1].axvline(d.purchased.mean() * 100, color="#E45756", linestyle="--", label="overall")
ax[1].set_xlabel("purchase conversion, % (95% CI)"); ax[1].set_title("Conversion by traffic medium"); ax[1].legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(ROOT, "docs", "figures", "funnel_segments.png"), dpi=150)
print("saved figures")
