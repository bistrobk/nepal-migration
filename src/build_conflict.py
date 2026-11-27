"""N5: conflict deaths by district, 1996-2006 (UCDP GED v26.1, checked against INSEC).

Inputs  raw/ucdp_ged261_nepal.csv, raw/pop_2001_syb2025.csv,
        raw/insec/insec_killed_by_district.csv, data/district_key.csv
Output  data/conflict_by_district.csv (75 districts)
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / "raw", ROOT / "data"

UCDP_FIX = {"Chitwan": "Chitawan", "Dhanusha": "Dhanusa", "Kapilvastu": "Kapilbastu",
            "Makawanpur": "Makwanpur", "Panchathar": "Panchthar", "Parvat": "Parbat",
            "Sindhupalchowk": "Sindhupalchok", "Udaypur": "Udayapur"}
NO_ADM2 = {"Nepal (Gulariya village)": "Bardiya", "Nepal (Jagatpur-6, Nayabasti)": "Chitawan"}

key = pd.read_csv(DATA / "district_key.csv")[["district"]]
pop = pd.read_csv(RAW / "pop_2001_syb2025.csv")
insec = pd.read_csv(RAW / "insec" / "insec_killed_by_district.csv")

u = pd.read_csv(RAW / "ucdp_ged261_nepal.csv")
u = u[u["year"].between(1996, 2006)].copy()
assert len(u) == 5607 and u["best"].sum() == 12296, (len(u), u["best"].sum())
u["district"] = u["adm_2"].str.replace(r" district$", "", regex=True).replace(UCDP_FIX)
miss = u["district"].isna()
u.loc[miss, "district"] = u.loc[miss, "where_coordinates"].map(NO_ADM2)
dropped = u[u["district"].isna()]
# country-level points ("Nepal", 28N 84E) cannot be placed in a district: 3 events, 2 best deaths
assert len(dropped) == 3 and dropped["best"].sum() == 2, dropped
u = u.dropna(subset=["district"])
bad = set(u["district"]) - set(key["district"])
assert not bad, bad

g = u.groupby("district").agg(ucdp_events=("best", "size"), ucdp_best=("best", "sum"),
                              ucdp_low=("low", "sum"), ucdp_high=("high", "sum")).reset_index()
df = key.merge(g, on="district", how="left").fillna({c: 0 for c in g.columns[1:]})
df[g.columns[1:]] = df[g.columns[1:]].astype(int)
df = df.merge(pop, on="district", how="left").merge(insec, on="district", how="left")
df["ucdp_deaths_per1000"] = (1000 * df["ucdp_best"] / df["pop_2001"]).round(3)
df["insec_killed_per1000"] = (1000 * df["insec_killed"] / df["pop_2001"]).round(3)
df["insec_killed"] = df["insec_killed"].astype("Int64")
df["insec_total"] = df["insec_total"].astype("Int64")
df = df[["district", "ucdp_events", "ucdp_best", "ucdp_low", "ucdp_high", "pop_2001",
         "pop_2001_estimated", "ucdp_deaths_per1000", "insec_killed", "insec_total",
         "insec_killed_per1000"]]

# checks
assert len(df) == 75 and df["district"].is_unique
assert df["ucdp_best"].sum() == 12296 - 2, df["ucdp_best"].sum()
assert df["pop_2001"].notna().all() and df["pop_2001"].sum() == 23151423, df["pop_2001"].sum()
assert df["insec_killed"].sum() == 13236 and df["insec_total"].sum() == 15027
assert df.loc[df["insec_killed"].isna(), "district"].tolist() == ["Mustang"]

df.to_csv(DATA / "conflict_by_district.csv", index=False)
print(f"wrote {len(df)} rows; dropped {len(dropped)} country-level UCDP events "
      f"({dropped['best'].sum()} best deaths)")
ok = df.dropna(subset=["insec_killed"])
for a, b in [("ucdp_best", "insec_killed"), ("ucdp_deaths_per1000", "insec_killed_per1000")]:
    print(f"{a} vs {b}: Pearson {ok[a].corr(ok[b]):.3f}, "
          f"Spearman {ok[a].corr(ok[b], method='spearman'):.3f}")
cols = ["district", "ucdp_best", "insec_killed", "ucdp_deaths_per1000", "insec_killed_per1000"]
print("\nTop 5 by UCDP deaths per 1,000:")
print(df.nlargest(5, "ucdp_deaths_per1000")[cols].to_string(index=False))
print("\nTop 5 by INSEC killed per 1,000:")
print(df.nlargest(5, "insec_killed_per1000")[cols].to_string(index=False))
