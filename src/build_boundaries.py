"""Build data/districts_75_official.geojson: 75 district boundaries on Nepal's official 2020 map.

Source: raw/newmap/geoportal_district.geojson (77 districts from Nepal's National GeoPortal, Survey Department,
via github.com/manishacharya60/nepal-geojson). This follows the political map Nepal issued on 20 May 2020,
which includes Lipulekh, Kalapani and Limpiyadhura in Darchula district (an area India also claims).
The 2015 splits are dissolved back to 75 districts so they match the census panel:
  Nawalpur + Parasi -> Nawalparasi;  Rukum East + Rukum West -> Rukum.

Run: .venv/bin/python src/build_boundaries.py
"""
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
norm = lambda s: re.sub(r"[^a-z]", "", str(s).lower())

g = gpd.read_file(ROOT / "raw/newmap/geoportal_district.geojson")
key = pd.read_csv(ROOT / "data/district_key.csv")
canon = {norm(c): c for c in key.district}
alias = {"dhanusha": "Dhanusa", "kabhrepalanchok": "Kavrepalanchok", "makawanpur": "Makwanpur",
         "nawalpur": "Nawalparasi", "parasi": "Nawalparasi", "rukumeast": "Rukum", "rukumwest": "Rukum"}
g["district"] = g.DISTRICT.map(lambda d: alias.get(norm(d), canon.get(norm(d))))
assert g.district.notna().all(), g[g.district.isna()].DISTRICT.tolist()

out = g[["district", "geometry"]].dissolve(by="district", as_index=False)
out["geometry"] = out.geometry.make_valid()
assert len(out) == 75 and set(out.district) == set(key.district)
area = out.to_crs(6933).area / 1e6
print(f"75 districts, total area {area.sum():,.0f} km2; Darchula {area[out.district == 'Darchula'].item():,.0f} km2")
out.to_file(ROOT / "data/districts_75_official.geojson", driver="GeoJSON")
print("saved data/districts_75_official.geojson")
