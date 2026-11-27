"""N2: build clean district tables for census 2011 and 2021 on a common 75-district key.

Outputs (data/):
  district_key.csv     75 districts: canonical name, 2011 order number, 2021 names (77 -> 75), province (2021)
  districts_2011.csv   one row per district, census 2011 (HDX tables)
  districts_2021.csv   one row per district, census 2021 (NSO CSVs), Nawalparasi and Rukum East+West merged
  districts_panel.csv  long format (district, year) with the measures both censuses share

Run: .venv/bin/python src/build_districts.py
"""
import re
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "raw", ROOT / "data"
XLS = RAW / "census2011_hdx/district_hh_pop_2011.xls"
C21 = RAW / "census2021"

def norm(s):
    return re.sub(r"[^a-z]", "", str(s).lower())

# ---------------------------------------------------------------- 2011
def district_block(sheet):
    """Tables laid out as: a 'District' header row, then one row per district (name in col 3)."""
    d = pd.read_excel(XLS, sheet, header=None)
    start = d.index[d[2].astype(str).str.strip() == "District"][0] + 1
    block = d.iloc[start:start + 75].copy()
    block = block[block[3].notna()]
    assert len(block) == 75, (sheet, len(block))
    block.index = block[3].astype(str).str.strip()
    return block

def district_sex_block(sheet):
    """Tables laid out as: district name row (col 1), then Total / Male / Female rows. Returns the Total rows."""
    d = pd.read_excel(XLS, sheet, header=None)
    start = d.index[d[0].astype(str).str.strip() == "District"][0] + 1
    rows, name = {}, None
    for _, r in d.iloc[start:].iterrows():
        if pd.notna(r[1]) and str(r[1]).strip():
            name = str(r[1]).strip()
        elif name and str(r[2]).strip() == "Total":
            rows[name] = r
    out = pd.DataFrame(rows).T
    assert len(out) == 75, (sheet, len(out))
    return out

t11 = district_block("Hhld_Table11")      # absent
t12 = district_block("Indv_Table12")      # households, population
t07 = district_block("Hhld_Table07")      # lighting
t09 = district_block("Hhld_Table09")      # facilities
t25 = district_sex_block("IndTab25")      # literacy (pop 5+)
t26 = district_sex_block("IndTab26")      # attainment (literate pop 5+)

names11 = list(t11.index)
d11 = pd.DataFrame(index=pd.Index(names11, name="district"))
d11["order_2011"] = range(1, 76)
d11["population"] = t12[5].astype(int)
d11["households"] = t12[4].astype(int)
d11["absent_households"] = t11[5].astype(int)
d11["absent_pop"] = t11[6].astype(int)
d11["absent_pop_female"] = t11[8].astype(int)
d11["pop_5plus"] = t25[3].astype(int)
d11["literate"] = t25[4].astype(int)
d11["slc_plus"] = t26[[8, 9, 10, 11]].astype(int).sum(axis=1)   # SLC, intermediate, graduate, post-graduate
d11["hh_total_facilities"] = t09[4].astype(int)
d11["hh_electricity"] = t07[5].astype(int)
d11["hh_mobile"] = t09[13].astype(int)
d11["hh_internet"] = t09[11].astype(int)

# ---------------------------------------------------------------- 2021
def dist21(fname, **filters):
    d = pd.read_csv(C21 / fname)
    d = d[(d.dist > 0) & (d.gapa == 0)]
    for k, v in filters.items():
        d = d[d[k] == v]
    return d.set_index("dname")

a17 = dist21("Hhld17_AbsentHousehold.csv")
a19 = dist21("Hhld19_AbsentPopnByCountry.csv", sex=0, agegrp=0)
p01 = dist21("Indv01_PopulationBySex.csv")
l17 = dist21("Indv17_PopulationByLiteracyStatus.csv", sex=0, agegrp=0)
e18 = dist21("Indv18_PopulationByEduLevel.csv", sex=0, agegrp=0)
b22 = dist21("Indv22_PopulationByPlaceOfBirth.csv", sex=0, agegrp=0)
h08 = dist21("Hhld08_SourceOfLighting.csv")
h10 = dist21("Hhld10_HouseholdFacility.csv")

raw21 = pd.DataFrame(index=a17.index)
raw21["province_2021"] = a17["prov"]
raw21["population"] = p01["total"]
raw21["households"] = a17["TotHhld"]
raw21["absent_households"] = a17["absntHhld"]
raw21["absent_pop"] = a17["total"]
raw21["absent_pop_female"] = a17["female"]
for col, src in {"abs_india": "a_india", "abs_middle_east": "d_midleast", "abs_asean": "c_asean",
                 "abs_other_asia": "e_othrasian", "abs_pacific": "k_pacific", "abs_north_america": "h_northamericn"}.items():
    raw21[col] = a19[src]
raw21["abs_europe"] = a19["f_eucntry"] + a19["g_othreuropn"]
raw21["pop_5plus"] = l17["rowtotal"]
raw21["literate"] = l17["a_readwrite"]
raw21["slc_plus"] = e18[["e_slc", "f_inter", "g_graduat", "h_pgraduat"]].sum(axis=1)
raw21["born_other_district"] = b22[["nb_othrDist_M", "nb_othrDist_H", "nb_othrDist_T", "nb_othrDist_NS"]].sum(axis=1)
raw21["born_abroad"] = b22["fBorn"]
raw21["hh_total_facilities"] = h10["rowtotal"]
raw21["hh_electricity"] = h08["a_Electricity"]
# mobile: the census lists basic phones and smartphones separately and households can have both,
# so the larger of the two is a LOWER bound on "household has any mobile phone".
raw21["hh_mobile"] = h10[["d_MobilePhone1", "e_MobilePhone2"]].max(axis=1)
raw21["hh_smartphone"] = h10["e_MobilePhone2"]
raw21["hh_internet"] = h10["g_Internet"]

# ---------------------------------------------------------------- 77 -> 75 key
alias = {"nawalparasibardaghatsustaeast": "Nawalparasi", "nawalparasibardaghatsustawest": "Nawalparasi",
         "rukumeast": "Rukum", "rukumwest": "Rukum"}
by_norm = {norm(n): n for n in names11}
key21 = {}
for n21 in raw21.index:
    k = norm(n21)
    canon = alias.get(k, by_norm.get(k))
    if canon is None:
        raise SystemExit(f"Unmatched 2021 district: {n21}")
    key21[n21] = canon
raw21["district"] = raw21.index.map(key21)
prov = raw21.groupby("district")["province_2021"].agg(lambda s: "/".join(str(x) for x in sorted(set(s))))
d21 = raw21.drop(columns="province_2021").groupby("district").sum()
d21.insert(0, "province_2021", prov)
d21 = d21.reindex(names11)
assert d21.notna().all().all() and len(d21) == 75

key = pd.DataFrame({"district": names11, "order_2011": range(1, 76)})
key["names_2021"] = key.district.map(lambda c: "; ".join(n for n, v in key21.items() if v == c))
key["province_2021"] = key.district.map(prov)
key["split_in_2015"] = key.names_2021.str.contains(";")

# ---------------------------------------------------------------- rates
def add_rates(d):
    d["absent_per100"] = (100 * d.absent_pop / d.population).round(2)
    d["absent_hh_pct"] = (100 * d.absent_households / d.households).round(2)
    d["absent_female_pct"] = (100 * d.absent_pop_female / d.absent_pop).round(2)
    d["literacy_pct"] = (100 * d.literate / d.pop_5plus).round(2)
    d["slc_plus_pct"] = (100 * d.slc_plus / d.pop_5plus).round(2)
    d["electricity_pct"] = (100 * d.hh_electricity / d.hh_total_facilities).round(2)
    d["mobile_pct"] = (100 * d.hh_mobile / d.hh_total_facilities).round(2)
    d["internet_pct"] = (100 * d.hh_internet / d.hh_total_facilities).round(2)
    return d

d11, d21 = add_rates(d11), add_rates(d21)
dest = ["abs_india", "abs_middle_east", "abs_asean", "abs_europe", "abs_other_asia", "abs_pacific", "abs_north_america"]
for c in dest:
    d21[c.replace("abs_", "dest_") + "_pct"] = (100 * d21[c] / d21.absent_pop).round(2)
d21["born_other_district_pct"] = (100 * d21.born_other_district / d21.population).round(2)

# ---------------------------------------------------------------- checks against official national totals
checks = {"2011 absent population": (d11.absent_pop.sum(), 1_921_494),
          "2021 absent population": (d21.absent_pop.sum(), 2_190_592),
          "2011 population": (d11.population.sum(), 26_494_504),
          "2021 population": (d21.population.sum(), 29_164_578)}
for label, (got, want) in checks.items():
    print(f"{'OK ' if got == want else 'DIFF'} {label}: {got:,} (official {want:,})")

# ---------------------------------------------------------------- save
OUT.mkdir(exist_ok=True)
key.to_csv(OUT / "district_key.csv", index=False)
d11.to_csv(OUT / "districts_2011.csv")
d21.to_csv(OUT / "districts_2021.csv")
shared = ["population", "households", "absent_pop", "absent_households", "absent_per100", "absent_hh_pct",
          "absent_female_pct", "literacy_pct", "slc_plus_pct", "electricity_pct", "mobile_pct", "internet_pct"]
panel = pd.concat([d11[shared].assign(year=2011), d21[shared].assign(year=2021)]).reset_index()
panel = panel[["district", "year"] + shared].sort_values(["district", "year"])
panel.to_csv(OUT / "districts_panel.csv", index=False)
print(f"saved: district_key ({len(key)}), districts_2011 ({len(d11)}), districts_2021 ({len(d21)}), panel ({len(panel)} rows)")
