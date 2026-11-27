"""Build data/national.csv: Nepal national series 1990-2024 for the timeline.

Sources (all in raw/):
  - World Bank WDI API JSON (calendar years): remittances USD and % GDP, GDP per capita, population,
    mobile subscriptions, internet users, electricity access.
  - V-Dem electoral democracy index (via Our World in Data).
  - Labour approvals (new permits to work abroad, excluding India), by Nepali fiscal year:
      * NRB monthly "Migrant Worker" sheet, summed Aug-Jul (fiscal years 2021/22 to 2025/26).
      * Figures quoted in the text of the Labour Migration Reports (LMR) for earlier years; the full
        yearly series 2004-2021 is only in chart images there, so those years are left empty for now.
Fiscal-year values are placed on the calendar year in which the fiscal year ENDS (e.g. 2013/14 -> 2014).

Run: .venv/bin/python src/build_national.py
"""
import datetime as dt
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "raw", ROOT / "data"
YEARS = range(1990, 2025)

WDI = {
    "remit_usd": "BX.TRF.PWKR.CD.DT",
    "remit_pct_gdp": "BX.TRF.PWKR.DT.GD.ZS",
    "gdp_pc_usd": "NY.GDP.PCAP.CD",
    "population": "SP.POP.TOTL",
    "mobile_per100": "IT.CEL.SETS.P2",
    "internet_pct": "IT.NET.USER.ZS",
    "electricity_pct": "EG.ELC.ACCS.ZS",
}

def wdi(code):
    d = json.load(open(RAW / f"wdi_{code}.json"))
    rows = d[1] if isinstance(d, list) else d
    return pd.Series({int(r["date"]): r["value"] for r in rows if r["value"] is not None}, dtype="float")

df = pd.DataFrame(index=pd.Index(YEARS, name="year"))
for col, code in WDI.items():
    df[col] = wdi(code)
df["remit_usd_bn"] = (df.pop("remit_usd") / 1e9).round(3)

v = pd.read_csv(RAW / "owid_vdem_electoral_democracy_NPL.csv")
df["vdem_electoral_democracy"] = v.set_index("year")["electdem_vdem__estimate_best"]

# --- labour approvals (new), by fiscal year -> calendar year the FY ends
permits = {}  # end_year: (value, source)
for fy, val in {"1993/94": 3605, "1999/00": 27796, "2001/02": 104736, "2003/04": 106660,
                "2013/14": 519638, "2017/18": 354098, "2018/19": 236208}.items():
    permits[int(fy[:4]) + 1] = (val, "LMR report text")

m = pd.read_excel(RAW / "nrb/Migrant-workers.xlsx", sheet_name="Migrant Worker", header=None)
rows = [(pd.Timestamp(r[0]), r[1]) for _, r in m.iterrows()
        if isinstance(r[0], (dt.datetime, pd.Timestamp)) and pd.notna(r[1])]
nm = pd.DataFrame(rows, columns=["month", "new"])
nm["fy_end"] = nm.month.dt.year.where(nm.month.dt.month < 8, nm.month.dt.year + 1)
full = nm.groupby("fy_end").agg(n=("new", "size"), new=("new", "sum"))
for end_year, r in full[full.n == 12].iterrows():
    permits.setdefault(int(end_year), (int(r.new), "NRB monthly (Aug-Jul sum)"))

pser = pd.Series({y: v for y, (v, _) in permits.items()})
df["labour_permits_new_fy"] = pser.reindex(df.index).astype("Int64")
df["labour_permits_source"] = pd.Series({y: s for y, (_, s) in permits.items()}).reindex(df.index)

# --- events for the timeline
events = {
    1990: "Democracy restored (People's Movement)",
    1996: "Maoist civil war begins",
    2001: "Royal massacre; state of emergency",
    2005: "King's takeover",
    2006: "Peace agreement; war ends",
    2007: "Foreign Employment Act 2007",
    2008: "Republic declared",
    2015: "Earthquake; new constitution; border blockade",
    2020: "COVID-19",
}
df["event"] = pd.Series(events).reindex(df.index)

df = df.round({"remit_pct_gdp": 2, "gdp_pc_usd": 1, "mobile_per100": 2, "internet_pct": 2,
               "electricity_pct": 2, "vdem_electoral_democracy": 3})
OUT.mkdir(exist_ok=True)
df.to_csv(OUT / "national.csv")
print(df.to_string())
