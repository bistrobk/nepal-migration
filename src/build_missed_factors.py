"""N12 data: factors we had missed, on the 75-district key.

Writes
  data/caste_2021_by_district.csv   caste/ethnic group shares, census 2021 (NSO caste report, Annex 1)
  data/young_male_2021.csv          males aged 15-34 as % of all residents, census 2021 (Indv04)

Run: .venv/bin/python src/build_missed_factors.py
"""
import re
from pathlib import Path

import pandas as pd
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "raw/caste2021_report/report.pdf"
AGE = ROOT / "raw/census2021_age/Indv04_PopulationByFiveYear.csv"

norm = lambda s: re.sub(r"[^a-z]", "", s.lower())
key = pd.read_csv(ROOT / "data/district_key.csv")
to75 = {}
for _, r in key.iterrows():
    to75[norm(r.district)] = r.district
    for n in str(r.names_2021).split(";"):
        to75[norm(n)] = r.district
to75.update({"rukumeast": "Rukum", "rukumwest": "Rukum"})

# ------------------------------------------------------------ caste groups
KHAS = {"Brahman - Hill", "Kshetri", "Thakuri", "Sanyasi/Dasnami"}
DALIT = {"Bishwokarma", "Pariyar", "Mijar", "Gaine", "Badi",                       # hill
         "Chamar/Harijan/Ram", "Musahar", "Dusadh/Pasawan/Pasi", "Tatma/Tatwa", "Khatwe", "Dom",
         "Bantar/Sardar", "Chidimar", "Dhobi", "Halkhor", "Kalar", "Lohar", "Natuwa", "Dhandi",
         "Khatik", "Kori", "Sarbaria"}                                            # tarai
JANAJATI = {"Magar", "Tharu", "Tamang", "Newa: (Newar)", "Rai", "Gurung", "Yakthung/Limbu", "Sherpa",
            "Kumal", "Gharti/Bhujel", "Majhi", "Chepang/Praja", "Ranatharu", "Danuwar", "Sunuwar",
            "Rajbansi", "Santhal", "Oraon/Kudukh", "Ghale", "Kulung", "Thami", "Dhimal", "Tajpuriya",
            "Darai", "Yakkha", "Bhote", "Bantawa", "Pahari", "Gondh/Gond", "Chamling", "Chhantyal/Chhantel",
            "Thakali", "Bote", "Pun", "Hyolmo/Yholmopa", "Yamphu", "Baram / Baramu", "Nachhiring", "Bahing",
            "Thulung", "Jirel", "Khaling", "Dolpo", "Mewahang", "Byasi/Sauka", "Dura", "Meche", "Raji",
            "Sampang", "Chumba/Nubri", "Munda", "Lepcha", "Hayu", "Loharung", "Done", "Mugal/Mugum",
            "Karmarong", "Kisan", "Lhopa", "Phree", "Koche", "Topkegola", "Raute", "Walung", "Lhomi",
            "Surel", "Kusunda", "Bankariya", "Nurang", "Aathpahariya", "Jhangad/Dhagar", "Kisan"}
# everything else (Yadav, Teli, Musalman, Brahman - Tarai, ...) = Madhesi castes and Muslims

HDR = {"Total", "Male", "Female", "Caste/ethinicity", "Population", "Area"}


def parse_annex(pdf):
    doc = pymupdf.open(pdf)
    lines = []
    for i in range(30, len(doc)):
        t = doc[i].get_text()
        if "Annex 1:" not in t:
            continue
        L = [x.strip() for x in t.split("\n") if x.strip()]
        L = [x for x in L if x not in HDR and not x.startswith("Annex 1")]
        if L and L[0].isdigit():
            L = L[1:]  # page number
        lines += L
    areas, cur, i = {}, None, 0
    num = lambda j: j < len(lines) and re.fullmatch(r"\d+", lines[j])
    while i < len(lines):
        x = lines[i]
        if i + 1 < len(lines) and lines[i + 1] == "All Castes":
            cur = x; areas[cur] = {}; i += 2; continue
        if cur and num(i + 1) and num(i + 2) and num(i + 3) and not num(i):
            areas[cur][x] = int(lines[i + 1]); i += 4; continue
        if cur and num(i) and "_all" not in areas[cur]:
            areas[cur]["_all"] = int(x); i += 3; continue
        i += 1
    return areas


areas = parse_annex(PDF)
rows = []
for name, c in areas.items():
    d = to75.get(norm(name))
    if d is None:
        continue  # Nepal, provinces
    rows.append({"district": d, "population": c["_all"],
                 "khas_arya": sum(v for k, v in c.items() if k in KHAS),
                 "dalit": sum(v for k, v in c.items() if k in DALIT),
                 "janajati": sum(v for k, v in c.items() if k in JANAJATI),
                 "muslim": c.get("Musalman", 0)})
caste = pd.DataFrame(rows).groupby("district", as_index=False).sum()
caste["madhesi_other"] = caste.population - caste[["khas_arya", "dalit", "janajati", "muslim"]].sum(axis=1)
for g in ["khas_arya", "dalit", "janajati", "muslim", "madhesi_other"]:
    caste[f"{g}_pct"] = (100 * caste[g] / caste.population).round(2)
assert len(caste) == 75, len(caste)
caste.to_csv(ROOT / "data/caste_2021_by_district.csv", index=False)

# ------------------------------------------------------------ young-male share
a = pd.read_csv(AGE)
a = a[(a.dist > 0) & (a.gapa == 0)].copy()
a["district"] = a.dname.map(lambda s: to75[norm(s)])
tot = a[a.agegrp == 0].groupby("district").rowtotal.sum()
ym = a[a.agegrp.between(4, 7)].groupby("district").a_male.sum()
young = pd.DataFrame({"population": tot, "male_15_34": ym}).reset_index()
young["young_male_pct"] = (100 * young.male_15_34 / young.population).round(2)
assert len(young) == 75, len(young)
young.to_csv(ROOT / "data/young_male_2021.csv", index=False)

print(f"caste: {len(caste)} districts, national check {caste.population.sum():,}")
print(caste[["khas_arya_pct", "dalit_pct", "janajati_pct", "muslim_pct", "madhesi_other_pct"]].describe().round(1))
print(f"young male: {len(young)} districts, range {young.young_male_pct.min()}-{young.young_male_pct.max()}%")
