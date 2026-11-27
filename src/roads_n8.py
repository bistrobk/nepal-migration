"""N8: does the road network explain district migration? And how much does each factor explain?

Road data: Department of Roads, Statistics of Strategic Road Network (SSRN) 2015/16, via Open Data Nepal
("Total SRN Length, Influenced Population and Area in Districts", CC BY). Saved in raw/opendatanepal/.
SRN = national highways + feeder roads (12,898 km). Local/rural roads are not in it.

Inputs  raw/opendatanepal/srn_length_by_district.csv, data/panel_wide.csv, data/districts_75_official.geojson
Outputs data/roads_by_district.csv, results/n8_roads.md, charts/11_roads.png, charts/12_what_explains.png
"""
from itertools import combinations
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parent.parent
DATA, CHARTS, RES = ROOT / "data", ROOT / "charts", ROOT / "results"
rng = np.random.default_rng(42)

# ---- build road table -------------------------------------------------------------
r = pd.read_csv(ROOT / "raw/opendatanepal/srn_length_by_district.csv")
r.columns = ["district", "pop_2011_dor", "area_km2", "srn_km", "pop_per_road_km_dor", "density_dor"]
r = r[~r["district"].isin(["Total of Nepal", "Km2)"])].copy()
for c in r.columns[1:]:
    r[c] = pd.to_numeric(r[c])
r["district"] = r["district"].replace({"Chitwan": "Chitawan", "Dhanusha": "Dhanusa"})
r["road_km_per100km2"] = 100 * r["srn_km"] / r["area_km2"]           # recomputed: DoR rounds to integers
r["road_km_per1000pop"] = 1000 * r["srn_km"] / r["pop_2011_dor"]
r["no_srn"] = (r["srn_km"] == 0).astype(int)
r["log_road_density"] = np.log1p(r["road_km_per100km2"])
assert len(r) == 75
r[["district", "area_km2", "srn_km", "road_km_per100km2", "road_km_per1000pop", "no_srn",
   "log_road_density"]].round(3).to_csv(DATA / "roads_by_district.csv", index=False)

w = pd.read_csv(DATA / "panel_wide.csv").merge(r[["district", "area_km2", "srn_km", "road_km_per100km2",
                                                   "road_km_per1000pop", "no_srn", "log_road_density"]],
                                                on="district", validate="1:1")
assert len(w) == 75
w["log_road_pc"] = np.log1p(w["road_km_per1000pop"])


def star(p):
    return "***" if p < .01 else "**" if p < .05 else "*" if p < .1 else ""


def cell(m, v):
    if v not in m.params:
        return ""
    return f"{m.params[v]:.3f}{star(m.pvalues[v])} ({m.bse[v]:.3f})"


base = "log_conflict + literacy_pct_2011 + electricity_pct_2011 + mobile_pct_2011 + absent_per100_2011"
specs = {
    "R1 roads only": "d_absent_per100 ~ log_road_density",
    "R2 M3 + roads": f"d_absent_per100 ~ {base} + log_road_density",
    "R3 + income + India share": f"d_absent_per100 ~ {base} + log_road_density + log_income + india_share",
    "R4 + province": f"d_absent_per100 ~ {base} + log_road_density + C(province)",
    "R5 roads per person": f"d_absent_per100 ~ {base} + log_road_pc",
    "R6 2021 level": "absent_per100_2021 ~ log_road_density + log_conflict + literacy_pct_2011 + "
                     "electricity_pct_2011 + mobile_pct_2011 + log_income",
    "R7 2001→2011 + roads": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001 + log_road_density",
}
fits = {n: smf.ols(f, data=w).fit(cov_type="HC1") for n, f in specs.items()}
keep = ["log_road_density", "log_road_pc", "log_conflict", "literacy_pct_2011", "electricity_pct_2011",
        "mobile_pct_2011", "absent_per100_2011", "log_income", "india_share", "literacy_pct_2001", "absent_per100_2001"]
rows = [[v] + [cell(m, v) for m in fits.values()] for v in keep]
rows += [["province effects"] + ["yes" if "province" in specs[n] else "" for n in fits],
         ["N"] + [str(int(m.nobs)) for m in fits.values()],
         ["R²"] + [f"{m.rsquared:.2f}" for m in fits.values()]]
hdr = ["term"] + list(fits)
table = ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)] + ["| " + " | ".join(x) + " |" for x in rows]

# ---- effect size: 25th -> 75th percentile on roads --------------------------------
q25, q75 = w["log_road_density"].quantile([.25, .75])
raw25, raw75 = w["road_km_per100km2"].quantile([.25, .75])
r2m = fits["R2 M3 + roads"]
iqr_eff = r2m.params["log_road_density"] * (q75 - q25)
lvl = fits["R6 2021 level"]
iqr_lvl = lvl.params["log_road_density"] * (q75 - q25)

# ---- robustness for the road coefficient (R2) -------------------------------------
f2 = specs["R2 M3 + roads"]
V = "log_road_density"
rob = []
draws = np.array([smf.ols(f2, data=w.sample(75, replace=True, random_state=int(rng.integers(1e9)))).fit().params[V]
                  for _ in range(2000)])
lo, hi = np.percentile(draws, [2.5, 97.5])
rob.append(["Bootstrap 95% CI (2,000 draws)", f"[{lo:.3f}, {hi:.3f}]"])
lp = [smf.ols(f2, data=w[w["province"] != p]).fit().params[V] for p in sorted(w["province"].unique())]
rob.append(["Leave one province out (7 fits)", f"{min(lp):.3f} to {max(lp):.3f}"])
m_nz = smf.ols(f2, data=w[w["no_srn"] == 0]).fit(cov_type="HC1")
rob.append([f"Drop {int(w['no_srn'].sum())} districts with no SRN road", cell(m_nz, V)])
m_raw = smf.ols(f2.replace("log_road_density", "road_km_per100km2"), data=w).fit(cov_type="HC1")
rob.append(["Road density in levels (km/100 km²)", cell(m_raw, "road_km_per100km2")])
m_wls = smf.wls(f2, data=w, weights=w["population_2011"]).fit(cov_type="HC1")
rob.append(["Population-weighted (WLS)", cell(m_wls, V)])

g = gpd.read_file(DATA / "districts_75_official.geojson").set_index("district").loc[w["district"]].reset_index()
geom = g.geometry
Wm = np.zeros((75, 75))
for i in range(75):
    nb = geom.touches(geom.iloc[i]) | geom.intersects(geom.iloc[i].buffer(1e-4))
    nb.iloc[i] = False
    Wm[i, nb.values] = 1
try:
    import spreg
    from libpysal.weights import full2W
    Wl = full2W(Wm, ids=list(range(75))); Wl.transform = "r"
    xs = [t.strip() for t in f2.split("~")[1].split("+")]
    k = xs.index(V) + 1
    se_ = spreg.ML_Error(w[["d_absent_per100"]].values, w[xs].values, w=Wl, name_x=xs)
    rob.append([f"Spatial error model (ML), λ={se_.lam:.2f}",
                f"{se_.betas[k][0]:.3f}{star(se_.z_stat[k][1])} ({se_.std_err[k]:.3f})"])
except ImportError:
    pass

# ---- how much does each factor explain? (dominance analysis on R²) ---------------
def dominance(y, preds, data):
    """General dominance: average gain in R² from adding each predictor, over all subsets of the others."""
    def r2(s):
        if not s:
            return 0.0
        return smf.ols(f"{y} ~ " + " + ".join(s), data=data).fit().rsquared
    cache = {}
    for k_ in range(len(preds) + 1):
        for s in combinations(preds, k_):
            cache[frozenset(s)] = r2(list(s))
    out = {}
    for p in preds:
        others = [q for q in preds if q != p]
        by_size = []
        for k_ in range(len(others) + 1):
            gains = [cache[frozenset(s) | {p}] - cache[frozenset(s)] for s in combinations(others, k_)]
            by_size.append(np.mean(gains))
        out[p] = np.mean(by_size)
    return pd.Series(out), cache[frozenset(preds)]


labels = {"log_conflict": "Conflict deaths", "literacy_pct_2011": "Literacy 2011",
          "electricity_pct_2011": "Electricity 2011", "mobile_pct_2011": "Mobile phones 2011",
          "absent_per100_2011": "Migration level 2011", "log_road_density": "Road density",
          "log_income": "Income 2011", "india_share": "India share", "C(province)": "Province (geography)"}
preds = ["log_conflict", "literacy_pct_2011", "electricity_pct_2011", "mobile_pct_2011",
         "absent_per100_2011", "log_road_density", "log_income", "C(province)"]
dom, r2_full = dominance("d_absent_per100", preds, w)
dom = dom.sort_values(ascending=False)
dom_tbl = ["| Factor | Share of R² explained | % of explained |", "|---|---|---|"]
dom_tbl += [f"| {labels[k]} | {v:.3f} | {100 * v / r2_full:.0f}% |" for k, v in dom.items()]
dom_tbl += [f"| **All together** | **{r2_full:.2f}** | 100% |"]

preds01 = ["log_conflict", "literacy_pct_2001", "absent_per100_2001", "log_road_density", "log_income", "C(province)"]
labels.update({"literacy_pct_2001": "Literacy 2001", "absent_per100_2001": "Migration level 2001"})
dom01, r2_01 = dominance("d01_absent_per100", preds01, w)
dom01 = dom01.sort_values(ascending=False)
dom01_tbl = ["| Factor | Share of R² explained | % of explained |", "|---|---|---|"]
dom01_tbl += [f"| {labels[k]} | {v:.3f} | {100 * v / r2_01:.0f}% |" for k, v in dom01.items()]
dom01_tbl += [f"| **All together** | **{r2_01:.2f}** | 100% |"]

# standardised effects (1 SD change in X -> change in Y, in points per 100)
std_m = smf.ols(f"d_absent_per100 ~ {base} + log_road_density + log_income", data=w).fit(cov_type="HC1")
sd_rows = ["| Factor | +1 SD in factor → change in 2011→21 rise (per 100) | p |", "|---|---|---|"]
for v in ["absent_per100_2011", "mobile_pct_2011", "electricity_pct_2011", "literacy_pct_2011",
          "log_road_density", "log_income", "log_conflict"]:
    sd_rows.append(f"| {labels[v]} | {std_m.params[v] * w[v].std():+.2f} | {std_m.pvalues[v]:.3f} |")

# road density by cluster
cl = pd.read_csv(DATA / "district_clusters.csv")
ccol = [c for c in cl.columns if "name" in c.lower() or "label" in c.lower()]
ccol = ccol[0] if ccol else cl.columns[-1]
wc = w.merge(cl[["district", ccol]], on="district")
by_cl = (wc.groupby(ccol).agg(districts=("district", "size"), road_density=("road_km_per100km2", "median"),
                              road_per1000=("road_km_per1000pop", "median"), absent_2021=("absent_per100_2021", "median"))
         .round(1).sort_values("absent_2021", ascending=False))

rho_lvl = w[["road_km_per100km2", "absent_per100_2021"]].corr(method="spearman").iloc[0, 1]
rho_chg = w[["road_km_per100km2", "d_absent_per100"]].corr(method="spearman").iloc[0, 1]
rho_mob = w[["road_km_per100km2", "mobile_pct_2011"]].corr(method="spearman").iloc[0, 1]

# ---- charts -----------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
for a, y, t in [(ax[0], "absent_per100_2021", "People abroad per 100 residents, 2021"),
                (ax[1], "d_absent_per100", "Change 2011 → 2021 (per 100)")]:
    a.scatter(w["road_km_per100km2"], w[y], s=w["population_2011"] / 12000, c="#0D9488", alpha=.6, edgecolor="white")
    b = np.polyfit(w["log_road_density"], w[y], 1)
    xx = np.linspace(0, w["road_km_per100km2"].max(), 100)
    a.plot(xx, b[1] + b[0] * np.log1p(xx), color="#F97316", lw=2)
    for _, rr in w.nlargest(3, y).iterrows():
        a.annotate(rr["district"], (rr["road_km_per100km2"], rr[y]), fontsize=8, xytext=(4, 2), textcoords="offset points")
    a.set_xscale("symlog", linthresh=5); a.set_xlabel("Strategic road km per 100 km² (DoR 2015/16)"); a.set_title(t, fontsize=11)
    a.spines[["top", "right"]].set_visible(False)
fig.suptitle("Roads and migration across 75 districts (dot size = population)", fontsize=12)
fig.tight_layout(); fig.savefig(CHARTS / "11_roads.png", dpi=160); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
for a, d, tot, t in [(ax[0], dom01, r2_01, "2001 → 2011"), (ax[1], dom, r2_full, "2011 → 2021")]:
    d = d.sort_values()
    cols = ["#0D9488" if k == "C(province)" else "#F97316" if k == "log_road_density" else "#94A3B8" for k in d.index]
    a.barh([labels[k] for k in d.index], 100 * d.values / tot, color=cols)
    for i, v in enumerate(100 * d.values / tot):
        a.text(v + .8, i, f"{v:.0f}%", va="center", fontsize=9)
    a.set_title(f"{t}: share of explained variation (R² = {tot:.2f})", fontsize=11)
    a.spines[["top", "right"]].set_visible(False); a.set_xlabel("% of R²")
fig.tight_layout(); fig.savefig(CHARTS / "12_what_explains.png", dpi=160); plt.close(fig)

# ---- write up ---------------------------------------------------------------------
out = [
    "# N8: the road network, and how much each factor explains",
    "Built by `src/roads_n8.py`. 75 districts. Roads = Strategic Road Network (national highways + feeder roads), "
    "Department of Roads SSRN 2015/16, via Open Data Nepal. Road density = SRN km per 100 km² (log(1+x) in models). "
    "OLS with robust (HC1) standard errors. * p<0.1, ** p<0.05, *** p<0.01.",
    "",
    f"Road density: median {w['road_km_per100km2'].median():.1f} km per 100 km² "
    f"(25th–75th: {raw25:.1f}–{raw75:.1f}); {int(w['no_srn'].sum())} districts have no SRN road at all "
    f"({', '.join(w.loc[w['no_srn'] == 1, 'district'])}).",
    f"Spearman: roads vs 2021 migration level {rho_lvl:.2f}; roads vs 2011→21 change {rho_chg:.2f}; "
    f"roads vs 2011 mobile ownership {rho_mob:.2f}.",
    "", "## Models", *table, "",
    f"Moving a district from the 25th to the 75th percentile of road density changes the 2011→2021 rise by "
    f"**{iqr_eff:+.2f}** per 100 (R2) and the 2021 level by **{iqr_lvl:+.2f}** per 100 (R6).",
    "", "## Robustness of the road coefficient (R2)", "| Check | Road coefficient |", "|---|---|",
    *[f"| {a} | {b} |" for a, b in rob],
    "", "## How much does each factor explain? (dominance analysis)",
    "Each factor's average gain in R² when added to every possible subset of the other factors. "
    "Shares add up to the full model's R². Province = 7 province dummies, treated as one factor.",
    "", "### 2011 → 2021", *dom_tbl, "", "### 2001 → 2011", *dom01_tbl,
    "", "## Standardised effects (2011 → 2021, model with income and roads)", *sd_rows,
    "", "## Roads by migration cluster (medians)", by_cl.to_markdown(),
    "", "## Limits",
    "- SRN covers only national highways and feeder roads (about 13,000 km). Local and rural roads "
    "are not in it, so hill districts with dense local tracks look emptier than they are.",
    "- The road year (2015/16) sits inside the 2011→2021 window and after the 2001→2011 window. "
    "For 2001→2011 it is a proxy for long-run access, not a cause measured beforehand.",
    "- Roads go where people and money already are, so the coefficient is an association, not a causal effect.",
]
(RES / "n8_roads.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
