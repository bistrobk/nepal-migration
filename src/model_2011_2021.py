"""N6: change in migration by district (2001 -> 2011 and 2011 -> 2021), explained by conflict and baselines.

2001 absentees come from Sharma (2014), Social Science Baha, Annex 2 (district census tables);
2001 literacy and population from the 2001 census (build_districts_2001.py).
Inputs  data/districts_panel.csv, data/conflict_by_district.csv, data/district_key.csv,
        data/income_by_district.csv, data/destination_2021.csv
Outputs data/panel_wide.csv, results/n6_models.md, charts/06_*.png
"""
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA, CHARTS, RES = ROOT / "data", ROOT / "charts", ROOT / "results"
CHARTS.mkdir(exist_ok=True); RES.mkdir(exist_ok=True)

p = pd.read_csv(DATA / "districts_panel.csv")
c = pd.read_csv(DATA / "conflict_by_district.csv")
k = pd.read_csv(DATA / "district_key.csv")
inc = pd.read_csv(DATA / "income_by_district.csv")
dest = pd.read_csv(DATA / "destination_2021.csv")
k["province"] = k["province_2021"].astype(str).str[0].astype(int)  # split districts: first province

meas = ["absent_per100", "absent_hh_pct", "absent_female_pct", "literacy_pct",
        "slc_plus_pct", "electricity_pct", "mobile_pct", "internet_pct", "population"]
w = p.pivot(index="district", columns="year", values=meas)
w.columns = [f"{m}_{y}" for m, y in w.columns]
w = w.reset_index()
for m in ["absent_per100", "absent_hh_pct", "literacy_pct", "electricity_pct", "mobile_pct"]:
    w[f"d_{m}"] = w[f"{m}_2021"] - w[f"{m}_2011"]
w["d01_absent_per100"] = w["absent_per100_2011"] - w["absent_per100_2001"]
w["pop_growth_pct"] = 100 * (w["population_2021"] / w["population_2011"] - 1)
w = (w.merge(c[["district", "ucdp_best", "ucdp_deaths_per1000", "insec_killed_per1000"]], on="district")
      .merge(k[["district", "province"]], on="district")
      .merge(inc[["district", "income_pc_ppp"]], on="district")
      .merge(dest[["district", "india_share"]], on="district"))
w["log_conflict"] = np.log1p(w["ucdp_deaths_per1000"])
w["log_conflict_insec"] = np.log1p(w["insec_killed_per1000"])
w["log_income"] = np.log(w["income_pc_ppp"])
assert len(w) == 75 and w["d_absent_per100"].notna().all() and w["d01_absent_per100"].notna().all()
w.to_csv(DATA / "panel_wide.csv", index=False)

# ---- models: OLS with robust (HC1) standard errors -------------------------------
base = "log_conflict + literacy_pct_2011 + electricity_pct_2011 + mobile_pct_2011"
specs = {
    "M1 conflict only": "d_absent_per100 ~ log_conflict",
    "M2 + 2011 baselines": f"d_absent_per100 ~ {base}",
    "M3 + 2011 migration level": f"d_absent_per100 ~ {base} + absent_per100_2011",
    "M4 + province effects": f"d_absent_per100 ~ {base} + absent_per100_2011 + C(province)",
    "M5 INSEC conflict (check)": "d_absent_per100 ~ log_conflict_insec + literacy_pct_2011 + "
                                 "electricity_pct_2011 + mobile_pct_2011 + absent_per100_2011",
    "M6 households outcome": f"d_absent_hh_pct ~ {base} + absent_hh_pct_2011",
    "M7 + income 2011": f"d_absent_per100 ~ {base} + absent_per100_2011 + log_income",
    "M8 + income + province": f"d_absent_per100 ~ {base} + absent_per100_2011 + log_income + C(province)",
    "M9 + India share 2021": f"d_absent_per100 ~ {base} + absent_per100_2011 + log_income + india_share",
    "M10 + India share + province": f"d_absent_per100 ~ {base} + absent_per100_2011 + log_income + india_share + C(province)",
    "M11 INSEC + India share": "d_absent_per100 ~ log_conflict_insec + literacy_pct_2011 + "
                               "electricity_pct_2011 + mobile_pct_2011 + absent_per100_2011 + log_income + india_share",
}
fits = {n: smf.ols(f, data=w).fit(cov_type="HC1") for n, f in specs.items()}

# ---- 2001 -> 2011: the decade right after the conflict --------------------------
specs01 = {
    "A1 conflict only": "d01_absent_per100 ~ log_conflict",
    "A2 + 2001 literacy": "d01_absent_per100 ~ log_conflict + literacy_pct_2001",
    "A3 + 2001 migration level": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001",
    "A4 + income": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001 + log_income",
    "A5 + province": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001 + log_income + C(province)",
    "A6 INSEC conflict": "d01_absent_per100 ~ log_conflict_insec + literacy_pct_2001 + absent_per100_2001 + log_income",
}
fits01 = {n: smf.ols(f, data=w).fit(cov_type="HC1") for n, f in specs01.items()}

keep = ["log_conflict", "log_conflict_insec", "literacy_pct_2011", "electricity_pct_2011",
        "mobile_pct_2011", "absent_per100_2011", "absent_hh_pct_2011", "log_income", "india_share"]
def cell(m, v):
    if v not in m.params: return ""
    b, pv = m.params[v], m.pvalues[v]
    star = "***" if pv < .01 else "**" if pv < .05 else "*" if pv < .1 else ""
    return f"{b:.3f}{star} ({m.bse[v]:.3f})"
rows = [[v] + [cell(m, v) for m in fits.values()] for v in keep]
rows += [["province effects"] + ["yes" if "province" in specs[n] else "" for n in fits],
         ["N"] + [str(int(m.nobs)) for m in fits.values()],
         ["R²"] + [f"{m.rsquared:.2f}" for m in fits.values()]]
hdr = ["term"] + list(fits)
table = ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)] + ["| " + " | ".join(r) + " |" for r in rows]

keep01 = ["log_conflict", "log_conflict_insec", "literacy_pct_2001", "absent_per100_2001", "log_income"]
rows01 = [[v] + [cell(m, v) for m in fits01.values()] for v in keep01]
rows01 += [["province effects"] + ["yes" if "province" in specs01[n] else "" for n in fits01],
           ["N"] + [str(int(m.nobs)) for m in fits01.values()],
           ["R²"] + [f"{m.rsquared:.2f}" for m in fits01.values()]]
hdr01 = ["term"] + list(fits01)
table01 = (["| " + " | ".join(hdr01) + " |", "|" + "---|" * len(hdr01)]
           + ["| " + " | ".join(r) + " |" for r in rows01])
a3 = fits01["A3 + 2001 migration level"]

corr_cols = ["d_absent_per100", "log_conflict", "literacy_pct_2011", "electricity_pct_2011",
             "mobile_pct_2011", "absent_per100_2011", "log_income", "india_share", "pop_growth_pct"]
corr = w[corr_cols].corr(method="spearman").round(2)

desc = w[["absent_per100_2001", "d01_absent_per100", "absent_per100_2011", "absent_per100_2021", "d_absent_per100", "ucdp_deaths_per1000",
          "literacy_pct_2011", "electricity_pct_2011", "mobile_pct_2011", "income_pc_ppp"]].describe().T.round(2)

m3 = fits["M3 + 2011 migration level"]
iqr = w["log_conflict"].quantile(.75) - w["log_conflict"].quantile(.25)
out = [
    "# N6: what explains the rise in migration by district, 2001 → 2011 → 2021?",
    "Built by `src/model_2011_2021.py`. 75 districts. Outcome: change in people abroad per 100 residents "
    "(2021 minus 2011). OLS with robust (HC1) standard errors in brackets. * p<0.1, ** p<0.05, *** p<0.01.",
    "Conflict = log(1 + UCDP deaths per 1,000 people, 1996–2006). Baselines are 2011 census values. "
    "Income = log per-capita income 2011, PPP US$ (Nepal Human Development Report 2014). "
    "India share = % of a district's 2021 absentees living in India (NPHC 2021 International Migration, Annex 25).",
    "2001 absentees: Sharma (2014), *Some Aspects of Nepal's Social Demography: Census 2011 Update*, "
    "Social Science Baha, Annex 2 (from the 2001 and 2011 census district tables).",
    "", "## 2001 → 2011 (the decade right after the conflict)",
    "Outcome: people abroad per 100 residents, 2011 minus 2001.", *table01,
    "", f"25th → 75th percentile on conflict changes the 2001→2011 rise by "
    f"{a3.params['log_conflict'] * iqr:+.2f} absentees per 100 residents (A3).",
    "", "## 2011 → 2021", *table,
    "", f"Moving from the 25th to the 75th percentile district on conflict changes the 2011→2021 rise by "
    f"{m3.params['log_conflict'] * iqr:+.2f} absentees per 100 residents (M3).",
    "", "## Spearman correlations", corr.to_markdown(),
    "", "## Descriptive statistics", desc.to_markdown(),
    "", "## Limits",
    "- 75 districts is a small sample, and neighbouring districts are not independent (no spatial model yet).",
    "- Cross-section, so these are associations, not causal effects.",
    "- Income is the NHDR 2014 district estimate for 2011 (PPP US$): a modelled figure, not a survey of each district.",
    "- India share is measured in 2021, inside the outcome period, so it is partly an outcome itself. "
    "M9–M11 are a robustness check (does conflict survive a destination-mix control?), not a causal design.",
    "- 2001 has no electricity or mobile data at district level, so the 2001→2011 models use literacy, "
    "the 2001 migration level and 2011 income only.",
    "- Rukum's 2001 absentee count is partly unreadable in the source; it is solved from the national total (3,414).",
]
(RES / "n6_models.md").write_text("\n".join(out))

# ---- charts ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
for ax, (x, lab) in zip(axes, [("ucdp_deaths_per1000", "Conflict deaths per 1,000 (1996–2006, UCDP)"),
                               ("absent_per100_2011", "People abroad per 100 residents, 2011"),
                               ("literacy_pct_2011", "Literacy %, 2011")]):
    ax.scatter(w[x], w["d_absent_per100"], s=22, color="#2c6e8f", alpha=.8)
    b = np.polyfit(w[x], w["d_absent_per100"], 1)
    xs = np.linspace(w[x].min(), w[x].max(), 50)
    ax.plot(xs, np.polyval(b, xs), color="#c0392b", lw=1.5)
    for _, r in w.nlargest(3, "d_absent_per100").iterrows():
        ax.annotate(r["district"], (r[x], r["d_absent_per100"]), fontsize=8, xytext=(3, 3),
                    textcoords="offset points")
    ax.set_xlabel(lab); ax.grid(alpha=.3)
axes[0].set_ylabel("Change in people abroad per 100, 2011→2021")
fig.suptitle("What goes with a bigger rise in migration? 75 districts of Nepal", fontsize=12)
fig.tight_layout(); fig.savefig(CHARTS / "06_scatter_change.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.5, 6))
im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
labs = ["Δ abroad/100", "conflict (log)", "literacy 2011", "electricity 2011", "mobile 2011",
        "abroad/100 2011", "income 2011 (log)", "India share 2021", "pop growth %"]
ax.set_xticks(range(len(labs)), labs, rotation=40, ha="right"); ax.set_yticks(range(len(labs)), labs)
for i in range(len(labs)):
    for j in range(len(labs)):
        ax.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=8)
fig.colorbar(im, shrink=.8); ax.set_title("Spearman correlations, 75 districts")
fig.tight_layout(); fig.savefig(CHARTS / "06_correlations.png", dpi=150); plt.close(fig)

print("\n".join(table01)); print(f"IQR effect of conflict (A3): {a3.params['log_conflict'] * iqr:+.2f}\n")
print("\n".join(table))
print(f"\nIQR effect of conflict (M3): {m3.params['log_conflict'] * iqr:+.2f}")
print(corr.to_string())
print("\nTop 5 rises:", w.nlargest(5, "d_absent_per100")[["district", "d_absent_per100"]].values.tolist())
print("Falls:", w[w["d_absent_per100"] < 0][["district", "d_absent_per100"]].values.tolist())
