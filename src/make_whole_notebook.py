"""Build notebooks/00_whole_project.ipynb: the whole project, end to end, in one notebook.
Run: python3 src/make_whole_notebook.py, then execute it with jupyter nbconvert."""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
nb = nbf.v4.new_notebook()
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Why Nepal Left: war, education, connectivity and money
**District migration 2011 → 2021, inside a 1990–2024 national story**

**Question.** Did districts hit harder by the Maoist conflict (1996–2006) see emigration grow faster afterwards?
Or do education, electricity and phones, income and the India route explain it better?

**Outcome:** change in people living abroad per 100 residents, 2011 → 2021, for 75 districts.
**Rule:** these are associations, not causes.

Contents: 1 national timeline · 2 district data · 3 maps · 4 conflict · 5 income · 6 India share · 7 panel · 8 models · 9 charts · 10 findings and next steps
""")

code("""
import numpy as np, pandas as pd, statsmodels.formula.api as smf
import matplotlib.pyplot as plt
from IPython.display import Image, IFrame, display, Markdown
import time
pd.set_option("display.width", 160); pd.set_option("display.max_columns", 30)
D, CH = "../data", "../charts"
V = int(time.time())  # cache-buster for the map pages
""")

md("""
## 1. National timeline, 1990–2024
World Bank WDI, V-Dem and labour-permit figures, one row per year.
Remittances went from almost nothing to about a quarter of GDP. The 2001 → 2002 jump is partly a recording change
(hundi moving to formal channels), not a one-year boom.
""")
code("""
nat = pd.read_csv(f"{D}/national.csv")
nat[["year", "remit_pct_gdp", "remit_usd_bn", "gdp_pc_usd", "mobile_per100", "internet_pct",
     "vdem_electoral_democracy", "labour_permits_new_fy"]].iloc[::5].round(2)
""")
code('display(Image(f"{CH}/01_timeline.png", width=900))')
code("""
nat.dropna(subset=["event"])[["year", "event"]]
""")

md("""
## 2. District data, census 2011 and 2021
All on the 75 pre-2015 districts (Nawalparasi and Rukum East + West merged back).
Check: district sums must equal the official national totals.
""")
code("""
d11 = pd.read_csv(f"{D}/districts_2011.csv"); d21 = pd.read_csv(f"{D}/districts_2021.csv")
chk = pd.DataFrame({
    "population": [d11.population.sum(), d21.population.sum()],
    "official population": [26_494_504, 29_164_578],
    "absent abroad": [d11.absent_pop.sum(), d21.absent_pop.sum()],
    "official absent": [1_921_494, 2_190_592]}, index=["2011", "2021"])
chk["match"] = (chk["population"] == chk["official population"]) & (chk["absent abroad"] == chk["official absent"])
chk
""")
code("""
cols = ["absent_per100", "absent_hh_pct", "literacy_pct", "electricity_pct", "mobile_pct", "internet_pct"]
pd.concat({"2011": d11[cols].describe().T, "2021": d21[cols].describe().T}).round(1)[["mean", "min", "50%", "max"]]
""")
code("""
print("Top 10 districts, absentees per 100 residents, 2021")
d21.nlargest(10, "absent_per100")[["district", "province_2021", "absent_per100", "absent_hh_pct", "dest_india_pct", "dest_middle_east_pct"]].round(1)
""")

md("""
## 3. Maps
Boundaries: Nepal's official political map of 20 May 2020 (includes Lipulekh, Kalapani, Limpiyadhura), dissolved to 75 districts.
""")
code('display(Image(f"{CH}/02_maps_absent.png", width=900))')
code('display(Image(f"{CH}/02_maps_destination.png", width=900))')
md("Interactive maps (hover a district). Change 2011 → 2021 first, then the 2021 level.")
code('IFrame(f"{CH}/maps/change.html?v={V}", width="100%", height=520)')
code('IFrame(f"{CH}/maps/absent_2021.html?v={V}", width="100%", height=520)')
md("Other maps in `charts/maps/`: absent_2011, india_2021, gulf_2021, literacy_2021, internet_2021, born_other_2021.")

md("""
## 4. Conflict, 1996–2006
Main measure: UCDP GED deaths per 1,000 people (2001 population). Cross-check: INSEC people killed per 1,000.
""")
code("""
con = pd.read_csv(f"{D}/conflict_by_district.csv")
print("UCDP deaths (districts):", int(con.ucdp_best.sum()), "| INSEC killed:", int(con.insec_killed.sum()))
both = con.dropna(subset=["insec_killed_per1000"])
print(f"UCDP vs INSEC per 1,000: Pearson {both.ucdp_deaths_per1000.corr(both.insec_killed_per1000):.2f}, "
      f"Spearman {both.ucdp_deaths_per1000.corr(both.insec_killed_per1000, method='spearman'):.2f} ({len(both)} districts)")
con.nlargest(10, "ucdp_deaths_per1000")[["district", "ucdp_events", "ucdp_best", "ucdp_deaths_per1000", "insec_killed_per1000"]].round(2)
""")

md("## 5. Income, 2011\nPer-capita income (PPP US$) from the Nepal Human Development Report 2014.")
code("""
inc = pd.read_csv(f"{D}/income_by_district.csv")
pop = d11.set_index("district").population
wmean = (inc.set_index("district").income_pc_ppp * pop).sum() / pop.sum()
print(f"Population-weighted mean: {wmean:,.0f} PPP$ (NHDR national figure: 1,160)")
pd.concat([inc.nlargest(5, "income_pc_ppp"), inc.nsmallest(5, "income_pc_ppp")])[["district", "income_pc_ppp", "pov_index"]].round(1)
""")

md("""
## 6. India share of absentees, 2021
From the NPHC 2021 International Migration report, Annex 25. India needs no permit, so it is a different, cheaper route than the Gulf.
**Caveat:** measured in 2021, inside the outcome period, so it is a robustness check, not a causal control.
""")
code("""
dest = pd.read_csv(f"{D}/destination_2021.csv")
print("India:", int(dest.india.sum()), "| total:", int(dest.total.sum()))
print(dest.india_share.describe().round(1).to_string())
""")

md("## 7. The model panel\nOne row per district: 2011 and 2021 values, changes, conflict, income and India share.")
code("""
w = pd.read_csv(f"{D}/panel_wide.csv")
show = ["d_absent_per100", "absent_per100_2011", "log_conflict", "log_conflict_insec", "literacy_pct_2011",
        "electricity_pct_2011", "mobile_pct_2011", "log_income", "india_share"]
w[show].describe().T.round(2)[["count", "mean", "std", "min", "max"]]
""")

md("""
## 8. Models M1–M11
OLS, 75 districts, robust (HC1) standard errors. Outcome: change in absentees per 100 (M6: change in % of households with someone abroad).
""")
code("""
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

def cell(m, v):
    if v not in m.params: return ""
    b, p = m.params[v], m.pvalues[v]
    return f"{b:.3f}{'***' if p < .01 else '**' if p < .05 else '*' if p < .1 else ''}"
keep = ["log_conflict", "log_conflict_insec", "literacy_pct_2011", "electricity_pct_2011", "mobile_pct_2011",
        "absent_per100_2011", "absent_hh_pct_2011", "log_income", "india_share"]
tab = pd.DataFrame({n.split()[0]: [cell(m, v) for v in keep] + [f"{m.rsquared:.2f}", int(m.nobs)]
                    for n, m in fits.items()}, index=keep + ["R²", "N"])
tab
""")
md("`*` p<0.1, `**` p<0.05, `***` p<0.01. Standard errors are in `results/n6_models.md`.")
code("""
conf = pd.DataFrame([{"model": n,
                      "conflict var": "INSEC" if "log_conflict_insec" in m.params else "UCDP",
                      "coef": m.params.get("log_conflict", m.params.get("log_conflict_insec")),
                      "se": m.bse.get("log_conflict", m.bse.get("log_conflict_insec")),
                      "p": m.pvalues.get("log_conflict", m.pvalues.get("log_conflict_insec")),
                      "R²": m.rsquared} for n, m in fits.items()])
conf.round(3)
""")
code("""
iqr = w.log_conflict.quantile(.75) - w.log_conflict.quantile(.25)
b = fits["M3 + 2011 migration level"].params["log_conflict"]
print(f"M3: moving from the 25th to the 75th percentile of conflict changes the outcome by {b*iqr:+.2f} "
      f"absentees per 100 (outcome sd = {w.d_absent_per100.std():.1f})")
""")

md("""
## 8b. The decade right after the conflict: 2001 → 2011 (models A1–A6)
2001 absentees by district come from Sharma (2014), *Some Aspects of Nepal's Social Demography: Census 2011 Update*,
Social Science Baha, Annex 2 ([PDF](https://soscbaha.org/wp-content/uploads/2019/11/some-aspects-on-nepals-social-demography.pdf)).
They add up to the national 2001 total of 762,181; the 2011 column matches our 2011 census file exactly.
Rukum's 2001 figure is partly unreadable in the PDF, so it is solved from the total (3,414).
No district electricity or mobile data exist for 2001, so these models use literacy, the 2001 level and income.
""")
code("""
specs01 = {
    "A1 conflict only": "d01_absent_per100 ~ log_conflict",
    "A2 + 2001 literacy": "d01_absent_per100 ~ log_conflict + literacy_pct_2001",
    "A3 + 2001 migration level": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001",
    "A4 + income": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001 + log_income",
    "A5 + province": "d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001 + log_income + C(province)",
    "A6 INSEC conflict": "d01_absent_per100 ~ log_conflict_insec + literacy_pct_2001 + absent_per100_2001 + log_income",
}
fits01 = {n: smf.ols(f, data=w).fit(cov_type="HC1") for n, f in specs01.items()}
keep01 = ["log_conflict", "log_conflict_insec", "literacy_pct_2001", "absent_per100_2001", "log_income"]
pd.DataFrame({n.split()[0]: [cell(m, v) for v in keep01] + [f"{m.rsquared:.2f}", int(m.nobs)]
              for n, m in fits01.items()}, index=keep01 + ["R²", "N"])
""")
code("""
fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
for a, x, lab in [(ax[0], "ucdp_deaths_per1000", "Conflict deaths per 1,000 (UCDP)"),
                  (ax[1], "literacy_pct_2001", "Literacy %, 2001")]:
    a.scatter(w[x], w.d01_absent_per100, s=20, color="#2c6e8f")
    a.set_xlabel(lab); a.grid(alpha=.3)
ax[0].set_ylabel("Change in people abroad per 100, 2001→2011")
plt.tight_layout(); plt.show()
""")

md("## 9. Correlations and scatter plots")
code("""
w[show].corr(method="spearman")["d_absent_per100"].drop("d_absent_per100").sort_values().round(2).to_frame("Spearman with change")
""")
code('display(Image(f"{CH}/06_correlations.png", width=800))')
code('display(Image(f"{CH}/06_scatter_change.png", width=900))')

md("""
## 10. Findings, limits, next steps

**What the data say so far**
- **Conflict:** no sign that harder-hit districts saw emigration grow faster, in either decade. 2001→2011: conflict is negative alone (A1) and goes to zero once 2001 literacy is added (A2–A6). 2011→2021: UCDP is near zero or negative; INSEC is significantly negative (M5, M11).
- **2001→2011 was led by literate districts** and by districts that already had people abroad in 2001; by 2011→2021 this flips into catch-up.
- **Catch-up:** districts that already had many people abroad in 2011 grew least (strong negative on the 2011 level).
- **Income:** richer districts grew less (M7), but this weakens once the India share is added.
- **India route:** districts sending mostly to India grew more (M9). Treat as a robustness check (measured in 2021).
- **Province effects** absorb most of the variation (R² up to about 0.75): geography matters more than any single driver.

**Limits**
- Three district waves (2001, 2011, 2021); no 1991 district data. 2001 has fewer district variables.
- No remittances by district; the share of households with someone abroad is the proxy.
- Permits exclude India, so they undercount migration; the yearly permit series has gaps.
- 75 districts is a small sample; associations, not causes.

**Next steps**
- Fill the labour-permit gaps (2004–2021) from DoFE tables.
- Write-up comparing with Sharma & Gibson 2019, Bohra-Mishra & Massey 2011, Do & Iyer 2010.
""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
out = ROOT / "notebooks" / "00_whole_project.ipynb"
nbf.write(nb, out)
print("wrote", out)
