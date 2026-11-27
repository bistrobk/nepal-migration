"""N7: district clusters (k-means) and labour permits 2008/09-2023/24.

Needs data/panel_wide.csv, data/permits_by_district.csv, data/permits_by_destination.csv,
data/districts_75_official.geojson. Writes results/n7_clusters.md and charts 08_*.png.
"""
from pathlib import Path
import shutil

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
w = pd.read_csv(ROOT / "data/panel_wide.csv")
pm = pd.read_csv(ROOT / "data/permits_by_district.csv")
de = pd.read_csv(ROOT / "data/permits_by_destination.csv")
g = gpd.read_file(ROOT / "data/districts_75_official.geojson")
out = ["# N7: district clusters and labour permits", "", "Run by `src/clusters_n7.py`.", ""]

# ---------------- 1. clusters -----------------------------------------------------
FEAT = {"absent_per100_2021": "absentees per 100 (2021)",
        "d_absent_per100": "change 2011→21",
        "literacy_pct_2021": "literacy % (2021)",
        "internet_pct_2021": "internet % (2021)",
        "india_share": "India share of absentees %",
        "absent_female_pct_2021": "female % of absentees"}
X = StandardScaler().fit_transform(w[list(FEAT)])
sil = {}
for k in range(3, 7):          # 3-6: silhouette keeps creeping up with k, so cap for readability
    sil[k] = silhouette_score(X, KMeans(k, n_init=50, random_state=42).fit_predict(X))
K = max(sil, key=sil.get)
km = KMeans(K, n_init=50, random_state=42).fit(X)
w["cluster_raw"] = km.labels_
# order clusters by absentee rate, then name them from their profile
order = w.groupby("cluster_raw")["absent_per100_2021"].mean().sort_values(ascending=False).index
w["cluster"] = w["cluster_raw"].map({c: i + 1 for i, c in enumerate(order)})
prof = w.groupby("cluster")[list(FEAT)].mean().round(1)
prof["n"] = w.groupby("cluster").size()


SHORT = {"absent_per100_2021": "migration", "d_absent_per100": "growth", "literacy_pct_2021": "literacy",
         "internet_pct_2021": "internet", "india_share": "India share", "absent_female_pct_2021": "female share"}
Z = pd.DataFrame(X, columns=list(FEAT)).groupby(w.cluster.values).mean()


def name(r):
    z = Z.loc[r.name]
    top = z.abs().sort_values(ascending=False).index[:2]
    return ", ".join(f"{'high' if z[f] > 0 else 'low'} {SHORT[f]}" for f in top)


# hand labels after reading the profiles (k=6, ordered by absentee rate); anchor districts guard against drift
LABELS = {1: ("Far-west, India-bound", "Doti"), 2: ("Western hills, Gulf-bound", "Baglung"),
          3: ("Cities and connected", "Kathmandu"), 4: ("East and inner Terai, average", "Morang"),
          5: ("Madhesh plains, men only", "Dhanusa"), 6: ("Remote mountains, low migration", "Humla")}
if K == 6 and all(w.loc[w.district == a, "cluster"].item() == c for c, (_, a) in LABELS.items()):
    prof["label"] = [LABELS[c][0] for c in prof.index]
else:
    prof["label"] = prof.apply(name, axis=1)
w["cluster_label"] = w["cluster"].map(prof["label"])
w[["district", "province", "cluster", "cluster_label"]].to_csv(ROOT / "data/district_clusters.csv", index=False)

out += ["## 1. District clusters", "",
        f"k-means on 6 standardised features: {', '.join(FEAT.values())}.",
        "Silhouette by k: " + ", ".join(f"k={k} {v:.2f}" for k, v in sil.items()) + f". Chosen k = **{K}**.", "",
        "| Cluster | n | " + " | ".join(FEAT.values()) + " |",
        "|---|---|" + "---|" * len(FEAT)]
for c, r in prof.iterrows():
    out.append(f"| {c}. {r.label} | {r.n} | " + " | ".join(f"{r[f]}" for f in FEAT) + " |")
out.append("")
for c in prof.index:
    ds = sorted(w.loc[w.cluster == c, "district"])
    out.append(f"- **{c}. {prof.loc[c, 'label']}** ({len(ds)}): {', '.join(ds)}")
out.append("")

# ---------------- 2. permits ----------------------------------------------------
new = pm[pm.type == "new"].copy()
nat = new.groupby("fy")[["male", "female", "total"]].sum()
nat["female_pct"] = 100 * nat.female / nat.total
pop = w.set_index("district")
new["per1000"] = 1000 * new.total / new.district.map(pop.population_2011)
early = new[new.fy.isin(["2008/09", "2009/10", "2010/11"])].groupby("district").per1000.mean()
mid = new[new.fy.isin(["2014/15", "2015/16", "2016/17"])].groupby("district").per1000.mean()
late = new[new.fy.isin(["2022/23", "2023/24"])].copy()
late["per1000"] = 1000 * late.total / late.district.map(pop.population_2021)
late = late.groupby("district").per1000.mean()
fem = new[new.fy.isin(["2022/23", "2023/24"])].groupby("district")[["female", "total"]].sum()
w = w.set_index("district")
w["permits_pk_0810"], w["permits_pk_1417"], w["permits_pk_2224"] = early, mid, late
w["permit_female_pct"] = 100 * fem.female / fem.total
w = w.reset_index()

r11 = w[["permits_pk_0810", "absent_per100_2011"]].corr().iloc[0, 1]
r21 = w[["permits_pk_2224", "absent_per100_2021"]].corr().iloc[0, 1]
r_persist = w[["permits_pk_0810", "permits_pk_2224"]].corr(method="spearman").iloc[0, 1]
m = smf.ols("absent_per100_2021 ~ permits_pk_2224 + india_share", data=w).fit(cov_type="HC1")

out += ["## 2. Labour permits (new, excluding India)", "",
        "| FY | Male | Female | Total | Female % |", "|---|---|---|---|---|"]
out += [f"| {fy} | {int(r.male):,} | {int(r.female):,} | {int(r.total):,} | {r.female_pct:.1f} |" for fy, r in nat.iterrows()]
growth = nat.total.iloc[-1] / nat.total.iloc[0]
out += ["", f"New permits rose {growth:.1f}× from 2008/09 to 2023/24; the dip in 2015/16–2016/17 follows the 2015 earthquake "
        "and the 'free visa, free ticket' rule.", "",
        "**Do permits match the census?** Correlation of permits per 1,000 people with census absentees per 100:",
        f"- 2008/09–2010/11 permits vs 2011 census: r = {r11:.2f}",
        f"- 2022/23–2023/24 permits vs 2021 census: r = {r21:.2f}",
        f"- Same districts send the most over time (Spearman 2008–11 vs 2022–24): ρ = {r_persist:.2f}",
        f"- 2021 absentees ~ permits + India share: permits {m.params['permits_pk_2224']:.3f} (p={m.pvalues['permits_pk_2224']:.3f}), "
        f"India share {m.params['india_share']:.3f} (p={m.pvalues['india_share']:.3f}), R² {m.rsquared:.2f}. "
        "Permits miss India migration, so India-corridor districts sit above the line.", ""]

top = w.nlargest(10, "permits_pk_2224")[["district", "permits_pk_2224", "absent_per100_2021", "cluster_label"]]
out += ["**Top 10 districts by new permits per 1,000 people (2022–24 average):**", "",
        "| District | Permits / 1,000 / yr | Absentees / 100 (2021) | Cluster |", "|---|---|---|---|"]
out += [f"| {r.district} | {r.permits_pk_2224:.1f} | {r.absent_per100_2021:.1f} | {r.cluster_label} |" for r in top.itertuples()]
cl = w.groupby(["cluster", "cluster_label"])[["permits_pk_0810", "permits_pk_1417", "permits_pk_2224", "permit_female_pct"]].mean().round(1)
out += ["", "**Permits by cluster (mean of districts):**", "",
        "| Cluster | per 1,000 2008–11 | 2014–17 | 2022–24 | Female % of permits 2022–24 |", "|---|---|---|---|---|"]
out += [f"| {i[0]}. {i[1]} | {r.permits_pk_0810} | {r.permits_pk_1417} | {r.permits_pk_2224} | {r.permit_female_pct} |" for i, r in cl.iterrows()]

dsum = de.groupby("country")[["new_total", "new_female"]].sum()
dsum["share"] = 100 * dsum.new_total / dsum.new_total.sum()
dsum["female_pct"] = 100 * dsum.new_female / dsum.new_total
dtop = dsum.nlargest(12, "new_total")
gulf = ["UAE", "Saudi Arabia", "Qatar", "Kuwait", "Oman", "Bahrain"]
by_fy = de.assign(grp=np.where(de.country.isin(gulf), "Gulf", np.where(de.country == "Malaysia", "Malaysia", "Other"))) \
          .groupby(["fy", "grp"]).new_total.sum().unstack()
by_fy = (100 * by_fy.div(by_fy.sum(axis=1), axis=0)).round(1)
out += ["", "## 3. Destinations (new approvals, 2022/23 + 2023/24)", "",
        "| Country | New approvals | Share % | Female % |", "|---|---|---|---|"]
out += [f"| {c} | {int(r.new_total):,} | {r.share:.1f} | {r.female_pct:.1f} |" for c, r in dtop.iterrows()]
out += ["", "Share by group: " + "; ".join(f"{fy}: " + ", ".join(f"{k} {v}%" for k, v in r.items()) for fy, r in by_fy.iterrows()), ""]

eur = dsum[dsum.index.isin(["Croatia", "Romania", "Poland", "Malta", "Portugal", "Serbia", "Cyprus",
                            "Bulgaria", "Hungary", "Lithuania", "Slovakia", "Czech Republic", "Albania"])]
out += [f"Europe (13 countries listed) took {int(eur.new_total.sum()):,} new approvals in the two years "
        f"({100 * eur.new_total.sum() / dsum.new_total.sum():.1f}%).", ""]

# ---------------- charts --------------------------------------------------------
gg = g.merge(w[["district", "cluster", "cluster_label", "permits_pk_2224"]], on="district")
cols = ["#C44E52", "#4C72B0", "#DD8452", "#55A868", "#8172B3", "#937860", "#DA8BC3", "#8C8C8C"]
fig, ax = plt.subplots(1, 2, figsize=(14, 5.5), gridspec_kw={"width_ratios": [1.6, 1]})
for c in sorted(gg.cluster.unique()):
    gg[gg.cluster == c].plot(ax=ax[0], color=cols[c - 1], edgecolor="white", lw=.4,
                             label=f"{c}. {prof.loc[c, 'label']}")
ax[0].legend(loc="lower left", fontsize=8, frameon=False); ax[0].set_axis_off()
ax[0].set_title(f"District clusters (k-means, k={K})")
zs = Z
im = ax[1].imshow(zs.values, cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
ax[1].set_xticks(range(len(FEAT)), list(FEAT.values()), rotation=35, ha="right", fontsize=8)
ax[1].set_yticks(range(len(zs)), [f"{c}. {prof.loc[c, 'label']}" for c in zs.index], fontsize=8)
ax[1].set_title("Cluster profile (z-scores)"); fig.colorbar(im, ax=ax[1], shrink=.7)
fig.tight_layout(); fig.savefig(ROOT / "charts/08_clusters.png", dpi=130)
shutil.copy(ROOT / "charts/08_clusters.png", ROOT / "charts/05_clusters.png")

fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
ax[0].bar(nat.index, nat.male, color="#4C72B0", label="male")
ax[0].bar(nat.index, nat.female, bottom=nat.male, color="#C44E52", label="female")
ax[0].set_xticks(range(len(nat)), nat.index, rotation=45, ha="right", fontsize=8)
ax[0].set_title("New labour permits by fiscal year\n(2017/18–2021/22 not in data)"); ax[0].legend(frameon=False)
ax[0].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
for c in sorted(w.cluster.unique()):
    s = w[w.cluster == c]
    ax[1].scatter(s.permits_pk_2224, s.absent_per100_2021, color=cols[c - 1], s=22, label=prof.loc[c, "label"])
for r in w.nlargest(4, "india_share").itertuples():
    ax[1].annotate(r.district, (r.permits_pk_2224, r.absent_per100_2021), fontsize=7)
ax[1].set_xlabel("new permits per 1,000 / yr (2022–24)"); ax[1].set_ylabel("absentees per 100 (2021 census)")
ax[1].set_title(f"Permits vs census, r = {r21:.2f}"); ax[1].legend(fontsize=7, frameon=False)
d12 = dtop.iloc[::-1]
ax[2].barh(d12.index, d12.new_total / 1000, color="#4C72B0")
ax[2].set_xlabel("new approvals, thousands (2022/23 + 2023/24)"); ax[2].set_title("Top destinations")
fig.tight_layout(); fig.savefig(ROOT / "charts/08_permits.png", dpi=130)

fig, ax = plt.subplots(figsize=(7, 6))
gg.plot(column="permits_pk_2224", cmap="viridis", legend=True, ax=ax, edgecolor="white", lw=.3,
        legend_kwds={"label": "new permits per 1,000 people per year", "shrink": .6})
ax.set_axis_off(); ax.set_title("New labour permits per 1,000 people, 2022/23–2023/24")
fig.tight_layout(); fig.savefig(ROOT / "charts/08_permits_map.png", dpi=130)

w.to_csv(ROOT / "data/panel_n7.csv", index=False)
(ROOT / "results/n7_clusters.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
