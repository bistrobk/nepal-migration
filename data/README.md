# data/

## national.csv — Nepal, one row per calendar year, 1990–2024
Built by `src/build_national.py` from files in `raw/` (re-run it to rebuild).

| Column | Meaning | Source | Years available |
|---|---|---|---|
| year | Calendar year | | 1990–2024 |
| remit_pct_gdp | Personal remittances received, % of GDP | World Bank WDI BX.TRF.PWKR.DT.GD.ZS | 1993–2024 |
| remit_usd_bn | Personal remittances received, current US$ billions | WDI BX.TRF.PWKR.CD.DT | 1993–2024 |
| gdp_pc_usd | GDP per person, current US$ | WDI NY.GDP.PCAP.CD | 1990–2024 |
| population | Total population | WDI SP.POP.TOTL | 1990–2024 |
| mobile_per100 | Mobile subscriptions per 100 people | WDI IT.CEL.SETS.P2 | 1990–2024 |
| internet_pct | Internet users, % of population | WDI IT.NET.USER.ZS | 1990–2024 |
| electricity_pct | Access to electricity, % of population | WDI EG.ELC.ACCS.ZS | 1996–2024 |
| vdem_electoral_democracy | V-Dem electoral democracy index (0–1) | V-Dem via Our World in Data | 1990–2024 |
| labour_permits_new_fy | New labour approvals to work abroad (excludes India), Nepali fiscal year ending in that calendar year | LMR report text; NRB monthly data | 1994, 2000, 2002, 2004, 2014, 2018, 2019, 2022–2024 |
| labour_permits_source | Where each permit figure came from | | |
| event | Key event for the timeline | | |

## Caveats to mention in the write-up
- **Remittance jump 2001 → 2002 (2.4% → 11.2% of GDP)** is partly a recording change: many transfers moved from informal (hundi) to formal channels and were counted from then. Do not read it as a one-year boom.
- **Remittances 1990–92** are not in WDI. NRB's older balance of payments only shows total private transfers in rupees, so those years are left empty.
- **Labour permits:** the full yearly series 2004–2021 appears only as chart images in the Labour Migration Reports. The gaps can be filled later from the reports' source tables (DoFE) or by reading the charts; the trend is clear from the points we have. NRB's monthly sum for 2022/23 + 2023/24 (959,387) matches the LMR 2024 total (954,319) within 0.5%.
- Permits exclude India (open border, no permit needed), so they undercount total migration.
- Fiscal year runs mid-July to mid-July; it is placed on the calendar year it ends in.

## District tables (N2) — built by `src/build_districts.py`
All on a common **75-district key** (the pre-2015 districts). In 2021, Nawalparasi East + West and Rukum East + West are added together before any rate is calculated.

| File | Rows | What |
|---|---|---|
| `district_key.csv` | 75 | canonical name, 2011 order, the 2021 name(s) merged into it, 2021 province(s), split flag |
| `districts_2011.csv` | 75 | census 2011 counts + rates (HDX tables 07, 09, 11, 12, 25, 26) |
| `districts_2021.csv` | 75 | census 2021 counts + rates (NSO Hhld08, 10, 17, 19; Indv01, 17, 18, 22) incl. destination mix and born-in-another-district |
| `districts_panel.csv` | 150 | long format (district × 2011/2021) with the measures both years share |

**Checks:** district sums equal the official national totals exactly for population (26,494,504 / 29,164,578) and absent population (1,921,494 / 2,190,592).

| Measure | Definition |
|---|---|
| absent_per100 | people living abroad per 100 residents |
| absent_hh_pct | % of households with at least one member abroad (the remittance proxy) |
| absent_female_pct | % of absentees who are women |
| literacy_pct | can read and write, % of population aged 5+ |
| slc_plus_pct | passed SLC (grade 10) or higher, % of population aged 5+ |
| electricity_pct | % of households using electricity for lighting |
| mobile_pct | % of households with a mobile phone. **2021 is a lower bound**: the census lists basic phones and smartphones separately and a household can have both, so we take the larger of the two |
| internet_pct | % of households with internet |
| dest_*_pct (2021 only) | where absentees are: India, Middle East (Gulf), ASEAN (mostly Malaysia), Europe, other Asia, Pacific (mostly Australia), North America |
| born_other_district_pct (2021 only) | % of residents born in another district (lifetime internal migration) |

## Map boundaries — `districts_75_official.geojson` (built by `src/build_boundaries.py`)
Nepal's **official political map of 20 May 2020** (Survey Department), from the National GeoPortal district file (via github.com/manishacharya60/nepal-geojson), dissolved from 77 to 75 districts (Nawalpur + Parasi → Nawalparasi; Rukum East + West → Rukum). It includes Lipulekh, Kalapani and Limpiyadhura in Darchula (Darchula ≈ 2,660 km² vs 2,338 km² on older maps). GADM and the UN/HDX boundaries still show the pre-2020 outline, so they are not used for maps.

## Conflict by district (N5) — `conflict_by_district.csv`, built by `src/build_conflict.py`
75 rows on the district key. Window: **1996–2006** (the Maoist conflict, start of the People's War to the peace agreement).

| Column | Meaning |
|---|---|
| ucdp_events | UCDP GED events in the district, 1996–2006 |
| ucdp_best / ucdp_low / ucdp_high | UCDP deaths: best estimate, low and high |
| pop_2001 | 2001 census population (NSO Statistical Year Book 2025, "National Population and Housing Census") |
| pop_2001_estimated | 1 if the census figure is marked * (estimated: enumeration was incomplete in conflict areas): Jhapa, Siraha, Dolakha, Sindhupalchok, Sindhuli, Dolpa, Mugu, Jumla, Kalikot, Salyan, Surkhet, Bajura |
| ucdp_deaths_per1000 | 1000 × ucdp_best / pop_2001 (main conflict measure) |
| insec_killed / insec_total | INSEC cross-check: people killed (state + Maoists) and total victims, 1996–2006 |
| insec_killed_per1000 | 1000 × insec_killed / pop_2001 |

**Checks:** 75 districts; population sums to 23,151,423; INSEC sums to 13,236 killed / 15,027 total.
UCDP has 5,607 events and 12,296 best deaths in Nepal for 1996–2006. Three country-level events (coordinates 28N 84E, no district, 2 best deaths) are dropped, so the districts sum to 12,294. Two events with no adm_2 but a named place are assigned by hand: Gulariya → Bardiya, Jagatpur-6 → Chitawan. Manang and Mustang have no UCDP events (0).
**Mustang has no INSEC row**, so its INSEC columns are empty (NA), not zero.
UCDP vs INSEC agree well: deaths per 1,000 Pearson 0.81, Spearman 0.88 (74 districts). Highest UCDP rates: Rukum, Rolpa, Kalikot, Jumla, Myagdi.
Kalikot is kept separate here (75 districts, pre-2015 key).

**Sources and citation**
- UCDP Georeferenced Event Dataset (GED) Global version 26.1, CC BY 4.0. Cite: Sundberg, Ralph and Erik Melander (2013) "Introducing the UCDP Georeferenced Event Dataset", *Journal of Peace Research* 50(4); and Davies, Shawn, Therése Pettersson and Magnus Öberg (2026), UCDP organized violence article in *Journal of Peace Research*.
- INSEC (Informal Sector Service Centre), conflict victim records 1996–2006. Free for non-profit use, with acknowledgement: "Data: INSEC, Nepal".

## Model panel (N6 stage 1) — `panel_wide.csv`, built by `src/model_2011_2021.py`
75 rows, one per district. Each measure from `districts_panel.csv` as `<measure>_2011` and `<measure>_2021`, plus:

| Column | Meaning |
|---|---|
| d_absent_per100, d_absent_hh_pct, d_literacy_pct, d_electricity_pct, d_mobile_pct | change, 2021 minus 2011 |
| pop_growth_pct | population growth 2011→2021, % |
| ucdp_best, ucdp_deaths_per1000, insec_killed_per1000 | from `conflict_by_district.csv` |
| log_conflict / log_conflict_insec | log(1 + deaths per 1,000), UCDP / INSEC |
| province | 2021 province (first one for districts split across two) |
| income_pc_ppp, log_income | per-capita income 2011, PPP US$, and its log, from `income_by_district.csv` |
| india_share | % of 2021 absentees living in India, from `destination_2021.csv` |

The same script writes `results/n6_models.md` (OLS models M1–M11 with HC1 robust SEs, correlations, descriptives, limits) and `charts/06_scatter_change.png`, `charts/06_correlations.png`.
2001 absentees come from Sharma (2014) Annex 2; see `absentees_2001_2011_sharma.csv`.

## Income by district — `income_by_district.csv`, built by `src/build_income.py`
75 rows on the district key. Year: **2011**. From the Nepal Human Development Report 2014 (UNDP / National Planning Commission), as published in the GeoDa Center "Nepal" dataset (`raw/geoda_nepal/`). All 75 names match the key.

| Column | Meaning |
|---|---|
| income_pc_usd | per-capita income, nominal US$ |
| income_pc_ppp | per-capita income, PPP US$ (used in the models) |
| income_pc_rs | per-capita income, Nepali rupees |
| pov_index | NHDR human poverty index |

**Checks:** population-weighted mean PPP income 1,155 vs the NHDR national figure 1,160. Highest: Manang 3,166, Kathmandu 2,764; lowest: Baitadi 487, Bajhang 523, Achham 536.
Sources: https://geodacenter.github.io/data-and-lab/nepal/ ; HDX "District-wise per capita gross national income 2014".

## Destination of absentees 2021 — `destination_2021.csv`, built by `src/build_destination_2021.py`
75 rows on the district key (77 districts of 2021 merged back to 75). Year: **2021**. From NPHC 2021 *International Migration* report, Annex 25 (absent population by district and country of destination). Build: `python3 src/build_destination_2021.py <report text file>` (text from `pdftotext -layout`).

| Column | Meaning |
|---|---|
| india | absentees living in India |
| middle_east | absentees in Gulf countries (NaN for 7 districts: blank zero cells make the columns unreliable there) |
| total | all absentees |
| india_share | 100 × india / total |

**Checks:** India 744,855 and total 2,190,592 match the national figures; district totals match `absent_pop` 2021 in the panel exactly. india_share median 19.9, range 3.5–97.8.
**Caveat:** a 2021 variable inside the 2011→2021 outcome period, so models using it (M9–M11) are a robustness check, not a causal control.

## 2001 wave (data/districts_2001.csv, 2001 rows of districts_panel.csv)

| column | meaning |
|---|---|
| population | 2001 census population |
| literacy_pct | literacy rate, age 6+, % |

Source: CBS Statistical Year Book of Nepal 2025, Table 6.2 (district literacy and population, 2001).
**Checks:** 75 districts; literacy mean 51.3, range 27.1–77.2; total population 23,151,423 (matches the 2001 census total); no district falls between 2001 and 2011.
**2001 absentees abroad by district:** from Sharma (2014), *Some Aspects of Nepal's Social Demography: Census 2011 Update*, Social Science Baha, Annex 2 (https://soscbaha.org/wp-content/uploads/2019/11/some-aspects-on-nepals-social-demography.pdf). Built by `src/build_absentees_2001.py` into `absentees_2001_2011_sharma.csv`; sums to the national 762,181 (2001) and 1,921,494 (2011). Rukum 2001 was unreadable in the PDF, so it is solved from the national total (3,414). IPUMS is no longer used (dropped 2026-11-26).

## Labour permits by district — `permits_by_district.csv`, built by `src/build_permits.py`
975 rows = 75 districts × 11 fiscal years (+ new+renewed for 2022/23 and 2023/24). Fiscal year runs mid-July to mid-July. **India is not included** (no permit needed).

| Column | Meaning |
|---|---|
| district | district on the 75-district key (Nawalparasi E/W and Rukum E/W summed) |
| fy | fiscal year, e.g. 2015/16 |
| type | `new` (first-time permits) or `new+renewed` |
| male, female, total | permits issued to people from the district |
| source | report and page |

Sources: DoFE *Labour Migration Status Report 2015/16–2016/17* annex (pp. 82–84, FY 2008/09–2016/17) and MoLESS *Nepal Labour Migration Report 2024*, Annex 5 (pp. 124–127, FY 2022/23–2023/24).
**Checks:** every year sums to the printed national total (e.g. 2008/09 163,886; 2013/14 441,117; 2023/24 new 460,074). Two cells fused in the PDF and Dhanusa's row were fixed by hand (`CELL_FIX`, `OVERRIDE_A`).
**Gap:** FY 2017/18–2021/22 is not used (no clean district table found).

## Labour approvals by destination — `permits_by_destination.csv`, built by `src/build_permits.py`
One row per country × fiscal year (2022/23, 2023/24). From *Nepal Labour Migration Report 2024*, Annexes 3–4 (pp. 116–123).

| Column | Meaning |
|---|---|
| g2g_*, individual_new_*, agency_new_*, renewal_* | permits by route, each as `_female`, `_male`, `_total` |
| new_total, new_female | g2g + individual new + agency new |

**Checks:** each column sums to the printed Total row. One report typo: Morocco 2022/23 renewal T=10 but F+M=11, so the renewal total is 1 under the print.

## Caste groups by district — `caste_2021_by_district.csv`, built by `src/build_missed_factors.py`
One row per district (75-district key), census 2021. From the NSO caste/ethnicity report, Annex 1 (`raw/caste2021_report/report.pdf`).

| Column | Meaning |
|---|---|
| population | all residents |
| khas_arya, dalit, janajati, muslim, madhesi_other | people in each group (groups listed in the script) |
| *_pct | each group as % of residents |

**Note:** caste is from 2021 and is used as slow-changing structure for the 2001–11 and 2011–21 changes.

## Young-male share — `young_male_2021.csv`, built by `src/build_missed_factors.py`
One row per district. Census 2021 table Indv04 (population by five-year age group).

| Column | Meaning |
|---|---|
| population | all residents |
| male_15_34 | resident males aged 15–34 |
| young_male_pct | male_15_34 as % of residents |

**Note:** measured after the change, so used only as a robustness check (N12).
