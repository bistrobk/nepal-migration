"""N12: what the cause analysis had missed.

Adds to the N8 dominance analysis
  * caste mix (Dalit %, Janajati %, census 2021 - slow-changing, used as structure)
  * women's share of absentees (2011, so it is measured at the start of 2011-21)
  * robustness only (measured in 2021, after the period): young-male share, born in another district

Run: .venv/bin/python src/missed_n12.py   -> results/n12_missed.md
"""
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"

w = (pd.read_csv(D / "panel_wide.csv")
     .merge(pd.read_csv(D / "roads_by_district.csv")[["district", "log_road_density"]], on="district")
     .merge(pd.read_csv(D / "caste_2021_by_district.csv")[["district", "dalit_pct", "janajati_pct", "khas_arya_pct"]], on="district")
     .merge(pd.read_csv(D / "young_male_2021.csv")[["district", "young_male_pct"]], on="district")
     .merge(pd.read_csv(D / "districts_2021.csv")[["district", "born_other_district_pct"]], on="district"))
assert len(w) == 75, len(w)


def dominance(y, preds, data):
    """General dominance: each predictor's average R2 gain over all subsets of the others."""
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
          "log_income": "Income 2011", "C(province)": "Province (geography)",
          "literacy_pct_2001": "Literacy 2001", "absent_per100_2001": "Migration level 2001",
          "dalit_pct": "Dalit share", "janajati_pct": "Janajati share",
          "absent_female_pct_2011": "Women's share of absentees 2011",
          "young_male_pct": "Young men 15-34 (2021)", "born_other_district_pct": "Born in another district (2021)"}


def table(dom, r2):
    t = ["| Factor | R² share | % of explained |", "|---|---|---|"]
    t += [f"| {labels[k]} | {v:.3f} | {100 * v / r2:.0f}% |" for k, v in dom.sort_values(ascending=False).items()]
    t.append(f"| **All together** | **{r2:.2f}** | 100% |")
    return t


base11 = ["log_conflict", "literacy_pct_2011", "electricity_pct_2011", "mobile_pct_2011",
          "absent_per100_2011", "log_road_density", "log_income", "C(province)"]
preds11 = base11 + ["absent_female_pct_2011", "dalit_pct", "janajati_pct"]
dom11, r2_11 = dominance("d_absent_per100", preds11, w)

preds01 = ["log_conflict", "literacy_pct_2001", "absent_per100_2001", "log_road_density", "log_income",
           "C(province)", "dalit_pct", "janajati_pct"]
dom01, r2_01 = dominance("d01_absent_per100", preds01, w)

# old N8 R2 for comparison
r2_old11 = smf.ols("d_absent_per100 ~ " + " + ".join(base11), data=w).fit().rsquared
r2_old01 = smf.ols("d01_absent_per100 ~ " + " + ".join(preds01[:6]), data=w).fit().rsquared

# robustness: add the 2021-only factors to the 2011-21 model
rob_vars = ["young_male_pct", "born_other_district_pct"]
m_new = smf.ols("d_absent_per100 ~ " + " + ".join(preds11), data=w).fit(cov_type="HC1")
m_rob = smf.ols("d_absent_per100 ~ " + " + ".join(preds11 + rob_vars), data=w).fit(cov_type="HC1")
rows = ["| Factor | Effect of +1 SD (absentees per 100) | p-value |", "|---|---|---|"]
for v in ["absent_female_pct_2011", "dalit_pct", "janajati_pct"] + rob_vars:
    rows.append(f"| {labels[v]} | {m_rob.params[v] * w[v].std():+.2f} | {m_rob.pvalues[v]:.3f} |")
rows.append(f"| **R² with / without the 2021-only factors** | **{m_rob.rsquared:.2f} / {m_new.rsquared:.2f}** | |")

# simple correlations, for the plain-English notes
cors = w[["d_absent_per100", "dalit_pct", "janajati_pct", "khas_arya_pct", "absent_female_pct_2011",
          "young_male_pct", "born_other_district_pct"]].corr()["d_absent_per100"].round(2)

md = ["# N12 — What we had missed", "",
      "Adds caste mix, women's share of absentees and two 2021-only factors to the N8 cause analysis (75 districts).", "",
      "### 2011 → 2021", "", *table(dom11, r2_11), "",
      f"R² rose from {r2_old11:.2f} (N8) to {r2_11:.2f} with the three new factors.", "",
      "Caste mix takes a large share from region: districts with more Janajati people (Magar, Tamang, Rai, Gurung, Tharu...) "
      "saw migration rise less (r = %+.2f), and Khas-Arya-heavy districts saw it rise more (r = %+.2f). "
      "Caste and province overlap, so in one regression neither caste share is significant on its own." % (cors["janajati_pct"], cors["khas_arya_pct"]), "",
      "### 2001 → 2011", "", *table(dom01, r2_01), "",
      f"R² rose from {r2_old01:.2f} (N8) to {r2_01:.2f}. Women's share of absentees is missing for 2001, so it is not tested here.", "",
      "### Robustness: 2021-only factors (2011–21 model, HC1 errors)", "", *rows, "",
      "These are measured in 2021, after the change, so they can be results of migration, not causes. "
      "Young men are the people who leave, so a low young-male share is partly the outcome itself.", "",
      "### Simple correlations with the 2011–21 change", "",
      "| Factor | r |", "|---|---|",
      *[f"| {k} | {v:+.2f} |" for k, v in cors.drop("d_absent_per100").items()], "",
      "### Limits", "",
      "- **COVID count.** The census was taken in Nov 2021, during COVID. Many workers had come home or could not leave, "
      "so absentees are undercounted, and by different amounts in different districts.",
      "- **Region is a stand-in.** \"Province\" hides the real drivers: the open India border, long migration history "
      "(Gorkha soldiers, hill routes), poor hill farmland and caste/village networks that pass on jobs and loans.",
      "- **Ecological.** We compare districts, not people. A district pattern need not hold for each household.",
      "- **Reverse causation.** Remittances pay for schooling, phones and houses, so 2011 literacy and phones can be partly "
      "caused by earlier migration.",
      "- **Household reports.** Absentees are reported by the family at home; people who left with the whole household are missed.",
      "- **Caste is 2021.** Caste shares come from the 2021 census and are used as slow-changing structure.",
      "- **Land not tested.** District farm-holding data (Agriculture Census 2021/22) could not be downloaded, so land size is not in the model.",
      ""]
(ROOT / "results" / "n12_missed.md").write_text("\n".join(md))
print("\n".join(md))
