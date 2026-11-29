# 03 - Filter incomplete station-seasons and write ds2

## Category
Data preparation - O2

## Plan step
Data preparation step 3

## Objective
Exclude station-seasons with insufficient SWE or ENSO observations and write the filtered station-season dataset.

## Implementation
- Work in `src/o2/ds2.py`.
- Remove station-seasons with fewer than five SWE observations or fewer than five matching ENSO months.
- Retain observation counts and station identifiers needed downstream.
- Write `data/ds2.csv`.

## Initial ds2 variables
`station_name`, `season`, `huc6`, `elevation_m`, `SWE_mm`, `n_SWE_mm`, `ENSO_c`, `n_ENSO_c`, `TAVG_c`, `n_TAVG_c`, `PRCP_mm`, `n_PRCP_mm`.

## Acceptance criteria
- No retained row has `n_SWE_mm < 5` or `n_ENSO_c < 5`.
- Retained station identifiers, watershed, elevation, seasonal values, and counts are complete enough for downstream cell assignment.
- `data/ds2.csv` is written with the intended station-season grain.
