"""Build the N7b notebook: notebooks/07_students.ipynb
Students abroad: census 2021 by district, census 2001/2011/2021, and the national trend
(UNESCO UIS, MoEST NOC letters). Run src/study_n7b.py and src/student_trend_n7b.py first, then this, then
jupyter nbconvert --execute --inplace notebooks/07_students.ipynb.
Note: importing make_n6_notebooks rebuilds 04 and 05 without outputs; re-execute them afterwards."""
from make_n6_notebooks import build  # noqa: E402  (reuses the same cell builder)

SETUP = """
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from IPython.display import Image, Markdown, display
pd.set_option("display.width", 160); pd.set_option("display.max_columns", 30); pd.set_option("display.precision", 1)
D, CH, R = "../data", "../charts", "../results"
s = pd.read_csv(f"{D}/study_2021.csv")
w = pd.read_csv(f"{D}/panel_n7.csv").merge(s, on="district")
hist = pd.read_csv(f"{D}/study_history.csv")
t = pd.read_csv(f"{D}/students_national_trend.csv")
print(w.shape, hist.shape, t.shape)
"""

build("07_students.ipynb", [
    ("md", """
# 07 · Students abroad
N7b. How many Nepalis go abroad to study, from where, and how has it changed?

Three sources, kept apart because they count different things:
- **Census 2021** (NPHC tables Hhld20/Hhld21): people absent abroad whose reason was study. A stock, by district.
- **Census 2001 / 2011** (Population Monograph 2014): the same share, national only.
- **UNESCO UIS**: Nepali tertiary students enrolled abroad, as host countries report them. A stock, by year.
- **MoEST NOC letters**: no-objection letters issued each fiscal year. A flow. Figures come from news reports quoting the NOC branch.

Built by `src/study_n7b.py` and `src/student_trend_n7b.py`. Full write-up: `results/n7b_study.md`.
"""),
    ("code", SETUP),
    ("md", "## 1. National picture, census 2021"),
    ("code", """
nat = pd.Series({"absent abroad": s.absent_abroad_2021.sum(), "students": s.students_2021.sum(), "workers": s.workers_2021.sum()})
print(nat.map("{:,.0f}".format).to_string())
print(f"study share: {100 * nat.students / nat['absent abroad']:.1f}%")
"""),
    ("md", "## 2. Districts\nStudy share = students as % of all absentees abroad. Students per 1,000 people uses 2021 population."),
    ("code", """
cols = ["district", "cluster_label", "study_pct", "students_2021", "students_per1000", "student_female_pct", "students_not_india_pct"]
display(w.nlargest(10, "study_pct")[cols])
w.nsmallest(5, "study_pct")[cols]
"""),
    ("code", 'display(Image(f"{CH}/09_study_map.png"))'),
    ("code", 'display(Image(f"{CH}/09_study.png"))'),
    ("md", "## 3. By N7 cluster"),
    ("code", """
g = w.groupby("cluster_label").agg(districts=("district", "size"), study_pct=("study_pct", "mean"),
                                   students=("students_2021", "sum"), per1000=("students_per1000", "mean"))
g.sort_values("study_pct", ascending=False)
"""),
    ("md", "## 4. What goes with student migration\nOLS, HC1 robust SE, 75 districts. Richer, better-connected districts send "
           "more students; poorer ones send more workers."),
    ("code", """
w["log_students_pk"] = np.log(w.students_per1000)
X = "literacy_pct_2021 + internet_pct_2021 + log_income"
rows = {}
for y in ["study_pct", "log_students_pk", "absent_per100_2021"]:
    m = smf.ols(f"{y} ~ {X}", data=w).fit(cov_type="HC1")
    rows[y] = pd.concat([m.params, m.bse.rename(lambda k: k + " SE")]).drop(["Intercept", "Intercept SE"]).round(3)
    rows[y]["R2"] = round(m.rsquared, 2)
pd.DataFrame(rows).T
"""),
    ("md", "## 5. Census 2001 → 2011 → 2021 (national)\n2001 and 2011 student counts are share × absentees, so they are rounded estimates."),
    ("code", "hist"),
    ("md", "## 6. National trend: UNESCO, NOC, census"),
    ("code", """
cols = ["year", "uis_total", "uis_female", "noc_letters", "census_students_abroad", "uis_outbound_ratio_pct"]
t[t.year >= 2001][cols].set_index("year").dropna(how="all")
"""),
    ("code", 'display(Image(f"{CH}/10_student_trend.png"))'),
    ("code", """
U = t.set_index("year").uis_total.dropna()
g = lambda a, b: (U[b] / U[a]) ** (1 / (b - a)) - 1
print(f"UNESCO growth: {g(2001, 2011):.0%} a year 2001-11, {g(2011, 2024):.0%} a year 2011-24")
f = (t.set_index("year").uis_female / U * 100).dropna()
print(f"women: {f.iloc[0]:.0f}% ({f.index[0]}) -> {f.iloc[-1]:.0f}% ({f.index[-1]})")
"""),
    ("md", "NOC figures and their quality notes:"),
    ("code", 't.dropna(subset=["noc_letters"])[["fiscal_year", "noc_letters", "noc_quality", "noc_source"]]'),
    ("md", """
## What this says
- Students are about 1 in 10 Nepalis abroad (2021), up from 1 in 24 in 2001. Women are a growing share (21% → 38%).
- Student migration is a city story: Kathmandu valley, Chitawan and Kaski send far more students per person, and most go beyond India.
  Poorer hill and plains districts mostly send workers.
- UNESCO's count grew about 23 times from 2001 to 2024, and NOC letters have run at 110–118k a year since 2021/22.
- The census count (209k in 2021) is about twice UNESCO's (89k) because it includes language and diploma students
  and people who moved from study to work.

Caveats: NOC numbers come from news reports and do not always agree; no yearly NOC figures were found for 2014/15–2017/18;
UNESCO's latest years are estimates; there is no district-level study data for 2011 yet.
"""),
])
