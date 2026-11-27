"""Build the two N6 notebooks (PLAN weeks 5-6):
  notebooks/04_panel_eda.ipynb  - the 2001/2011/2021 district panel: descriptives, correlations, maps of change
  notebooks/05_model.ipynb      - models of change in absentees per 100, plus robustness checks
Run: python src/make_n6_notebooks.py, then execute both with jupyter nbconvert --execute --inplace."""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
SETUP = """
import numpy as np, pandas as pd, statsmodels.formula.api as smf
import matplotlib.pyplot as plt, geopandas as gpd
from IPython.display import Image, Markdown, display
pd.set_option("display.width", 160); pd.set_option("display.max_columns", 30); pd.set_option("display.precision", 2)
D, CH, R = "../data", "../charts", "../results"
w = pd.read_csv(f"{D}/panel_wide.csv")
print(w.shape)
"""


def build(name, parts):
    nb = nbf.v4.new_notebook()
    nb["cells"] = [nbf.v4.new_markdown_cell(s.strip()) if kind == "md" else nbf.v4.new_code_cell(s.strip())
                   for kind, s in parts]
    nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nbf.write(nb, ROOT / "notebooks" / name)
    print("wrote", name)


# ---------------------------------------------------------------- 04 panel EDA
build("04_panel_eda.ipynb", [
    ("md", """
# 04 · The district panel, 2001 · 2011 · 2021
PLAN week 5. One row per district (75, pre-2015 boundaries), three census waves.
Built by `src/model_2011_2021.py` → `data/panel_wide.csv`. 2001 absentees come from Sharma (2014) Annex 2.

**Outcome:** absentees abroad per 100 residents (`absent_per100`).
"""),
    ("code", SETUP),
    ("md", "## 1. Long view: each measure in each year"),
    ("code", """
measures = ["absent_per100", "absent_hh_pct", "absent_female_pct", "literacy_pct",
            "electricity_pct", "mobile_pct", "internet_pct", "population"]
rows = []
for m in measures:
    for y in (2001, 2011, 2021):
        c = f"{m}_{y}"
        if c in w and w[c].notna().any():
            s = w[c]
            rows.append([m, y, s.notna().sum(), s.mean(), s.median(), s.std(), s.min(), s.max()])
desc = pd.DataFrame(rows, columns=["measure", "year", "n", "mean", "median", "sd", "min", "max"])
desc.set_index(["measure", "year"])
"""),
    ("md", "2001 has only absentees, literacy and population at district level; the household, female, "
           "SLC, electricity and phone columns start in 2011."),
    ("md", "## 2. How absentees per 100 moved, district by district"),
    ("code", """
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
for _, r in w.iterrows():
    ax[0].plot([2001, 2011, 2021], [r.absent_per100_2001, r.absent_per100_2011, r.absent_per100_2021],
               color="grey", alpha=.35, lw=.8)
ax[0].plot([2001, 2011, 2021], [w[f"absent_per100_{y}"].median() for y in (2001, 2011, 2021)],
           color="#C44E52", lw=3, marker="o", label="median district")
ax[0].set_xticks([2001, 2011, 2021]); ax[0].set_ylabel("absentees per 100 residents"); ax[0].legend()
ax[0].set_title("Every district, three waves")
ax[1].scatter(w.d01_absent_per100, w.d_absent_per100, c=w.log_conflict, cmap="Reds", edgecolor="k", lw=.3)
for _, r in w.nlargest(4, "d_absent_per100").iterrows():
    ax[1].annotate(r.district, (r.d01_absent_per100, r.d_absent_per100), fontsize=8)
for _, r in w.nsmallest(4, "d_absent_per100").iterrows():
    ax[1].annotate(r.district, (r.d01_absent_per100, r.d_absent_per100), fontsize=8)
ax[1].axhline(0, color="k", lw=.6); ax[1].axvline(0, color="k", lw=.6)
ax[1].set_xlabel("change 2001→2011"); ax[1].set_ylabel("change 2011→2021")
ax[1].set_title("Growth in one decade vs the next (colour = conflict)")
plt.tight_layout(); plt.show()
print("corr of the two decades' changes:", round(w.d01_absent_per100.corr(w.d_absent_per100), 2))
"""),
    ("md", "## 3. Biggest risers and fallers, 2011 → 2021"),
    ("code", """
cols = ["district", "province", "absent_per100_2001", "absent_per100_2011", "absent_per100_2021",
        "d_absent_per100", "ucdp_deaths_per1000"]
display(w.nlargest(8, "d_absent_per100")[cols])
display(w.nsmallest(8, "d_absent_per100")[cols])
"""),
    ("md", "## 4. By province (2021 province, first one for split districts)"),
    ("code", """
w.groupby("province").agg(districts=("district", "size"),
    absent_2001=("absent_per100_2001", "mean"), absent_2011=("absent_per100_2011", "mean"),
    absent_2021=("absent_per100_2021", "mean"), change_01_11=("d01_absent_per100", "mean"),
    change_11_21=("d_absent_per100", "mean"), conflict_per1000=("ucdp_deaths_per1000", "mean"),
    literacy_2011=("literacy_pct_2011", "mean")).round(2)
"""),
    ("md", "## 5. Correlations (Spearman)"),
    ("code", """
vars_ = ["d_absent_per100", "d01_absent_per100", "absent_per100_2001", "absent_per100_2011", "log_conflict",
         "log_conflict_insec", "literacy_pct_2001", "literacy_pct_2011", "electricity_pct_2011",
         "mobile_pct_2011", "log_income", "india_share"]
C = w[vars_].corr(method="spearman")
fig, ax = plt.subplots(figsize=(9, 7.5))
im = ax.imshow(C, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(vars_)), vars_, rotation=60, ha="right", fontsize=8)
ax.set_yticks(range(len(vars_)), vars_, fontsize=8)
for i in range(len(vars_)):
    for j in range(len(vars_)):
        ax.text(j, i, f"{C.iloc[i, j]:.2f}", ha="center", va="center", fontsize=6.5)
plt.colorbar(im, shrink=.8); plt.tight_layout(); plt.show()
"""),
    ("md", "## 6. Conflict against the change in each decade"),
    ("code", """
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5), sharey=False)
for a, y, t in [(ax[0], "d01_absent_per100", "2001 → 2011"), (ax[1], "d_absent_per100", "2011 → 2021")]:
    a.scatter(w.log_conflict, w[y], c=w.literacy_pct_2011, cmap="viridis", edgecolor="k", lw=.3)
    b = np.polyfit(w.log_conflict, w[y], 1); xs = np.linspace(w.log_conflict.min(), w.log_conflict.max(), 20)
    a.plot(xs, np.polyval(b, xs), color="#C44E52")
    a.set_xlabel("log(1 + conflict deaths per 1,000), UCDP"); a.set_ylabel("change in absentees per 100")
    a.set_title(f"{t}  (slope {b[0]:.2f}; colour = literacy 2011)")
plt.tight_layout(); plt.show()
"""),
    ("md", "## 7. Maps of change"),
    ("code", """
g = gpd.read_file(f"{D}/districts_75_official.geojson").merge(w, on="district")
fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
for a, c, t, cm in [(ax[0], "d01_absent_per100", "Change 2001→2011", "PuOr"),
                    (ax[1], "d_absent_per100", "Change 2011→2021", "PuOr"),
                    (ax[2], "log_conflict", "Conflict (log deaths per 1,000)", "Reds")]:
    lim = g[c].abs().max() if cm == "PuOr" else None
    g.plot(c, ax=a, cmap=cm, legend=True, edgecolor="white", lw=.3,
           vmin=-lim if lim else None, vmax=lim)
    a.set_title(t); a.axis("off")
plt.tight_layout(); plt.show()
"""),
    ("md", """
## What the panel shows
- Absentees per 100 rose in almost every district from 2001 to 2011, then the picture split: some kept rising, some fell back.
- Change tends to cluster in space (neighbouring districts move together), which the model notebook has to handle.
- The raw conflict–change slope is negative in both decades, but conflict districts also started with lower literacy and different migration levels, so the next step is to control for those.

Next: `05_model.ipynb`.
"""),
])

# ---------------------------------------------------------------- 05 model
build("05_model.ipynb", [
    ("md", """
# 05 · Models: did conflict districts see emigration grow faster?
PLAN week 6. Outcome: change in absentees per 100 residents. OLS with HC1 robust standard errors, 75 districts.
Two decades: **A** = 2001 → 2011 (right after the war), **M** = 2011 → 2021.
Scripts: `src/model_2011_2021.py` (main tables) and `src/robustness_n6.py` (checks). These are associations, not causes.
"""),
    ("code", SETUP),
    ("code", """
def cell(m, v):
    if v not in m.params: return ""
    p = m.pvalues[v]; s = "***" if p < .01 else "**" if p < .05 else "*" if p < .1 else ""
    return f"{m.params[v]:.3f}{s}\\n({m.bse[v]:.3f})"

def table(specs):
    fits = {n: smf.ols(f, data=w).fit(cov_type="HC1") for n, f in specs.items()}
    vs = [v for v in dict.fromkeys(v for m in fits.values() for v in m.params.index)
          if v != "Intercept" and not v.startswith("C(")]
    t = pd.DataFrame({n: [cell(m, v) for v in vs] for n, m in fits.items()}, index=vs)
    t.loc["province effects"] = ["yes" if "province" in f else "" for f in specs.values()]
    t.loc["N"] = [str(int(m.nobs)) for m in fits.values()]
    t.loc["R²"] = [f"{m.rsquared:.2f}" for m in fits.values()]
    return fits, t.style.set_properties(**{"white-space": "pre-wrap", "text-align": "center"})
"""),
    ("md", "## 1. 2001 → 2011, the decade right after the conflict"),
    ("code", """
specs01 = {
    "A1": "d01_absent_per100 ~ log_conflict",
    "A2": "d01_absent_per100 ~ log_conflict + literacy_pct_2001",
    "A3": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001",
    "A4": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001 + log_income",
    "A5": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001 + log_income + C(province)",
    "A6": "d01_absent_per100 ~ log_conflict_insec + literacy_pct_2001 + absent_per100_2001 + log_income",
}
fits01, t01 = table(specs01); t01
"""),
    ("md", "Conflict looks negative on its own (A1), but the effect disappears once 2001 literacy is added. "
           "More literate districts, and those already sending people abroad, grew faster."),
    ("md", "## 2. 2011 → 2021"),
    ("code", """
base = "log_conflict + literacy_pct_2011 + electricity_pct_2011 + mobile_pct_2011"
specs = {
    "M1": "d_absent_per100 ~ log_conflict",
    "M2": f"d_absent_per100 ~ {base}",
    "M3": f"d_absent_per100 ~ {base} + absent_per100_2011",
    "M4": f"d_absent_per100 ~ {base} + absent_per100_2011 + C(province)",
    "M5": "d_absent_per100 ~ log_conflict_insec + literacy_pct_2011 + electricity_pct_2011 + mobile_pct_2011 + absent_per100_2011",
    "M6 (hh)": f"d_absent_hh_pct ~ {base} + absent_hh_pct_2011",
    "M7": f"d_absent_per100 ~ {base} + absent_per100_2011 + log_income",
    "M9": f"d_absent_per100 ~ {base} + absent_per100_2011 + log_income + india_share",
    "M10": f"d_absent_per100 ~ {base} + absent_per100_2011 + log_income + india_share + C(province)",
}
fits, t = table(specs); t
"""),
    ("md", "## 3. How big is the conflict effect? Moving from the 25th to the 75th percentile of conflict"),
    ("code", """
iqr = w.log_conflict.quantile(.75) - w.log_conflict.quantile(.25)
for n, m in [("A3", fits01["A3"]), ("M3", fits["M3"]), ("M4", fits["M4"])]:
    lo, hi = m.conf_int().loc["log_conflict"] * iqr
    print(f"{n}: {m.params['log_conflict'] * iqr:+.2f} absentees per 100  (95% CI {lo:+.2f} to {hi:+.2f})")
print(f"for scale: mean change 2001→11 {w.d01_absent_per100.mean():.2f}, 2011→21 {w.d_absent_per100.mean():.2f}")
"""),
    ("md", "## 4. Residual checks for M3"),
    ("code", """
m = smf.ols(specs["M3"], data=w).fit()
infl = m.get_influence(); cd = infl.cooks_distance[0]
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
ax[0].scatter(m.fittedvalues, m.resid, edgecolor="k", lw=.3); ax[0].axhline(0, color="k", lw=.6)
ax[0].set_xlabel("fitted"); ax[0].set_ylabel("residual"); ax[0].set_title("Residuals vs fitted")
import scipy.stats as st
st.probplot(m.resid, plot=ax[1]); ax[1].set_title("Normal Q-Q")
ax[2].stem(range(75), cd); ax[2].axhline(4 / 75, color="#C44E52", ls="--")
for i in np.argsort(cd)[-3:]:
    ax[2].annotate(w.district[i], (i, cd[i]), fontsize=8)
ax[2].set_title("Cook's distance (line = 4/n)")
plt.tight_layout(); plt.show()
"""),
    ("code", """
g = gpd.read_file(f"{D}/districts_75_official.geojson").merge(w[["district"]].assign(resid=m.resid), on="district")
lim = g.resid.abs().max()
ax = g.plot("resid", cmap="RdBu_r", vmin=-lim, vmax=lim, legend=True, edgecolor="white", lw=.3, figsize=(9, 4.5))
ax.set_title("M3 residuals on the map: neighbours share the same sign"); ax.axis("off"); plt.show()
"""),
    ("md", "## 5. Robustness checks (`src/robustness_n6.py`)"),
    ("code", 'display(Markdown(open(f"{R}/n6_robustness.md").read().split("\\n", 2)[2]))'),
    ("code", 'display(Image(f"{CH}/07_robustness.png", width=950))'),
    ("md", """
## 6. Findings
1. **No robust conflict effect in either decade.** The coefficient is near zero or negative and not significant in
   almost every check: dropping influential districts, trimming, population weights, Huber regression, tertile
   dummies, neighbours' conflict, province effects, and spatial error and spatial lag models.
   Bootstrap 95% intervals include zero.
2. The one exception is the INSEC measure for 2011 → 2021 (negative, p<0.05). Since it is negative, it does not
   support "conflict districts sent more people abroad", and it does not hold for UCDP.
3. **What does predict growth:** the starting level of migration and literacy, both strongly positive in 2001 → 2011.
   That is a network and capability story, not a war-shock story. In 2011 → 2021 the sign flips for the starting
   level: high-migration districts levelled off while the rest caught up. Overall growth was about zero (39 of 75 districts rose).
4. **Space matters.** Residuals are strongly clustered (Moran's I about 0.4). Province effects remove most of this
   for 2011 → 2021. Spatial models move the conflict estimate a little but don't change the conclusion.
5. Collinearity is fine except electricity with mobile in 2011 (VIF about 7). Conflict's own VIF is about 1.5.

**Limits:** 75 districts; district boundaries are pre-2015; 2001 absentees are taken from Sharma (2014); there are no
remittances by district; India migration is under-recorded. None of this gives a causal estimate.

Next (N7): cluster districts by migration path and bring in DoFE labour permits.
"""),
])
