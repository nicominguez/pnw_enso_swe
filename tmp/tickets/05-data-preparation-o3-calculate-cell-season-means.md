# 05 - Calculate equal-weighted cell-season SWE means

## Category
Data preparation - O3

## Plan step
Data preparation step 5

## Objective
Aggregate valid station-season peak SWE values for each cell-season.

## Implementation
- Work in `src/o3/ds3.py`.
- Calculate `cell_SWE_c` as the equal-weighted mean of valid station-season peak SWE values.
- Calculate `cell_n_station-seasons` as the number of contributing station-seasons.
- Count distinct station-seasons rather than duplicated observations.
- Attach both values to every member station-season row, repeating each cell-season value for rows in the same cell-season.

## Acceptance criteria
- `cell_SWE_c` is the mean of valid station-season SWE values with equal station-season weighting.
- `cell_n_station-seasons` equals the number of station-seasons contributing to the mean.
- Values repeat consistently for all rows belonging to the same cell-season.
