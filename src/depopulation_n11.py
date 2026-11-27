"""N11: does migration today predict an emptier district tomorrow?

Links each census's absentee rate to population growth over the next decade.
Writes results/n11_depopulation.md and results/n11_depopulation.csv.
"""
from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
p = pd.read_csv(ROOT / "data/panel_n7.csv")
p = p.drop(columns=[c for c in p.columns if c.startswith("cluster")], errors="ignore")
p = p.merge(pd.read_csv(ROOT / "data/district_clusters.csv")[["district", "cluster_label"]], on="district")
p["g_0111"] = 100 * (p.population_2011 / p.population_2001 - 1)
p["g_1121"] = 100 * (p.population_2021 / p.population_2011 - 1)

hh = []
for y in (2011, 2021):
    d = pd.read_csv(ROOT / f"data/districts_{y}.csv")[["district", "population", "households"]]
    hh.append(d.rename(columns={"population": f"pop{y}", "households": f"hh{y}"}))
p = p.merge(hh[0], on="district").merge(hh[1], on="district")

lines = ["# N11: migration first, emptier districts next", ""]
nat = p[["population_2001", "population_2011", "population_2021"]].sum()
lines += [f"Nepal grew {100*(nat.population_2011/nat.population_2001-1):.1f}% in 2001–11 and "
          f"{100*(nat.population_2021/nat.population_2011-1):.1f}% in 2011–21.", ""]
lines += [f"Districts that shrank: {(p.g_0111<0).sum()} of 75 in 2001–11, {(p.g_1121<0).sum()} of 75 in 2011–21.", ""]

rows = []
for col, g, label in [("absent_per100_2001", "g_0111", "2001 rate → 2001–11 growth"),
                      ("absent_per100_2011", "g_1121", "2011 rate → 2011–21 growth")]:
    r = spearmanr(p[col], p[g])
    q = p[col] >= p[col].quantile(0.75)
    rows.append(dict(link=label, spearman=round(r.statistic, 2), p=f"{r.pvalue:.4f}",
                     top_quarter_median_growth=round(p.loc[q, g].median(), 1),
                     rest_median_growth=round(p.loc[~q, g].median(), 1),
                     top_quarter_shrank_pct=round(100 * (p.loc[q, g] < 0).mean()),
                     rest_shrank_pct=round(100 * (p.loc[~q, g] < 0).mean())))
t = pd.DataFrame(rows)
lines += ["## High migration now, slower growth next decade", "", t.to_markdown(index=False), ""]

cl = p.groupby("cluster_label").agg(
    districts=("district", "size"),
    shrank_0111=("g_0111", lambda s: int((s < 0).sum())),
    shrank_1121=("g_1121", lambda s: int((s < 0).sum())),
    pop2011=("pop2011", "sum"), pop2021=("pop2021", "sum"), hh2011=("hh2011", "sum"), hh2021=("hh2021", "sum"))
cl["growth_1121_pct"] = (100 * (cl.pop2021 / cl.pop2011 - 1)).round(1)
cl["hh_size_2011"] = (cl.pop2011 / cl.hh2011).round(2)
cl["hh_size_2021"] = (cl.pop2021 / cl.hh2021).round(2)
cl = cl.drop(columns=["pop2011", "pop2021", "hh2011", "hh2021"]).sort_values("growth_1121_pct")
lines += ["## By cluster", "", cl.to_markdown(), ""]

both = p[(p.g_0111 < 0) & (p.g_1121 < 0)]
lines += [f"Shrank in both decades: {len(both)} districts: " + ", ".join(sorted(both.district)), ""]
lines += ["Reading: migration runs ahead of depopulation. Where many people were away in one census, "
          "the district grew more slowly, or shrank, over the next ten years. This fits the n10 result: "
          "in the western hills whole households now leave (for Kathmandu, the Terai or abroad), so the "
          "absentee count falls while the population also falls. Caveat: correlation only. Births, internal "
          "moves and district boundary effects are not separated here."]
(ROOT / "results/n11_depopulation.md").write_text("\n".join(lines) + "\n")
p[["district", "cluster_label", "absent_per100_2001", "absent_per100_2011", "g_0111", "g_1121"]].to_csv(
    ROOT / "results/n11_depopulation.csv", index=False)
print("\n".join(lines))
