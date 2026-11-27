"""N13: migration by caste group of district (census 2021 caste shares).

No census table gives absentees by caste, so districts are grouped by their main caste group
(a group over half the people, else "Mixed"). Group values = sum of counts / sum of population.

Run: .venv/bin/python src/caste_level.py   -> results/n13_caste.md
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"

c = pd.read_csv(D / "caste_2021_by_district.csv").set_index("district")
c["madhesi_muslim"] = c.madhesi_other + c.muslim
sh = c[["khas_arya", "janajati", "madhesi_muslim", "dalit"]].div(c.population, axis=0)
lab = {"khas_arya": "Khas-Arya majority", "janajati": "Janajati majority",
       "madhesi_muslim": "Madhesi majority", "dalit": "Dalit majority"}
grp = sh.idxmax(axis=1).map(lab).where(sh.max(axis=1) > 0.5, "Mixed (no group over half)")

y = {yr: pd.read_csv(D / f"districts_{yr}.csv").set_index("district") for yr in (2001, 2011, 2021)}
d01, d11, d21 = y[2001], y[2011], y[2021]
g = lambda col, t: col.groupby(grp.reindex(t.index)).sum()
out = pd.DataFrame({
    "districts": grp.value_counts(),
    "people_2021": g(d21.population, d21),
    "abs01": 100 * g(d01.absent_pop, d01) / g(d01.pop_2001, d01),
    "abs11": 100 * g(d11.absent_pop, d11) / g(d11.population, d11),
    "abs21": 100 * g(d21.absent_pop, d21) / g(d21.population, d21),
    "hh21": 100 * g(d21.absent_households, d21) / g(d21.households, d21),
    "fem11": 100 * g(d11.absent_pop_female, d11) / g(d11.absent_pop, d11),
    "fem21": 100 * g(d21.absent_pop_female, d21) / g(d21.absent_pop, d21),
    "india21": 100 * g(d21.abs_india, d21) / g(d21.absent_pop, d21),
    "gulf21": 100 * g(d21.abs_middle_east, d21) / g(d21.absent_pop, d21),
})
out["ch0111"] = out.abs11 - out.abs01
out["ch1121"] = out.abs21 - out.abs11
order = [k for k in ["Khas-Arya majority", "Janajati majority", "Madhesi majority", "Dalit majority",
                     "Mixed (no group over half)"] if k in out.index]
out = out.loc[order]

# Dalit share has no majority district, so split districts into thirds by Dalit share
c3 = pd.qcut(c.dalit / c.population, 3, labels=["Low Dalit share", "Middle", "High Dalit share"])
gd = lambda col, t: col.groupby(c3.reindex(t.index), observed=True).sum()
dal = pd.DataFrame({
    "range": (100 * c.dalit / c.population).groupby(c3, observed=True).agg(lambda v: f"{v.min():.0f}-{v.max():.0f}%"),
    "abs11": 100 * gd(d11.absent_pop, d11) / gd(d11.population, d11),
    "abs21": 100 * gd(d21.absent_pop, d21) / gd(d21.population, d21),
    "hh21": 100 * gd(d21.absent_households, d21) / gd(d21.households, d21),
})

# national caste totals for context
nat = c[["khas_arya", "janajati", "madhesi_muslim", "dalit"]].sum() / c.population.sum() * 100

f = lambda v: f"{v:.1f}"
md = ["# N13 — Migration by caste group", "",
      "Each district is put in a caste group: the group that is more than half its people (census 2021), "
      "else \"Mixed\". The census does not count absentees by caste, so this compares **districts**, not people.", "",
      "Nepal in 2021: Khas-Arya %.0f%%, Janajati %.0f%%, Madhesi and Muslim %.0f%%, Dalit %.0f%%." % tuple(nat), "",
      "### Absentees per 100 residents", "",
      "| Caste group | Districts | People 2021 | 2001 | 2011 | 2021 | Change 01–11 | Change 11–21 |",
      "|---|---|---|---|---|---|---|---|"]
for k, r in out.iterrows():
    md.append(f"| {k} | {r.districts:.0f} | {r.people_2021/1e6:.1f} m | {f(r.abs01)} | {f(r.abs11)} | {f(r.abs21)} | "
              f"{r.ch0111:+.1f} | {r.ch1121:+.1f} |")
md += ["", "### Who leaves and where to (2021)", "",
       "| Caste group | Households with someone abroad | Women among absentees 2011 → 2021 | In India | In the Gulf |",
       "|---|---|---|---|---|"]
for k, r in out.iterrows():
    md.append(f"| {k} | {f(r.hh21)}% | {f(r.fem11)}% → {f(r.fem21)}% | {f(r.india21)}% | {f(r.gulf21)}% |")
md += ["", "### Dalit share (no district is Dalit-majority, so districts are split into thirds)", "",
       "| Dalit share | Range | Absent per 100, 2011 | 2021 | Households abroad 2021 |", "|---|---|---|---|---|"]
for k, r in dal.iterrows():
    md.append(f"| {k} | {r.range} | {f(r.abs11)} | {f(r.abs21)} | {f(r.hh21)}% |")
md += ["", "### Districts in each group", ""]
for k in order:
    md.append(f"- **{k}:** " + ", ".join(sorted(grp[grp == k].index)))
md += ["", "### Limits", "",
       "- **Ecological.** A Janajati-majority district is not only Janajati people. The numbers say how districts differ, "
       "not how each caste migrates.",
       "- **Caste and place overlap.** Khas-Arya districts are mostly hill and far-west, Madhesi districts are Terai, "
       "so caste groups also stand for geography (see N12: in one model, caste and province share the same effect).",
       "- **Caste is 2021.** Shares from the 2021 census are used for all three years.", ""]
(ROOT / "results" / "n13_caste.md").write_text("\n".join(md))
print("\n".join(md))
