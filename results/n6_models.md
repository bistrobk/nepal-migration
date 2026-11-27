# N6: what explains the rise in migration by district, 2001 → 2011 → 2021?
Built by `src/model_2011_2021.py`. 75 districts. Outcome: change in people abroad per 100 residents (2021 minus 2011). OLS with robust (HC1) standard errors in brackets. * p<0.1, ** p<0.05, *** p<0.01.
Conflict = log(1 + UCDP deaths per 1,000 people, 1996–2006). Baselines are 2011 census values. Income = log per-capita income 2011, PPP US$ (Nepal Human Development Report 2014). India share = % of a district's 2021 absentees living in India (NPHC 2021 International Migration, Annex 25).
2001 absentees: Sharma (2014), *Some Aspects of Nepal's Social Demography: Census 2011 Update*, Social Science Baha, Annex 2 (from the 2001 and 2011 census district tables).

## 2001 → 2011 (the decade right after the conflict)
Outcome: people abroad per 100 residents, 2011 minus 2001.
| term | A1 conflict only | A2 + 2001 literacy | A3 + 2001 migration level | A4 + income | A5 + province | A6 INSEC conflict |
|---|---|---|---|---|---|---|
| log_conflict | -1.157* (0.606) | -0.171 (0.582) | -0.282 (0.544) | -0.297 (0.540) | 0.170 (0.357) |  |
| log_conflict_insec |  |  |  |  |  | -0.889 (0.588) |
| literacy_pct_2001 |  | 0.072*** (0.018) | 0.062*** (0.017) | 0.064*** (0.023) | 0.047** (0.024) | 0.058** (0.025) |
| absent_per100_2001 |  |  | 0.125*** (0.039) | 0.121*** (0.045) | 0.094 (0.064) | 0.110** (0.047) |
| log_income |  |  |  | -0.115 (0.754) | -0.948 (0.625) | -0.302 (0.794) |
| province effects |  |  |  |  | yes |  |
| N | 75 | 75 | 75 | 75 | 75 | 74 |
| R² | 0.05 | 0.25 | 0.31 | 0.31 | 0.50 | 0.33 |

25th → 75th percentile on conflict changes the 2001→2011 rise by -0.10 absentees per 100 residents (A3).

## 2011 → 2021
| term | M1 conflict only | M2 + 2011 baselines | M3 + 2011 migration level | M4 + province effects | M5 INSEC conflict (check) | M6 households outcome | M7 + income 2011 | M8 + income + province | M9 + India share 2021 | M10 + India share + province | M11 INSEC + India share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| log_conflict | 0.369 (0.667) | -0.761 (0.696) | -0.766 (0.643) | 0.085 (0.632) |  | -2.775** (1.141) | -0.745 (0.632) | 0.086 (0.641) | -1.045* (0.557) | 0.114 (0.606) |  |
| log_conflict_insec |  |  |  |  | -1.776** (0.780) |  |  |  |  |  | -2.327*** (0.655) |
| literacy_pct_2011 |  | 0.001 (0.031) | 0.033 (0.032) | 0.045 (0.041) | 0.041 (0.032) | -0.085 (0.069) | 0.060* (0.032) | 0.047 (0.043) | 0.020 (0.029) | 0.040 (0.041) | 0.033 (0.030) |
| electricity_pct_2011 |  | 0.036** (0.016) | 0.033** (0.016) | 0.026*** (0.010) | 0.027* (0.016) | 0.048 (0.039) | 0.042*** (0.015) | 0.026*** (0.009) | 0.041*** (0.009) | 0.022** (0.009) | 0.034*** (0.009) |
| mobile_pct_2011 |  | -0.116*** (0.037) | -0.111*** (0.041) | -0.036 (0.024) | -0.118*** (0.042) | -0.106 (0.075) | -0.102** (0.042) | -0.035 (0.024) | -0.045* (0.027) | -0.017 (0.025) | -0.054** (0.026) |
| absent_per100_2011 |  |  | -0.166** (0.067) | -0.202*** (0.057) | -0.183*** (0.059) |  | -0.234*** (0.072) | -0.212*** (0.072) | -0.271*** (0.062) | -0.250*** (0.062) | -0.302*** (0.058) |
| absent_hh_pct_2011 |  |  |  |  |  | -0.283*** (0.037) |  |  |  |  |  |
| log_income |  |  |  |  |  |  | -1.903** (0.927) | -0.242 (0.683) | -0.168 (0.582) | -0.030 (0.681) | -0.256 (0.615) |
| india_share |  |  |  |  |  |  |  |  | 0.055*** (0.007) | 0.042* (0.022) | 0.057*** (0.007) |
| province effects |  |  |  | yes |  |  |  | yes |  | yes |  |
| N | 75 | 75 | 75 | 75 | 74 | 75 | 75 | 75 | 75 | 75 | 74 |
| R² | 0.00 | 0.23 | 0.32 | 0.73 | 0.34 | 0.59 | 0.36 | 0.73 | 0.63 | 0.75 | 0.67 |

Moving from the 25th to the 75th percentile district on conflict changes the 2011→2021 rise by -0.28 absentees per 100 residents (M3).

## Spearman correlations
|                      |   d_absent_per100 |   log_conflict |   literacy_pct_2011 |   electricity_pct_2011 |   mobile_pct_2011 |   absent_per100_2011 |   log_income |   india_share |   pop_growth_pct |
|:---------------------|------------------:|---------------:|--------------------:|-----------------------:|------------------:|---------------------:|-------------:|--------------:|-----------------:|
| d_absent_per100      |              1    |           0.01 |               -0.41 |                  -0.16 |             -0.37 |                -0.54 |        -0.25 |          0.34 |             0.38 |
| log_conflict         |              0.01 |           1    |               -0.23 |                  -0.57 |             -0.52 |                -0.05 |        -0.3  |          0.39 |            -0.27 |
| literacy_pct_2011    |             -0.41 |          -0.23 |                1    |                   0.54 |              0.75 |                 0.5  |         0.5  |         -0.34 |            -0.15 |
| electricity_pct_2011 |             -0.16 |          -0.57 |                0.54 |                   1    |              0.84 |                 0.2  |         0.62 |         -0.55 |             0.15 |
| mobile_pct_2011      |             -0.37 |          -0.52 |                0.75 |                   0.84 |              1    |                 0.38 |         0.63 |         -0.5  |             0.16 |
| absent_per100_2011   |             -0.54 |          -0.05 |                0.5  |                   0.2  |              0.38 |                 1    |        -0.02 |          0.05 |            -0.38 |
| log_income           |             -0.25 |          -0.3  |                0.5  |                   0.62 |              0.63 |                -0.02 |         1    |         -0.68 |             0.1  |
| india_share          |              0.34 |           0.39 |               -0.34 |                  -0.55 |             -0.5  |                 0.05 |        -0.68 |          1    |            -0.02 |
| pop_growth_pct       |              0.38 |          -0.27 |               -0.15 |                   0.15 |              0.16 |                -0.38 |         0.1  |         -0.02 |             1    |

## Descriptive statistics
|                      |   count |    mean |    std |    min |    25% |     50% |     75% |     max |
|:---------------------|--------:|--------:|-------:|-------:|-------:|--------:|--------:|--------:|
| absent_per100_2001   |      75 |    3.71 |   3.45 |   0.13 |   1.4  |    2.6  |    5    |   15.12 |
| d01_absent_per100    |      75 |    3.96 |   1.72 |  -0.07 |   2.96 |    4.2  |    5.15 |    7.05 |
| absent_per100_2011   |      75 |    7.68 |   4.36 |   1.22 |   5.16 |    7.15 |    9.78 |   20.9  |
| absent_per100_2021   |      75 |    7.68 |   3.93 |   1.01 |   5.3  |    6.68 |    9.46 |   19.3  |
| d_absent_per100      |      75 |    0.01 |   2.2  |  -4.04 |  -1.89 |    0.1  |    1.01 |    7.25 |
| ucdp_deaths_per1000  |      75 |    0.73 |   0.77 |   0    |   0.28 |    0.48 |    0.85 |    4.52 |
| literacy_pct_2011    |      75 |   65.11 |   9.53 |  41.69 |  57.05 |   66.21 |   71.88 |   86.25 |
| electricity_pct_2011 |      75 |   57.09 |  25.92 |   4.02 |  31.22 |   64.19 |   76.96 |   98.12 |
| mobile_pct_2011      |      75 |   58.06 |  15.75 |  22.1  |  46.54 |   60.11 |   68.96 |   90.73 |
| income_pc_ppp        |      75 | 1079.83 | 443.05 | 487    | 797.5  | 1007    | 1219    | 3166    |

## Limits
- 75 districts is a small sample, and neighbouring districts are not independent (no spatial model yet).
- Cross-section, so these are associations, not causal effects.
- Income is the NHDR 2014 district estimate for 2011 (PPP US$): a modelled figure, not a survey of each district.
- India share is measured in 2021, inside the outcome period, so it is partly an outcome itself. M9–M11 are a robustness check (does conflict survive a destination-mix control?), not a causal design.
- 2001 has no electricity or mobile data at district level, so the 2001→2011 models use literacy, the 2001 migration level and 2011 income only.
- Rukum's 2001 absentee count is partly unreadable in the source; it is solved from the national total (3,414).