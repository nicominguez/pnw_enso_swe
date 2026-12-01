# Association between ENSO and SWE by Watershed and Elevation in the Pacific Northwest, USA

**Nicolas Minguez Aguirre**

## Abstract

El Niño–Southern Oscillation (ENSO) variability may alter mountain snowpack, but associations may differ across watersheds and elevations. This study quantified the relationship between the seasonal NOAA Niño 3.4 sea-surface-temperature anomaly and the December–April monthly maximum snow water equivalent (SWE) across the Pacific Northwest. We analyzed 10,963 complete station–seasons from 288 Snowpack Telemetry (SNOTEL) sites, aggregated into 1,920 cell–seasons within 43 occupied hydrologic unit code 6 (HUC6) watershed–elevation cells over 45 winters (1981/82–2025/26). For each cell, ordinary least squares models related $\log(1+\overline{\mathrm{SWE}})$ to seasonal Niño 3.4 while adjusting for a linear time trend. Inference used Newey–West heteroskedasticity- and autocorrelation-consistent standard errors. All 43 estimated associations were negative. The median estimated change was $-7.7\%$ in $1+\overline{\mathrm{SWE}}$ per $+1\,^{\circ}\mathrm{C}$ of Niño 3.4, with cell estimates ranging from $-22.6\%$ to $-3.0\%$; unadjusted 95% intervals excluded zero in 24 cells. Median associations became less negative with elevation: $-15.0\%$ in low-elevation, $-7.5\%$ in mid-elevation, and $-5.5\%$ in high-elevation cells. This descriptive pattern was not tested formally. Spatial dependence and spatial heterogeneity were outside the scope of a pooled analysis; consequently, no global model was formulated. These observational, cell-specific associations should not be interpreted as causal ENSO effects.

## 1. Introduction

Snow water equivalent (SWE) is the amount of liquid water contained in a snowpack and is relevant to seasonal water availability in the Pacific Northwest. Prior work has examined interannual climate variability and western U.S. snowpack [2], while regional studies have documented long-term changes in Cascade snowpack and their relationships with temperature and precipitation [3]. The El Niño–Southern Oscillation (ENSO) is a coupled ocean–atmosphere phenomenon; this analysis uses the monthly sea-surface-temperature anomaly in the Niño 3.4 region as its ENSO measure [4] to try to explain part of the large-scale coupled atmosphere–ocean circulation that govern the many factors that actually determine the SWE[enso_climate]. Although ENSO is not the best individual predictor of SWE, it is particularly valuable because its oscillations allow forecasts with longer lead times than other predictors, and because it is exogenous to SWE.

$$\text{ENSO} \rightarrow \{\text{TAVG, PRCP, other factors}\} \xrightarrow[\text{elevation}]{\text{subregion}} \text{SWE}$$

We estimate the association between seasonal Niño 3.4 and peak SWE for each occupied HUC6 watershed–elevation cell in the Pacific Northwest. Watershed and elevation are geographically related, and neighboring cells may share climate variability. The separate cell estimates characterize spatial variation in the observed network but do not constitute a formal test of watershed or elevation contrasts. The analysis is descriptive and does not identify a causal ENSO effect.

## 2. Data and methods

**Data sources.**
Monthly SWE and station metadata were obtained from the U.S. Department of Agriculture (USDA) Natural Resources Conservation Service (NRCS) Snowpack Telemetry (SNOTEL) network through the Air and Water Database (AWDB) application programming interface [1]. Monthly Niño 3.4 anomalies were obtained from the National Oceanic and Atmospheric Administration (NOAA) Physical Sciences Laboratory (PSL) time-series file [4]. The study area is hydrologic unit code 2 region 17, restricted to station elevations from 500–4,500 m.

| Source | Type | Variables |
|:--|:--|:--|
| SNOTEL | Nominal | station id, station name, huc6, zone name |
| SNOTEL | Discrete | season |
| SNOTEL | Continuous | TAVG, PRCP, SWE$^{*}$, latitude, longitude, elevation$^{*}$ |
| NOAA PSL | Continuous | ENSO$^{*}$ |

**Table 1.** Dataset variables. $^{*}$Used in the main analysis.

The source records cover available months between December 1980 and April 2026. A winter is labeled by its ending year. Most SNOTEL stations were installed around 1980 [3]. The retained analysis period spans 45 winters, from 1981/82 through 2025/26.

**Methods.**
SNOTEL and NOAA PSL data were retrieved for the study region (HUC2-17, 500-4500m) and period (1981/82–2025/26), explored, and preprocessed to the station–season level. Station elevations were discretized into global terciles, and crossing these with HUC6 subregions defined the analysis cells. Within each cell, station–season peak SWE was averaged with equal weights into one value per cell–season, so that each station contributes equally and each cell contributes at most one observation per winter. Averaged cell SWE was transformed as $\log(1+\mathrm{SWE})$ to reduce heteroskedasticity and to express the association as a percentage change in $1+\mathrm{SWE}$ per unit of Niño 3.4. In each cell, the transformed SWE was regressed on mean Niño 3.4 by ordinary least squares, with heteroskedasticity- and autocorrelation-consistent (HAC) standard errors to account for non-constant variance and residual serial dependence. Coefficient estimates were back-transformed as $100[\exp(\beta)-1]\%$.

$$\text{Sources} \xrightarrow{\text{acquisition}} \text{DS1} \xrightarrow{\text{condensation}} \text{DS2} \xrightarrow{\text{stratification}} \text{DS3} \xrightarrow{\text{estimation}} \text{Results}$$

## 3. Seasonal condensation

![Monthly SWE at Stampede Pass and the one-month-lagged Niño 3.4 SST anomaly, November 2023–April 2026.](./images/o2/swe_enso_monthly_stampede-pass.png)

**Figure 1** (label `fig:swe_enso_station`). Monthly SWE at Stampede Pass and the one-month-lagged Niño 3.4 SST anomaly, November 2023–April 2026.

**Condensation.**
Figure 4 shows monthly SWE at Stampede Pass, an illustrative station for the study region, alongside the preceding-month Niño 3.4 SST anomaly. Monthly SWE anomalies, computed relative to each station's calendar-month mean, were strongly autocorrelated at lag one (median station-specific $r=0.70$), as was the monthly Niño 3.4 series ($r=0.95$; Table 2).

| Series | Lag 1 month | Lag 12 months |
|:--|--:|--:|
| Raw SWE | $0.76$ (288) | $0.76$ (287) |
| SWE anomaly | $0.70$ (287) | $0.01$ (287) |
| Niño 3.4 | $0.95$ (544) | $-0.07$ (533) |

**Table 2.** Sample Pearson autocorrelations at the station–month level, before condensation. SWE values are medians of station-specific estimates; Niño 3.4 values are from the regional series. Parentheses give the number of stations (SWE) or valid lag pairs (Niño 3.4).

**Seasonal aggregation.**
The data were therefore aggregated to the station–season level, pairing the maximum monthly SWE observed from December through April with mean Niño 3.4 from the preceding November through March. Seasonal autocorrelation is weak for this December–April maximum SWE ($r=-0.02$ at lag one, $0.09$ at lag two) and for mean Niño 3.4 at lag one ($r=-0.07$; Table 3). Independence of SWE across seasons is physically plausible, since the snowpack melts almost completely each summer, but it is not assumed from the calendar alone. The lag-two autocorrelation of Niño 3.4 ($r=-0.36$, $n=43$) exceeds the rough approximate bound $\pm 2/\sqrt{n}\approx 0.30$, consistent with the alternation of ENSO phases. Aggregation redefined the unit of analysis at the seasonal level, so within-season dependence no longer needed to be modeled explicitly. Independence across seasons was not assumed.

| Series | Lag 1 season | Lag 2 seasons |
|:--|--:|--:|
| Peak SWE | $-0.02$ (287) | $0.09$ (286) |
| Mean Niño 3.4 | $-0.07$ (44) | $-0.36$ (43) |

**Table 3.** Sample Pearson autocorrelations at the station–season level, after condensation. Entries and parentheses as in Table 2.

**Invalid measurements.**
The station-season outcome requires five matching SWE observations and five monthly Niño 3.4 observations. In the current prepared DS3 dataset, 10,963 station-seasons meet this completeness criterion and no station-season is marked as excluded by the support filter. The current pooled station-season SWE–ENSO correlation is $r=-0.159585$ in the retained dataset. Because no observations were removed, this value does not provide evidence that a completeness filter is neutral or that other missingness mechanisms are absent.

**Effective sample size.**
Because all stations share the same $n=45$ seasonal Niño 3.4 values and subregions and elevations are spatially correlated (neighbor subregions are not independent), the effective sample size is far smaller than the number of station–season rows $N$. This motivates aggregation into cell–seasons and fitting a separate model for each cell. Each occupied cell has at most 45 seasonal observations; in the current dataset, cells contain 40–45 distinct seasons. Separate cell models do not, however, account for spatial dependence between cell estimates.

## 4. Cell stratification

**Cell definition and cell–season outcome.**
To estimate the SWE–ENSO association separately by watershed and elevation, each station–season was assigned to an analysis cell defined by its HUC6 subregion and one of three elevation classes. Eligible stations were deduplicated by station name for elevation classification; a stable station identifier was not available in the prepared analysis table. Global tercile cut-points were computed once from the 288 unique eligible stations and applied identically across subregions. The cut-points were 1,477.264 m and 1,880.616 m. The resulting low ($\leq 1{,}477.264$ m), mid ($>1{,}477.264$ and $\leq 1{,}880.616$ m), and high ($>1{,}880.616$ m) bands contained 96, 98, and 94 stations, respectively. A cell therefore represents the same elevation band wherever it occurs, but subregions differ in how many stations fall into each band. Across the 20 HUC6 subregions, 43 of the 60 possible subregion–tertile combinations contain stations and 17 are empty; empty combinations have no data or estimate. Ten occupied cells contain no more than two stations. HUC6 is used as a watershed proxy and not as a climate zone.
Station elevations were divided into global terciles using the name-deduplicated eligible station list. The cut-points were 1,477.264 m and 1,880.616 m; for display these are rounded to 1,477 m and 1,881 m, while assignments use the unrounded values. Each analysis cell is one HUC6 watershed crossed with one elevation tercile. HUC6 is used as a watershed proxy, not as a climate zone. Of the 60 possible combinations across 20 watersheds, 43 contain stations and 17 are empty. Empty combinations have no observations or estimates. Cell support was defined as at least 20 distinct cell–seasons; all 43 occupied cells exceed this floor, with 40–45 seasons each, so no cells or station–seasons were removed by the support filter.

**SWE mean by cell.**
For each cell–season, cell peak SWE was calculated as the equal-weighted mean of the peak SWE values of its member station–seasons, so that every contributing station has the same influence. The number of contributing station–seasons was stored alongside it as a measure of support. Both values are attached to every member station–season row, and consequently repeat across the rows of the same cell–season. The unit of estimation is the cell–season, so each model uses one value per winter and the repeated rows are collapsed before fitting.
For each cell and winter, cell peak SWE is the arithmetic mean of the peak SWE values at its contributing stations, with equal station weights.

**Invalid measurements.**
A cell was retained only if it contained at least 20 distinct cell–seasons (winters). The threshold counts winters, not station–season rows, because a cell with many stations but few winters carries no more information about the temporal association than a cell with one station over the same winters. It provides only a practical support safeguard: all 43 occupied cells contain 40–45 distinct seasons, so the filter removes no cells, station–season rows, or stations; all 10,963 rows from 288 stations remain. Thus, the current analysis population comprises the occupied combinations rather than all 60 possible combinations or the full SNOTEL network. The pooled SWE–ENSO correlation is unchanged by this filter because it removes no observations.

![Peak SWE declines over the record, so each cell model requires a temporal term. The one displayed is that of Stampede Pass' cell.](./images/o2/season_vs_swe_with_enso.png)

**Figure 2** (label `fig:season_swe_enso`). Peak SWE declines over the record, so each cell model requires a temporal term. The one displayed is that of Stampede Pass' cell.

![Seasonal peak SWE against mean Niño 3.4 at the cell where Stampede Pass belongs, shown for illustration. The spread around the relationship indicates that factors other than ENSO, including a long-term trend, contribute to SWE.](./images/o2/enso_vs_swe_stampede-pass.png)

**Figure 3** (label `fig:enso_swe_station`). Seasonal peak SWE against mean Niño 3.4 at the cell where Stampede Pass belongs, shown for illustration. The spread around the relationship indicates that factors other than ENSO, including a long-term trend, contribute to SWE.

**Time trend.**
Figures 2 and 3 illustrate two empirical patterns that inform the model specification. First, the median cell-level trend was $-0.0055$ log points per year (interquartile range $-0.0107$ to $-0.0018$), although individual trends ranged from $-0.0273$ to $0.0046$. Long-term changes unrelated to ENSO may contribute to these trends, so omitting time from the model could confound the ENSO association. Each cell-level model therefore includes a linear time term, so that the Niño 3.4 coefficient quantifies the association after adjustment for the linear temporal trend. Second, peak SWE tends to be higher during La Niña winters than during El Niño winters, but substantial variability within each ENSO phase suggests that the association may be modest and that cell-level estimates may be imprecise in many locations.

**SWE transformation.**
SWE was transformed as $\log(1+\mathrm{SWE})$ before modelling. The transformation accommodates zero-valued observations and reduces heteroskedasticity: the Koenker studentized Breusch–Pagan statistic decreased from 325.6 for raw cell-season SWE to 169.2 after transformation, but both tests rejected constant variance ($p<10^{-16}$). Consequently, the result is an association with $1+\mathrm{SWE}$ rather than a conventional log-SWE elasticity. A coefficient $\beta$ is reported as $100[\exp(\beta)-1]\%$ per $+1\,^{\circ}\mathrm{C}$ Niño 3.4.

## 5. Coefficient estimation

**Station-set stability.**
SNOTEL stations were installed and decommissioned throughout the record, so the mean SWE of a cell can change between winters because station composition changed. This can affect both the temporal trend and the association with Niño 3.4. As an exploratory sensitivity analysis, the cell models were refitted using stations observed in at least 90% of their available cell-seasons. This restriction removed 2,104 of 10,963 station–season records (19.2%); all 43 cell associations remained negative. The median absolute change in the reported percentage estimate was 0.07 percentage points, and the largest change was 5.42 percentage points. The full station set is retained for the primary analysis because it provides greater support, while the sensitivity result indicates that roster composition may be consequential in individual cells.

**Seasonal completeness and cell support.**
Table 4 lists, for each occupied cell, the number of stations, the number of winters spanned, and the number of cell–seasons available to the regression (points). No unsupported or unstable flag is applied: all occupied cells meet the 20-season support threshold, and the repository does not implement a separate instability criterion.
The 43 occupied cells contribute 1,920 unique cell–seasons. Ten cells have no more than two stations, and cell support ranges from 40 to 45 winters. Because all stations in a cell-season share the same seasonal Niño 3.4 value, station–season rows are not independent ENSO observations; the temporal unit for each cell model is the cell–season. Spatial dependence between neighboring cell estimates is not modeled.

**Standard errors.**
Residual serial dependence was assessed in each cell with the Durbin–Watson statistic. Across the 43 trend-adjusted models, values ranged from 1.61 to 2.34 with a median of 1.95. Standard errors were computed with the Newey–West heteroskedasticity- and autocorrelation-consistent (HAC) estimator, using a Bartlett kernel and three lags in every cell. The lag rule is $\lfloor4(T/100)^{2/9}\rfloor$, capped at $T-1$, and the observed cell support of 40–45 seasons gives $L=3$. The statsmodels HAC covariance uses the small-sample correction and a normal reference distribution (`use_t=False`).

**Model and inference.**
For each occupied cell $c$ and winter $t$, we fitted

$$\log\!\left(1+\overline{\mathrm{SWE}}_{c,t}\right)
=\alpha_c+\beta_c N_t+\gamma_c(t-\bar{t}_c)+\varepsilon_{c,t}, \tag{1}$$

where $N_t$ is seasonal Niño 3.4 in degrees Celsius and the centered time term adjusts for a linear trend. The estimand reported is $100\{\exp(\beta_c)-1\}$, the percent change in $1+\overline{\mathrm{SWE}}$ per $+1\,^{\circ}\mathrm{C}$ of Niño 3.4, conditional on the linear time trend. It is not an exact percent change in SWE itself, particularly at low SWE, and is not a ratio of arithmetic SWE means.

Standard errors use the Newey–West heteroskedasticity- and autocorrelation-consistent (HAC) covariance estimator with a Bartlett kernel. For each cell with $T$ consecutive annual observations, the maximum lag is $\lfloor4(T/100)^{2/9}\rfloor$; for the observed $T=40$–$45$, this gives three lags in every cell. The statsmodels fit applies its small-sample covariance correction and uses a normal reference distribution (`use_t=False`). Thus, the reported 95% intervals are normal HAC intervals, not $t(n-3)$ intervals. Durbin–Watson values from the trend-adjusted models are used descriptively, not as formal tests. Estimates and intervals are reported separately by cell without multiplicity adjustment.
Point estimates were back-transformed as $100[\exp(\hat\beta_c)-1]\%$, the reported percent change in $1+\overline{\mathrm{SWE}}$ per $+1\,^{\circ}\mathrm{C}$ of Niño 3.4. Because the exponential is monotone, 95% confidence intervals were obtained by exponentiating the endpoints of the normal HAC interval for $\beta_c$. These intervals are asymmetric on the percentage scale. Results are given in Table 4.

**Variance and temporal diagnostics.**
The Koenker studentized Breusch–Pagan statistic decreased from 325.6 on raw cell-season SWE to 169.2 after the $\log(1+\mathrm{SWE})$ transformation, but both tests rejected constant variance (both $p<10^{-16}$). The transformation therefore did not eliminate heteroskedasticity. Across the 43 trend-adjusted cell models, Durbin–Watson statistics had a median of 1.95 and ranged from 1.61 to 2.34. These summaries are descriptive; HAC standard errors were retained to allow for heteroskedasticity and residual serial dependence.

In an additive fixed-effects decomposition of station-season $\log(1+\mathrm{SWE})$, the combined station and season model explained 81.5% of the variance. Adding station effects after season effects accounted for 68.9% of total variance (conditional partial $R^2=0.788$); adding season effects after station effects accounted for 12.6% (conditional partial $R^2=0.405$). These conditional contributions are descriptive and need not sum to the combined $R^2$. We do not report F-test $p$-values: an independent-row reference would ignore repeated stations and shared, potentially serially dependent seasons.

The median estimated temporal coefficient $\gamma_c$ was $-0.0055$ log points per year (interquartile range $-0.0105$ to $-0.0025$). Separately, the mean station-climatology of the represented roster increased by an estimated 0.522 mm per year (HAC standard error 0.166, $p=0.003$). The latter describes changing station representation, not a within-station snowpack trend. A sensitivity analysis retained only stations observed in at least 90% of the seasons available in their cell. It removed 2,104 of 10,963 station–season rows (19.2%); all 43 cell coefficients remained negative. The median absolute change in the reported percent estimate was 0.07 percentage points, and the largest change was 5.42 points in cell 170601, elevation tercile 1. We retain the full station set as the primary analysis to preserve station support, while treating this sensitivity as evidence that some cell estimates depend on roster composition.

**Niño 3.4 associations.**
All 43 cell point estimates were negative. The median estimated change in $1+\overline{\mathrm{SWE}}$ was $-7.7\%$ per $+1\,^{\circ}\mathrm{C}$ of seasonal Niño 3.4, with a range from $-22.6\%$ to $-3.0\%$. Twenty-four of 43 unadjusted 95% HAC intervals excluded zero, and none indicated a positive association. The intervals are not multiplicity-adjusted; if all 43 null hypotheses were true and independent, about 2.2 intervals would be expected to exclude zero by chance. Cell estimates are spatially dependent, so that calculation is only a reference point, not a family-wise error estimate. The full cell results are in Table 4.
The unadjusted plots for HUC6 171100, elevation tercile 1 (the cell containing Stampede Pass), illustrate the temporal and ENSO–SWE patterns; they are not substitutes for the trend-adjusted models.

**Table 4.** Support and trend-adjusted Niño 3.4 association by HUC6 watershed and global elevation tercile. The estimate and interval are percent changes in $1+$ cell-season mean SWE per $+1\,^{\circ}\mathrm{C}$; intervals are unadjusted 95% normal HAC intervals. All occupied cells meet the 20-season support floor; the 17 empty combinations are omitted.

| HUC6 | Tercile | Stations | Seasons | Mean SWE (mm) | Estimate [95% interval] (%) |
|:--|--:|--:|--:|--:|:--|
| 170101 | 1 | 3 | 45 | 282.2 | $-7.66$ [$-13.04$, $-1.95$] |
| 170101 | 2 | 4 | 45 | 734.2 | $-7.53$ [$-12.58$, $-2.19$] |
| 170101 | 3 | 1 | 45 | 634.7 | $-5.34$ [$-12.42$, $2.31$] |
| 170102 | 1 | 3 | 45 | 273.6 | $-11.26$ [$-15.66$, $-6.64$] |
| 170102 | 2 | 18 | 45 | 617.2 | $-7.71$ [$-12.44$, $-2.73$] |
| 170102 | 3 | 15 | 45 | 571.9 | $-7.75$ [$-11.92$, $-3.39$] |
| 170103 | 1 | 5 | 45 | 398.8 | $-14.96$ [$-21.01$, $-8.45$] |
| 170103 | 2 | 3 | 45 | 714.8 | $-9.31$ [$-14.89$, $-3.36$] |
| 170200 | 1 | 9 | 45 | 481.5 | $-4.61$ [$-10.08$, $1.19$] |
| 170200 | 2 | 4 | 45 | 677.8 | $-4.19$ [$-8.54$, $0.37$] |
| 170300 | 1 | 4 | 45 | 698.3 | $-9.04$ [$-14.53$, $-3.20$] |
| 170300 | 2 | 5 | 45 | 852.3 | $-5.36$ [$-10.78$, $0.38$] |
| 170401 | 3 | 12 | 45 | 523.1 | $-6.94$ [$-13.52$, $0.14$] |
| 170402 | 2 | 2 | 40 | 274.2 | $-7.21$ [$-16.85$, $3.54$] |
| 170402 | 3 | 32 | 45 | 433.4 | $-4.64$ [$-12.11$, $3.47$] |
| 170501 | 1 | 1 | 40 | 132.3 | $-10.92$ [$-25.28$, $6.20$] |
| 170501 | 2 | 12 | 45 | 367.8 | $-5.64$ [$-13.74$, $3.21$] |
| 170501 | 3 | 17 | 45 | 520.9 | $-4.71$ [$-12.14$, $3.36$] |
| 170502 | 2 | 5 | 45 | 416.2 | $-6.33$ [$-13.58$, $1.53$] |
| 170601 | 1 | 2 | 45 | 105.8 | $-19.68$ [$-32.62$, $-4.27$] |
| 170601 | 2 | 4 | 45 | 460.0 | $-8.19$ [$-15.06$, $-0.75$] |
| 170601 | 3 | 2 | 45 | 497.7 | $-6.08$ [$-11.10$, $-0.77$] |
| 170602 | 2 | 2 | 45 | 423.5 | $-6.86$ [$-13.35$, $0.13$] |
| 170602 | 3 | 8 | 45 | 581.2 | $-5.63$ [$-11.91$, $1.10$] |
| 170603 | 1 | 3 | 42 | 537.3 | $-17.88$ [$-23.88$, $-11.40$] |
| 170603 | 2 | 5 | 44 | 1031.3 | $-8.12$ [$-14.92$, $-0.77$] |
| 170603 | 3 | 2 | 45 | 828.4 | $-11.50$ [$-15.87$, $-6.90$] |
| 170701 | 1 | 5 | 45 | 482.3 | $-17.27$ [$-26.22$, $-7.23$] |
| 170701 | 2 | 6 | 45 | 584.9 | $-10.77$ [$-18.02$, $-2.87$] |
| 170702 | 2 | 3 | 45 | 294.4 | $-6.52$ [$-15.25$, $3.11$] |
| 170703 | 1 | 1 | 45 | 307.4 | $-22.64$ [$-36.71$, $-5.45$] |
| 170703 | 2 | 6 | 45 | 535.0 | $-8.28$ [$-15.85$, $-0.04$] |
| 170800 | 1 | 16 | 45 | 764.8 | $-17.42$ [$-25.56$, $-8.38$] |
| 170800 | 2 | 1 | 45 | 1420.6 | $-11.17$ [$-16.72$, $-5.25$] |
| 170900 | 1 | 15 | 45 | 422.7 | $-22.06$ [$-30.67$, $-12.38$] |
| 170900 | 2 | 3 | 45 | 687.8 | $-15.62$ [$-24.70$, $-5.44$] |
| 171003 | 1 | 3 | 45 | 210.4 | $-14.34$ [$-26.82$, $0.28$] |
| 171003 | 2 | 3 | 45 | 484.2 | $-7.47$ [$-19.07$, $5.79$] |
| 171100 | 1 | 26 | 45 | 779.5 | $-15.01$ [$-21.42$, $-8.07$] |
| 171100 | 2 | 9 | 45 | 1242.4 | $-7.19$ [$-11.63$, $-2.53$] |
| 171100 | 3 | 1 | 44 | 1100.9 | $-4.41$ [$-10.61$, $2.23$] |
| 171200 | 2 | 3 | 45 | 171.5 | $-6.97$ [$-19.09$, $6.95$] |
| 171200 | 3 | 4 | 45 | 546.8 | $-3.02$ [$-13.13$, $8.26$] |

**Spatial interpretation.**
The estimated Niño 3.4 associations are negative in every occupied cell after adjustment for a linear temporal trend, but their magnitudes and interval widths differ. The cell-scale estimand is the percent change in $1+$ the arithmetic mean of station peak SWE, not a direct multiplicative change in SWE. Differences in baseline cell means (105.8–1,420.6 mm) and in station support make that distinction important.
Figure 4 provides the corresponding watershed-scale spatial context. The maps show point estimates for occupied HUC6–elevation combinations; gray outlines denote watersheds without an estimate in that elevation tercile. Estimates are consistently below 1.0 on the multiplicative scale, visually reflecting the negative model coefficients, although the map does not depict interval uncertainty or formally test spatial differences. The descriptive elevation medians are $-15.0\%$ (low), $-7.5\%$ (mid), and $-5.5\%$ (high) per $+1\,^{\circ}\mathrm{C}$ Niño 3.4. These summaries remain exploratory because the cell estimates share climate forcing and may share spatial dependence.

| ![Low](./images/geojson/huc6_low_coef.pdf) | ![Mid](./images/geojson/huc6_mid_coef.pdf) | ![High](./images/geojson/huc6_high_coef.pdf) |
|:--:|:--:|:--:|

**Figure 4** (label `fig:huc6_maps`). Spatial distribution of trend-adjusted Niño 3.4 coefficients across occupied HUC6 watershed–elevation cells. Panels show low, middle, and high global elevation terciles, from left to right. Map labels are multiplicative coefficient values, $\exp(\beta_c)$, for the effect of a $+1\,^{\circ}\mathrm{C}$ seasonal Niño 3.4 increase on $1+$ cell-season mean SWE; values below 1 correspond to negative percentage associations. Gray outlines indicate cells with no stations in the displayed elevation tercile.

**Conclusion.**
Across 43 occupied HUC6-by-elevation cells, the estimated association between seasonal Niño 3.4 and trend-adjusted peak SWE was negative, with a median change of $-7.7\%$ in $1+$ cell-mean SWE per $+1\,^{\circ}\mathrm{C}$. Twenty-four unadjusted 95% HAC intervals excluded zero. The descriptive elevation medians were $-15.0\%$ for low-elevation, $-7.5\%$ for mid-elevation, and $-5.5\%$ for high-elevation cells; this pattern was not tested formally. The station network is non-random, station coverage changes over time, and HUC6 watersheds are only spatial proxies. The linear time term adjusts for temporal trend but does not attribute it to warming or other mechanisms, and nearby cell estimates share the same climate forcing and may share spatial dependence. These results describe spatially varying associations in the observed network; they do not establish ENSO causation or statistically significant watershed or elevation contrasts.

**Data and code availability.**
The processed data and coefficient table are available in the Kaggle dataset [ENSO and SWE by zone and elevation in the Pacific Northwest](https://www.kaggle.com/datasets/nicomnguez/enso-and-swe-by-zone-and-elevation-pnw). The public GitHub repository URL for the analysis scripts and calculation summaries is to be added.

## References

1. U.S. Department of Agriculture, Natural Resources Conservation Service, National Water and Climate Center, "Air and Water Database (AWDB) REST API, v1." <https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1>; API documentation: <https://wcc.sc.egov.usda.gov/awdbRestApi/swagger-ui/index.html>.
2. D. R. Cayan, "Interannual climate variability and snowpack in the western United States," *Journal of Climate*, vol. 9, no. 5, pp. 928–948, 1996. <https://doi.org/10.1175/1520-0442(1996)009<0928:ICVASI>2.0.CO;2>.
3. P. W. Mote, A. F. Hamlet, and E. Salathé, "Has spring snowpack declined in the Washington Cascades?" *Hydrology and Earth System Sciences*, vol. 12, no. 1, pp. 193–206, 2008. [doi:10.5194/hess-12-193-2008](https://doi.org/10.5194/hess-12-193-2008).
4. NOAA Physical Sciences Laboratory, "Monthly Niño 3.4 anomaly index, long record (1870–present)," monthly time series in CSV. <https://psl.noaa.gov/data/timeseries/month/data/nino34.long.anom.csv>.