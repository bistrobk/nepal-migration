"""Build dashboard/index.html: one self-contained page to explore every metric
for a district, province, ecological belt, development region, cluster or caste group.

Inputs (all in data/): districts_2001/2011/2021.csv, panel_n7.csv, study_2021.csv,
age_2021.csv, income_by_district.csv, roads_by_district.csv,
conflict_by_district.csv, permits_by_district.csv, districts_75_official.geojson

Group values are recomputed from counts (ratio of sums), so a province's
"absent per 100" is its absentees / its population, not an average of districts.
Where only a district rate exists (age, income, 2001 literacy) the group value is
a population-weighted mean.

Run: .venv/bin/python src/build_dashboard.py
"""
import json
import math
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
OUT = ROOT / "dashboard" / "index.html"

# ---------------------------------------------------------------- groupings
BELT_REGION = {
    "Eastern": {
        "Mountain": "Taplejung Sankhuwasabha Solukhumbu",
        "Hill": "Panchthar Ilam Terhathum Dhankuta Bhojpur Khotang Okhaldhunga Udayapur",
        "Terai": "Jhapa Morang Sunsari Saptari Siraha"},
    "Central": {
        "Mountain": "Dolakha Sindhupalchok Rasuwa",
        "Hill": "Sindhuli Ramechhap Kavrepalanchok Lalitpur Bhaktapur Kathmandu Nuwakot Dhading Makwanpur",
        "Terai": "Dhanusa Mahottari Sarlahi Rautahat Bara Parsa Chitawan"},
    "Western": {
        "Mountain": "Manang Mustang",
        "Hill": "Gorkha Lamjung Tanahu Syangja Kaski Myagdi Parbat Baglung Gulmi Palpa Arghakhanchi",
        "Terai": "Nawalparasi Rupandehi Kapilbastu"},
    "Mid-Western": {
        "Mountain": "Dolpa Jumla Kalikot Mugu Humla",
        "Hill": "Pyuthan Rolpa Rukum Salyan Surkhet Dailekh Jajarkot",
        "Terai": "Dang Banke Bardiya"},
    "Far-Western": {
        "Mountain": "Bajura Bajhang Darchula",
        "Hill": "Achham Doti Dadeldhura Baitadi",
        "Terai": "Kailali Kanchanpur"},
}
PROVINCES = {1: "Koshi", 2: "Madhesh", 3: "Bagmati", 4: "Gandaki",
             5: "Lumbini", 6: "Karnali", 7: "Sudurpashchim"}

belt, region = {}, {}
for r, belts in BELT_REGION.items():
    for b, names in belts.items():
        for n in names.split():
            belt[n], region[n] = b, r

# ---------------------------------------------------------------- load
panel = pd.read_csv(D / "panel_n7.csv").set_index("district")
names = sorted(panel.index)
assert set(belt) == set(names), set(names) ^ set(belt)

d01 = pd.read_csv(D / "districts_2001.csv").set_index("district")
d11 = pd.read_csv(D / "districts_2011.csv").set_index("district")
d21 = pd.read_csv(D / "districts_2021.csv").set_index("district")
study = pd.read_csv(D / "study_2021.csv").set_index("district")
age = pd.read_csv(D / "age_2021.csv").set_index("district")
inc = pd.read_csv(D / "income_by_district.csv").set_index("district")
roads = pd.read_csv(D / "roads_by_district.csv").set_index("district")
conf = pd.read_csv(D / "conflict_by_district.csv").set_index("district")
perm = pd.read_csv(D / "permits_by_district.csv")
caste = pd.read_csv(D / "caste_2021_by_district.csv").set_index("district")
caste["madhesi_muslim"] = caste.madhesi_other + caste.muslim
for t in (d01, d11, d21, study, age, inc, roads, conf, caste):
    assert set(t.index) == set(names)

pop01, pop11, pop21 = d01.pop_2001, d11.population, d21.population

# ---------------------------------------------------------------- metric specs
# Each metric-year key has a district numerator and denominator; group value =
# sum(num) / sum(den) * scale.  den=None means a plain sum (counts).
NUM, DEN, META = {}, {}, []


CORE = {"absent_per100", "absent_hh_pct", "absent_female_pct", "study_pct", "literacy_pct",
        "median_age", "population", "permits_2224"}


def add(mid, label, group, unit, years, fmt=1, note="", kind="seq"):
    """years: {year: (num, den, scale)}"""
    keys = []
    for y, (num, den, scale) in years.items():
        k = f"{mid}@{y}"
        num = num.reindex(names).astype(float) * scale
        if den is None:
            NUM[k], DEN[k] = num, None
        else:
            den = den.reindex(names).astype(float)
            ok = num.notna() & den.notna()
            NUM[k], DEN[k] = num.where(ok), den.where(ok)
        keys.append(y)
    META.append(dict(id=mid, label=label, group=group, unit=unit,
                     years=keys, fmt=fmt, note=note, kind=kind, core=mid in CORE))


def wmean(val, w):
    return (val * w, w, 1)


def ratio(num, den, scale=100):
    return (num, den, scale)


def total(s):
    return (s, None, 1)


G = "Migration"
add("absent_per100", "People abroad per 100 residents", G, "per 100",
    {2001: ratio(d01.absent_pop, pop01), 2011: ratio(d11.absent_pop, pop11),
     2021: ratio(d21.absent_pop, pop21)},
    note="Census: people living abroad, per 100 people at home.")
add("absent_hh_pct", "Households with someone abroad", G, "%",
    {2011: ratio(d11.absent_households, d11.households),
     2021: ratio(d21.absent_households, d21.households)})
add("absent_female_pct", "Women among people abroad", G, "%",
    {2011: ratio(d11.absent_pop_female, d11.absent_pop),
     2021: ratio(d21.absent_pop_female, d21.absent_pop)})
add("absent_pop", "People abroad", G, "people",
    {2001: total(d01.absent_pop), 2011: total(d11.absent_pop), 2021: total(d21.absent_pop)}, fmt=0)
add("born_other_district_pct", "Born in another district", G, "%",
    {2021: ratio(d21.born_other_district, pop21)},
    note="Internal migration: residents born in a different district.")
add("born_abroad_pct", "Born abroad", G, "%",
    {2021: ratio(d21.born_abroad, pop21)}, fmt=2)

G = "Destinations"
DEST = [("india", "India"), ("middle_east", "Gulf / Middle East"), ("asean", "Malaysia & ASEAN"),
        ("other_asia", "Other Asia (Japan, Korea…)"), ("europe", "Europe"),
        ("north_america", "North America"), ("pacific", "Australia & Pacific")]
for k, lab in DEST:
    add(f"dest_{k}_pct", f"Share abroad in {lab}", G, "%",
        {2021: ratio(d21[f"abs_{k}"], d21.absent_pop)},
        note="Share of the district's people abroad, 2021 census.")

G = "Education & study"
add("literacy_pct", "Literacy (age 5+)", G, "%",
    {2001: wmean(d01.literacy_pct, pop01), 2011: ratio(d11.literate, d11.pop_5plus),
     2021: ratio(d21.literate, d21.pop_5plus)})
add("slc_plus_pct", "SLC / SEE or higher (age 5+)", G, "%",
    {2011: ratio(d11.slc_plus, d11.pop_5plus), 2021: ratio(d21.slc_plus, d21.pop_5plus)})
add("study_pct", "Abroad to study (of people abroad)", G, "%",
    {2021: ratio(study.students_2021, study.absent_abroad_2021)}, fmt=2)
add("students_per1000", "Students abroad per 1,000 residents", G, "per 1,000",
    {2021: ratio(study.students_2021, pop21, 1000)}, fmt=2)
add("student_female_pct", "Women among students abroad", G, "%",
    {2021: ratio(study.student_female_pct * study.students_2021 / 100, study.students_2021)})
add("students_not_india_pct", "Students abroad outside India", G, "%",
    {2021: wmean(study.students_not_india_pct, study.students_2021)})

G = "Connectivity"
for mid, lab, col in [("electricity_pct", "Households with electricity", "hh_electricity"),
                      ("mobile_pct", "Households with a mobile phone", "hh_mobile"),
                      ("internet_pct", "Households with internet", "hh_internet")]:
    add(mid, lab, G, "%", {2011: ratio(d11[col], d11.hh_total_facilities),
                           2021: ratio(d21[col], d21.hh_total_facilities)})
add("smartphone_pct", "Households with a smartphone", G, "%",
    {2021: ratio(d21.hh_smartphone, d21.hh_total_facilities)})

G = "Age of people abroad"
ab = d21.absent_pop
add("share_0_14", "Aged 0–14", G, "%", {2021: wmean(age.share_0_14 * 100, ab)},
    note="Share of the district's people abroad in this age group (2021 census, N9).")
add("share_15_24", "Aged 15–24", G, "%", {2021: wmean(age.share_15_24 * 100, ab)})
add("share_15_34", "Aged 15–34", G, "%", {2021: wmean(age.share_15_34 * 100, ab)})
add("share_35_plus", "Aged 35+", G, "%", {2021: wmean(age.share_35_plus * 100, ab)})
add("mean_age", "Mean age of people abroad", G, "years", {2021: wmean(age.mean_age, ab)})
add("median_age", "Median age of people abroad", G, "years", {2021: wmean(age.median_age, ab)},
    note="Group value is the weighted mean of district medians (approximate).")

G = "Population"
add("population", "Population at home", G, "people",
    {2001: total(pop01), 2011: total(pop11), 2021: total(pop21)}, fmt=0)
add("households", "Households", G, "households",
    {2011: total(d11.households), 2021: total(d21.households)}, fmt=0)

G = "Caste & ethnicity (2021)"
add("khas_arya_pct", "Khas-Arya (Brahman, Chhetri, Thakuri)", G, "%", {2021: ratio(caste.khas_arya, caste.population)})
add("janajati_pct", "Janajati (Magar, Tharu, Tamang, Rai...)", G, "%", {2021: ratio(caste.janajati, caste.population)})
add("madhesi_pct", "Madhesi castes and Muslims", G, "%", {2021: ratio(caste.madhesi_muslim, caste.population)})
add("dalit_pct", "Dalit", G, "%", {2021: ratio(caste.dalit, caste.population)})

G = "Economy & roads"
add("income_pc_ppp", "Income per person (PPP $)", G, "PPP $", {2011: wmean(inc.income_pc_ppp, pop11)}, fmt=0,
    note="Nepal Human Development Report 2014 (2011 data).")
add("income_pc_usd", "Income per person (US $)", G, "US $", {2011: wmean(inc.income_pc_usd, pop11)}, fmt=0)
add("pov_index", "Human poverty index", G, "index", {2011: wmean(inc.pov_index, pop11)})
add("road_density", "Strategic roads per 100 km²", G, "km", {2021: ratio(roads.srn_km, roads.area_km2, 100)})
add("road_per1000", "Strategic roads per 1,000 people", G, "km", {2021: ratio(roads.srn_km, pop21, 1000)}, fmt=2)

G = "Conflict (1996–2006)"
add("ucdp_best", "Conflict deaths (UCDP)", G, "deaths", {2001: total(conf.ucdp_best)}, fmt=0)
add("ucdp_per1000", "Conflict deaths per 1,000 (UCDP)", G, "per 1,000",
    {2001: ratio(conf.ucdp_best, pop01, 1000)}, fmt=2)
add("insec_per1000", "People killed per 1,000 (INSEC)", G, "per 1,000",
    {2001: ratio(conf.insec_killed, pop01, 1000)}, fmt=2)

# permits: new labour permits per FY (district data only for these years)
new = perm[perm.type == "new"]
FYS = sorted(new.fy.unique())
ptab = new.pivot_table(index="district", columns="fy", values="total", aggfunc="sum").reindex(names)
pfem = new.pivot_table(index="district", columns="fy", values="female", aggfunc="sum").reindex(names)
early = ["2008/09", "2009/10", "2010/11"]
late = ["2022/23", "2023/24"]
G = "Labour permits"
add("permits_0810", "New labour permits a year per 1,000 (2008–11)", G, "per 1,000",
    {2011: ratio(ptab[early].sum(axis=1) / 3, pop11, 1000)}, fmt=1)
add("permits_2224", "New labour permits a year per 1,000 (2022–24)", G, "per 1,000",
    {2021: ratio(ptab[late].sum(axis=1) / 2, pop21, 1000)}, fmt=1)
add("permit_female_pct", "Women among new permits (2022–24)", G, "%",
    {2021: ratio(pfem[late].sum(axis=1), ptab[late].sum(axis=1))})

# ---------------------------------------------------------------- aggregate
# Caste group of a district: the group that is over half its people, else "Mixed".
_sh = caste[["khas_arya", "janajati", "madhesi_muslim", "dalit"]].div(caste.population, axis=0)
_lab = {"khas_arya": "Khas-Arya majority", "janajati": "Janajati majority",
        "madhesi_muslim": "Madhesi majority", "dalit": "Dalit majority"}
caste_group = _sh.idxmax(axis=1).map(_lab).where(_sh.max(axis=1) > 0.5, "Mixed (no group over half)")

LEVELS = {
    "district": ("District", pd.Series(names, index=names)),
    "province": ("Province", panel.province.map(lambda p: f"{p} {PROVINCES[p]}")),
    "belt": ("Ecological belt", pd.Series(belt)),
    "region": ("Development region", pd.Series(region)),
    "cluster": ("Cluster", panel.cluster.astype(str) + ". " + panel.cluster_label),
    "caste": ("Caste group", caste_group),
}
ORDER = {"caste": [g for g in ["Khas-Arya majority", "Janajati majority", "Madhesi majority",
                   "Dalit majority", "Mixed (no group over half)"] if g in set(caste_group)],
         "belt": ["Mountain", "Hill", "Terai"],
         "region": ["Eastern", "Central", "Western", "Mid-Western", "Far-Western"]}


def agg(groups):
    out = {}
    for k in NUM:
        n = NUM[k].groupby(groups).sum(min_count=1)
        if DEN[k] is None:
            v = n
        else:
            v = n / DEN[k].groupby(groups).sum(min_count=1)
        out[k] = v
    return pd.DataFrame(out)


def add_changes(df):
    pairs = [("absent_per100", 2001, 2011), ("absent_per100", 2011, 2021),
             ("absent_hh_pct", 2011, 2021), ("absent_female_pct", 2011, 2021),
             ("literacy_pct", 2011, 2021), ("electricity_pct", 2011, 2021),
             ("mobile_pct", 2011, 2021), ("internet_pct", 2011, 2021)]
    for m, a, b in pairs:
        df[f"d_{m}_{a % 100:02d}{b % 100:02d}@{b}"] = df[f"{m}@{b}"] - df[f"{m}@{a}"]
    df["pop_growth@2021"] = 100 * (df["population@2021"] / df["population@2011"] - 1)
    return df


lab = {m["id"]: m for m in META}
for m, a, b in [("absent_per100", 2001, 2011), ("absent_per100", 2011, 2021),
                ("absent_hh_pct", 2011, 2021), ("absent_female_pct", 2011, 2021),
                ("literacy_pct", 2011, 2021), ("electricity_pct", 2011, 2021),
                ("mobile_pct", 2011, 2021), ("internet_pct", 2011, 2021)]:
    base = lab[m]
    unit = "points" if base["unit"] == "%" else base["unit"]
    META.append(dict(id=f"d_{m}_{a % 100:02d}{b % 100:02d}", label=f"Change {a}→{b}: {base['label'].lower()}",
                     group="Change", unit=unit, years=[b], fmt=1, note="", kind="div"))
META.append(dict(id="pop_growth", label="Population growth 2011→2021", group="Change", unit="%",
                 years=[2021], fmt=1, note="", kind="div"))

DESTK = ["india", "middle_east", "asean", "other_asia", "europe", "north_america", "pacific"]


def flow_of(ds):
    """2021 census: who is abroad (work / study / other) and where (region) for districts ds."""
    ab = int(d21.loc[ds, "absent_pop"].sum())
    w, st = int(study.loc[ds, "workers_2021"].sum()), int(study.loc[ds, "students_2021"].sum())
    dest = {k: int(d21.loc[ds, f"abs_{k}"].sum()) for k in DESTK}
    return dict(abroad=ab, workers=w, students=st, other=max(0, ab - w - st), dest=dest,
                unknown=max(0, ab - sum(dest.values())))


nation = add_changes(agg(pd.Series("Nepal", index=names)))
levels_out, members = {}, {}
for lv, (title, groups) in LEVELS.items():
    df = add_changes(agg(groups.reindex(names)))
    order = ORDER.get(lv) or sorted(df.index, key=lambda s: (s.split(". ")[0].zfill(3) if lv == "cluster" else s))
    if lv == "province":
        order = sorted(df.index, key=lambda s: int(s.split()[0]))
    df = df.loc[order]
    # permits series per entity (per 1,000 population of the census nearest the FY)
    pser = {}
    for e in order:
        ds = groups.index[groups.reindex(names) == e] if lv != "district" else [e]
        ds = [d for d in names if (groups.get(d) == e)]
        row = []
        for fy in FYS:
            popref = pop11 if int(fy[:4]) < 2018 else pop21
            row.append(round(1000 * ptab.loc[ds, fy].sum() / popref[ds].sum(), 2))
        pser[e] = row
    levels_out[lv] = dict(title=title, order=order, flow={e: flow_of([d for d in names if groups.get(d) == e])
                                                       for e in order},
                          values={e: {k: (None if pd.isna(v) else round(float(v), 3))
                                      for k, v in df.loc[e].items()} for e in order},
                          permits=pser)
    members[lv] = {d: groups.get(d) for d in names}

nat_row = nation.loc["Nepal"]
nat_vals = {k: (None if pd.isna(v) else round(float(v), 3)) for k, v in nat_row.items()}
nat_permits = [round(1000 * ptab[fy].sum() / (pop11 if int(fy[:4]) < 2018 else pop21).sum(), 2) for fy in FYS]
nat_permits_total = [int(ptab[fy].sum()) for fy in FYS]
nat_flow = flow_of(names)

# permits by channel -> destination country, per FY (top 8 countries + other)
pdest = pd.read_csv(D / "permits_by_destination.csv")
CH = [("g2g", "Government (G2G)"), ("individual_new", "Individual"), ("agency_new", "Recruitment agency")]
permflow = {}
for fy, g in pdest.groupby("fy"):
    g = g.set_index("country")
    top = list(g.new_total.sort_values(ascending=False).index[:8])
    rest = [c for c in g.index if c not in top]
    links = []
    for ci, (c, _) in enumerate(CH):
        for ki, k in enumerate(top + ["Other countries"]):
            rows = [k] if k != "Other countries" else rest
            n, f = int(g.loc[rows, f"{c}_total"].sum()), int(g.loc[rows, f"{c}_female"].sum())
            if n:
                links.append([ci, ki, n, f])
    permflow[fy] = dict(channels=[lab for _, lab in CH], countries=top + ["Other countries"], links=links,
                        total=int(g.new_total.sum()), female=int(g.new_female.sum()))

# sanity: national absent per 100 in 2021 from counts
print("Nepal absent per 100, 2001/2011/2021:",
      [nat_vals[f"absent_per100@{y}"] for y in (2001, 2011, 2021)])
print("permit totals:", nat_permits_total)

# ---------------------------------------------------------------- geometry
geo = gpd.read_file(D / "districts_75_official.geojson").to_crs(4326)
geo = geo.set_index("district").reindex(names)
geo["geometry"] = geo.geometry.simplify(0.006, preserve_topology=True)
minx, miny, maxx, maxy = geo.total_bounds
kx = math.cos(math.radians((miny + maxy) / 2))
W = 900
s = W / ((maxx - minx) * kx)
H = (maxy - miny) * s


def ring(coords):
    pts = [f"{(x - minx) * kx * s:.1f},{(maxy - y) * s:.1f}" for x, y in coords]
    return "M" + "L".join(pts) + "Z"


def path(g):
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    out = []
    for p in polys:
        out.append(ring(p.exterior.coords))
        out += [ring(i.coords) for i in p.interiors]
    return "".join(out)


paths = {d: path(geo.geometry[d]) for d in names}
cent = {d: [round((geo.geometry[d].representative_point().x - minx) * kx * s, 1),
            round((maxy - geo.geometry[d].representative_point().y) * s, 1)] for d in names}

DATA = dict(levels=levels_out, members=members, nation=dict(values=nat_vals, permits=nat_permits,
            permits_total=nat_permits_total, flow=nat_flow), permflow=permflow, metrics=META, fys=list(FYS),
            map=dict(w=W, h=round(H, 1), paths=paths, cent=cent))
js = json.dumps(DATA, separators=(",", ":"), allow_nan=False)

import sys
sys.path.insert(0, str(ROOT / "src"))
from story import build_story
html = (ROOT / "src" / "dashboard_template.html").read_text().replace("/*__DATA__*/null", js)
html = html.replace("<!--__STORY__-->", build_story(ROOT))
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(html)
print(f"wrote {OUT.relative_to(ROOT)}  ({OUT.stat().st_size / 1e6:.2f} MB), {len(META)} metrics")
