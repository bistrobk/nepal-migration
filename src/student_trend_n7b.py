"""N7b step 2: national trend of Nepali students going abroad.

Three different measures, kept apart because they count different things:
  - UNESCO UIS: stock of Nepali tertiary students enrolled abroad (calendar year, host-country reports).
  - MoEST NOC: flow, no-objection letters issued per Nepali fiscal year (mid-July to mid-July).
    Figures are from news reports quoting the MoEST NOC branch; no official yearly table was found.
  - Census: stock of absentees abroad whose reason was study (2001, 2011, 2021; data/study_history.csv).
Raw UIS JSON is in data/raw/uis/ (API v20261125-0771d5ca).
Run after src/study_n7b.py: it rewrites results/n7b_study.md, and this script appends its own section.
Writes data/students_national_trend.csv and charts/10_student_trend.png.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/uis"


def uis(code):
    d = json.loads((RAW / f"{code}.json").read_text())
    r = d.get("records", d) if isinstance(d, dict) else d
    return pd.Series({int(x["year"]): x["value"] for x in r}, name=code)


u = pd.concat([uis("OE.5T8.40510"), uis("OE.5T8.40510.F"), uis("OE.5T8.40500"),
               uis("OE.5T8.40515"), uis("OE.5T8.40535"), uis("MOGER.5T8.40510")], axis=1)
u.columns = ["uis_total", "uis_female", "uis_n_america_w_europe", "uis_east_asia_pacific",
             "uis_south_west_asia", "uis_outbound_ratio_pct"]
u.index.name = "year"

# NOC letters by fiscal year. year = AD year in which the fiscal year ends.
NOC = [  # (fiscal year, count, quality, source)
    ("2013/14", 16504, "single report", "Kathmandu Post (via search), 2019"),
    ("2018/19", 63295, "reports differ (62,800 also cited)", "Kathmandu Post 2019-06-13; news summaries"),
    ("2019/20", 34096, "single report", "news summary; Covid year"),
    ("2020/21", 28239, "27,900 also cited", "myRepublica"),
    ("2021/22", 117563, "reports differ (95,532 / 114,000 also cited); BS 2078/79 vs 2079 unclear", "edusanjal"),
    ("2022/23", 110217, "OnlineKhabar headline mislabels as 2023/24", "OnlineKhabar 2023-07-18, MoEST NOC branch"),
    ("2023/24", 112968, "112,593 / 112,256 also cited", "OnlineKhabar 2025-02-17, MoEST NOC branch"),
]
noc = pd.DataFrame(NOC, columns=["fiscal_year", "noc_letters", "noc_quality", "noc_source"])
noc["year"] = noc.fiscal_year.str[:2] + noc.fiscal_year.str[-2:]
noc["year"] = noc.year.astype(int)

cen = pd.read_csv(ROOT / "data/study_history.csv")[["year", "students"]].rename(
    columns={"students": "census_students_abroad"})

t = u.reset_index().merge(noc, on="year", how="outer").merge(cen, on="year", how="outer").sort_values("year")
t.to_csv(ROOT / "data/students_national_trend.csv", index=False)

# ---- numbers for the text ---------------------------------------------------------
U = u.uis_total
grow = lambda a, b: (U[b] / U[a]) ** (1 / (b - a)) - 1
fem = (u.uis_female / U * 100).dropna()
nawe = (u.uis_n_america_w_europe / U * 100).dropna()

# ---- chart ------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
ax[0].plot(U.index, U / 1000, "-o", ms=3, color="#4C72B0", label="UNESCO: Nepali tertiary students enrolled abroad (stock)")
ax[0].plot(noc.year, noc.noc_letters / 1000, "s", color="#C44E52", label="MoEST: NOC letters issued in fiscal year (flow)")
ax[0].plot(cen.year, cen.census_students_abroad / 1000, "D", ms=8, color="#55A868",
           label="Census: absentees abroad for study (stock)")
ax[0].axvspan(2019.5, 2021.5, color="grey", alpha=.15)
ax[0].text(2020.5, 5, "Covid", ha="center", fontsize=8)
ax[0].set_ylabel("Thousands"); ax[0].set_title("Nepali students abroad, three measures")
ax[0].legend(fontsize=7, loc="upper left")
reg = u[["uis_n_america_w_europe", "uis_east_asia_pacific", "uis_south_west_asia"]].dropna(how="all")
for c, lab in [("uis_n_america_w_europe", "N. America & W. Europe"), ("uis_east_asia_pacific", "East Asia & Pacific"),
               ("uis_south_west_asia", "South & West Asia")]:
    ax[1].plot(reg.index, reg[c] / U.loc[reg.index] * 100, "-o", ms=3, label=lab)
ax[1].set_ylabel("% of Nepali students abroad (UNESCO)"); ax[1].set_title("Where they study")
ax[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(ROOT / "charts/10_student_trend.png", dpi=130)

# ---- markdown section (appended after study_n7b.py output) ------------------------
MARK = "## National trend (UNESCO, NOC, census)"
md_path = ROOT / "results/n7b_study.md"
md = md_path.read_text().split(MARK)[0].rstrip() + "\n\n"
tab = t[t.year.isin([2001, 2005, 2010, 2011, 2014, 2016, 2018, 2019, 2020, 2021, 2022, 2023, 2024])]
f = lambda v: "" if pd.isna(v) else f"{v:,.0f}"
lines = [MARK, "", "Run by `src/student_trend_n7b.py`. Chart: `charts/10_student_trend.png`.", "",
         "| Year | UNESCO students abroad | NOC letters (FY ending) | Census students abroad |", "|---|---|---|---|"]
lines += [f"| {r.year} | {f(r.uis_total)} | {f(r.noc_letters)} | {f(r.census_students_abroad)} |" for r in tab.itertuples()]
lines += ["",
          f"- UNESCO count grew from {U[2001]:,.0f} (2001) to {U[2011]:,.0f} (2011) to {U[2024]:,.0f} (2024): "
          f"{grow(2001, 2011):.0%} a year in 2001–11, {grow(2011, 2024):.0%} a year in 2011–24.",
          f"- Flat 2011–2014, fast rise 2015–2020, a Covid dip in 2021, then a new jump ({U[2023]:,.0f} → {U[2024]:,.0f} in 2023–24).",
          f"- Women: {fem.iloc[0]:.0f}% of students abroad in {fem.index[0]} → {fem.iloc[-1]:.0f}% in {fem.index[-1]} "
          "(census says 38% in 2021; both show women rising).",
          f"- North America & Western Europe share: {nawe[2011]:.0f}% (2011) → {nawe[2018]:.0f}% (2018) → {nawe[2024]:.0f}% (2024); "
          "East Asia & Pacific (Australia, Japan) overtook it around 2014 and was 61% by 2018 (UNESCO stops that series in 2018).",
          "- NOC letters run at about 110,000–118,000 a year since 2021/22, roughly 3–4× the 2019–21 Covid level.",
          f"- Outbound ratio: Nepalis studying abroad equal {u.uis_outbound_ratio_pct[2024]:.1f}% of the tertiary-age population "
          f"(2024), up from {u.uis_outbound_ratio_pct[2011]:.1f}% in 2011.",
          "",
          "How the three compare: the census (209,377 in 2021) is above UNESCO (89,066 in 2021) because it counts everyone "
          "abroad for study, including language schools and diplomas (big for Japan) and people whose study visa turned "
          "into work. UNESCO counts only tertiary students that host countries report. NOC is a yearly flow, not a stock, "
          "and not everyone with a letter leaves.",
          "",
          "Caveats: NOC figures come from news reports quoting the MoEST NOC branch and do not always agree "
          "(alternatives are in the CSV). No NOC figures were found for 2014/15–2017/18 one by one; a news report "
          "gives 639,148 letters for the decade to 2023/24. UNESCO's latest years are estimates and get revised."]
md_path.write_text(md + "\n".join(lines) + "\n")
print("\n".join(lines))
