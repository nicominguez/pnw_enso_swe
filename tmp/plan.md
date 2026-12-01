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
- Stick to the current repository skeleton. Write the bare minimum amount of slop and always take the most simple and minimal route when at an intersection. Target LOC for any file is under 100.
- O3 ends when `data/ds3.csv` is prepared. Inference using that dataset belongs to O4,
  lives in `src/o4/calc/`, and writes to `results/res4.json`. The final coefficient
  table is written by `src/o4/coeff.py` to `data/coeff.csv`; it is not a plot.

## Plan matrix

<table style="width: 100%; table-layout: fixed;">
<colgroup>
<col style="width: 8%;">
<col style="width: 30.67%;">
<col style="width: 30.67%;">
<col style="width: 30.66%;">
</colgroup>
<thead>
<tr><th>Step</th><th>Data preparation</th><th>Statistical analysis</th><th>Plotting</th></tr>
</thead>
<tbody>
<tr>
<td>1 (O1)</td>
<td><strong>Ticket 01.</strong> Fetch SNOTEL station metadata and monthly AWDB WTEQ, TAVG, and PRCP observations for HUC2-17 and 500-4,500 m, plus monthly NOAA PSL Niño 3.4. Convert WTEQ/PRCP to mm and TAVG to °C if not already done, and write unit-explicit columns to <code>data/ds1.csv</code> at station-month grain. A fetch overwrites <code>ds1.csv</code>. Initial dataset 1 variables: {station_name, month, year, TAVG, PRCP, SWE, latitude, longitude, elevation_m, huc6, enso}.</td>
<td><strong>Ticket 08.</strong> Initial ds1.csv dimensions (rows, stations, seasons, zones, elevation range).</td>
<td></td>
</tr>
<tr>
<td>2 (O2)</td>
<td><strong>Ticket 02.</strong> Condense station-month observations into station-seasons labelled by the following winter year. For winter year Y, use SWE observations from December 1 (Y-1) through April 1 (Y), and pair them with Niño 3.4 from November (Y-1) through March (Y), shifting Niño one month earlier than the SWE observation month. Calculate station-season peak SWE and mean Niño 3.4. Retain TAVG/PRCP as QC-only seasonal summaries, plus observation counts and relevant quality flags. Condensation changes temporal resolution; it is not assumed to reduce autocorrelation.</td>
<td><strong>Ticket 09.</strong> r Pearson before and after month-to-season condensation with lag to measure temporal autocorrelation decrease.</td>
<td><strong>Ticket 18.</strong> Plot <code>swe_enso_monthly_stampede-pass.png</code>.</td>
</tr>
<tr>
<td>3 (O2)</td>
<td><strong>Ticket 03.</strong> Exclude station-seasons with fewer than five SWE observations (<code>n_SWE_mm</code>) or fewer than five matching ENSO months (<code>n_ENSO_c</code>). Write the station-season dataset to <code>data/ds2.csv</code>; retain the observation counts and needed station identifiers. Initial dataset 2 variables: {station_name, season, huc6, elevation_m, SWE_mm, n_SWE_mm, ENSO_c, n_ENSO_c, TAVG_c, n_TAVG_c, PRCP_mm, n_PRCP_mm}.</td>
<td><strong>Ticket 10.</strong> Number of rows and stations, and an r Pearson bias measurement when dropping seasons to confirm that not only snowy seasons are being removed.</td>
<td><strong>Ticket 19.</strong> Plot <code>season_vs_swe_with_enso.png</code> and <code>enso_vs_swe_sampede-pass.png</code>. Caption includes need for temporal term in final model.</td>
</tr>
<tr>
<td>4 (O3)</td>
<td><strong>Ticket 04.</strong> Assign each station-season to a cell defined by HUC6 watershed and one of three global elevation tertiles. Keep the row grain at station-season and carry the station/cell identifiers forward. HUC6 is a watershed proxy, not a climate zone.</td>
<td><strong>Ticket 11.</strong> Calculate tertile cut-points once from unique eligible stations and apply the same cut-points across HUC6 groups.</td>
<td></td>
</tr>
<tr>
<td>5 (O3)</td>
<td><strong>Ticket 05.</strong> For each cell-season, calculate <code>cell_SWE_c</code> as the equal-weighted mean of the valid station-season peak SWE values and <code>cell_n_station-seasons</code> as the number of station-seasons contributing to that mean. Attach these cell-season values to each member station-season row; values repeat for rows in the same cell-season.</td>
<td></td>
<td></td>
</tr>
<tr>
<td>6 (O3)</td>
<td><strong>Ticket 06.</strong> Count distinct cell-seasons (winter years) per cell, not station-season rows. Remove all station-season rows belonging to cells with fewer than 20 distinct cell-seasons; retain cells with 20 or more. Write the resulting dataset to <code>data/ds3.csv</code>. Initial dataset 3 variables: {station_name, season, huc6, elevation_m, SWE_mm, n_SWE_mm, ENSO_c, n_ENSO_c, TAVG_c, n_TAVG_c, PRCP_mm, n_PRCP_mm, cell_SWE_c, cell_n_station-seasons}.</td>
<td><strong>Ticket 12 (O4).</strong> Number of rows and stations, and a Pearson-r comparison before/after filtering cells with fewer than 20 seasons.</td>
<td></td>
</tr>
<tr>
<td>7 (O3)</td>
<td><strong>Ticket 07.</strong> Include <code>log1pSWE_mm</code> as a dimension in the dataset.</td>
<td><strong>Ticket 13 (O4).</strong> Homoscedasticity test results for SWE before/after transformation.</td>
<td></td>
</tr>
<tr>
<td>8 (O4)</td>
<td></td>
<td><strong>Ticket 14.</strong> Significance in station vs season to see if set of stations tracked changes over time, potentially affecting <code>SWE~ENSO</code> signal.</td>
<td></td>
</tr>
<tr>
<td>9 (O4)</td>
<td></td>
<td><strong>Ticket 15.</strong> Counts in stations, seasons, seasons before and after condensation, total points after condensation, and Durbin-Watson per cell to justify HAC. No spatial because it is external in the sense of a global factor in selected models (one per zone).</td>
<td></td>
</tr>
<tr>
<td>10 (O4)</td>
<td></td>
<td><strong>Ticket 16.</strong> HAC parameter calculations.</td>
<td></td>
</tr>
<tr>
<td>11 (O4)</td>
<td></td>
<td><strong>Ticket 17.</strong> Coefficient back-transformed confidence intervals and unbiased estimates considering general downtrend for external factors. Write coefficient estimates and intervals to <code>data/coeff.csv</code></td>
<td><strong>Ticket 20.</strong> Shade map HUC6 maps with estimate distance from 1 with red scale.</td>
</tr>
</tbody>
</table>
