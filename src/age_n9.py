"""N9: how old are the migrants? Census 2021, absentees abroad by age group, sex and reason.

Inputs  raw/census2021_absent/Hhld20_AbsentPopnByReasonOfAbsence.csv, data/district_key.csv,
        data/district_clusters.csv
Outputs data/age_2021.csv, results/n9_age.md, charts/13_age.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
t = pd.read_csv(ROOT / "data/raw/census2021_absent/Hhld20_AbsentPopnByReasonOfAbsence.csv")
key = pd.read_csv(ROOT / "data/district_key.csv")
cl = pd.read_csv(ROOT / "data/district_clusters.csv")
n2d = {p.strip(): r.district for r in key.itertuples() for p in r.names_2021.split(";")}

AGES = ["00 - 14", "15 - 24", "25 - 34", "35 - 44", "45 - 54", "55 - 64", "65 +"]
LAB = ["0-14", "15-24", "25-34", "35-44", "45-54", "55-64", "65+"]
MID = np.array([7, 19.5, 29.5, 39.5, 49.5, 59.5, 70])
REASON = {"Work (salary + job-seeking + trade)": ["a_salary", "d_jobseek", "b_trade"],
          "Study": ["c_study"], "Dependant": ["e_dependnt"]}


def shares(rows, cols="rowtotal"):
    """Share of each age group (stated ages only) for a set of rows indexed by agegrpname."""
    v = rows.set_index("agegrpname").reindex(AGES)
    v = v[cols].sum(axis=1) if isinstance(cols, list) else v[cols]
    return v / v.sum()


def median_age(s):
    """Median by straight-line interpolation inside the age group."""
    edges = [0, 15, 25, 35, 45, 55, 65, 80]
    c = s.cumsum().values
    i = int(np.searchsorted(c, 0.5))
    lo = c[i - 1] if i else 0
    return edges[i] + (0.5 - lo) / s.values[i] * (edges[i + 1] - edges[i])


nat = t[(t.dist == 0) & (t.prov == 0)]
out = []
lines = ["# N9: age of migrants (census 2021, absentees abroad)", ""]
tot = nat[(nat.sex == 0) & (nat.agegrp == 0)].rowtotal.iat[0]
ns = nat[(nat.sex == 0) & (nat.agegrpname == "Not stated")].rowtotal.iat[0]
lines += [f"Absentees: {tot:,}. Age not stated: {ns:,} ({ns / tot:.1%}), left out of the shares.", ""]

groups = {"All": nat[nat.sex == 0], "Men": nat[nat.sex == 1], "Women": nat[nat.sex == 2]}
table = {}
for name, rows in groups.items():
    table[name] = shares(rows)
for name, cols in REASON.items():
    table[name] = shares(nat[nat.sex == 0], cols)
df = pd.DataFrame(table, index=AGES).set_axis(LAB)
lines += ["## Age shares (%)", "", "| Group | " + " | ".join(LAB) + " | 15-34 | 15-44 | Median |",
          "|---|" + "---|" * (len(LAB) + 3)]
for c in df:
    s = df[c]
    lines.append(f"| {c} | " + " | ".join(f"{x:.1%}" for x in s) +
                 f" | {s.iloc[1:3].sum():.1%} | {s.iloc[1:4].sum():.1%} | {median_age(s):.1f} |")

# reason mix within each age group
r = nat[(nat.sex == 0)].set_index("agegrpname").reindex(AGES)
mix = pd.DataFrame({k: r[v].sum(axis=1) for k, v in REASON.items()}).div(r.rowtotal, axis=0).set_axis(LAB)
lines += ["", "## Why they are away, by age (% of the age group)", "", "| Age | Work | Study | Dependant |",
          "|---|---|---|---|"]
for a, row in mix.iterrows():
    lines.append(f"| {a} | {row.iloc[0]:.0%} | {row.iloc[1]:.0%} | {row.iloc[2]:.0%} |")

# women's share by age
w = nat[nat.sex == 2].set_index("agegrpname").reindex(AGES).rowtotal
a_ = nat[nat.sex == 0].set_index("agegrpname").reindex(AGES).rowtotal
lines += ["", "Women's share of absentees by age: " +
          ", ".join(f"{l} {x:.0%}" for l, x in zip(LAB, (w / a_).values))]

# districts
d = t[(t.dist > 0) & (t.gapa == 0) & (t.sex == 0)].copy()
d["district"] = d.dname.map(n2d)
assert d.district.notna().all()
g = d[d.agegrpname.isin(AGES)].groupby(["district", "agegrpname"]).rowtotal.sum().unstack()[AGES]
sh = g.div(g.sum(axis=1), axis=0)
dist = pd.DataFrame({"district": sh.index,
                     "share_0_14": sh["00 - 14"].values,
                     "share_15_24": sh["15 - 24"].values,
                     "share_15_34": (sh["15 - 24"] + sh["25 - 34"]).values,
                     "share_35_plus": sh[AGES[3:]].sum(axis=1).values,
                     "mean_age": (sh.values * MID).sum(axis=1)})
dist["median_age"] = [median_age(row) for _, row in sh.iterrows()]
dist = dist.merge(cl[["district", "cluster_label"]], on="district", how="left")
dist.round(4).to_csv(ROOT / "data/age_2021.csv", index=False)

c = dist.groupby("cluster_label")[["share_0_14", "share_15_24", "share_35_plus", "median_age"]].mean()
c = c.sort_values("median_age")
lines += ["", "## By cluster (district means)", "", "| Cluster | 0-14 | 15-24 | 35+ | Median age |", "|---|---|---|---|---|"]
for k, row in c.iterrows():
    lines.append(f"| {k} | {row.share_0_14:.0%} | {row.share_15_24:.0%} | {row.share_35_plus:.0%} | {row.median_age:.1f} |")
dd = dist.sort_values("median_age")
lines += ["", "Youngest (median): " + ", ".join(f"{r.district} {r.median_age:.1f}" for r in dd.head(5).itertuples()),
          "Oldest (median): " + ", ".join(f"{r.district} {r.median_age:.1f}" for r in dd.tail(5).itertuples())]
(ROOT / "results/n9_age.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# chart: age pyramid-style bars (men vs women) + reason mix by age
fig, ax = plt.subplots(1, 2, figsize=(12, 5))
m = nat[nat.sex == 1].set_index("agegrpname").reindex(AGES).rowtotal / 1000
f = nat[nat.sex == 2].set_index("agegrpname").reindex(AGES).rowtotal / 1000
y = np.arange(len(LAB))
ax[0].barh(y, -m, color="#3b6ea5", label="Men")
ax[0].barh(y, f, color="#d1495b", label="Women")
ax[0].set_yticks(y, LAB)
ax[0].set_xticks(ax[0].get_xticks(), [f"{abs(int(x))}" for x in ax[0].get_xticks()])
ax[0].set_xlabel("Absentees abroad (thousands)")
ax[0].set_title("Who is away: age and sex")
ax[0].legend(frameon=False)
left = np.zeros(len(LAB))
for (k, col) in zip(mix.columns, ["#3b6ea5", "#edae49", "#8d8d8d"]):
    ax[1].barh(y, mix[k], left=left, color=col, label=k.split(" (")[0])
    left += mix[k].values
ax[1].set_yticks(y, LAB)
ax[1].set_xlim(0, 1)
ax[1].set_xlabel("Share of the age group")
ax[1].set_title("Why they are away, by age")
ax[1].legend(frameon=False, loc="lower right", fontsize=9)
for a in ax:
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("Census 2021: absentees abroad by age (2.19 million)", fontweight="bold")
fig.tight_layout()
fig.savefig(ROOT / "charts/13_age.png", dpi=150)
