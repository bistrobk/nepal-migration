"""District per-capita income, 2011 (Nepal Human Development Report 2014, via GeoDa Center).

Input   raw/geoda_nepal/x/nepal.dbf (GeoDa "Nepal" dataset, NHDR 2014 district indicators)
Output  data/income_by_district.csv (75 districts)
"""
from pathlib import Path
import struct
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / "raw", ROOT / "data"


def read_dbf(path):
    """Minimal dBase III reader (no geopandas needed)."""
    b = path.read_bytes()
    n, hlen, rlen = struct.unpack("<IHH", b[4:12])
    fields, off = [], 32
    while b[off] != 0x0D:
        fields.append((b[off:off + 11].split(b"\0")[0].decode(), b[off + 16]))
        off += 32
    rows = []
    for i in range(n):
        r, p, d = b[hlen + i * rlen: hlen + (i + 1) * rlen], 1, {}
        for name, fl in fields:
            d[name] = r[p:p + fl].decode("latin1").strip(); p += fl
        rows.append(d)
    return pd.DataFrame(rows)


g = read_dbf(RAW / "geoda_nepal" / "x" / "nepal.dbf")
g = pd.DataFrame({
    "district": g["district"],
    "income_pc_usd": pd.to_numeric(g["pcinc"]),
    "income_pc_ppp": pd.to_numeric(g["pcincppp"]),
    "income_pc_rs": pd.to_numeric(g["pcincmp"]),
    "pov_index": pd.to_numeric(g["povindex"]),
})
key = pd.read_csv(DATA / "district_key.csv")[["district"]]
assert set(g["district"]) == set(key["district"]), set(g["district"]) ^ set(key["district"])
df = key.merge(g, on="district", how="left")

# checks
assert len(df) == 75 and df["district"].is_unique and df.notna().all().all()
spot = df.set_index("district")["income_pc_ppp"]
assert (spot["Manang"], spot["Kathmandu"], spot["Mustang"]) == (3166, 2764, 1922)

df.to_csv(DATA / "income_by_district.csv", index=False)
pop = pd.read_csv(DATA / "districts_2011.csv")[["district", "population"]]
m = df.merge(pop, on="district")
wmean = (m["income_pc_ppp"] * m["population"]).sum() / m["population"].sum()
print(f"wrote {len(df)} rows; population-weighted mean PPP income {wmean:,.0f} (NHDR national: 1,160)")
print(df.describe().T.round(0).to_string())
print("\nLowest 5 PPP:", df.nsmallest(5, "income_pc_ppp")[["district", "income_pc_ppp"]].values.tolist())
