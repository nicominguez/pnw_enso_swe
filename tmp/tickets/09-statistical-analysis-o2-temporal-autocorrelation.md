# 09 - Measure temporal autocorrelation before and after condensation

## Category
Statistical analysis - O2

## Plan step
Statistical analysis step 2

## Objective
Calculate lagged temporal autocorrelation for monthly SWE, monthly SWE anomalies, monthly ENSO, seasonal peak SWE, and seasonal mean ENSO.

## Implementation
- Work under `src/o2/calc/`.
- For monthly series, calculate lag-1-month and lag-12-month correlations for raw SWE, station-specific SWE anomalies, and ENSO.
- Define each monthly SWE anomaly as SWE minus that station's mean SWE for the same calendar month across all available years.
- For seasonal series, use station-season peak SWE and one mean ENSO value per season; calculate lag-1-season and lag-2-season correlations.
- Calculate SWE correlations within each station and report station-level results plus the median and range. Calculate ENSO once as its own series, not once per station.
- Use only observations exactly the specified lag apart; do not bridge missing months. Report the valid pair count for each coefficient.
- Write explicit, labeled series, lags, coefficients, and pair counts to `results/res2.json`.

## Acceptance criteria
- Monthly SWE, SWE anomaly, and ENSO autocorrelation are reported separately at lags 1 and 12 months.
- Seasonal peak SWE and mean ENSO autocorrelation are reported separately at lags 1 and 2 seasons.
- SWE station-level coefficients and their median/range, single-series ENSO coefficients, and valid pair counts are reported.
- No lag calculation treats observations separated by a missing time step as adjacent.
