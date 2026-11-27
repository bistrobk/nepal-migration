"""2001 wave: literacy (age 5+), population and absentees abroad for the 75 districts.

Input:  raw/syb/Nepal-Statistical-Year-Book-2025.pdf  (Table 6.2, pages 213-217)
        raw/pop_2001_syb2025.csv
Output: data/districts_2001.csv, and 2001 rows added to data/districts_panel.csv
"""
import re
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / "raw", ROOT / "data"

ALIAS = {"Panchathar": "Panchthar", "Mahotari": "Mahottari", "Sindhupalchoke": "Sindhupalchok",
         "Kavre": "Kavrepalanchok", "Kavrepalanchowk": "Kavrepalanchok", "Tanahun": "Tanahu",
         "Chitwan": "Chitawan", "Dhanusha": "Dhanusa", "Tehrathum": "Terhathum",
         "Kapilvastu": "Kapilbastu", "Makawanpur": "Makwanpur", "Nawalparasi": "Nawalparasi"}
SKIP = {"443", "547", "553", "666"}  # 2021-only East/West halves
NUM = r"-?\d+(?:\.\d+)?|-"
ROW = re.compile(rf"^\s*(\d{{3}}|-)?\s*([A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)?)\s+((?:(?:{NUM})\s+)*(?:{NUM}))\s*$")


def literacy_2001():
    reader = PdfReader(RAW / "syb" / "Nepal-Statistical-Year-Book-2025.pdf")
    out = {}
    for page in reader.pages[212:217]:
        for line in page.extract_text().splitlines():
            m = ROW.match(line)
            if not m or m.group(1) in SKIP:
                continue
            name, vals = m.group(2), m.group(3).split()
            if name in {"Total", "Nepal"}: continue
            while vals and vals[-1] == "-":  # no 2021 triple (merged/split districts)
                vals.pop()
            if len(vals) < 12 or "-" in vals:
                continue
            v = [float(x) for x in vals]
            # columns: 1971, 1981, 1991, 2001, 2011, [2021] x (M, F, total).
            # A wide gap right after the name means 1971 is blank (Jumla, Kalikot).
            if re.search(re.escape(name) + r"\s{4,}\d", line):
                v = [None] * 3 + v
            total01 = v[11]
            out[ALIAS.get(name, name)] = total01
    return pd.Series(out, name="literacy_pct")


def main():
    key = pd.read_csv(DATA / "district_key.csv")[["district"]]
    lit = literacy_2001()
    extra = set(lit.index) - set(key.district)
    assert not extra, f"unmatched names: {sorted(extra)}"
    pop = pd.read_csv(RAW / "pop_2001_syb2025.csv")
    df = key.merge(lit.rename_axis("district").reset_index(), on="district", how="left") \
            .merge(pop, on="district", how="left")
    missing = df[df.literacy_pct.isna() | df.pop_2001.isna()].district.tolist()
    assert not missing, f"missing: {missing}"
    assert len(df) == 75 and df.district.is_unique
    for d, want in {"Taplejung": 52.6, "Kathmandu": 77.2, "Jumla": 32.5, "Kalikot": 38.5,
                    "Nawalparasi": 53.3, "Rukum": 40.3, "Mugu": 28.0, "Humla": 27.1}.items():
        got = df.loc[df.district == d, "literacy_pct"].item()
        assert abs(got - want) < 0.05, (d, got, want)
    # absentees abroad, 2001 (Sharma 2014 Annex 2; built by build_absentees_2001.py)
    ab = pd.read_csv(DATA / "absentees_2001_2011_sharma.csv")[["district", "abs_2001"]]
    df = df.merge(ab.rename(columns={"abs_2001": "absent_pop"}), on="district", how="left")
    assert df.absent_pop.notna().all() and df.absent_pop.sum() == 762_181
    df["absent_per100"] = (100 * df.absent_pop / df.pop_2001).round(2)
    df.insert(1, "year", 2001)
    df.to_csv(DATA / "districts_2001.csv", index=False)

    panel = pd.read_csv(DATA / "districts_panel.csv")
    panel = panel[panel.year != 2001]
    new = df.rename(columns={"pop_2001": "population"})[["district", "year", "population", "literacy_pct", "absent_pop", "absent_per100"]]
    panel = pd.concat([panel, new], ignore_index=True)
    order = {d: i for i, d in enumerate(key.district)}
    panel = panel.sort_values(["year", "district"], key=lambda s: s.map(order) if s.name == "district" else s)
    panel.to_csv(DATA / "districts_panel.csv", index=False)
    print(f"2001: {len(df)} districts, literacy mean {df.literacy_pct.mean():.1f}, "
          f"range {df.literacy_pct.min()}-{df.literacy_pct.max()}, pop {df.pop_2001.sum():,.0f}")
    print(f"panel rows: {len(panel)} ({panel.year.value_counts().sort_index().to_dict()})")


if __name__ == "__main__":
    main()
