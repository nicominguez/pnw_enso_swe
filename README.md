# ENSO and SWE in the Pacific Northwest

This analysis estimates separate, trend-adjusted associations between the November–March mean Niño 3.4 anomaly and December–April maximum monthly snow water equivalent (SWE). Station-season SWE maxima are averaged within occupied HUC6 watershed-proxy × global elevation-tercile cells for each winter. The analysis covers 288 SNOTEL stations, 43 occupied cells, and 45 winters (1981/82–2025/26). The model is linear in `log(1 + SWE)`. [`data/coeff.csv`](data/coeff.csv) reports `100 * (exp(beta) - 1)`, the percent change in `1 +` cell-mean SWE per +1 °C in Niño 3.4; its unadjusted 95% normal-reference HAC intervals are transformed to the same scale. The paper reports the first-order approximation `100 * beta`. These observational estimates are not causal and do not test watershed or elevation contrasts.

Processed data and coefficient estimates: [Kaggle dataset](https://www.kaggle.com/datasets/nicomnguez/enso-and-swe-by-zone-and-elevation-in-the-pnw?select=ds3.csv).
Paper: [paper/paper.pdf](paper/paper.pdf).

<div align="center">
  <img src="images/geojson/huc6_low_coef.png" width="32%" alt="ENSO coefficient estimates in the low-elevation tercile">
  <img src="images/geojson/huc6_mid_coef.png" width="32%" alt="ENSO coefficient estimates in the middle-elevation tercile">
  <img src="images/geojson/huc6_high_coef.png" width="32%" alt="ENSO coefficient estimates in the high-elevation tercile">
</div>

## Data pipeline

```mermaid
flowchart LR
    S["Sources: SNOTEL AWDB + NOAA PSL"]
    S --> D1["data/ds1.csv<br>station-month"]
    D1 --> D2["data/ds2.csv<br>station-season"]
    D2 --> D3["data/ds3.csv<br>cell-season"]
    D3 --> C["data/coeff.csv<br>cell estimates"]
```

## Files

| File | Description |
| --- | --- |
| [`data/ds1.csv`](data/ds1.csv) | Monthly station observations |
| [`data/ds2.csv`](data/ds2.csv) | Station-season data |
| [`data/ds3.csv`](data/ds3.csv) | Cell-season data |
| [`data/coeff.csv`](data/coeff.csv) | Cell-specific estimates and 95% confidence intervals |
| [`src/`](src/) | Data pipeline and analysis scripts |
| [`results/`](results/) | Calculation summaries and diagnostics |
| [`paper/paper.pdf`](paper/paper.pdf) | Project paper |

Code: [GitHub repository](https://github.com/nicominguez/pnw_enso_swe).

## Running

Run from the repository root. The first command fetches current data from AWDB and NOAA PSL and overwrites `data/ds1.csv`.

```bash
pip install -r requirements.txt

# Prepare data
python -m src.o1.ds1
python -m src.o2.ds2
python -m src.o3.ds3

# Statistical analyses and coefficient table
python -m src.o1.calc.summarize_ds1
python -m src.o2.calc.measure_temporal_autocorrelation
python -m src.o2.calc.measure_selection_bias
python -m src.o4.calc.measure_selection_bias
python -m src.o4.calc.measure_homoscedasticity
python -m src.o4.calc.measure_station_season_stability
python -m src.o4.calc.measure_station_set_sensitivity
python -m src.o4.calc.measure_support_and_durbin_watson
python -m src.o4.calc.measure_hac_parameters
python -m src.o4.coeff

# Plots
python -m src.o2.graphs.monthly_swe_enso
python -m src.o2.graphs.seasonal_relationships
```

## Findings

All 43 cell estimates are negative. The median is -7.71% (range: -22.64% to -3.02%); 24 of 43 unadjusted 95% intervals exclude zero. The table below reproduces [`data/coeff.csv`](data/coeff.csv); elevation bands are global station-elevation terciles. Estimates and interval endpoints are percentages.

<details>
<summary>Cell-specific coefficient estimates and 95% confidence intervals</summary>

| HUC6 | Elevation tercile | Estimate (%) | 95% CI lower | 95% CI upper |
| --- | --- | ---: | ---: | ---: |
| 170101 | Low | -7.66 | -13.04 | -1.95 |
| 170101 | Middle | -7.53 | -12.58 | -2.19 |
| 170101 | High | -5.34 | -12.42 | 2.31 |
| 170102 | Low | -11.26 | -15.66 | -6.64 |
| 170102 | Middle | -7.71 | -12.44 | -2.73 |
| 170102 | High | -7.75 | -11.92 | -3.39 |
| 170103 | Low | -14.96 | -21.01 | -8.45 |
| 170103 | Middle | -9.31 | -14.89 | -3.36 |
| 170200 | Low | -4.61 | -10.08 | 1.19 |
| 170200 | Middle | -4.19 | -8.54 | 0.37 |
| 170300 | Low | -9.04 | -14.53 | -3.20 |
| 170300 | Middle | -5.36 | -10.78 | 0.38 |
| 170401 | High | -6.94 | -13.52 | 0.14 |
| 170402 | Middle | -7.21 | -16.85 | 3.54 |
| 170402 | High | -4.64 | -12.11 | 3.47 |
| 170501 | Low | -10.92 | -25.28 | 6.20 |
| 170501 | Middle | -5.64 | -13.74 | 3.21 |
| 170501 | High | -4.71 | -12.14 | 3.36 |
| 170502 | Middle | -6.33 | -13.58 | 1.53 |
| 170601 | Low | -19.68 | -32.62 | -4.27 |
| 170601 | Middle | -8.19 | -15.06 | -0.75 |
| 170601 | High | -6.08 | -11.10 | -0.77 |
| 170602 | Middle | -6.86 | -13.35 | 0.13 |
| 170602 | High | -5.63 | -11.91 | 1.10 |
| 170603 | Low | -17.88 | -23.88 | -11.40 |
| 170603 | Middle | -8.12 | -14.92 | -0.77 |
| 170603 | High | -11.50 | -15.87 | -6.90 |
| 170701 | Low | -17.27 | -26.22 | -7.23 |
| 170701 | Middle | -10.77 | -18.02 | -2.87 |
| 170702 | Middle | -6.52 | -15.25 | 3.11 |
| 170703 | Low | -22.64 | -36.71 | -5.45 |
| 170703 | Middle | -8.28 | -15.85 | -0.04 |
| 170800 | Low | -17.42 | -25.56 | -8.38 |
| 170800 | Middle | -11.17 | -16.72 | -5.25 |
| 170900 | Low | -22.06 | -30.67 | -12.38 |
| 170900 | Middle | -15.62 | -24.70 | -5.44 |
| 171003 | Low | -14.34 | -26.82 | 0.28 |
| 171003 | Middle | -7.47 | -19.07 | 5.79 |
| 171100 | Low | -15.01 | -21.42 | -8.07 |
| 171100 | Middle | -7.19 | -11.63 | -2.53 |
| 171100 | High | -4.41 | -10.61 | 2.23 |
| 171200 | Middle | -6.97 | -19.09 | 6.95 |
| 171200 | High | -3.02 | -13.13 | 8.26 |

</details>
