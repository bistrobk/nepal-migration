# N7b: students abroad by district (Census 2021)

Run by `src/study_n7b.py`. Source: NPHC 2021 census dataset, tables Hhld20 and Hhld21 (absentees **abroad**, reason as reported by the household). 77 districts summed to 75.

## National picture

- Absent abroad: **2,190,592**. Study/training: **209,377 (9.6%)**. Work (salary + job seeking + business): 1,706,048 (77.9%). Dependants: 227,072.
- Women are 38% of students abroad, against 11% of salary workers.
- Students aged 15–24: 67%; 25–34: 25%.

### Where students go vs where workers go

| Destination | Students | % of students | Workers | % of workers |
|---|---|---|---|---|
| Australia / Pacific | 66,477 | 31.7 | 14,705 | 0.9 |
| North America | 36,179 | 17.3 | 28,361 | 1.7 |
| Other Asia (Japan, Korea...) | 34,774 | 16.6 | 74,723 | 4.4 |
| India | 33,266 | 15.9 | 559,465 | 32.8 |
| EU | 18,678 | 8.9 | 39,799 | 2.3 |
| Other Europe (UK...) | 10,629 | 5.1 | 19,344 | 1.1 |
| Gulf / Middle East | 4,154 | 2.0 | 768,013 | 45.0 |
| Other South Asia | 1,940 | 0.9 | 4,015 | 0.2 |
| South-east Asia | 1,356 | 0.6 | 186,745 | 10.9 |
| Africa | 936 | 0.4 | 3,943 | 0.2 |
| Other | 459 | 0.2 | 3,248 | 0.2 |
| Not stated | 403 | 0.2 | 3,101 | 0.2 |
| South America | 126 | 0.1 | 586 | 0.0 |

## Districts

Study share of absentees abroad: median 5.8%, range 0.9% (Dailekh) to 52.1% (Dolpa).

| Top 10 by study share | Study % | Students | Per 1,000 people | Female % | Not India % |
|---|---|---|---|---|---|
| Dolpa | 52.1 | 224 | 5.2 | 30 | 18 |
| Bhaktapur | 40.0 | 9,624 | 22.3 | 43 | 96 |
| Kathmandu | 38.7 | 56,115 | 27.5 | 43 | 96 |
| Lalitpur | 38.5 | 14,197 | 25.7 | 44 | 96 |
| Humla | 31.3 | 249 | 4.5 | 45 | 35 |
| Manang | 23.5 | 75 | 13.3 | 47 | 68 |
| Mustang | 21.9 | 264 | 18.3 | 39 | 57 |
| Kavrepalanchok | 21.5 | 4,275 | 11.7 | 39 | 94 |
| Chitawan | 20.2 | 13,168 | 18.3 | 36 | 96 |
| Kaski | 17.6 | 11,678 | 19.5 | 39 | 96 |

| Bottom 5 | Study % | Students |
|---|---|---|
| Pyuthan | 1.5 | 472 |
| Rolpa | 1.4 | 283 |
| Doti | 1.4 | 403 |
| Jajarkot | 1.0 | 63 |
| Dailekh | 0.9 | 169 |

### By N7 cluster

| Cluster | Study % (mean) | Students per 1,000 | Students |
|---|---|---|---|
| 1. Far-west, India-bound | 2.4 | 3.1 | 10,370 |
| 2. Western hills, Gulf-bound | 5.6 | 6.6 | 20,961 |
| 3. Cities and connected | 26.1 | 19.1 | 112,772 |
| 4. East and inner Terai, average | 6.5 | 3.9 | 46,015 |
| 5. Madhesh plains, men only | 5.2 | 1.9 | 11,945 |
| 6. Remote mountains, low migration | 14.6 | 4.3 | 7,314 |

## What goes with student migration

OLS, HC1 robust SE, 75 districts. Same three predictors for students and for all absentees.

| Outcome | literacy % | internet % | log income | R² |
|---|---|---|---|---|
| Study share % | -0.350** (0.154) | 0.175* (0.105) | 13.538*** (3.028) | 0.35 |
| log students per 1,000 | -0.010 (0.013) | 0.030*** (0.005) | 0.786*** (0.240) | 0.57 |
| Absentees per 100 (all) | 0.197*** (0.056) | 0.074** (0.031) | -6.319*** (1.555) | 0.33 |

Correlation of study share with: literacy_pct_2021 0.16, internet_pct_2021 0.41, log_income 0.56, india_share -0.34, absent_per100_2021 -0.31, permits_pk_2224 -0.26.

## Adding study share to the clusters

k-means (k=6) on the 6 N7 features plus study share. Agreement with N7 clusters: adjusted Rand 0.29; 48 of 75 districts stay with their main group.


## 2001 → 2011 → 2021 (national only)

| Census | Absent abroad | Students (approx.) | Study % | Women as % of students | % of absent women studying |
|---|---|---|---|---|---|
| 2001 | 762,181 | 31,923 | 4.2 | 21 | 8.2 |
| 2011 | 1,921,429 | 111,443 | 5.8 | 30 | 14.2 |
| 2021 | 2,190,592 | 209,377 | 9.6 | 38 | 20.2 |

Notes: 2001 and 2011 come from the Population Monograph 2014 (Tables 6.7, 6.10, 8.21); student counts are share × absentees, so they are rounded estimates. Reason lists differ (2011: private job, institutional job, conflict, dependant; 2021: salary, job seeking, dependant), and 2011 had 4.3% 'not stated'. A district-level 2011 table by reason (CBS District Reports, Table 17) could not be downloaded, so the district change cannot be computed yet.

## National trend (UNESCO, NOC, census)

Run by `src/student_trend_n7b.py`. Chart: `charts/10_student_trend.png`.

| Year | UNESCO students abroad | NOC letters (FY ending) | Census students abroad |
|---|---|---|---|
| 2001 | 5,939 |  | 31,923 |
| 2005 | 10,401 |  |  |
| 2010 | 27,416 |  |  |
| 2011 | 29,818 |  | 111,443 |
| 2014 | 35,820 | 16,504 |  |
| 2016 | 49,541 |  |  |
| 2018 | 82,145 |  |  |
| 2019 | 93,471 | 63,295 |  |
| 2020 | 98,959 | 34,096 |  |
| 2021 | 89,066 | 28,239 | 209,377 |
| 2022 | 95,240 | 117,563 |  |
| 2023 | 108,186 | 110,217 |  |
| 2024 | 139,043 | 112,968 |  |

- UNESCO count grew from 5,939 (2001) to 29,818 (2011) to 139,043 (2024): 18% a year in 2001–11, 13% a year in 2011–24.
- Flat 2011–2014, fast rise 2015–2020, a Covid dip in 2021, then a new jump (108,186 → 139,043 in 2023–24).
- Women: 29% of students abroad in 2012 → 42% in 2024 (census says 38% in 2021; both show women rising).
- North America & Western Europe share: 50% (2011) → 24% (2018) → 33% (2024); East Asia & Pacific (Australia, Japan) overtook it around 2014 and was 61% by 2018 (UNESCO stops that series in 2018).
- NOC letters run at about 110,000–118,000 a year since 2021/22, roughly 3–4× the 2019–21 Covid level.
- Outbound ratio: Nepalis studying abroad equal 4.7% of the tertiary-age population (2024), up from 1.0% in 2011.

How the three compare: the census (209,377 in 2021) is above UNESCO (89,066 in 2021) because it counts everyone abroad for study, including language schools and diplomas (big for Japan) and people whose study visa turned into work. UNESCO counts only tertiary students that host countries report. NOC is a yearly flow, not a stock, and not everyone with a letter leaves.

Caveats: NOC figures come from news reports quoting the MoEST NOC branch and do not always agree (alternatives are in the CSV). No NOC figures were found for 2014/15–2017/18 one by one; a news report gives 639,148 letters for the decade to 2023/24. UNESCO's latest years are estimates and get revised.
