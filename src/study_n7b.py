"""N7b step 1: students abroad by district, Census 2021.

Source: NPHC 2021 census dataset (NSO), absentees ABROAD only:
  Hhld20 - absent population abroad by age group and reason (nation/province/district/local, by sex)
  Hhld21 - absent population abroad by destination region and reason
Raw files in data/raw/census2021_absent/. 77 districts are summed to the 75 pre-2015 districts
with data/district_key.csv (Nawalparasi E+W, Rukum E+W).

Writes data/study_2021.csv, results/n7b_study.md, charts/09_study.png, charts/09_study_map.png.
"""
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/census2021_absent"
t20 = pd.read_csv(RAW / "Hhld20_AbsentPopnByReasonOfAbsence.csv")
t21 = pd.read_csv(RAW / "Hhld21_AbsentPopnByCountry.csv")
key = pd.read_csv(ROOT / "data/district_key.csv")
w = pd.read_csv(ROOT / "data/panel_n7.csv")
g = gpd.read_file(ROOT / "data/districts_75_official.geojson")

# 2021 name -> 75-district name
n2d = {p.strip(): r.district for r in key.itertuples() for p in r.names_2021.split(";")}
REASONS = ["a_salary", "b_trade", "c_study", "d_jobseek", "e_dependnt", "f_others", "g_notstd"]

# ---- table 20: reason by district and sex ------------------------------------------
d20 = t20[(t20.dist > 0) & (t20.gapa == 0)].copy()
assert d20.dname.nunique() == 77
d20["district"] = d20.dname.map(n2d)
assert d20.district.notna().all()
nat = t20[(t20.prov == 0) & (t20.sex == 0) & (t20.agegrp == 0)].iloc[0]
assert nat[REASONS].sum() == nat.rowtotal

def by(sex, age=0):
    s = d20[(d20.sex == sex) & (d20.agegrp == age)].groupby("district")[["rowtotal"] + REASONS].sum()
    return s

tot, fem = by(0), by(2)
s = pd.DataFrame(index=tot.index)
s["absent_abroad_2021"] = tot.rowtotal
s["students_2021"] = tot.c_study
s["workers_2021"] = tot.a_salary + tot.d_jobseek + tot.b_trade
s["study_pct"] = 100 * tot.c_study / tot.rowtotal
s["student_female_pct"] = 100 * fem.c_study / tot.c_study
s["student_1524_pct"] = 100 * by(0, 2).c_study / tot.c_study
assert s.students_2021.sum() == nat.c_study

# ---- table 21: destination by reason (district) ------------------------------------
DEST = {"a_india": "India", "b_saarc": "Other South Asia", "c_asean": "South-east Asia",
        "d_midleast": "Gulf / Middle East", "e_othrasian": "Other Asia (Japan, Korea...)",
        "f_eucntry": "EU", "g_othreuropn": "Other Europe (UK...)", "h_northamericn": "North America",
        "i_southamericn": "South America", "j_african": "Africa", "k_pacific": "Australia / Pacific",
        "l_other": "Other", "m_notstd": "Not stated"}
d21 = t21[(t21.dist > 0) & (t21.gapa == 0) & (t21.sex == 0)].copy()
d21["district"] = d21.dname.map(n2d)
st21 = d21[d21.reasonname.str.strip() == "Study/training"].groupby("district")[list(DEST)].sum()
s["students_not_india_pct"] = 100 * (1 - st21.a_india / st21.sum(axis=1))
s["students_per1000"] = 1000 * s.students_2021 / w.set_index("district").population_2021
s = s.round(2).reset_index()
s.to_csv(ROOT / "data/study_2021.csv", index=False)

# ---- national contrast: students vs workers by destination --------------------------
n21 = t21[(t21.prov == 0) & (t21.sex == 0)]; n21 = n21.set_index(n21.reasonname.str.strip())
stu = n21.loc["Study/training", list(DEST)]
wrk = n21.loc[["Salary/wage,  job", "Seeking job", "Trade/business"], list(DEST)].sum()
dest = pd.DataFrame({"students": stu, "workers": wrk}).rename(index=DEST)
dest["students_pct"] = 100 * dest.students / dest.students.sum()
dest["workers_pct"] = 100 * dest.workers / dest.workers.sum()
dest = dest.sort_values("students", ascending=False)
nat_f = t20[(t20.prov == 0) & (t20.sex == 2) & (t20.agegrp == 0)].iloc[0]
nat_a = t20[(t20.prov == 0) & (t20.sex == 0)].set_index("agegrpname")

# ---- join with panel --------------------------------------------------------------
w = w.merge(s, on="district")
out = ["# N7b: students abroad by district (Census 2021)", "",
       "Run by `src/study_n7b.py`. Source: NPHC 2021 census dataset, tables Hhld20 and Hhld21 "
       "(absentees **abroad**, reason as reported by the household). 77 districts summed to 75.", "",
       "## National picture", "",
       f"- Absent abroad: **{nat.rowtotal:,}**. Study/training: **{nat.c_study:,} ({100*nat.c_study/nat.rowtotal:.1f}%)**. "
       f"Work (salary + job seeking + business): {nat.a_salary+nat.d_jobseek+nat.b_trade:,} "
       f"({100*(nat.a_salary+nat.d_jobseek+nat.b_trade)/nat.rowtotal:.1f}%). Dependants: {nat.e_dependnt:,}.",
       f"- Women are {100*nat_f.c_study/nat.c_study:.0f}% of students abroad, "
       f"against {100*nat_f.a_salary/nat.a_salary:.0f}% of salary workers.",
       f"- Students aged 15–24: {100*nat_a.loc['15 - 24','c_study']/nat.c_study:.0f}%; "
       f"25–34: {100*nat_a.loc['25 - 34','c_study']/nat.c_study:.0f}%.", "",
       "### Where students go vs where workers go", "",
       "| Destination | Students | % of students | Workers | % of workers |", "|---|---|---|---|---|"]
out += [f"| {i} | {r.students:,.0f} | {r.students_pct:.1f} | {r.workers:,.0f} | {r.workers_pct:.1f} |"
        for i, r in dest.iterrows()]

# ---- district ranking and clusters ---------------------------------------------------
top = w.sort_values("study_pct", ascending=False)
out += ["", "## Districts", "",
        f"Study share of absentees abroad: median {w.study_pct.median():.1f}%, "
        f"range {w.study_pct.min():.1f}% ({w.loc[w.study_pct.idxmin(),'district']}) to "
        f"{w.study_pct.max():.1f}% ({w.loc[w.study_pct.idxmax(),'district']}).", "",
        "| Top 10 by study share | Study % | Students | Per 1,000 people | Female % | Not India % |",
        "|---|---|---|---|---|---|"]
out += [f"| {r.district} | {r.study_pct:.1f} | {r.students_2021:,} | {r.students_per1000:.1f} | "
        f"{r.student_female_pct:.0f} | {r.students_not_india_pct:.0f} |" for r in top.head(10).itertuples()]
out += ["", "| Bottom 5 | Study % | Students |", "|---|---|---|"]
out += [f"| {r.district} | {r.study_pct:.1f} | {r.students_2021:,} |" for r in top.tail(5).itertuples()]
cl = w.groupby(["cluster", "cluster_label"]).agg(study_pct=("study_pct", "mean"),
                                                 per1000=("students_per1000", "mean"),
                                                 students=("students_2021", "sum")).round(1)
out += ["", "### By N7 cluster", "", "| Cluster | Study % (mean) | Students per 1,000 | Students |",
        "|---|---|---|---|"]
out += [f"| {c}. {l} | {r.study_pct} | {r.per1000} | {int(r.students):,} |" for (c, l), r in cl.iterrows()]

# ---- what predicts study share ----------------------------------------------------
w["log_students_pk"] = np.log(w.students_per1000)
models = {"Study share %": "study_pct ~ literacy_pct_2021 + internet_pct_2021 + log_income",
          "log students per 1,000": "log_students_pk ~ literacy_pct_2021 + internet_pct_2021 + log_income",
          "Absentees per 100 (all)": "absent_per100_2021 ~ literacy_pct_2021 + internet_pct_2021 + log_income"}
out += ["", "## What goes with student migration", "",
        "OLS, HC1 robust SE, 75 districts. Same three predictors for students and for all absentees.", "",
        "| Outcome | literacy % | internet % | log income | R² |", "|---|---|---|---|---|"]
def c(m, v):
    p = m.pvalues[v]
    return f"{m.params[v]:.3f}{'***' if p<.01 else '**' if p<.05 else '*' if p<.1 else ''} ({m.bse[v]:.3f})"
for n, f in models.items():
    m = smf.ols(f, data=w).fit(cov_type="HC1")
    out.append(f"| {n} | {c(m,'literacy_pct_2021')} | {c(m,'internet_pct_2021')} | {c(m,'log_income')} | {m.rsquared:.2f} |")
r = w[["study_pct", "literacy_pct_2021", "internet_pct_2021", "log_income", "india_share",
       "absent_per100_2021", "permits_pk_2224"]].corr()["study_pct"].drop("study_pct").round(2)
out += ["", "Correlation of study share with: " + ", ".join(f"{k} {v}" for k, v in r.items()) + "."]

# ---- clustering with study share as a 7th feature ---------------------------------
F6 = ["absent_per100_2021", "d_absent_per100", "literacy_pct_2021", "internet_pct_2021",
      "india_share", "absent_female_pct_2021"]
lab7 = KMeans(6, n_init=50, random_state=42).fit_predict(StandardScaler().fit_transform(w[F6 + ["study_pct"]]))
ari = adjusted_rand_score(w.cluster, lab7)
moved = pd.crosstab(w.cluster_label, lab7)
stay = moved.max(axis=1).sum()
out += ["", "## Adding study share to the clusters", "",
        f"k-means (k=6) on the 6 N7 features plus study share. Agreement with N7 clusters: "
        f"adjusted Rand {ari:.2f}; {stay} of 75 districts stay with their main group.", ""]
# ---- 2001 / 2011 / 2021 national comparison ----------------------------------------
# Population Monograph of Nepal 2014, Vol II (CBS/UNFPA): Table 6.7 (absentees by sex,
# from NPHC 2011 Vol I Table 11), Table 6.10 (2001 reason by sex), Table 8.21 (2011 reason,
# from NPHC 2011 Vol 4 Table 17). No district table by reason for 2011 could be reached.
HIST = {2001: dict(m=679_469, f=82_712, pm=3.7, pf=8.2),
        2011: dict(m=1_684_029, f=237_400, pm=4.6, pf=14.2, pall=5.8)}
rows = []
for yr, h in HIST.items():
    tot_ = h["m"] + h["f"]
    stu_f = h["pf"] / 100 * h["f"]
    stu = h.get("pall", None)
    stu = stu / 100 * tot_ if stu else h["pm"] / 100 * h["m"] + stu_f
    rows.append((yr, tot_, stu, 100 * stu / tot_, 100 * stu_f / stu, h["pf"]))
rows.append((2021, nat.rowtotal, nat.c_study, 100 * nat.c_study / nat.rowtotal,
             100 * nat_f.c_study / nat.c_study, 100 * nat_f.c_study / nat_f.rowtotal))
hist = pd.DataFrame(rows, columns=["year", "absent", "students", "study_pct", "female_pct_of_students",
                                   "study_pct_of_absent_women"])
hist.round(1).to_csv(ROOT / "data/study_history.csv", index=False)
out += ["", "## 2001 → 2011 → 2021 (national only)", "",
        "| Census | Absent abroad | Students (approx.) | Study % | Women as % of students | % of absent women studying |",
        "|---|---|---|---|---|---|"]
out += [f"| {int(r.year)} | {r.absent:,.0f} | {r.students:,.0f} | {r.study_pct:.1f} | "
        f"{r.female_pct_of_students:.0f} | {r.study_pct_of_absent_women:.1f} |" for r in hist.itertuples()]
out += ["", "Notes: 2001 and 2011 come from the Population Monograph 2014 (Tables 6.7, 6.10, 8.21); "
        "student counts are share × absentees, so they are rounded estimates. Reason lists differ "
        "(2011: private job, institutional job, conflict, dependant; 2021: salary, job seeking, dependant), "
        "and 2011 had 4.3% 'not stated'. A district-level 2011 table by reason (CBS District Reports, Table 17) "
        "could not be downloaded, so the district change cannot be computed yet."]
(ROOT / "results/n7b_study.md").write_text("\n".join(out) + "\n")

# ---- charts -----------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
d = dest[dest.index != "Not stated"].sort_values("students_pct")
y = np.arange(len(d))
ax[0].barh(y - .2, d.students_pct, .4, label="Students", color="#4C72B0")
ax[0].barh(y + .2, d.workers_pct, .4, label="Workers", color="#C44E52")
ax[0].set_yticks(y, d.index); ax[0].set_xlabel("% of group"); ax[0].legend()
ax[0].set_title("Where Nepalis abroad are, by reason (Census 2021)")
for cid, gdf in w.groupby("cluster"):
    ax[1].scatter(gdf.literacy_pct_2021, gdf.study_pct, label=gdf.cluster_label.iloc[0], s=30)
for r_ in top.head(6).itertuples():
    ax[1].annotate(r_.district, (r_.literacy_pct_2021, r_.study_pct), fontsize=8)
ax[1].set_xlabel("Literacy % (2021)"); ax[1].set_ylabel("Students as % of absentees abroad")
ax[1].set_title("Study share by district"); ax[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig(ROOT / "charts/09_study.png", dpi=130)

gm = g.merge(w[["district", "study_pct"]], on="district")
fig, ax = plt.subplots(figsize=(10, 5.5))
gm.plot(column="study_pct", cmap="Blues", legend=True, ax=ax, edgecolor="grey", lw=.3,
        legend_kwds={"label": "Students as % of absentees abroad (2021)"})
ax.set_axis_off(); ax.set_title("Student share of migration by district, Census 2021")
fig.tight_layout(); fig.savefig(ROOT / "charts/09_study_map.png", dpi=130)
print("\n".join(out))
