# 06 - Filter cells by distinct season support and write ds3

## Category
Data preparation - O3

## Plan step
Data preparation step 6

## Objective
Remove station-season rows belonging to cells with too little winter-year support and write `data/ds3.csv`.

## Implementation
- Work in `src/o3/ds3.py`.
- For each cell, count distinct cell-seasons (winter years), not station-season rows.
- Remove all station-season rows belonging to cells with fewer than 20 distinct cell-seasons.
- Retain cells with 20 or more distinct cell-seasons.

## Initial ds3 variables
`station_name`, `season`, `huc6`, `elevation_m`, `SWE_mm`, `n_SWE_mm`, `ENSO_c`, `n_ENSO_c`, `TAVG_c`, `n_TAVG_c`, `PRCP_mm`, `n_PRCP_mm`, `cell_SWE_c`, `cell_n_station-seasons`.

## Acceptance criteria
- A cell is retained only if it has at least 20 distinct winter-year cell-seasons.
- Distinct seasons are counted by winter year, not by number of station-season rows.
- Removing a row excludes the entire ineligible cell membership represented by that row.
- `data/ds3.csv` is written with the required variables and row grain.
