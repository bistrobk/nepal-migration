# N12 — What we had missed

Adds caste mix, women's share of absentees and two 2021-only factors to the N8 cause analysis (75 districts).

### 2011 → 2021

| Factor | R² share | % of explained |
|---|---|---|
| Province (geography) | 0.351 | 45% |
| Janajati share | 0.111 | 14% |
| Migration level 2011 | 0.095 | 12% |
| Women's share of absentees 2011 | 0.063 | 8% |
| Mobile phones 2011 | 0.049 | 6% |
| Literacy 2011 | 0.026 | 3% |
| Electricity 2011 | 0.019 | 2% |
| Road density | 0.018 | 2% |
| Dalit share | 0.018 | 2% |
| Income 2011 | 0.018 | 2% |
| Conflict deaths | 0.004 | 1% |
| **All together** | **0.77** | 100% |

R² rose from 0.75 (N8) to 0.77 with the three new factors.

Caste mix takes a large share from region: districts with more Janajati people (Magar, Tamang, Rai, Gurung, Tharu...) saw migration rise less (r = -0.54), and Khas-Arya-heavy districts saw it rise more (r = +0.40). Caste and province overlap, so in one regression neither caste share is significant on its own.

### 2001 → 2011

| Factor | R² share | % of explained |
|---|---|---|
| Province (geography) | 0.190 | 35% |
| Janajati share | 0.096 | 17% |
| Literacy 2001 | 0.085 | 16% |
| Migration level 2001 | 0.067 | 12% |
| Road density | 0.053 | 10% |
| Dalit share | 0.024 | 4% |
| Income 2011 | 0.022 | 4% |
| Conflict deaths | 0.012 | 2% |
| **All together** | **0.55** | 100% |

R² rose from 0.51 (N8) to 0.55. Women's share of absentees is missing for 2001, so it is not tested here.

### Robustness: 2021-only factors (2011–21 model, HC1 errors)

| Factor | Effect of +1 SD (absentees per 100) | p-value |
|---|---|---|
| Women's share of absentees 2011 | +0.20 | 0.474 |
| Dalit share | -0.06 | 0.920 |
| Janajati share | -0.09 | 0.809 |
| Young men 15-34 (2021) | -0.38 | 0.129 |
| Born in another district (2021) | +1.16 | 0.001 |
| **R² with / without the 2021-only factors** | **0.81 / 0.77** | |

These are measured in 2021, after the change, so they can be results of migration, not causes. Young men are the people who leave, so a low young-male share is partly the outcome itself.

### Simple correlations with the 2011–21 change

| Factor | r |
|---|---|
| dalit_pct | +0.19 |
| janajati_pct | -0.54 |
| khas_arya_pct | +0.40 |
| absent_female_pct_2011 | +0.33 |
| young_male_pct | +0.04 |
| born_other_district_pct | +0.09 |

### Limits

- **COVID count.** The census was taken in Nov 2021, during COVID. Many workers had come home or could not leave, so absentees are undercounted, and by different amounts in different districts.
- **Region is a stand-in.** "Province" hides the real drivers: the open India border, long migration history (Gorkha soldiers, hill routes), poor hill farmland and caste/village networks that pass on jobs and loans.
- **Ecological.** We compare districts, not people. A district pattern need not hold for each household.
- **Reverse causation.** Remittances pay for schooling, phones and houses, so 2011 literacy and phones can be partly caused by earlier migration.
- **Household reports.** Absentees are reported by the family at home; people who left with the whole household are missed.
- **Caste is 2021.** Caste shares come from the 2021 census and are used as slow-changing structure.
- **Land not tested.** District farm-holding data (Agriculture Census 2021/22) could not be downloaded, so land size is not in the model.
