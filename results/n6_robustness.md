# N6 robustness checks

Run by `src/robustness_n6.py`. Coefficient on log conflict deaths per 1,000 (UCDP 1996–2006), HC1 robust SE in brackets. `*` p<0.1, `**` p<0.05, `***` p<0.01.
Spatial weights: queen contiguity from district polygons, row-standardised; mean 4.9 neighbours, 0 isolates.

## M3 (2011→2021)

`d_absent_per100 ~ log_conflict + literacy_pct_2011 + electricity_pct_2011 + mobile_pct_2011 + absent_per100_2011`

| Check | Conflict coefficient (SE) | N |
|---|---|---|
| Baseline (OLS, HC1) | -0.766 (0.643) | 75 |
| Drop Cook's D > 4/n (3 districts) | -0.608 (0.418) | 72 |
| Trim outcome to 5th–95th pct | -0.414 (0.433) | 67 |
| WLS weighted by population 2011 | -0.142 (0.777) | 75 |
| Robust regression (Huber M) | -0.444 (0.552) | 75 |
| Tertile dummy: mid vs low conflict | -0.403 (0.538) | 75 |
| Tertile dummy: high vs low conflict | -0.560 (0.591) | 75 |
| INSEC killings instead of UCDP | -1.776** (0.780) | 74 |
| + neighbours' conflict (SLX) | -0.997 (0.664) | 75 |
|    neighbours' conflict itself | 0.766 (1.067) |  |
| + province fixed effects | 0.085 (0.632) | 75 |
| Spatial error model (ML), λ=0.72 | -0.660 (0.640) | 75 |
| Spatial lag model (ML), ρ=0.66 | -0.487 (0.571) | 75 |
| Leave one province out (range of 7) | -1.403 to 0.039 | 68–72 |
| Bootstrap 95% CI (2,000 draws) | [-2.059, 0.659] | 75 |

Influential districts dropped: Achham, Bajhang, Khotang.

VIF: log_conflict 1.5, literacy_pct_2011 2.6, electricity_pct_2011 4.9, mobile_pct_2011 7.0, absent_per100_2011 1.3 (max 7.0; above 5 would be a worry).

Moran's I, outcome: 0.628 (p=0.001). Residuals: 0.434 (p=0.001). Residuals with province effects: 0.073 (p=0.231).

## A3 (2001→2011)

`d01_absent_per100 ~ log_conflict + literacy_pct_2001 + absent_per100_2001`

| Check | Conflict coefficient (SE) | N |
|---|---|---|
| Baseline (OLS, HC1) | -0.282 (0.544) | 75 |
| Drop Cook's D > 4/n (4 districts) | -0.338 (0.511) | 71 |
| Trim outcome to 5th–95th pct | 0.064 (0.495) | 67 |
| WLS weighted by population 2001 | -0.227 (0.612) | 75 |
| Robust regression (Huber M) | -0.139 (0.530) | 75 |
| Tertile dummy: mid vs low conflict | 0.288 (0.414) | 75 |
| Tertile dummy: high vs low conflict | -0.468 (0.431) | 75 |
| INSEC killings instead of UCDP | -0.837 (0.605) | 74 |
| + neighbours' conflict (SLX) | 0.719 (0.527) | 75 |
|    neighbours' conflict itself | -2.599** (1.038) |  |
| + province fixed effects | 0.306 (0.366) | 75 |
| Spatial error model (ML), λ=0.71 | 0.416 (0.493) | 75 |
| Spatial lag model (ML), ρ=0.62 | 0.130 (0.427) | 75 |
| Leave one province out (range of 7) | -0.899 to 0.394 | 68–72 |
| Bootstrap 95% CI (2,000 draws) | [-1.537, 0.658] | 75 |

Influential districts dropped: Arghakhanchi, Mahottari, Rasuwa, Rukum.

VIF: log_conflict 1.2, literacy_pct_2001 1.3, absent_per100_2001 1.1 (max 1.3; above 5 would be a worry).

Moran's I, outcome: 0.523 (p=0.001). Residuals: 0.372 (p=0.001). Residuals with province effects: 0.198 (p=0.006).

## What this says

- **M3 (2011→2021)**: baseline -0.766; bootstrap CI includes zero; residuals are spatially clustered (Moran's I 0.43), so plain OLS SEs are too small; the spatial error model gives -0.660 (p=0.30); max VIF 7.0.
- **A3 (2001→2011)**: baseline -0.282; bootstrap CI includes zero; residuals are spatially clustered (Moran's I 0.37), so plain OLS SEs are too small; the spatial error model gives 0.416 (p=0.40); max VIF 1.3.
