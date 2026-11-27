"""Labour permits (final approvals) by district, 2008/09-2023/24, excluding India.

Sources (Department of Foreign Employment, via MoLESS reports):
  * Labour Migration Status Report 2015-17, annex table pp.83-85: new permits by
    district, M/F/T, 2008/09-2016/17 (9 fiscal years).
  * Nepal Labour Migration Report 2024, Annex 5 pp.125-128: new and new+renewed
    permits by district, F/M/T, 2022/23-2023/24.
  * Nepal Labour Migration Report 2024, Annexes 3/4: approvals by destination.
2017/18-2021/22 district data are not used (gap in published district tables).
Writes data/permits_by_district.csv and data/permits_by_destination.csv.
"""
from pathlib import Path
import re

import pandas as pd
import pdfplumber

from rotext import rotated_rows, split_row, num

ROOT = Path(__file__).resolve().parents[1]
key = pd.read_csv(ROOT / "data/district_key.csv")
D75 = set(key["district"])

ALIAS = {
    "Acham": "Achham", "Argakhanchi": "Arghakhanchi", "Dadeldhuda": "Dadeldhura",
    "Ramechap": "Ramechhap", "Tehrathum": "Terhathum", "Udaypur": "Udayapur",
    "Terhathum": "Terhathum", "Udayapur": "Udayapur", "Ramechhap": "Ramechhap",
    "Arghakhanchi": "Arghakhanchi", "Dadeldhura": "Dadeldhura", "Achham": "Achham",
    "Sindhupalchowk": "Sindhupalchok", "Kavrepalanchowk": "Kavrepalanchok",
    "Chitwan": "Chitawan", "Kapilvastu": "Kapilbastu", "Dhanusha": "Dhanusa",
    "Nawalparasi East": "Nawalparasi", "Nawalparasi West": "Nawalparasi",
    "Rukum East": "Rukum", "Rukum West": "Rukum",
}


def canon(n):
    n = re.sub(r"\s+", " ", n.replace("- ", "").replace("-", "")).strip()
    n = ALIAS.get(n, n)
    if n in D75:
        return n
    low = {d.lower().replace(" ", ""): d for d in D75}
    return low.get(n.lower().replace(" ", ""))


# ---------------- Status Report 2015-17 (2008/09-2016/17) -------------------------
FY_A = [f"{y}/{str(y + 1)[2:]}" for y in range(2008, 2017)]
TOTALS_A = {"2008/09": (162484, 1402, 163886), "2009/10": (221760, 3440, 225200),
            "2010/11": (237951, 3026, 240977), "2011/12": (253534, 6496, 260030),
            "2012/13": (378485, 17176, 395661), "2013/14": (426427, 14690, 441117),
            "2014/15": (431869, 16651, 448520), "2015/16": (352456, 14465, 366921),
            "2016/17": (337339, 16643, 353982)}
# rows the text layer garbles; fixed by reading the raw cells (see data/README.md)
OVERRIDE_A = {"Dhanusa": [10947, 3, 10950, 11933, 9, 11942, 11911, 12, 11923, 11622, 21, 11643,
                           18847, 47, 18894, 21305, 52, 21357, 22193, 46, 22239, 19890, 56, 19946,
                           20638, 55, 20693]}
CELL_FIX = {"1 15118 655": ["1151", "18655"], "73117 829": ["731", "17829"]}

recs = []
with pdfplumber.open(ROOT / "raw/lmr/Labour-Migration-Status-Report-2015-17.pdf") as pdf:
    rows = [r for p in (82, 83, 84) for r in rotated_rows(pdf.pages[p])]
pending, got = [], {}
for cells in rows:
    cells = [x for c in cells for x in CELL_FIX.get(c, [c])]
    if cells and cells[0] == "Mahottari" and "15 640" not in cells:
        i = cells.index("45")
        cells.insert(i + 1, "15 640")
    nums = [num(c) for c in cells]
    if cells and all(v is None for v in nums):
        pending.append(" ".join(cells))        # wrapped name piece, e.g. 'Kavrepalan-' / 'chowk'
        continue
    if pending and len(nums) == 27 and all(v is not None for v in nums):
        # name is split around the numbers line: 'Kavrepalan-' / numbers / 'chowk'
        name = {"Kavrepalan-": "Kavrepalanchowk", "Sankhuwas-": "Sankhuwasabha",
                "Sindhupal-": "Sindhupalchowk"}.get(pending[-1], pending[-1])
    else:
        sr = split_row(cells)
        if sr is None:
            pending = []; continue
        name, nums = sr
    pending = []
    d = canon(name)
    if d in OVERRIDE_A:
        nums = OVERRIDE_A[d]
    if d and len(nums) == 27:
        got[d] = nums
for d in OVERRIDE_A:
    got.setdefault(d, OVERRIDE_A[d])

missing = D75 - set(got)
assert not missing, f"Status report: missing {sorted(missing)}"
for i, fy in enumerate(FY_A):
    s = tuple(sum(got[d][3 * i + j] for d in D75) for j in range(3))
    assert s == TOTALS_A[fy], (fy, s, TOTALS_A[fy])
    for d in D75:
        m, f, t = got[d][3 * i:3 * i + 3]
        recs.append(dict(district=d, fy=fy, type="new", male=m, female=f, total=t,
                         source="Status Report 2015-17"))

# ---------------- LMR 2024 Annex 5 (2022/23-2023/24) -----------------------------
acc = {}
with pdfplumber.open(ROOT / "raw/lmr/Nepal-Labour-Migration-Report-2024.pdf") as pdf:
    rows = [r for p in range(124, 128) for r in rotated_rows(pdf.pages[p])]
grand = None
for cells in rows:
    if cells and num(cells[0]) is not None and len(cells) > 2:
        cells = cells[1:]                        # drop serial number
    sr = split_row(cells)
    if not sr or len(sr[1]) != 12:
        continue
    name, nums = sr
    if name.lower().startswith("grand"):
        grand = nums; continue
    if name.lower().startswith("total"):
        continue
    d = canon(name)
    assert d, f"LMR 2024: unknown district {name!r}"
    acc[d] = [a + b for a, b in zip(acc.get(d, [0] * 12), nums)]
assert set(acc) == D75, sorted(D75 - set(acc))
assert grand[0:3] == [52226, 436260, 488486] and grand[3:6] == [59547, 400527, 460074], grand
for d, v in acc.items():
    for k, (fy, typ) in enumerate([("2022/23", "new"), ("2023/24", "new"),
                                   ("2022/23", "new+renewed"), ("2023/24", "new+renewed")]):
        f, m, t = v[3 * k:3 * k + 3]
        recs.append(dict(district=d, fy=fy, type=typ, male=m, female=f, total=t,
                         source="Labour Migration Report 2024"))

out = pd.DataFrame(recs).sort_values(["type", "fy", "district"])
out.to_csv(ROOT / "data/permits_by_district.csv", index=False)
chk = out[out.type == "new"].groupby("fy")["total"].sum()
print(chk.to_string())
print(len(out), "rows written")

# ---------------- LMR 2024 Annexes 3/4: approvals by destination ------------------
HDR = ("Annex", "Destination", "Country", "Nepal Labour", "(by sex", "Annexes")
COLS = [f"{m}_{s}" for m in ("g2g", "individual_new", "agency_new", "renewal")
        for s in ("female", "male", "total")]
dest = []
with pdfplumber.open(ROOT / "raw/lmr/Nepal-Labour-Migration-Report-2024.pdf") as pdf:
    for fy, pages in (("2022/23", range(116, 120)), ("2023/24", range(120, 124))):
        recs_y, total = [], None
        for p in pages:
            for line in pdf.pages[p].extract_text().split("\n"):
                toks = line.split()
                k = 0
                while k < len(toks) and re.fullmatch(r"[\d,]+|-", toks[-1 - k]):
                    k += 1
                if line.startswith(HDR) or re.fullmatch(r"\d{1,3}", line.strip()):
                    continue
                if k == 12:
                    name = " ".join(toks[:-12]); vals = [num(t) for t in toks[-12:]]
                    if name == "Total":
                        total = vals
                    else:
                        recs_y.append([name] + vals)
                elif k == 0 and recs_y and line.strip():
                    recs_y[-1][0] += " " + line.strip()       # wrapped country name
        df = pd.DataFrame(recs_y, columns=["country"] + COLS)
        got = df[COLS].sum().tolist()
        bad = [(c, g, t) for c, g, t in zip(COLS, got, total) if g != t]
        # report's own typo: one renewal row's T is F+M-1; allow |diff|<=1 on totals only
        assert all(c.endswith("_total") and abs(g - t) <= 1 for c, g, t in bad), (fy, bad)
        for m in ("g2g", "individual_new", "agency_new", "renewal"):
            off = df[df[f"{m}_female"] + df[f"{m}_male"] != df[f"{m}_total"]]
            for _, r in off.iterrows():
                print(f"  note {fy} {r.country} {m}: F+M={r[f'{m}_female']+r[f'{m}_male']} vs T={r[f'{m}_total']} (report typo)")
        df.insert(1, "fy", fy)
        dest.append(df)
dest = pd.concat(dest)
dest["new_total"] = dest[["g2g_total", "individual_new_total", "agency_new_total"]].sum(1)
dest["new_female"] = dest[["g2g_female", "individual_new_female", "agency_new_female"]].sum(1)
dest.to_csv(ROOT / "data/permits_by_destination.csv", index=False)
print(dest.groupby("fy")[["new_total", "renewal_total"]].sum())
print(dest.sort_values("new_total", ascending=False).head(12)[["country", "fy", "new_total"]])
