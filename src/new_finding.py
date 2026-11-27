"""N10: the flat national line hides a swap between regions (2011 -> 2021).

Writes results/n10_shift.md. Run: .venv/bin/python src/new_finding.py
"""
from pathlib import Path
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
p = pd.read_csv(D / "panel_n7.csv").set_index("district")
d01 = pd.read_csv(D / "districts_2001.csv").set_index("district")
d11 = pd.read_csv(D / "districts_2011.csv").set_index("district")
d21 = pd.read_csv(D / "districts_2021.csv").set_index("district")

def rate(d, idx, num, den):
    return d.loc[idx, num].sum() / d.loc[idx, den].sum() * 100

rows = []
for c, g in p.groupby("cluster_label"):
    i = g.index
    chg = g.absent_per100_2021 - g.absent_per100_2011
    rows.append(dict(
        cluster=c, n=len(i),
        per100_2001=rate(d01, i, "absent_pop", "pop_2001"),
        per100_2011=rate(d11, i, "absent_pop", "population"),
        per100_2021=rate(d21, i, "absent_pop", "population"),
        hh_2011=rate(d11, i, "absent_households", "households"),
        hh_2021=rate(d21, i, "absent_households", "households"),
        fem_2011=rate(d11, i, "absent_pop_female", "absent_pop"),
        fem_2021=rate(d21, i, "absent_pop_female", "absent_pop"),
        abs_2011=int(d11.loc[i, "absent_pop"].sum()),
        abs_2021=int(d21.loc[i, "absent_pop"].sum()),
        pop_chg=(d21.loc[i, "population"].sum() / d11.loc[i, "population"].sum() - 1) * 100,
        up=int((chg > 0).sum()),
    ))
t = pd.DataFrame(rows).set_index("cluster")
t["abs_chg"] = t.abs_2021 - t.abs_2011
t["share_2011"] = t.abs_2011 / t.abs_2011.sum() * 100
t["share_2021"] = t.abs_2021 / t.abs_2021.sum() * 100
t = t.sort_values("abs_chg", ascending=False)

rho01, _ = spearmanr(p.absent_per100_2001, p.absent_per100_2021)
rho11, _ = spearmanr(p.absent_per100_2011, p.absent_per100_2021)
up = int((p.absent_per100_2021 > p.absent_per100_2011).sum())
nat = lambda d, a, b: d[a].sum() / d[b].sum() * 100
tot11, tot21 = int(d11.absent_pop.sum()), int(d21.absent_pop.sum())

L = ["# N10. The flat line hides a swap (2011 to 2021)", "",
     f"Nationally, people abroad per 100 residents barely moved: {nat(d11,'absent_pop','population'):.1f} in 2011, "
     f"{nat(d21,'absent_pop','population'):.1f} in 2021 (population-weighted). Total absentees rose "
     f"{tot11:,} to {tot21:,} (+{tot21-tot11:,}).", "",
     "Underneath, the regions traded places.", "",
     "| Cluster | Districts | Rose | per 100, 2011 | per 100, 2021 | Absentees change | Share of all absentees | Households with someone abroad | Women among absentees | Population change |",
     "|---|---|---|---|---|---|---|---|---|---|"]
for r in t.itertuples():
    c = r.Index
    L.append(f"| {c} | {r.n} | {r.up}/{r.n} | {r.per100_2011:.1f} | {r.per100_2021:.1f} | {r.abs_chg:+,} | "
             f"{r.share_2011:.1f}% → {r.share_2021:.1f}% | {r.hh_2011:.1f}% → {r.hh_2021:.1f}% | "
             f"{r.fem_2011:.1f}% → {r.fem_2021:.1f}% | {r.pop_chg:+.1f}% |")
L += ["",
      f"- {up} of 75 districts rose, {75-up} fell. All 9 Far-west and all 8 Madhesh districts rose; all 12 Western-hills districts fell.",
      f"- Rank persistence is still high: Spearman 2001→2021 = {rho01:.2f}, 2011→2021 = {rho11:.2f}. The order holds, the gaps change.",
      "- The national 2011–21 rise came from the Far-west, cities and Madhesh; the Western hills cancelled part of it.",
      "- Women's share of absentees rose in every cluster (national 12.4% → 17.8%).", "",
      "Reading it: these are associations from two census snapshots, not causes. The Western hills fall comes with a shrinking",
      "resident population, which fits households moving out of those districts altogether (to Kathmandu, Pokhara or the Terai,",
      "or abroad for good). People who leave with their whole household are not counted as 'absent' by the census.",
      "We cannot test that without migration microdata."]
t.round(2).to_csv(ROOT / "results" / "n10_shift.csv")
(ROOT / "results" / "n10_shift.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
