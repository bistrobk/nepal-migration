# Why Nepal Left — short report
*District migration 2001–2021 inside a 1990–2024 national story. All findings are associations, not causes.*

## 1. The question
Nepal sends more of its people abroad than almost any other country of its size. In 2021, 2.19 million people were absent abroad,
and remittances are about a quarter of GDP. Over the same years the country moved from the 1990 democracy, through a civil war
(1996–2006), into a long remittance boom. This report asks:
1. How did migration change over those three periods? (national, 1990–2024)
2. Which districts send the most people abroad, and what goes with it: war, education, connectivity, income? (75 districts, censuses 2001, 2011, 2021)
3. How do labour migrants and students differ?

**Short answers.**
| Question | Answer |
|---|---|
| How did migration change, 1990–2024? | From small and India-bound to about ¼ of GDP in remittances. The district rate doubled in the 2000s (3.7 → 7.7 per 100), then stayed flat. |
| Which districts send the most? | The far-west (12.8 per 100, 92% to India) and the western hills (12.4, Gulf-bound). Remote mountains are lowest (3.8). |
| Did the war drive migration? | **No.** Conflict explains 3% of the 2001–11 rise and 0% of the 2011–21 rise. |
| What does drive the differences? | **Region.** Province explains 52% of the 2001–11 rise and 64% of the 2011–21 rise. Literacy explains a further 20% of the first wave. |
| Do roads matter? | **Only a little.** Roads explain 2% (2011–21) and 10% (2001–11), and the effect disappears in a spatial model. |
| Students vs workers? | Richer districts send students, poorer send workers. Students were 9.6% of absentees in 2021; 38% of them are women. |

**In one line:** where you live in Nepal predicts migration far better than anything else. War and roads explain very little.

## 2. Data
The project uses only published tables: World Bank WDI and V-Dem for the national series, and census absentee tables for 2001,
2011 and 2021. The 2001 table comes from Sharma 2014, Annex 2. It also uses UCDP conflict deaths (checked against INSEC),
NHDR 2014 income, the Strategic Road Network (Department of Roads SSRN 2015/16, via Open Data Nepal), the NPHC 2021 destination annex, Department of Foreign Employment labour permits for 2008/09–2023/24,
and UNESCO UIS and MoEST figures for students. The 2021 districts are merged back to the 75 of 2011.
Full sources: `README.md` and `data-check.md`.

![Timeline](charts/01_timeline.png)

## 3. National story
- **Democracy (1990s):** remittances were small, under 2% of GDP for most of the decade. Migration was mostly to India, without papers.
- **Civil war (1996–2006):** remittances rose sharply after 2001. Part of the 2001–02 jump comes from a change in how remittances
  were recorded, not from more people leaving. Gulf and Malaysia labour routes opened in these years.
- **Remittance boom (2006–2024):** remittances rose to about a quarter of GDP. Labour permits grew 2.8 times, from 164k (2008/09)
  to 460k (2023/24). They dipped in 2015–17, after the earthquake and the "free visa, free ticket" rule.
  Women's share of permits rose from 1% to 13%.

Democracy changed for the whole country at once, so this project cannot test whether it caused anything.

## 4. Districts
**The level.** The average district had 3.7 people abroad per 100 residents in 2001, 7.7 in 2011 and 7.7 in 2021.
The rate doubled in the 2000s and then stayed flat. Districts with high rates cluster together on the map (Moran's I = 0.63).

![Absentees by district](charts/02_maps_absent.png)

**What goes with the change (OLS, robust errors, 75 districts):**

| | 2001→2011 | 2011→2021 |
|---|---|---|
| Conflict deaths per 1,000 | −0.28 (0.54), n.s. | −0.77 (0.64), n.s. |
| Literacy (start of period) | +0.06*** | — |
| Electricity | — | +0.03** |
| Mobile phone | — | −0.11*** |
| Starting level of absentees | +0.13*** | −0.17** |

- **War:** no clear link. Districts with more conflict deaths did not see a bigger rise in migration. The sign and significance
  change with the method. The bootstrap interval for 2011→21 is [−2.06, 0.66]. Only the INSEC death count gives a significant
  (negative) result. This fits the literature: conflict changes migration at the village and household level
  (Sharma & Gibson 2019; Bohra-Mishra & Massey 2011), and a district average hides much of that.
- **Education:** more literate districts had a bigger first wave in 2001–11.
- **Catch-up then levelling:** in 2001–11, districts that already had high migration grew faster. In 2011–21, they levelled off,
  and the districts that had been behind caught up.
- **Connectivity:** electricity goes with a rise in migration, mobile coverage with a fall. These are measured late in the
  period, so they may be results of migration, not causes.

![Robustness](charts/07_robustness.png)

### Roads, and how much each factor explains
Road density is Strategic Road Network km per 100 km² (median 11.2, middle half 6.4–14.7). Script: `src/roads_n8.py`; full tables: `results/n8_roads.md`.

- **Roads alone predict nothing** (−0.08, R² = 0.00).
- **With the controls above,** roads go with a bigger 2011–21 rise: +0.74** (SE 0.29). Going from the 25th to the 75th
  percentile of road density adds **+0.55 per 100**. The sign holds with income and India share (+0.62**), province effects (+0.58*),
  WLS (+0.85**), the bootstrap [0.11, 1.40] and leaving out each province (0.40–0.84).
- **But it is the region, not the road.** In a spatial error model the road effect falls to +0.11 (n.s., λ = 0.71).

**How much each factor explains** (dominance analysis: each factor's average gain in R² across all subsets of the others):

| Factor | 2001→2011 | 2011→2021 |
|---|---|---|
| Province (region) | 52% | 64% |
| Starting migration level | 12% | 14% |
| Literacy | 20% | 4% |
| Mobile phones | — | 9% |
| Electricity | — | 3% |
| Income | 3% | 3% |
| Road density | 10% | 2% |
| Conflict deaths | 3% | 0% |
| Model R² | 0.51 | 0.75 |

![What explains the rise](charts/12_what_explains.png)
![Roads](charts/11_roads.png)

## 5. Six kinds of migration district
k-means on standardised features (rate, India share, women's share, literacy, internet, income, conflict); k = 6.

| Cluster | Districts | Absentees per 100 | What stands out |
|---|---|---|---|
| Far-west, India-bound | 9 | 12.8 | 92% of absentees in India |
| Western hills, Gulf-bound | 12 | 12.4 | high rate, falling since 2011 |
| Cities and connected | 8 | 7.8 | internet 62%, many students |
| East and inner Terai, average | 27 | 6.2 | |
| Madhesh plains, men only | 8 | 4.9 | women 5% of absentees |
| Remote mountains, low | 11 | 3.8 | |

![Clusters](charts/08_clusters.png)

Labour permits per person agree with the census ranking (Spearman 0.81), but their correlation with absentee levels is weak
(r = 0.36 in 2011, 0.14 in 2021). The reason is that permits leave out the far-west, which goes to India and needs no permit.
Baglung has the most permits per person (36 per 1,000). In 2022–24 the main destinations were Malaysia (32%), the UAE (20%),
Saudi Arabia (14%), Qatar (9%) and Kuwait (6%). Europe took 8%, a new and growing route.

![Permits](charts/08_permits.png)

## 6. Students
- **Size:** 209k Nepalis were abroad for study in 2021, 9.6% of all absentees. The share was 4.2% in 2001 and 5.8% in 2011.
- **Women:** women are 38% of students but only 11% of workers. Among students, women's share rose from 21% (2001) to 30% (2011) to 38% (2021).
- **Where they go:** Australia and the Pacific 32%, North America 17%, the rest of Asia 17%, India 16%, the EU 9%.
- **Who goes:** Kathmandu sends 27.5 students per 1,000 people, and students are 39% of its absentees. In Dailekh, students are under 1% of absentees.
  Across districts, log income goes with a higher study share (+13.5***) and fewer absentees overall (−6.3***).
  Richer districts send students. Poorer districts send workers.
- **Trend:** UNESCO counts 5.9k Nepali tertiary students abroad in 2001, 29.8k in 2011 and 139k in 2024,
  growing about 18% a year and then 13% a year. East Asia and the Pacific became the main region around 2014.
  MoEST no-objection letters have run at 110–118k a year since 2021/22.
  The census count is above UNESCO's because it includes language and diploma students.

![Students](charts/09_study_map.png)
![Student trend](charts/10_student_trend.png)

## 7. Limits
- With 75 districts and three censuses, the tests have little power, and the data are cross-sectional, so the findings are patterns, not causes.
- Remittances are not available by district. Income is a modelled 2011 estimate.
- Labour permits leave out India. The 2021 mobile figure is a lower bound. No district data exist for 1991.
- Rukum's 2001 count was solved from the national total. There is no district-level study data for 2011.
- The NOC figures come from news reports and do not always agree.
- The road data cover only the Strategic Road Network (about 13,000 km of highways and feeder roads), not local or rural roads.

## 8. What would come next
- Use household microdata (NLSS, NLFS) to test conflict and education at the household level.
- Use village-level conflict data (as in Sharma & Gibson 2019) instead of district totals.
- Add district remittance data if Nepal Rastra Bank publishes it.

## References
- Bohra-Mishra, P. & Massey, D. (2011). Individual decisions to migrate during civil conflict. *Demography* 48(2).
- Do, Q.-T. & Iyer, L. (2010). Geography, poverty and conflict in Nepal. *Journal of Peace Research* 47(6).
- Sharma, K. (2014). Annex in *Population Monograph of Nepal* / Social Science Baha tables of absentees.
- Sharma, S. & Gibson, J. (2019). The effect of conflict on emigration: evidence from Nepal. Working paper.
- National Statistics Office (2021). *National Population and Housing Census 2021*.
- UCDP Georeferenced Event Dataset; INSEC conflict victim records; UNESCO UIS; World Bank WDI; V-Dem.
