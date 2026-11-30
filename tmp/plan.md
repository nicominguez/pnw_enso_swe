# Minimal SWE~ENSO by zone and elevation study plan

## Aim

Prepare data for a statistical study of the association between antecedent November-March
Niño 3.4 and peak SNOTEL snow water equivalent (SWE) observed on December 1
through April 1 in the HUC2-17 study area. This is an association study for
the eligible SNOTEL network, not a forecast or causal analysis.

## Global rules

- Keep data-preparation, statisitical-study and plotting in three separate categories. Dataset transformations and
  instance selection are done with pandas and live in `src/o_/ds_.py` and write versioned-grain
  datasets to `data/ds_.csv`. Study calculations are done with statsmodels and live in `src/o_/calc/` and
  write result artifacts to `results/res_.json`. Plot code is done with matplotlib and lives in `src/o_/graphs/` and saves the plots to `images/o_/`.
- Dataset files retain data-quality counts/flags and identifiers needed
  downstream (for example `n_SWE_c`, `cell_n_station-seasons`, and HUC6/cell
  keys). Study statistics such as Pearson R, tests, coefficients, intervals,
  and support/exclusion summaries stay in result files. Exact variables remain
  open and are not invented here
- Stick to the current repository skeleton.

## Plan matrix

| Step | Data preparation | Statistical analysis | Plotting |
|---|---|---|---|
| 1 (O1) | Fetch SNOTEL station metadata and monthly AWDB WTEQ, TAVG, and PRCP observations for HUC2-17 and 500-4,500 m, plus monthly NOAA PSL Niño 3.4. Convert WTEQ/PRCP to mm and TAVG to °C if not already done, and write unit-explicit columns to `data/ds1.csv` at station-month grain. A fetch overwrites `ds1.csv`. Initial dataset 1 variables: `{station_name, month, year,TAVG,PRCP,SWE,station_name,latitude,longitude,elevation_m,huc6,enso}`. | Initial ds1.csv dimensions (rows, stations, seasons, zones, elevation range). |  |
| 2 (O2) | Condense station-month observations into station-seasons labelled by the following winter year. For winter year Y, use SWE observations from December 1 (Y-1) through April 1 (Y), and pair them with Niño 3.4 from November (Y-1) through March (Y), shifting Niño one month earlier than the SWE observation month. Calculate station-season peak SWE and mean Niño 3.4. Retain TAVG/PRCP as QC-only seasonal summaries, plus observation counts and relevant quality flags. Condensation changes temporal resolution; it is not assumed to reduce autocorrelation. | r Pearson in before and after month-to-season condensation with lag to measure temporal autocorrelation decrease. | Plot `swe_enso_monthly_stampede-pass.png`. |
| 3 (O2) | Exclude station-seasons with fewer than five SWE observations (`n_SWE_mm`) or fewer than five matching ENSO months `n_ENSO_c`. Write the station-season dataset to `data/ds2.csv`; retain the observation counts and needed station identifiers. Initial dataset 2 variables: `{station_name,season,huc6,elevation_m,SWE_mm,n_SWE_mm,ENSO_c,n_ENSO_c,TAVG_c,n_TAVG_c,PRCP_mm,n_PRCP_mm}`. | Number of rows stations, and r Pearson bias measurement in dropping seasons to confirm not only snowy seasons are being removed, for example. | Plot `season_vs_swe_with_enso.png` and `enso_vs_swe_sampede-pass.png`. Caption includes need for temporal term in final model. |
| 4 (O3) | Assign each station-season to a cell defined by HUC6 watershed and one of three global elevation tertiles. Keep the row grain at station-season and carry the station/cell identifiers forward. HUC6 is a watershed proxy, not a climate zone. | Calculate tertile cut-points once from unique eligible stations and apply the same cut-points across HUC6 groups. |  |
| 5 (O3) | For each cell-season, calculate `cell_SWE_c` as the equal-weighted mean of the valid station-season peak SWE values and `cell_n_station-seasons` as the number of station-seasons contributing to that mean. Attach these cell-season values to each member station-season row; values repeat for rows in the same cell-season. |  |  |
| 6 (O3) | Count distinct cell-seasons (winter years) per cell, not station-season rows. Remove all station-season rows belonging to cells with fewer than 20 distinct cell-seasons; retain cells with 20 or more. Write the resulting dataset to `data/ds3.csv`. Initial dataset 3 variables: `{station_name,season,huc6,elevation_m,SWE_mm,n_SWE_mm,ENSO_c,n_ENSO_c,TAVG_c,n_TAVG_c,PRCP_mm,n_PRCP_mm,cell_SWE_c,cell_n_station-seasons}`. | Number of rows stations, and r Pearson bias measurement in dropping seasons to confirm not only snowy seasons are being removed, for example. |  |
| 7 (O3) | Include `log1pSWE_mm` as a dimension in the dataset. | Homoscedasticity test results for SWE before/after transformation. |  |
| 8 (O3) |  | Significance in station vs season to see if set of stations tracked changes over time, potentially affecting `SWE~ENSO` signal. |  |
| 9 (O3) |  | Counts in stations, seasons, seasons before and after condensation, total points after condensation and DW per cell to justify HAC. No spatial because its external in the sense of a global factor in selected models (one per zone). |  |
| 10 (O3) |  | HAC parameters calculations. |  |
| 11 (O3) |  | Coefficient back-transformed confidence intervals and unbiased estimates. | Plot `coeff_HAC_intervals.png`. |