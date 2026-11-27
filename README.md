# Why Nepal Left
**War, education, connectivity and money: district migration 2001–2021, inside a 1990–2024 national story**

**Live dashboard: https://bistrobk.github.io/nepal-migration/dashboard/**

In 2021, about 2.2 million Nepalis were living abroad, roughly 1 in 13 people. This project asks two questions:
how did migration change as Nepal went from democracy (1990) through civil war (1996–2006) to the remittance boom,
and **which districts sent the most people abroad, and what goes with it?**

All results are **associations, not proof of cause**. Democracy changed for the whole country at once, so it
appears on the timeline but is not tested.

Short report: [`report.md`](report.md). The whole project in one notebook: [`notebooks/00_whole_project.ipynb`](notebooks/00_whole_project.ipynb).

![Timeline](charts/01_timeline.png)

## Key findings
1. **Migration doubled from 2001 to 2011, then stopped growing.** The average district had 3.7 people abroad per 100 residents in 2001, 7.7 in 2011 and 7.7 in 2021.
   In 2011–21, the districts with the most migrants in 2011 levelled off or fell.
2. **The war is not a clear driver at district level.** Districts with more conflict deaths did not see a bigger rise
   in migration once literacy and the starting level are held constant (2001→11: −0.28, SE 0.54; 2011→21: −0.77, SE 0.64).
   This result does not hold up: it changes with the method, and the bootstrap interval [−2.06, 0.66] includes zero.
3. **Education went with the first wave.** Districts with higher literacy in 2001 had a bigger rise in migration by 2011 (+0.06 per point, p<0.01).
4. **There are six types of migration district** (k-means clustering):

   | Cluster | Districts | Absentees per 100 | What stands out |
   |---|---|---|---|
   | Far-west, India-bound | 9 | 12.8 | 92% of absentees are in India |
   | Western hills, Gulf-bound | 12 | 12.4 | high rate, falling since 2011 |
   | Cities and well connected | 8 | 7.8 | internet 62% |
   | East and inner Terai, average | 27 | 6.2 | |
   | Madhesh plains, men only | 8 | 4.9 | women only 5% of absentees |
   | Remote mountains, low | 11 | 3.8 | |
5. **Labour permits grew 2.8 times:** 164k (2008/09) to 460k (2023/24), not counting India. Women's share went from 1% to 13%.
   In 2022–24, Malaysia took 32% of new permits, the UAE 20% and Saudi Arabia 14%.
6. **Region explains most; war and roads very little.** Province explains 64% of the explained 2011–21 rise
   (52% for 2001–11). Conflict explains 0–3%. Roads explain 2% (2011–21) and 10% (2001–11): with controls, a low-road to
   high-road district (25th → 75th percentile) adds +0.55 per 100, but the effect disappears in a spatial model.
7. **Students are a growing share.** They were 4% of absentees in 2001 and 10% in 2021 (209k people), and 38% of them are women.
   Richer, better-connected districts (Kathmandu valley, Chitawan, Kaski) send students. Poorer districts send workers.
   UNESCO's count of Nepali tertiary students abroad went from 5.9k (2001) to 139k (2024).

| | |
|---|---|
| ![Absentees map](charts/02_maps_absent.png) | ![Clusters](charts/08_clusters.png) |
| ![Permits](charts/08_permits.png) | ![Students trend](charts/10_student_trend.png) |

## Data
No microdata is used: every source below is a published table.

| Topic | Source | Level, years |
|---|---|---|
| Remittances, GDP per person, population, mobile, internet, electricity | World Bank WDI | National, 1990–2024 |
| Democracy | V-Dem (via Our World in Data) | National, 1990–2024 |
| Absentees, literacy, connectivity | Census 2011 (HDX tables), Census 2021 (NSO tables) | District |
| Absentees 2001 | Sharma (2014), *Some Aspects of Nepal's Social Demography*, Annex 2 | District, 2001 and 2011 |
| Conflict deaths 1996–2006 | UCDP GED, checked against INSEC | District |
| Income per person | Nepal Human Development Report 2014 | District, 2011 |
| Destination (India share) | NPHC 2021 *International Migration*, Annex 25 | District, 2021 |
| Labour permits | Department of Foreign Employment / labour migration reports, NRB | District, 2008/09–2023/24 |
| Students abroad | Census 2021 (Hhld20/21), Population Monograph 2014, UNESCO UIS, MoEST NOC letters (news reports) | District 2021; national 2001–2024 |
| Road network | Department of Roads SSRN 2015/16 (Strategic Road Network), via Open Data Nepal | District, 2015/16 |
| Map | Survey Department official 2020 map (National GeoPortal) | 77 districts merged to 75 |

The 77 districts of 2021 are merged back to the 75 of 2011: Nawalparasi East and West become one district, and so do Rukum East and West.
More detail on each file is in [`data/README.md`](data/README.md) and [`data-check.md`](data-check.md).

## Method
- **Panel:** 75 districts × census 2001, 2011, 2021. The outcome is people abroad per 100 residents.
- **Models:** OLS with robust (HC1) errors, for the change 2001→11 and the change 2011→21. Drivers: conflict deaths per 1,000,
  literacy, electricity, mobile, internet, log income, and the starting migration level.
- **Robustness:** influential points (Cook's D), trimming, WLS, Huber, conflict tertiles, spatial models (SLX, spatial error and lag;
  Moran's I = 0.63), leaving out one province at a time, bootstrap, and INSEC instead of UCDP.
- **Roads and shares:** road density (SRN km per 100 km²) added to the models; dominance analysis splits R² between factors (`src/roads_n8.py`).
- **Clusters:** k-means on standardised district features, k = 6 (silhouette 0.29).
- **Students:** district shares from census 2021, compared with the UNESCO and NOC national series.

## Repo layout
```
README.md  report.md  PLAN.md  data-check.md  requirements.txt
data/       clean CSVs and the 75-district map (data/raw: small source tables used by the build scripts)
src/        build, model and chart scripts
notebooks/  00 whole project, 01 timeline, 02 district review, 03 maps, 04 panel EDA,
            05 model, 06 clusters and permits, 07 students
charts/     figures (PNG) and interactive maps (HTML)
results/    model, robustness, cluster and student write-ups (markdown)
```

## Reproduce
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```
The clean CSVs in `data/` are included, so the analysis runs without the raw downloads:
```bash
.venv/bin/python src/model_2011_2021.py      # N6 models     -> results/n6_models.md
.venv/bin/python src/robustness_n6.py        # robustness    -> results/n6_robustness.md
.venv/bin/python src/clusters_n7.py          # clusters, permits -> results/n7_clusters.md
.venv/bin/python src/study_n7b.py            # students by district
.venv/bin/python src/student_trend_n7b.py    # students national trend (run after study_n7b.py)
.venv/bin/jupyter lab notebooks/
```
To rebuild `data/` from scratch, download the raw files listed in `data-check.md` into `raw/`, then run the `src/build_*.py`
scripts, starting with `build_national.py`, `build_boundaries.py` and `build_districts.py`.
`make_*_notebook*.py` rebuild the notebooks (afterwards, re-run them with `jupyter nbconvert --execute --inplace`).

## Limits
- With only 75 districts and three censuses, the tests have little power. The data show patterns, not causes.
- Income is a modelled 2011 estimate. Remittances are not available by district.
- Labour permits leave out India, where no permit is needed. The 2021 mobile figure is a lower bound.
- The remittance jump from 2001 to 2002 is partly a change in how remittances were recorded.
- Rukum's 2001 count could not be read from the PDF, so it was solved from the national total.
- The NOC figures come from news reports and do not always agree with each other. UNESCO's latest years are estimates.
- There is no district-level study data for 2011.
- Road data cover only the Strategic Road Network, not local or rural roads.

## Related work
Sharma & Gibson (2019) on village conflict and emigration; Bohra-Mishra & Massey (2011) on violence and migration in Chitwan;
Do & Iyer (2010) on the geography of Nepal's conflict.
