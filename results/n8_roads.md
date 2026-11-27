# N8: the road network, and how much each factor explains
Built by `src/roads_n8.py`. 75 districts. Roads = Strategic Road Network (national highways + feeder roads), Department of Roads SSRN 2015/16, via Open Data Nepal. Road density = SRN km per 100 km² (log(1+x) in models). OLS with robust (HC1) standard errors. * p<0.1, ** p<0.05, *** p<0.01.

Road density: median 11.2 km per 100 km² (25th–75th: 6.4–14.7); 1 districts have no SRN road at all (Dolpa).
Spearman: roads vs 2021 migration level 0.26; roads vs 2011→21 change -0.05; roads vs 2011 mobile ownership 0.44.

## Models
| term | R1 roads only | R2 M3 + roads | R3 + income + India share | R4 + province | R5 roads per person | R6 2021 level | R7 2001→2011 + roads |
|---|---|---|---|---|---|---|---|
| log_road_density | -0.079 (0.320) | 0.736** (0.289) | 0.617** (0.283) | 0.581* (0.299) |  | -0.629 (0.651) | 0.347 (0.296) |
| log_road_pc |  |  |  |  | -1.256** (0.591) |  |  |
| log_conflict |  | -0.231 (0.727) | -0.610 (0.676) | 0.388 (0.695) | -0.988 (0.663) | -1.146 (1.444) | -0.062 (0.559) |
| literacy_pct_2011 |  | 0.030 (0.031) | 0.005 (0.029) | 0.020 (0.043) | 0.044 (0.033) | 0.261*** (0.055) |  |
| electricity_pct_2011 |  | 0.039*** (0.014) | 0.042*** (0.009) | 0.028*** (0.010) | 0.033** (0.016) | 0.061** (0.025) |  |
| mobile_pct_2011 |  | -0.128*** (0.041) | -0.063** (0.026) | -0.040* (0.024) | -0.120*** (0.042) | -0.039 (0.075) |  |
| absent_per100_2011 |  | -0.170*** (0.063) | -0.246*** (0.062) | -0.223*** (0.055) | -0.153** (0.068) |  |  |
| log_income |  |  | 0.676 (0.682) |  |  | -8.384*** (1.606) |  |
| india_share |  |  | 0.056*** (0.007) |  |  |  |  |
| literacy_pct_2001 |  |  |  |  |  |  | 0.054*** (0.018) |
| absent_per100_2001 |  |  |  |  |  |  | 0.126*** (0.040) |
| province effects |  |  |  | yes |  |  |  |
| N | 75 | 75 | 75 | 75 | 75 | 75 | 75 |
| R² | 0.00 | 0.36 | 0.65 | 0.75 | 0.36 | 0.40 | 0.33 |

Moving a district from the 25th to the 75th percentile of road density changes the 2011→2021 rise by **+0.55** per 100 (R2) and the 2021 level by **-0.47** per 100 (R6).

## Robustness of the road coefficient (R2)
| Check | Road coefficient |
|---|---|
| Bootstrap 95% CI (2,000 draws) | [0.110, 1.396] |
| Leave one province out (7 fits) | 0.400 to 0.843 |
| Drop 1 districts with no SRN road | 0.773** (0.314) |
| Road density in levels (km/100 km²) | 0.048*** (0.014) |
| Population-weighted (WLS) | 0.851** (0.374) |
| Spatial error model (ML), λ=0.71 | 0.110 (0.329) |

## How much does each factor explain? (dominance analysis)
Each factor's average gain in R² when added to every possible subset of the other factors. Shares add up to the full model's R². Province = 7 province dummies, treated as one factor.

### 2011 → 2021
| Factor | Share of R² explained | % of explained |
|---|---|---|
| Province (geography) | 0.480 | 64% |
| Migration level 2011 | 0.107 | 14% |
| Mobile phones 2011 | 0.066 | 9% |
| Literacy 2011 | 0.031 | 4% |
| Electricity 2011 | 0.026 | 3% |
| Income 2011 | 0.021 | 3% |
| Road density | 0.016 | 2% |
| Conflict deaths | 0.004 | 0% |
| **All together** | **0.75** | 100% |

### 2001 → 2011
| Factor | Share of R² explained | % of explained |
|---|---|---|
| Province (geography) | 0.266 | 52% |
| Literacy 2001 | 0.101 | 20% |
| Migration level 2001 | 0.060 | 12% |
| Road density | 0.051 | 10% |
| Income 2011 | 0.017 | 3% |
| Conflict deaths | 0.014 | 3% |
| **All together** | **0.51** | 100% |

## Standardised effects (2011 → 2021, model with income and roads)
| Factor | +1 SD in factor → change in 2011→21 rise (per 100) | p |
|---|---|---|
| Migration level 2011 | -0.93 | 0.004 |
| Mobile phones 2011 | -1.85 | 0.008 |
| Electricity 2011 | +1.11 | 0.003 |
| Literacy 2011 | +0.46 | 0.138 |
| Road density | +0.39 | 0.193 |
| Income 2011 | -0.43 | 0.306 |
| Conflict deaths | -0.13 | 0.615 |

## Roads by migration cluster (medians)
| cluster_label                   |   districts |   road_density |   road_per1000 |   absent_2021 |
|:--------------------------------|------------:|---------------:|---------------:|--------------:|
| Western hills, Gulf-bound       |          12 |           14.5 |            0.7 |          12.6 |
| Far-west, India-bound           |           9 |            9.7 |            0.6 |          12.2 |
| Cities and connected            |           8 |           11.4 |            0.3 |           7.7 |
| East and inner Terai, average   |          27 |           11.4 |            0.7 |           6.4 |
| Madhesh plains, men only        |           8 |           15   |            0.3 |           4.4 |
| Remote mountains, low migration |          11 |            6.1 |            0.8 |           3.8 |

## Limits
- SRN covers only national highways and feeder roads (about 13,000 km). Local and rural roads are not in it, so hill districts with dense local tracks look emptier than they are.
- The road year (2015/16) sits inside the 2011→2021 window and after the 2001→2011 window. For 2001→2011 it is a proxy for long-run access, not a cause measured beforehand.
- Roads go where people and money already are, so the coefficient is an association, not a causal effect.
