# Why Nepal Left — project plan

**Title:** Why Nepal Left: War, Education, Connectivity and Money — District Migration 2001–2021, inside a 1990–2024 national story
**Purpose:** personal portfolio project (GitHub + LinkedIn write-up), and personal interest.
**Started:** 2026-11-17 · **Target:** about 8 weeks, ~3–4 h a week around shifts and college (finish by end of January 2027).
**Data check:** `data-check.md` (what exists, where, how hard). Raw files: `raw/` (about 73 MB, outside iCloud).

## The question
As Nepal moved through democracy (1990), civil war (1996–2006), peace and a republic (2006–08), and the remittance boom,
**how did migration change, and which districts sent the most people away — and why?**

Drivers tested at district level (75 districts × censuses 2001, 2011, 2021):
- **War:** conflict deaths per 1,000 people, 1996–2006 (UCDP GED; INSEC as a cross-check)
- **Education:** literacy rate, share with secondary education (census)
- **Connectivity:** electricity / mobile / internet access by district (census 2011, 2021); road snapshots where available
- **Money:** district per-capita income (HDR 2014, 2011 data); share of households with someone abroad as the remittance proxy
- **Democracy:** national only (V-Dem) — shown on the timeline, not in the model

Outcome: absentees (people abroad) per 100 residents; share of households with an absentee; internal (lifetime) migration.

## How we work
- **Claude** does the data plumbing: downloading, PDF table extraction, cleaning, joining, the 77 → 75 district crosswalk.
- **You** do the analysis and writing: charts, maps, the model, and the conclusions, so you can explain every part in an interview.
- Every finding is written as an **association**, not proof of cause. Democracy cannot be tested statistically (it changed nationally, all at once).

## Weekly plan
| Week | Dates (approx.) | Goal | Who | Output |
|---|---|---|---|---|
| 1 | 24–30 Nov | National series 1990–2024 (remittances, GDP/person, population, mobile, internet, electricity, V-Dem) + **timeline chart** with events marked | Claude builds `data/national.csv`; you make the chart | `charts/01_timeline.png` |
| 2 | 1–7 Dec | District key (75 districts, name variants, 77 → 75 crosswalk) + clean 2021 and 2011 census district files | Claude; you review and explain the cleaning | `data/districts_2011.csv`, `data/districts_2021.csv` |
| 3 | 8–14 Dec | **Maps:** absentee rate 2011 vs 2021, change between them; internal migration (where people moved to) | You | `charts/02_maps.png` |
| 4 | 15–21 Dec | Conflict deaths by district (1996–2006); 2001 absentees from Sharma (2014) Annex 2 (IPUMS dropped 2026-11-26) | Claude parses | `data/conflict_by_district.csv` |
| 5 | 4–10 Jan | Build the panel (2001, 2011, 2021); descriptive stats and correlations | You (Statistics module skills) | `notebooks/03_panel_eda.ipynb` |
| 6 | 11–17 Jan | **Model:** change in absentee share ~ conflict deaths + literacy + connectivity + income (+ baseline). Check robustness. | You, with review | `notebooks/04_model.ipynb` |
| 7 | 18–24 Jan | District **clustering** (ML module): types of migration districts. Labour permits by district and destination, 2008–2024 (Gulf → Malaysia → Europe) | You | `charts/05_clusters.png` |
| 8 | 25–31 Jan | **Write-up:** README, short report, best charts; publish on GitHub; LinkedIn post | You (Claude reviews) | `README.md`, `report.md`, post |

Break: 22 Dec – 3 Jan (holidays). Shift weeks may push things back; that is fine.

## Known limits (from the data check)
- No district data for 1991 (only the national total 658,290 absent). 1991 appears in the national story only.
- No remittances by district: use households-with-someone-abroad as the proxy.
- No road-length series by district: use census electricity / mobile / internet.
- Labour permits by district only from 2008/09 (gap 2017/18–2018/19).
- Some Nepal government sites block foreign connections; use mirrors (HDX, Open Data Nepal) noted in `data-check.md`.

## Compare against
- Sharma & Gibson (2019), Waikato working paper 6/19: village conflict deaths vs 2001/2011 census emigration.
- Bohra-Mishra & Massey (2011), *Demography*: violence and migration in the Chitwan Valley.
- Do & Iyer (2010): geography, poverty and conflict in Nepal.

## Folder layout
```
nepal-migration/
  PLAN.md  data-check.md
  raw/        downloads, never edited
  data/       clean CSVs
  notebooks/  analysis
  charts/     figures for the write-up
  src/        cleaning scripts
```
